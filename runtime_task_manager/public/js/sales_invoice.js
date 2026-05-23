// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		if (frm.doc.custom_is_alternative_settlement) {
			frm.trigger("calculate_alternative_totals");

			// Show alternative settlement summary
			if (frm.doc.docstatus === 1) {
				frm.dashboard.add_indicator(
					__("Alternative: {0}", [format_currency(frm.doc.custom_alternative_total, frm.doc.currency)]),
					frm.doc.custom_alternative_total > 0 ? "blue" : "grey"
				);
				frm.dashboard.add_indicator(
					__("Cash/Bank: {0}", [format_currency(frm.doc.custom_cash_amount, frm.doc.currency)]),
					frm.doc.custom_cash_amount > 0 ? "orange" : "green"
				);
			}
		}
	},

	custom_is_alternative_settlement(frm) {
		if (frm.doc.custom_is_alternative_settlement) {
			frm.trigger("calculate_alternative_totals");
		} else {
			frm.set_value("custom_alternative_total", 0);
			frm.set_value("custom_cash_amount", frm.doc.grand_total);
		}
	},

	calculate_alternative_totals(frm) {
		let total = 0;
		(frm.doc.custom_alternative_items || []).forEach(function(row) {
			total += flt(row.amount);
		});
		frm.set_value("custom_alternative_total", total);
		frm.set_value("custom_cash_amount", flt(frm.doc.grand_total) - total);
	},

	grand_total(frm) {
		if (frm.doc.custom_is_alternative_settlement) {
			frm.trigger("calculate_alternative_totals");
		}
	}
});

frappe.ui.form.on("SI Alternative Item", {
	item_type(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		// Set default item code based on type
		let item_mapping = {
			"Old Gold": "GCGOLD",
			"Raw Materials": "GCGOLD",
			"Stones/Diamonds": "GCDIAMOND",
			"Polki": "GCPOLKI"
		};
		let default_item = item_mapping[row.item_type];
		if (default_item) {
			frappe.db.exists("Item", default_item).then(exists => {
				if (exists) {
					frappe.model.set_value(cdt, cdn, "item_code", default_item);
				}
			});
		}
	},

	weight(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},

	purity(frm, cdt, cdn) {
		// Purity doesn't affect amount directly, but can be used for valuation
	},

	carat(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},

	pcs(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},

	rate(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},

	custom_alternative_items_remove(frm) {
		frm.trigger("calculate_alternative_totals");
	}
});

function calculate_row_amount(frm, cdt, cdn) {
	let row = locals[cdt][cdn];
	let amount = 0;

	if (row.weight && row.rate) {
		amount = flt(row.weight) * flt(row.rate);
	} else if (row.pcs && row.rate) {
		amount = flt(row.pcs) * flt(row.rate);
	} else if (row.carat && row.rate) {
		amount = flt(row.carat) * flt(row.rate);
	} else {
		amount = flt(row.rate);
	}

	frappe.model.set_value(cdt, cdn, "amount", amount);
	frm.trigger("calculate_alternative_totals");
}
