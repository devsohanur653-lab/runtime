// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.listview_settings["Runtime Job"] = {
	add_fields: ["type", "in_type", "out_type", "amount", "party_type", "party", "gc_link"],

	get_indicator: function (doc) {
		if (doc.docstatus === 0) {
			return [__("Draft"), "red", "docstatus,=,0"];
		} else if (doc.docstatus === 1) {
			const type_map = {
				"In": ["In", "green"],
				"Out": ["Out", "orange"],
				"Transfer": ["Transfer", "blue"]
			};

			const type = type_map[doc.type];
			if (type) {
				return [__(type[0]), type[1], "type,=," + doc.type];
			}
		} else if (doc.docstatus === 2) {
			return [__("Cancelled"), "grey", "docstatus,=,2"];
		}
		return [__("Draft"), "red", "docstatus,=,0"];
	},

	formatters: {
		amount: function (value) {
			return format_currency(value);
		},
		type: function (value, df, doc) {
			let label = value;
			if (value === "In" && doc.in_type) {
				label = `In: ${doc.in_type}`;
			} else if (value === "Out" && doc.out_type) {
				label = `Out: ${doc.out_type}`;
			}
			return label;
		}
	},

	onload: function (listview) {
		// Add custom filters
		listview.page.add_field({
			fieldtype: "Select",
			label: __("Type"),
			fieldname: "type",
			options: [
				"",
				"In",
				"Out",
				"Transfer"
			],
			change: function () {
				listview.refresh();
			}
		});

		listview.page.add_field({
			fieldtype: "Select",
			label: __("In Type"),
			fieldname: "in_type",
			options: [
				"",
				"Cash",
				"Old Gold",
				"Old Soft Sale Return",
				"Sale Return (GC Product Return)",
				"GC Purchase"
			],
			change: function () {
				listview.refresh();
			}
		});

		listview.page.add_field({
			fieldtype: "Select",
			label: __("Out Type"),
			fieldname: "out_type",
			options: [
				"",
				"Customer Cash Return",
				"Vendor Payment",
				"Expense",
				"Bank Deposit / Sales Invoice",
				"Other",
				"GC Invoice"
			],
			change: function () {
				listview.refresh();
			}
		});

		listview.page.add_field({
			fieldtype: "Link",
			label: __("GC Task"),
			fieldname: "gc_link",
			options: "GC Task",
			change: function () {
				listview.refresh();
			}
		});
	}
};
