# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, today


def validate(doc, method):
	"""Validate alternative settlement items and calculate totals"""
	if doc.get("custom_is_alternative_settlement"):
		calculate_alternative_totals(doc)


def on_submit(doc, method):
	"""Update GC Task SI Total when Sales Invoice is submitted"""
	update_gc_task_si_total(doc)

	# Process alternative settlement items
	if doc.get("custom_is_alternative_settlement") and doc.get("custom_alternative_items"):
		process_alternative_settlement(doc)


def on_cancel(doc, method):
	"""Update GC Task SI Total when Sales Invoice is cancelled"""
	update_gc_task_si_total(doc)

	# Cancel associated Purchase Receipts
	if doc.get("custom_is_alternative_settlement") and doc.get("custom_alternative_items"):
		cancel_alternative_settlement(doc)


def update_gc_task_si_total(doc):
	"""Update SI Total on linked GC Task"""
	gc_task = doc.get("custom_gc_task")
	if not gc_task:
		return

	# Check if GC Task exists
	if not frappe.db.exists("GC Task", gc_task):
		return

	gc_doc = frappe.get_doc("GC Task", gc_task)

	# Calculate SI Total from all submitted Sales Invoices linked to this GC Task
	si_total = frappe.db.sql("""
		SELECT COALESCE(SUM(grand_total), 0)
		FROM `tabSales Invoice`
		WHERE custom_gc_task = %s
		AND docstatus = 1
	""", (gc_task,))[0][0]

	gc_doc.db_set("si_total", flt(si_total), update_modified=False)
	gc_doc.run_method("update_payment_status")
	gc_doc.run_method("update_gc_status")


def calculate_alternative_totals(doc):
	"""Calculate alternative total and remaining cash amount"""
	alternative_total = 0

	for row in doc.get("custom_alternative_items", []):
		# Calculate row amount based on weight/pcs and rate
		if row.weight and row.rate:
			row.amount = flt(row.weight) * flt(row.rate)
		elif row.pcs and row.rate:
			row.amount = flt(row.pcs) * flt(row.rate)
		elif row.carat and row.rate:
			row.amount = flt(row.carat) * flt(row.rate)
		else:
			row.amount = flt(row.rate)

		alternative_total += flt(row.amount)

	doc.custom_alternative_total = alternative_total
	doc.custom_cash_amount = flt(doc.grand_total) - alternative_total

	# Set initial status
	if not doc.custom_alternative_settlement_status:
		doc.custom_alternative_settlement_status = "Pending"


def process_alternative_settlement(doc):
	"""Create Purchase Receipts for old items received as alternative settlement"""
	items_to_process = []

	for row in doc.get("custom_alternative_items", []):
		if row.amount > 0 and not row.purchase_entry:
			items_to_process.append(row)

	if not items_to_process:
		doc.db_set("custom_alternative_settlement_status", "Processed", update_modified=False)
		return

	# Group items by type for Purchase Receipt creation
	pr = create_purchase_receipt_for_alternative_items(doc, items_to_process)

	if pr:
		# Update rows with Purchase Receipt reference
		for row in items_to_process:
			frappe.db.set_value("SI Alternative Item", row.name, "purchase_entry", pr.name)

		doc.db_set("custom_alternative_settlement_status", "Processed", update_modified=False)
		frappe.msgprint(_("Purchase Receipt {0} created for alternative settlement items").format(pr.name))


def create_purchase_receipt_for_alternative_items(si_doc, items):
	"""Create a Purchase Receipt for old gold, raw materials, etc."""
	# Get or create a default supplier for alternative settlement
	supplier = get_alternative_settlement_supplier(si_doc.company)

	if not supplier:
		frappe.throw(_("Please configure an Alternative Settlement Supplier for this company"))

	pr = frappe.new_doc("Purchase Receipt")
	pr.supplier = supplier
	pr.company = si_doc.company
	pr.posting_date = today()
	pr.set_posting_time = 1

	# Get default warehouse
	default_warehouse = frappe.db.get_single_value("Stock Settings", "default_warehouse")

	for row in items:
		item_code = row.item_code
		if not item_code:
			# Use default item code based on item_type
			item_code = get_default_item_for_type(row.item_type)

		if not item_code:
			frappe.throw(_("Please specify Item Code for {0} or configure default items").format(row.item_type))

		qty = row.weight or row.pcs or row.carat or 1

		pr.append("items", {
			"item_code": item_code,
			"qty": qty,
			"rate": flt(row.amount) / flt(qty) if qty else row.rate,
			"warehouse": default_warehouse,
			"description": f"{row.item_type}: {row.description or ''}"
		})

	pr.flags.ignore_permissions = True
	pr.insert()
	pr.submit()

	return pr


def get_alternative_settlement_supplier(company):
	"""Get or create a default supplier for alternative settlement purchases"""
	supplier_name = f"Alternative Settlement - {company}"

	if frappe.db.exists("Supplier", supplier_name):
		return supplier_name

	# Check if there's a configured supplier in company settings
	# For now, return None to prompt user to configure
	return None


def get_default_item_for_type(item_type):
	"""Get default item code based on item type"""
	item_mapping = {
		"Old Gold": "GCGOLD",
		"Raw Materials": "GCGOLD",
		"Stones/Diamonds": "GCDIAMOND",
		"Polki": "GCPOLKI",
		"Approved Valuables": None
	}

	item_code = item_mapping.get(item_type)

	if item_code and frappe.db.exists("Item", item_code):
		return item_code

	return None


def cancel_alternative_settlement(doc):
	"""Cancel Purchase Receipts created for alternative settlement"""
	for row in doc.get("custom_alternative_items", []):
		if row.purchase_entry:
			pr_doc = frappe.get_doc("Purchase Receipt", row.purchase_entry)
			if pr_doc.docstatus == 1:
				pr_doc.flags.ignore_permissions = True
				pr_doc.cancel()

			# Clear the reference
			frappe.db.set_value("SI Alternative Item", row.name, "purchase_entry", None)

	doc.db_set("custom_alternative_settlement_status", "Pending", update_modified=False)
