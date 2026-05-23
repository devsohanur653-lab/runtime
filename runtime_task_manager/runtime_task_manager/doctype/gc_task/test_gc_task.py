# Copyright (c) 2026, Sohanur Rahman and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today, flt


class TestGCTaskCalculations(FrappeTestCase):
	"""Unit tests for GC Task calculations"""

	def test_item_amount_calculation(self):
		"""Test that item amounts are calculated correctly"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"

		gc_task.append("items", {
			"item_code": "_Test Item",
			"item_name": "Test Item",
			"qty": 2,
			"rate": 1000
		})

		gc_task.calculate_item_amounts()

		self.assertEqual(gc_task.items[0].amount, 2000)

	def test_totals_calculation(self):
		"""Test that totals are calculated correctly"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"

		gc_task.append("items", {
			"item_code": "_Test Item",
			"item_name": "Test Item",
			"qty": 2,
			"rate": 1000
		})
		gc_task.append("items", {
			"item_code": "_Test Item 2",
			"item_name": "Test Item 2",
			"qty": 1,
			"rate": 500
		})

		gc_task.calculate_item_amounts()
		gc_task.calculate_totals()

		self.assertEqual(gc_task.total, 2500)
		self.assertEqual(gc_task.grand_total, 2500)
		self.assertEqual(gc_task.rounded_total, 2500)

	def test_discount_amount_calculation(self):
		"""Test that discount amount is applied correctly"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"
		gc_task.discount_amount = 100

		gc_task.append("items", {
			"item_code": "_Test Item",
			"item_name": "Test Item",
			"qty": 1,
			"rate": 1000
		})

		gc_task.calculate_item_amounts()
		gc_task.calculate_totals()

		self.assertEqual(gc_task.total, 1000)
		self.assertEqual(gc_task.grand_total, 900)

	def test_discount_percentage_calculation(self):
		"""Test that discount percentage is applied correctly"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"
		gc_task.discount_percentage = 10

		gc_task.append("items", {
			"item_code": "_Test Item",
			"item_name": "Test Item",
			"qty": 1,
			"rate": 1000
		})

		gc_task.calculate_item_amounts()
		gc_task.calculate_totals()

		self.assertEqual(gc_task.total, 1000)
		self.assertEqual(gc_task.discount_amount, 100)
		self.assertEqual(gc_task.grand_total, 900)

	def test_payment_status_draft(self):
		"""Test payment status is Draft when no payments"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.rt_total = 0
		gc_task.si_total = 0
		gc_task.rounded_total = 1000

		gc_task.update_payment_status()

		self.assertEqual(gc_task.paid_status, "Draft")

	def test_payment_status_partly_paid(self):
		"""Test payment status is Partly Paid when partial payment"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.rt_total = 500
		gc_task.si_total = 0
		gc_task.rounded_total = 1000

		gc_task.update_payment_status()

		self.assertEqual(gc_task.paid_status, "Partly Paid")

	def test_payment_status_paid(self):
		"""Test payment status is Paid when fully paid"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.rt_total = 500
		gc_task.si_total = 500
		gc_task.rounded_total = 1000

		gc_task.update_payment_status()

		self.assertEqual(gc_task.paid_status, "Paid")

	def test_payment_status_over_paid(self):
		"""Test payment status is Over Paid when overpaid"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.rt_total = 800
		gc_task.si_total = 500
		gc_task.rounded_total = 1000

		gc_task.update_payment_status()

		self.assertEqual(gc_task.paid_status, "Over Paid")

	def test_amount_owed_when_returned(self):
		"""Test amount owed calculation when returned"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.is_returned = 1
		gc_task.rt_total = 500
		gc_task.si_total = 300
		gc_task.rounded_total = 1000

		gc_task.calculate_amount_owed()

		self.assertEqual(gc_task.amount_owed, 800)  # Total paid amount

	def test_amount_owed_when_not_returned(self):
		"""Test amount owed is zero when not returned"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.is_returned = 0
		gc_task.rt_total = 500
		gc_task.si_total = 300
		gc_task.rounded_total = 1000

		gc_task.calculate_amount_owed()

		self.assertEqual(gc_task.amount_owed, 0)


class TestGCTaskIntegration(FrappeTestCase):
	"""Integration tests for GC Task with database operations"""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		# Create test data if needed
		cls.create_test_data()

	@classmethod
	def create_test_data(cls):
		"""Create test data for integration tests"""
		# Ensure test company exists
		if not frappe.db.exists("Company", "_Test Company"):
			company = frappe.new_doc("Company")
			company.company_name = "_Test Company"
			company.country = "India"
			company.default_currency = "INR"
			company.flags.ignore_permissions = True
			company.insert()

		# Ensure test customer exists
		if not frappe.db.exists("Customer", "_Test Customer"):
			customer = frappe.new_doc("Customer")
			customer.customer_name = "_Test Customer"
			customer.customer_type = "Individual"
			customer.flags.ignore_permissions = True
			customer.insert()

		# Ensure test sales person exists
		if not frappe.db.exists("Sales Person", "_Test Sales Person"):
			sp = frappe.new_doc("Sales Person")
			sp.sales_person_name = "_Test Sales Person"
			sp.flags.ignore_permissions = True
			sp.insert()

		# Ensure test item exists
		if not frappe.db.exists("Item", "_Test GC Item"):
			item = frappe.new_doc("Item")
			item.item_code = "_Test GC Item"
			item.item_name = "Test GC Item"
			item.item_group = "All Item Groups"
			item.stock_uom = "Nos"
			item.flags.ignore_permissions = True
			item.insert()

	def test_gc_task_submit(self):
		"""Test GC Task submission"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"

		gc_task.append("items", {
			"item_code": "_Test GC Item",
			"item_name": "Test GC Item",
			"qty": 1,
			"rate": 1000
		})

		gc_task.flags.ignore_permissions = True
		gc_task.insert()
		gc_task.submit()

		self.assertEqual(gc_task.docstatus, 1)
		self.assertEqual(gc_task.gc_status, "Open")

	def test_gc_task_log_creation(self):
		"""Test that logs are created on GC Task actions"""
		gc_task = frappe.new_doc("GC Task")
		gc_task.company = "_Test Company"
		gc_task.party_type = "Customer"
		gc_task.party_name = "_Test Customer"
		gc_task.posting_date = today()
		gc_task.sales_person = "_Test Sales Person"

		gc_task.append("items", {
			"item_code": "_Test GC Item",
			"item_name": "Test GC Item",
			"qty": 1,
			"rate": 1000
		})

		gc_task.flags.ignore_permissions = True
		gc_task.insert()

		# Check if creation log exists
		logs = frappe.get_all(
			"GC Task Log",
			filters={"gc_task": gc_task.name, "action": "Created"}
		)
		self.assertGreater(len(logs), 0)

		# Submit and check submission log
		gc_task.submit()
		logs = frappe.get_all(
			"GC Task Log",
			filters={"gc_task": gc_task.name, "action": "Submitted"}
		)
		self.assertGreater(len(logs), 0)

	def tearDown(self):
		"""Clean up test data"""
		frappe.db.rollback()
