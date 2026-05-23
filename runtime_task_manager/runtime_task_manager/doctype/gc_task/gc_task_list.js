// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.listview_settings["GC Task"] = {
	add_fields: ["gc_status", "paid_status", "grand_total", "rt_total", "si_total", "is_returned"],

	get_indicator: function (doc) {
		if (doc.is_returned) {
			return [__("Returned"), "purple", "is_returned,=,1"];
		}

		const status_map = {
			"Open": ["Open", "red"],
			"Partially Paid": ["Partially Paid", "orange"],
			"Processed": ["Processed", "blue"],
			"Closed": ["Closed", "green"],
			"Cancelled": ["Cancelled", "grey"]
		};

		const status = status_map[doc.gc_status];
		if (status) {
			return [__(status[0]), status[1], "gc_status,=," + doc.gc_status];
		}
		return [__("Open"), "red", "gc_status,=,Open"];
	},

	formatters: {
		grand_total: function (value) {
			return format_currency(value);
		}
	},

	onload: function (listview) {
		// Add custom filters
		listview.page.add_field({
			fieldtype: "Select",
			label: __("Status"),
			fieldname: "gc_status",
			options: [
				"",
				"Open",
				"Partially Paid",
				"Processed",
				"Closed",
				"Cancelled"
			],
			change: function () {
				listview.refresh();
			}
		});

		listview.page.add_field({
			fieldtype: "Select",
			label: __("Payment Status"),
			fieldname: "paid_status",
			options: [
				"",
				"Draft",
				"Partly Paid",
				"Paid",
				"Over Paid"
			],
			change: function () {
				listview.refresh();
			}
		});

		listview.page.add_field({
			fieldtype: "Check",
			label: __("Returned"),
			fieldname: "is_returned",
			change: function () {
				listview.refresh();
			}
		});
	}
};
