# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"label": _("Sales Invoice"),
			"fieldname": "sales_invoice",
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 150
		},
		{
			"label": _("Posting Date"),
			"fieldname": "posting_date",
			"fieldtype": "Date",
			"width": 100
		},
		{
			"label": _("Customer"),
			"fieldname": "customer",
			"fieldtype": "Link",
			"options": "Customer",
			"width": 150
		},
		{
			"label": _("Item Type"),
			"fieldname": "item_type",
			"fieldtype": "Data",
			"width": 120
		},
		{
			"label": _("Item Code"),
			"fieldname": "item_code",
			"fieldtype": "Link",
			"options": "Item",
			"width": 120
		},
		{
			"label": _("Weight (gm)"),
			"fieldname": "weight",
			"fieldtype": "Float",
			"width": 100
		},
		{
			"label": _("Purity"),
			"fieldname": "purity",
			"fieldtype": "Float",
			"width": 80
		},
		{
			"label": _("Carat"),
			"fieldname": "carat",
			"fieldtype": "Float",
			"width": 80
		},
		{
			"label": _("Pcs"),
			"fieldname": "pcs",
			"fieldtype": "Int",
			"width": 60
		},
		{
			"label": _("Rate"),
			"fieldname": "rate",
			"fieldtype": "Currency",
			"width": 100
		},
		{
			"label": _("Amount"),
			"fieldname": "amount",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Lot/Batch"),
			"fieldname": "lot_batch",
			"fieldtype": "Data",
			"width": 100
		},
		{
			"label": _("Purchase Receipt"),
			"fieldname": "purchase_entry",
			"fieldtype": "Link",
			"options": "Purchase Receipt",
			"width": 150
		},
		{
			"label": _("SI Grand Total"),
			"fieldname": "grand_total",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Alternative Total"),
			"fieldname": "alternative_total",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Cash Amount"),
			"fieldname": "cash_amount",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Status"),
			"fieldname": "settlement_status",
			"fieldtype": "Data",
			"width": 100
		},
		{
			"label": _("Company"),
			"fieldname": "company",
			"fieldtype": "Link",
			"options": "Company",
			"width": 150
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)

	data = frappe.db.sql("""
		SELECT
			si.name AS sales_invoice,
			si.posting_date,
			si.customer,
			sia.item_type,
			sia.item_code,
			sia.weight,
			sia.purity,
			sia.carat,
			sia.pcs,
			sia.rate,
			sia.amount,
			sia.lot_batch,
			sia.purchase_entry,
			si.grand_total,
			si.custom_alternative_total AS alternative_total,
			si.custom_cash_amount AS cash_amount,
			si.custom_alternative_settlement_status AS settlement_status,
			si.company
		FROM `tabSales Invoice` si
		INNER JOIN `tabSI Alternative Item` sia ON sia.parent = si.name
		WHERE si.custom_is_alternative_settlement = 1
		AND si.docstatus = 1
		{conditions}
		ORDER BY si.posting_date DESC, si.name, sia.idx
	""".format(conditions=conditions), filters, as_dict=1)

	return data


def get_conditions(filters):
	conditions = []

	if filters.get("company"):
		conditions.append("AND si.company = %(company)s")

	if filters.get("from_date"):
		conditions.append("AND si.posting_date >= %(from_date)s")

	if filters.get("to_date"):
		conditions.append("AND si.posting_date <= %(to_date)s")

	if filters.get("customer"):
		conditions.append("AND si.customer = %(customer)s")

	if filters.get("item_type"):
		conditions.append("AND sia.item_type = %(item_type)s")

	if filters.get("settlement_status"):
		conditions.append("AND si.custom_alternative_settlement_status = %(settlement_status)s")

	return " ".join(conditions)
