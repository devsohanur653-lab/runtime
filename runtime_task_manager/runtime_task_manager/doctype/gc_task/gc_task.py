# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, rounded, today, getdate


class GCTask(Document):
	def validate(self):
		self.calculate_item_amounts()
		self.calculate_totals()
		self.calculate_rt_total()
		self.calculate_si_total()
		self.update_payment_status()
		self.update_gc_status()
		self.calculate_amount_owed()

	def after_insert(self):
		self.create_log("Created", details=f"GC Task created with grand total {self.grand_total}")

	def on_submit(self):
		self.update_gc_status()
		self.create_log("Submitted", new_status=self.gc_status)

	def on_cancel(self):
		self.create_log("Cancelled", old_status=self.gc_status, new_status="Cancelled")

	def on_update_after_submit(self):
		self.calculate_amount_owed()
		if self.is_returned and self.return_status == "Processed":
			self.process_return()

	def create_log(self, action, old_status=None, new_status=None, details=None,
				   linked_document_type=None, linked_document=None):
		"""Create a log entry for this GC Task"""
		from runtime_task_manager.runtime_task_manager.doctype.gc_task_log.gc_task_log import create_gc_task_log
		create_gc_task_log(
			gc_task=self.name,
			action=action,
			old_status=old_status,
			new_status=new_status,
			details=details,
			linked_document_type=linked_document_type,
			linked_document=linked_document
		)

	def calculate_item_amounts(self):
		"""Calculate amount for each item row"""
		for row in self.items:
			row.amount = flt(row.qty) * flt(row.rate)

	def calculate_totals(self):
		"""Calculate total, discount, and grand total"""
		self.total = sum(flt(row.amount) for row in self.items)

		discount = flt(self.discount_amount)
		if flt(self.discount_percentage):
			discount = self.total * flt(self.discount_percentage) / 100

		self.discount_amount = discount
		self.grand_total = self.total - discount
		self.rounded_total = rounded(self.grand_total)

	def calculate_rt_total(self):
		"""Calculate RT Total from linked Runtime Job entries (GC Invoice type)"""
		if not self.name or self.is_new():
			return

		rt_total = frappe.db.sql("""
			SELECT COALESCE(SUM(amount), 0)
			FROM `tabRuntime Job`
			WHERE gc_link = %s
			AND out_type = 'GC Invoice'
			AND docstatus = 1
		""", (self.name,))[0][0]

		self.rt_total = flt(rt_total)

	def calculate_si_total(self):
		"""Calculate SI Total from linked Sales Invoices"""
		if not self.name or self.is_new():
			return

		# Query Sales Invoices with custom_gc_task = this doc
		si_total = frappe.db.sql("""
			SELECT COALESCE(SUM(grand_total), 0)
			FROM `tabSales Invoice`
			WHERE custom_gc_task = %s
			AND docstatus = 1
		""", (self.name,))[0][0]

		self.si_total = flt(si_total)

	def update_payment_status(self):
		"""Update payment status based on RT Total + SI Total vs Grand Total"""
		total_paid = flt(self.rt_total) + flt(self.si_total)
		grand_total = flt(self.rounded_total) or flt(self.grand_total)

		if not total_paid:
			self.paid_status = "Draft"
		elif total_paid < grand_total:
			self.paid_status = "Partly Paid"
		elif total_paid == grand_total:
			self.paid_status = "Paid"
		else:
			self.paid_status = "Over Paid"

	def update_gc_status(self):
		"""Update GC Status based on payment and delivery status"""
		total_paid = flt(self.rt_total) + flt(self.si_total)
		grand_total = flt(self.rounded_total) or flt(self.grand_total)

		if self.docstatus == 2:
			self.gc_status = "Cancelled"
		elif not total_paid:
			self.gc_status = "Open"
		elif total_paid < grand_total:
			self.gc_status = "Partially Paid"
		elif total_paid >= grand_total:
			if self.delivery_status == "Delivered":
				self.gc_status = "Closed"
			else:
				self.gc_status = "Processed"

		# Update in database if called from external method
		if self.docstatus == 1:
			self.db_set("gc_status", self.gc_status, update_modified=False)
			self.db_set("paid_status", self.paid_status, update_modified=False)

	def calculate_amount_owed(self):
		"""Calculate amount owed by company to customer when returned"""
		if self.is_returned:
			grand_total = flt(self.rounded_total) or flt(self.grand_total)
			total_paid = flt(self.rt_total) + flt(self.si_total)
			self.amount_owed = total_paid  # Company owes customer the paid amount
		else:
			self.amount_owed = 0

	def process_return(self):
		"""Process return - create Purchase Order for subcontracting"""
		if not self.return_serial_no:
			frappe.throw(_("Return Serial No is mandatory to process return"))

		if self.return_purchase_order:
			return  # Already processed

		# Create Purchase Order
		po = frappe.new_doc("Purchase Order")
		po.supplier = self.party_name if self.party_type == "Supplier" else None
		po.company = self.company
		po.transaction_date = today()
		po.schedule_date = today()

		# Add items from GC Task
		for row in self.items:
			po.append("items", {
				"item_code": row.item_code,
				"item_name": row.item_name,
				"qty": row.qty,
				"rate": row.rate,
				"schedule_date": today()
			})

		po.flags.ignore_permissions = True
		po.insert()

		self.db_set("return_purchase_order", po.name, update_modified=False)

		frappe.msgprint(_("Purchase Order {0} created for return processing").format(po.name))

	def can_create_sales_invoice(self):
		"""Check if Sales Invoice can be created (rt_total != grand_total)"""
		grand_total = flt(self.rounded_total) or flt(self.grand_total)
		return flt(self.rt_total) != grand_total


@frappe.whitelist()
def get_gc_task_for_si(gc_task_name):
	"""Get GC Task details for creating Sales Invoice"""
	gc_doc = frappe.get_doc("GC Task", gc_task_name)

	if gc_doc.docstatus != 1:
		frappe.throw(_("GC Task must be submitted to create Sales Invoice"))

	grand_total = flt(gc_doc.rounded_total) or flt(gc_doc.grand_total)
	remaining_amount = grand_total - flt(gc_doc.rt_total) - flt(gc_doc.si_total)

	if remaining_amount <= 0:
		frappe.throw(_("No remaining amount to invoice"))

	return {
		"gc_task": gc_doc.name,
		"customer": gc_doc.party_name if gc_doc.party_type == "Customer" else None,
		"party_type": gc_doc.party_type,
		"party_name": gc_doc.party_name,
		"company": gc_doc.company,
		"grand_total": grand_total,
		"rt_total": gc_doc.rt_total,
		"si_total": gc_doc.si_total,
		"remaining_amount": remaining_amount,
		"items": [
			{
				"item_code": row.item_code,
				"item_name": row.item_name,
				"qty": row.qty,
				"rate": row.rate,
				"amount": row.amount
			}
			for row in gc_doc.items
		]
	}


@frappe.whitelist()
def create_sales_invoice(gc_task_name):
	"""Create Sales Invoice from GC Task"""
	gc_doc = frappe.get_doc("GC Task", gc_task_name)

	if gc_doc.docstatus != 1:
		frappe.throw(_("GC Task must be submitted to create Sales Invoice"))

	if gc_doc.party_type != "Customer":
		frappe.throw(_("Sales Invoice can only be created for Customer party type"))

	grand_total = flt(gc_doc.rounded_total) or flt(gc_doc.grand_total)
	remaining_amount = grand_total - flt(gc_doc.rt_total) - flt(gc_doc.si_total)

	if remaining_amount <= 0:
		frappe.throw(_("No remaining amount to invoice"))

	si = frappe.new_doc("Sales Invoice")
	si.customer = gc_doc.party_name
	si.company = gc_doc.company
	si.posting_date = today()
	si.custom_gc_task = gc_doc.name

	for row in gc_doc.items:
		si.append("items", {
			"item_code": row.item_code,
			"item_name": row.item_name,
			"qty": row.qty,
			"rate": row.rate,
			"amount": row.amount
		})

	si.flags.ignore_permissions = True
	si.insert()

	# Log the action
	gc_doc.create_log(
		"Sales Invoice Created",
		details=f"Sales Invoice {si.name} created",
		linked_document_type="Sales Invoice",
		linked_document=si.name
	)

	return si.name


@frappe.whitelist()
def initiate_return(gc_task_name, serial_no):
	"""Initiate return on a GC Task"""
	gc_doc = frappe.get_doc("GC Task", gc_task_name)

	if gc_doc.docstatus != 1:
		frappe.throw(_("GC Task must be submitted to initiate return"))

	if gc_doc.is_returned:
		frappe.throw(_("Return already initiated for this GC Task"))

	gc_doc.is_returned = 1
	gc_doc.return_serial_no = serial_no
	gc_doc.return_date = today()
	gc_doc.return_status = "Unprocessed"
	gc_doc.save()

	# Log the action
	gc_doc.create_log(
		"Return Initiated",
		new_status="Unprocessed",
		details=f"Return initiated with Serial No: {serial_no}"
	)

	return {"message": _("Return initiated successfully")}


@frappe.whitelist()
def process_gc_return(gc_task_name):
	"""Process a GC Task return - change status to Processed and create PO"""
	gc_doc = frappe.get_doc("GC Task", gc_task_name)

	if gc_doc.docstatus != 1:
		frappe.throw(_("GC Task must be submitted"))

	if not gc_doc.is_returned:
		frappe.throw(_("Return not initiated for this GC Task"))

	if gc_doc.return_status == "Processed":
		frappe.throw(_("Return already processed"))

	if not gc_doc.return_serial_no:
		frappe.throw(_("Return Serial No is mandatory to process return"))

	gc_doc.return_status = "Processed"
	gc_doc.save()

	# Log the action
	gc_doc.create_log(
		"Return Processed",
		old_status="Unprocessed",
		new_status="Processed",
		details=f"Return processed. PO: {gc_doc.return_purchase_order or 'N/A'}",
		linked_document_type="Purchase Order" if gc_doc.return_purchase_order else None,
		linked_document=gc_doc.return_purchase_order
	)

	return {
		"message": _("Return processed successfully"),
		"purchase_order": gc_doc.return_purchase_order
	}


@frappe.whitelist()
def create_repack_stock_entry(gc_task_name):
	"""Create Stock Entry Repack from GC Task items"""
	gc_doc = frappe.get_doc("GC Task", gc_task_name)

	if gc_doc.docstatus != 1:
		frappe.throw(_("GC Task must be submitted"))

	# Get default warehouse
	default_warehouse = frappe.db.get_single_value("Stock Settings", "default_warehouse")

	se = frappe.new_doc("Stock Entry")
	se.stock_entry_type = "Repack"
	se.company = gc_doc.company
	se.posting_date = today()

	# Source items from GC Task
	for row in gc_doc.items:
		se.append("items", {
			"item_code": row.item_code,
			"qty": row.qty,
			"s_warehouse": default_warehouse,
			"is_finished_item": 0
		})

	# Target items - GC Raw Materials (GCGOLD, GCDIAMOND, etc.)
	# These item codes should be configured in the system
	gc_items = ["GCGOLD", "GCDIAMOND", "GCSTONE", "GCPOLKI"]

	for gc_item in gc_items:
		if frappe.db.exists("Item", gc_item):
			se.append("items", {
				"item_code": gc_item,
				"qty": 1,  # This should be calculated based on weights
				"t_warehouse": default_warehouse,
				"is_finished_item": 1
			})

	se.flags.ignore_permissions = True
	se.insert()

	# Log the action
	gc_doc.create_log(
		"Repack Created",
		details=f"Stock Entry Repack {se.name} created",
		linked_document_type="Stock Entry",
		linked_document=se.name
	)

	return se.name
