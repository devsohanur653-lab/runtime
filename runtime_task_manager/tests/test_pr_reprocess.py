# Copyright (c) 2026, Sohanur Rahman and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import flt, today

from erpnext.stock.doctype.purchase_receipt.test_purchase_receipt import make_purchase_receipt
from runtime_task_manager.events.purchase_receipt import create_reprocess_from_pr


class TestPRReprocess(FrappeTestCase):
	"""Integration test: cancelled PR → Runtime Job + Repack Stock Entry"""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.ensure_gc_materials()

	@classmethod
	def ensure_gc_materials(cls):
		for item_code in ("GCGOLD", "GCDIAMOND", "GCSTONE", "GCPOLKI"):
			if frappe.db.exists("Item", item_code):
				continue
			item = frappe.new_doc("Item")
			item.item_code = item_code
			item.item_name = item_code
			item.item_group = "All Item Groups"
			item.stock_uom = "Nos"
			item.is_stock_item = 1
			item.flags.ignore_permissions = True
			item.insert()

	def test_pr_reprocess_creates_runtime_job_and_stock_entry(self):
		"""Cancelled Purchase Receipt reprocess path creates Runtime Job and Repack"""
		if not frappe.db.exists("Company", "_Test Company"):
			self.skipTest("ERPNext _Test Company not available")

		pr = make_purchase_receipt(
			company="_Test Company",
			qty=2,
			rate=100,
			do_not_save=False,
		)
		pr.flags.ignore_permissions = True
		pr.save()
		pr.submit()
		pr.cancel()

		self.assertEqual(pr.docstatus, 2)

		result = create_reprocess_from_pr(pr.name)
		self.assertTrue(result.get("runtime_job"))
		self.assertTrue(result.get("stock_entry"))

		rj = frappe.get_doc("Runtime Job", result["runtime_job"])
		self.assertEqual(rj.docstatus, 1)
		self.assertEqual(rj.type, "In")
		self.assertEqual(rj.in_type, "GC Purchase")
		self.assertEqual(rj.purchase_receipt, pr.name)
		self.assertEqual(flt(rj.amount), flt(pr.grand_total))

		se = frappe.get_doc("Stock Entry", result["stock_entry"])
		self.assertEqual(se.stock_entry_type, "Repack")
		finished_items = [row.item_code for row in se.items if row.is_finished_item]
		self.assertTrue(any(code in finished_items for code in ("GCGOLD", "GCDIAMOND", "GCSTONE", "GCPOLKI")))

	def tearDown(self):
		frappe.db.rollback()
