# Copyright (c) 2026, Sohanur Rahman and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import flt, today


class TestRuntimeJobValidation(FrappeTestCase):
	"""Unit tests for Runtime Job validation helpers"""

	def test_validate_type_fields_in_requires_in_type(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "In"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_in_gc_purchase_requires_pr(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "In"
		job.in_type = "GC Purchase"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_in_old_gold_requires_gross_wt(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "In"
		job.in_type = "Old Gold"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_out_requires_out_type(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "Out"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_out_gc_invoice_requires_gc_link(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "Out"
		job.out_type = "GC Invoice"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_transfer_requires_to_company(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "Transfer"
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()

	def test_validate_type_fields_transfer_same_company(self):
		job = frappe.new_doc("Runtime Job")
		job.type = "Transfer"
		job.from_company = "_Test Company"
		job.to_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_type_fields()



class TestRuntimeJobIntegration(FrappeTestCase):
	"""Integration tests for Runtime Job with database operations"""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.ensure_test_masters()

	@classmethod
	def ensure_test_masters(cls):
		if not frappe.db.exists("Company", "_Test Company"):
			company = frappe.new_doc("Company")
			company.company_name = "_Test Company"
			company.abbr = "_TC"
			company.country = "India"
			company.default_currency = "INR"
			company.flags.ignore_permissions = True
			company.insert()

		if not frappe.db.exists("Company", "_Test Company 2"):
			company = frappe.new_doc("Company")
			company.company_name = "_Test Company 2"
			company.abbr = "_TC2"
			company.country = "India"
			company.default_currency = "INR"
			company.flags.ignore_permissions = True
			company.insert()

		if not frappe.db.exists("Customer", "_Test Customer"):
			customer = frappe.new_doc("Customer")
			customer.customer_name = "_Test Customer"
			customer.customer_type = "Individual"
			customer.flags.ignore_permissions = True
			customer.insert()

		if not frappe.db.exists("Sales Person", "_Test Sales Person"):
			sp = frappe.new_doc("Sales Person")
			sp.sales_person_name = "_Test Sales Person"
			sp.flags.ignore_permissions = True
			sp.insert()

		if not frappe.db.exists("Item", "_Test GC Item"):
			item = frappe.new_doc("Item")
			item.item_code = "_Test GC Item"
			item.item_name = "Test GC Item"
			item.item_group = "All Item Groups"
			item.stock_uom = "Nos"
			item.is_stock_item = 1
			item.flags.ignore_permissions = True
			item.insert()

	def make_gc_task(self, grand_total=1000):
		gc = frappe.new_doc("GC Task")
		gc.company = "_Test Company"
		gc.party_type = "Customer"
		gc.party_name = "_Test Customer"
		gc.posting_date = today()
		gc.sales_person = "_Test Sales Person"
		gc.append(
			"items",
			{
				"item_code": "_Test GC Item",
				"item_name": "Test GC Item",
				"qty": 1,
				"rate": grand_total,
			},
		)
		gc.flags.ignore_permissions = True
		gc.insert()
		gc.submit()
		return gc

	def make_runtime_job_gc_invoice(self, gc_link, amount=500):
		job = frappe.new_doc("Runtime Job")
		job.naming_series = "RT-.MM.-.YY.-.####."
		job.from_company = "_Test Company"
		job.type = "Out"
		job.out_type = "GC Invoice"
		job.posting_date = today()
		job.amount = amount
		job.gc_link = gc_link
		job.flags.ignore_permissions = True
		job.insert()
		job.submit()
		return job

	def test_validate_gc_link_rejects_cancelled_gc_task(self):
		"""Cannot link Runtime Job to a cancelled GC Task"""
		gc = self.make_gc_task(1000)
		gc.cancel()

		job = frappe.new_doc("Runtime Job")
		job.type = "Out"
		job.out_type = "GC Invoice"
		job.gc_link = gc.name
		job.from_company = "_Test Company"
		job.posting_date = today()
		job.amount = 100

		with self.assertRaises(frappe.ValidationError):
			job.validate_gc_link()

	def test_update_gc_task_rt_total(self):
		"""Submitting GC Invoice Runtime Job updates GC Task rt_total"""
		gc = self.make_gc_task(1000)
		self.make_runtime_job_gc_invoice(gc.name, 400)
		self.make_runtime_job_gc_invoice(gc.name, 100)

		rt_total = frappe.db.get_value("GC Task", gc.name, "rt_total")
		self.assertEqual(flt(rt_total), 500)

	def test_create_paired_transfer(self):
		"""Transfer submit creates paired Runtime Job in opposite company"""
		job = frappe.new_doc("Runtime Job")
		job.naming_series = "RT-.MM.-.YY.-.####."
		job.from_company = "_Test Company"
		job.to_company = "_Test Company 2"
		job.type = "Transfer"
		job.posting_date = today()
		job.amount = 250
		job.flags.ignore_permissions = True
		job.insert()
		job.submit()

		self.assertTrue(job.linked_transfer)
		paired = frappe.get_doc("Runtime Job", job.linked_transfer)
		self.assertEqual(paired.docstatus, 1)
		self.assertEqual(paired.from_company, "_Test Company 2")
		self.assertEqual(paired.to_company, "_Test Company")
		self.assertEqual(paired.linked_transfer, job.name)

	def test_cancel_paired_transfer(self):
		"""Cancelling transfer cancels the paired Runtime Job"""
		job = frappe.new_doc("Runtime Job")
		job.naming_series = "RT-.MM.-.YY.-.####."
		job.from_company = "_Test Company"
		job.to_company = "_Test Company 2"
		job.type = "Transfer"
		job.posting_date = today()
		job.amount = 250
		job.flags.ignore_permissions = True
		job.insert()
		job.submit()

		paired_name = job.linked_transfer
		job.cancel()

		paired_docstatus = frappe.db.get_value("Runtime Job", paired_name, "docstatus")
		self.assertEqual(paired_docstatus, 2)

	def tearDown(self):
		frappe.db.rollback()
