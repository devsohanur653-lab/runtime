# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class RuntimeJob(Document):
	def validate(self):
		self.validate_type_fields()
		self.validate_gc_link()

	def after_insert(self):
		self.create_log("Created", details=f"Runtime Job created: {self.type} - Amount: {self.amount}")

	def on_submit(self):
		self.update_gc_task_rt_total()
		self.create_paired_transfer()
		self.create_log("Submitted", details=f"{self.type} submitted")

		# Log GC Task link if applicable
		if self.gc_link:
			self.create_log(
				"GC Task Linked",
				details=f"Linked to GC Task {self.gc_link}",
				linked_document_type="GC Task",
				linked_document=self.gc_link
			)

	def on_cancel(self):
		self.update_gc_task_rt_total()
		self.cancel_paired_transfer()
		self.create_log("Cancelled", details=f"{self.type} cancelled")

	def create_log(self, action, old_status=None, new_status=None, details=None,
				   linked_document_type=None, linked_document=None):
		"""Create a log entry for this Runtime Job"""
		from runtime_task_manager.runtime_task_manager.doctype.runtime_job_log.runtime_job_log import create_runtime_job_log
		create_runtime_job_log(
			runtime_job=self.name,
			action=action,
			old_status=old_status,
			new_status=new_status,
			details=details,
			linked_document_type=linked_document_type,
			linked_document=linked_document
		)

	def validate_type_fields(self):
		"""Validate mandatory fields based on type/in_type/out_type"""
		if self.type == "In":
			if not self.in_type:
				frappe.throw(_("In Type is mandatory when Type is 'In'"))
			if self.in_type == "GC Purchase" and not self.purchase_receipt:
				frappe.throw(_("Purchase Receipt is mandatory for GC Purchase"))
			if self.in_type in ["Old Gold", "Old Soft Sale Return"] and not self.gross_wt:
				frappe.throw(_("Gross Weight is mandatory for {0}").format(self.in_type))
			if self.in_type == "Sale Return (GC Product Return)" and not self.ln_serial_no:
				frappe.throw(_("Guarantee Card No is mandatory for Sale Return"))

		elif self.type == "Out":
			if not self.out_type:
				frappe.throw(_("Out Type is mandatory when Type is 'Out'"))
			if self.out_type == "GC Invoice" and not self.gc_link:
				frappe.throw(_("GC Task is mandatory for GC Invoice"))
			if self.out_type == "Expense" and not self.expense_head:
				frappe.throw(_("Expense Head is mandatory for Expense"))
			if self.out_type == "Bank Deposit / Sales Invoice" and not self.bank_name:
				frappe.throw(_("Bank Name is mandatory for Bank Deposit / Sales Invoice"))
			if self.out_type in ["Customer Cash Return", "Vendor Payment"]:
				if not self.party_type or not self.party:
					frappe.throw(_("Party is mandatory for {0}").format(self.out_type))

		elif self.type == "Transfer":
			if not self.to_company:
				frappe.throw(_("To Company is mandatory for Transfer"))
			if self.from_company == self.to_company:
				frappe.throw(_("From Company and To Company cannot be the same"))

	def validate_gc_link(self):
		"""Validate GC Task link when out_type is GC Invoice"""
		if self.out_type == "GC Invoice" and self.gc_link:
			gc_doc = frappe.get_doc("GC Task", self.gc_link)
			if gc_doc.docstatus == 2:
				frappe.throw(_("Cannot link to cancelled GC Task {0}").format(self.gc_link))

	def update_gc_task_rt_total(self):
		"""Update RT Total on linked GC Task when out_type is GC Invoice"""
		if self.out_type != "GC Invoice" or not self.gc_link:
			return

		gc_doc = frappe.get_doc("GC Task", self.gc_link)

		# Calculate RT Total from all submitted Runtime Jobs linked to this GC Task
		rt_total = frappe.db.sql("""
			SELECT COALESCE(SUM(amount), 0)
			FROM `tabRuntime Job`
			WHERE gc_link = %s
			AND out_type = 'GC Invoice'
			AND docstatus = 1
		""", (self.gc_link,))[0][0]

		gc_doc.db_set("rt_total", flt(rt_total), update_modified=False)
		gc_doc.run_method("update_gc_status")

	def create_paired_transfer(self):
		"""Create paired Runtime Job for Transfer type"""
		if self.type != "Transfer" or self.linked_transfer:
			return

		paired_job = frappe.new_doc("Runtime Job")
		paired_job.naming_series = self.naming_series
		paired_job.from_company = self.to_company
		paired_job.to_company = self.from_company
		paired_job.type = "Transfer"
		paired_job.posting_date = self.posting_date
		paired_job.amount = self.amount
		paired_job.party_type = self.party_type
		paired_job.party = self.party
		paired_job.remarks = _("Paired transfer from {0}").format(self.name)
		paired_job.linked_transfer = self.name
		paired_job.flags.ignore_permissions = True
		paired_job.insert()
		paired_job.submit()

		# Link back to this document
		self.db_set("linked_transfer", paired_job.name, update_modified=False)

		# Log the transfer creation
		self.create_log(
			"Transfer Created",
			details=f"Paired transfer {paired_job.name} created to {self.to_company}",
			linked_document_type="Runtime Job",
			linked_document=paired_job.name
		)

	def cancel_paired_transfer(self):
		"""Cancel paired Runtime Job when this transfer is cancelled"""
		if self.type != "Transfer" or not self.linked_transfer:
			return

		paired_doc = frappe.get_doc("Runtime Job", self.linked_transfer)
		if paired_doc.docstatus == 1:
			paired_doc.flags.ignore_permissions = True
			paired_doc.cancel()
