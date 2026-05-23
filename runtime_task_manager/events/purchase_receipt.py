# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, today


@frappe.whitelist()
def create_reprocess_from_pr(purchase_receipt_name, reprocess_type="Reprocess"):
	"""Create Runtime Job and Stock Entry Repack from cancelled Purchase Receipt"""
	pr_doc = frappe.get_doc("Purchase Receipt", purchase_receipt_name)

	if pr_doc.docstatus != 2:
		frappe.throw(_("Purchase Receipt must be cancelled to create reprocess"))

	# Create Runtime Job with type = In, in_type = GC Purchase
	rj = frappe.new_doc("Runtime Job")
	rj.naming_series = "RT-.MM.-.YY.-.####."
	rj.from_company = pr_doc.company
	rj.type = "In"
	rj.in_type = "GC Purchase"
	rj.posting_date = today()
	rj.amount = flt(pr_doc.grand_total)
	rj.purchase_receipt = pr_doc.name
	rj.party_type = "Supplier"
	rj.party = pr_doc.supplier
	rj.remarks = _("Reprocess from cancelled Purchase Receipt {0}").format(pr_doc.name)
	rj.flags.ignore_permissions = True
	rj.flags.ignore_links = True
	rj.insert()
	rj.submit()

	# Create Stock Entry Repack
	se = create_repack_from_pr(pr_doc)

	return {
		"runtime_job": rj.name,
		"stock_entry": se
	}


def create_repack_from_pr(pr_doc):
	"""Create Stock Entry Repack from Purchase Receipt items"""
	default_warehouse = frappe.db.get_single_value("Stock Settings", "default_warehouse")

	se = frappe.new_doc("Stock Entry")
	se.stock_entry_type = "Repack"
	se.company = pr_doc.company
	se.posting_date = today()

	# Source items from PR (these go out)
	for row in pr_doc.items:
		se.append("items", {
			"item_code": row.item_code,
			"qty": row.qty,
			"s_warehouse": row.warehouse or default_warehouse,
			"serial_no": row.serial_no,
			"is_finished_item": 0
		})

	# Target items - GC Raw Materials
	gc_items = ["GCGOLD", "GCDIAMOND", "GCSTONE", "GCPOLKI"]

	for gc_item in gc_items:
		if frappe.db.exists("Item", gc_item):
			se.append("items", {
				"item_code": gc_item,
				"qty": 1,
				"t_warehouse": default_warehouse,
				"is_finished_item": 1
			})

	se.flags.ignore_permissions = True
	se.insert()

	return se.name


def generate_mi_number(serial_no, price, melt_date=None):
	"""Generate MI Number in format: MI-{FY}-{price/100}-{month}"""
	from frappe.utils import getdate, get_fiscal_year

	if not melt_date:
		melt_date = today()

	date_obj = getdate(melt_date)
	fy = get_fiscal_year(date_obj, as_dict=True)
	fy_short = fy.get("name", "")[-2:] if fy else str(date_obj.year)[-2:]

	price_code = int(flt(price) / 100)
	month = str(date_obj.month).zfill(2)

	mi_number = f"MI-{fy_short}-{price_code}-{month}"

	# Update Serial No with MI Number
	if serial_no and frappe.db.exists("Serial No", serial_no):
		frappe.db.set_value("Serial No", serial_no, {
			"custom_mi_number": mi_number,
			"custom_melt_date": melt_date
		})

	return mi_number
