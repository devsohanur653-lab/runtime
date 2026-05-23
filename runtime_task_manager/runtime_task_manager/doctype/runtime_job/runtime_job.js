// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.ui.form.on("Runtime Job", {
	refresh(frm) {
		frm.trigger("toggle_sections");
		frm.trigger("set_field_labels");

		// Show linked transfer
		frm.toggle_display("linked_transfer", frm.doc.type === "Transfer" && frm.doc.linked_transfer);

		// Add view GC Task button if linked
		if (frm.doc.gc_link && frm.doc.docstatus === 1) {
			frm.add_custom_button(__("View GC Task"), function () {
				frappe.set_route("Form", "GC Task", frm.doc.gc_link);
			});
		}

		// Show summary indicators
		if (frm.doc.docstatus === 1) {
			frm.dashboard.add_indicator(
				__("{0}: {1}", [frm.doc.type, format_currency(frm.doc.amount)]),
				frm.doc.type === "In" ? "green" : frm.doc.type === "Out" ? "orange" : "blue"
			);
		}
	},

	from_company(frm) {
		// Fetch company defaults when company changes
		if (frm.doc.from_company) {
			frm.trigger("fetch_company_defaults");
		}
	},

	fetch_company_defaults(frm) {
		frappe.call({
			method: "frappe.client.get_value",
			args: {
				doctype: "Company",
				filters: { name: frm.doc.from_company },
				fieldname: ["default_cash_account", "default_bank_account", "default_expense_account", "cost_center"]
			},
			callback: function (r) {
				if (r.message) {
					// Store defaults for use in other triggers
					frm._company_defaults = r.message;

					// Auto-set bank account if bank deposit type
					if (frm.doc.out_type === "Bank Deposit / Sales Invoice" && r.message.default_bank_account) {
						if (!frm.doc.bank_name) {
							// Extract bank name from account if possible
							frappe.db.get_value("Account", r.message.default_bank_account, "account_name", function (acc) {
								if (acc && acc.account_name) {
									frm.set_value("bank_name", acc.account_name);
								}
							});
						}
					}

					// Auto-set expense head if expense type
					if (frm.doc.out_type === "Expense" && r.message.default_expense_account) {
						if (!frm.doc.expense_head) {
							frm.set_value("expense_head", r.message.default_expense_account);
						}
					}
				}
			}
		});
	},

	type(frm) {
		frm.trigger("toggle_sections");
		frm.trigger("clear_type_fields");
	},

	in_type(frm) {
		frm.trigger("toggle_sections");
	},

	out_type(frm) {
		frm.trigger("toggle_sections");
		// Auto-set mandatory fields
		if (frm.doc.out_type === "GC Invoice") {
			frm.set_value("party_type", "Customer");
		}
	},

	toggle_sections(frm) {
		let type = frm.doc.type;
		let in_type = frm.doc.in_type;
		let out_type = frm.doc.out_type;

		// Party section visibility
		let show_party = type === "In" || type === "Out";
		frm.toggle_display("section_party", show_party);

		// Transfer section visibility
		frm.toggle_display("section_transfer", type === "Transfer");

		// Old Gold section visibility
		let show_old_gold = type === "In" && ["Old Gold", "Old Soft Sale Return", "Sale Return (GC Product Return)"].includes(in_type);
		frm.toggle_display("section_old_gold", show_old_gold);

		// Sale Return section visibility
		let show_sale_return = type === "In" && in_type === "Sale Return (GC Product Return)";
		frm.toggle_display("section_sale_return", show_sale_return);

		// Expense section visibility
		let show_expense = type === "Out" && out_type === "Expense";
		frm.toggle_display("section_expense", show_expense);

		// Bank section visibility
		let show_bank = type === "Out" && out_type === "Bank Deposit / Sales Invoice";
		frm.toggle_display("section_bank", show_bank);

		// GC Link visibility
		let show_gc_link = type === "Out" && out_type === "GC Invoice";
		frm.toggle_reqd("gc_link", show_gc_link);

		// Purchase Receipt visibility
		let show_pr = type === "In" && in_type === "GC Purchase";
		frm.toggle_reqd("purchase_receipt", show_pr);
	},

	clear_type_fields(frm) {
		// Clear sub-type fields when main type changes
		frm.set_value("in_type", "");
		frm.set_value("out_type", "");
		frm.set_value("to_company", "");
		frm.set_value("gc_link", "");
		frm.set_value("purchase_receipt", "");
	},

	set_field_labels(frm) {
		// Update field labels based on type
		if (frm.doc.type === "In") {
			frm.set_df_property("amount", "label", __("Amount Received"));
		} else if (frm.doc.type === "Out") {
			frm.set_df_property("amount", "label", __("Amount Paid"));
		} else {
			frm.set_df_property("amount", "label", __("Transfer Amount"));
		}
	},

	gc_link(frm) {
		// Fetch GC Task details when linked
		if (frm.doc.gc_link) {
			frappe.db.get_value("GC Task", frm.doc.gc_link, ["party_type", "party_name", "rounded_total", "rt_total"], function (r) {
				if (r) {
					frm.set_value("party_type", r.party_type);
					frm.set_value("party", r.party_name);

					let remaining = flt(r.rounded_total) - flt(r.rt_total);
					if (remaining > 0 && !frm.doc.amount) {
						frm.set_value("amount", remaining);
					}
				}
			});
		}
	},

	purchase_receipt(frm) {
		// Fetch PR details when linked
		if (frm.doc.purchase_receipt) {
			frappe.db.get_value("Purchase Receipt", frm.doc.purchase_receipt, ["supplier", "grand_total"], function (r) {
				if (r) {
					frm.set_value("party_type", "Supplier");
					frm.set_value("party", r.supplier);
					if (!frm.doc.amount) {
						frm.set_value("amount", r.grand_total);
					}
				}
			});
		}
	}
});
