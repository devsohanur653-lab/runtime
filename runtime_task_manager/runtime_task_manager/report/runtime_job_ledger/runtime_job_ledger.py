# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	summary = get_summary(data, filters)
	return columns, data, None, None, summary


def get_columns():
	return [
		{
			"label": _("Runtime Job"),
			"fieldname": "name",
			"fieldtype": "Link",
			"options": "Runtime Job",
			"width": 140
		},
		{
			"label": _("Date"),
			"fieldname": "posting_date",
			"fieldtype": "Date",
			"width": 100
		},
		{
			"label": _("Company"),
			"fieldname": "from_company",
			"fieldtype": "Link",
			"options": "Company",
			"width": 150
		},
		{
			"label": _("Type"),
			"fieldname": "type",
			"fieldtype": "Data",
			"width": 80
		},
		{
			"label": _("Sub Type"),
			"fieldname": "sub_type",
			"fieldtype": "Data",
			"width": 150
		},
		{
			"label": _("Party Type"),
			"fieldname": "party_type",
			"fieldtype": "Data",
			"width": 100
		},
		{
			"label": _("Party"),
			"fieldname": "party",
			"fieldtype": "Dynamic Link",
			"options": "party_type",
			"width": 150
		},
		{
			"label": _("GC Task"),
			"fieldname": "gc_link",
			"fieldtype": "Link",
			"options": "GC Task",
			"width": 120
		},
		{
			"label": _("In Amount"),
			"fieldname": "in_amount",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Out Amount"),
			"fieldname": "out_amount",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Balance"),
			"fieldname": "balance",
			"fieldtype": "Currency",
			"width": 120
		},
		{
			"label": _("Remarks"),
			"fieldname": "remarks",
			"fieldtype": "Data",
			"width": 200
		}
	]


def get_data(filters):
	conditions = get_conditions(filters)

	data = frappe.db.sql("""
		SELECT
			rj.name,
			rj.posting_date,
			rj.from_company,
			rj.type,
			CASE
				WHEN rj.type = 'In' THEN rj.in_type
				WHEN rj.type = 'Out' THEN rj.out_type
				ELSE CONCAT(rj.from_company, ' → ', rj.to_company)
			END as sub_type,
			rj.party_type,
			rj.party,
			rj.gc_link,
			CASE WHEN rj.type = 'In' THEN rj.amount ELSE 0 END as in_amount,
			CASE WHEN rj.type = 'Out' THEN rj.amount ELSE 0 END as out_amount,
			rj.remarks
		FROM `tabRuntime Job` rj
		WHERE rj.docstatus = 1
		{conditions}
		ORDER BY rj.posting_date, rj.creation
	""".format(conditions=conditions), filters, as_dict=1)

	# Calculate running balance
	balance = 0
	for row in data:
		balance += flt(row.in_amount) - flt(row.out_amount)
		row["balance"] = balance

	return data


def get_conditions(filters):
	conditions = []

	if filters.get("company"):
		conditions.append("AND rj.from_company = %(company)s")

	if filters.get("from_date"):
		conditions.append("AND rj.posting_date >= %(from_date)s")

	if filters.get("to_date"):
		conditions.append("AND rj.posting_date <= %(to_date)s")

	if filters.get("type"):
		conditions.append("AND rj.type = %(type)s")

	if filters.get("party_type"):
		conditions.append("AND rj.party_type = %(party_type)s")

	if filters.get("party"):
		conditions.append("AND rj.party = %(party)s")

	if filters.get("gc_task"):
		conditions.append("AND rj.gc_link = %(gc_task)s")

	return " ".join(conditions)


def get_summary(data, filters):
	total_in = sum(flt(row.get("in_amount", 0)) for row in data)
	total_out = sum(flt(row.get("out_amount", 0)) for row in data)
	net_balance = total_in - total_out

	return [
		{
			"value": total_in,
			"indicator": "Blue",
			"label": _("Total In"),
			"datatype": "Currency"
		},
		{
			"value": total_out,
			"indicator": "Orange",
			"label": _("Total Out"),
			"datatype": "Currency"
		},
		{
			"value": net_balance,
			"indicator": "Green" if net_balance >= 0 else "Red",
			"label": _("Net Balance"),
			"datatype": "Currency"
		}
	]
