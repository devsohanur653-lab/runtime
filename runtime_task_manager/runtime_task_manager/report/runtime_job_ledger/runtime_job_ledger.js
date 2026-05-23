// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.query_reports["Runtime Job Ledger"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company")
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -1)
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today()
		},
		{
			fieldname: "type",
			label: __("Type"),
			fieldtype: "Select",
			options: "\nIn\nOut\nTransfer"
		},
		{
			fieldname: "party_type",
			label: __("Party Type"),
			fieldtype: "Select",
			options: "\nCustomer\nSupplier\nEmployee\nShareholder",
			on_change: function () {
				frappe.query_report.set_filter_value("party", "");
			}
		},
		{
			fieldname: "party",
			label: __("Party"),
			fieldtype: "Dynamic Link",
			get_options: function () {
				let party_type = frappe.query_report.get_filter_value("party_type");
				return party_type || "Customer";
			}
		},
		{
			fieldname: "gc_task",
			label: __("GC Task"),
			fieldtype: "Link",
			options: "GC Task"
		}
	]
};
