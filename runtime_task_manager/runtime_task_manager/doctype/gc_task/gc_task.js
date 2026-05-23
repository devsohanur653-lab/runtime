// Copyright (c) 2026, Sohanur Rahman and contributors
// For license information, please see license.txt

frappe.ui.form.on("GC Task", {
	refresh(frm) {
		frm.set_df_property("gc_status", "read_only", frm.doc.docstatus === 1);

		// Add Create Sales Invoice button
		if (frm.doc.docstatus === 1 && frm.doc.gc_status !== "Closed" && frm.doc.gc_status !== "Cancelled") {
			let grand_total = flt(frm.doc.rounded_total) || flt(frm.doc.grand_total);
			let total_paid = flt(frm.doc.rt_total) + flt(frm.doc.si_total);
			let remaining = grand_total - total_paid;

			if (remaining > 0 && frm.doc.party_type === "Customer") {
				frm.add_custom_button(__("Create Sales Invoice"), function () {
					frappe.call({
						method: "runtime_task_manager.runtime_task_manager.doctype.gc_task.gc_task.create_sales_invoice",
						args: {
							gc_task_name: frm.doc.name
						},
						freeze: true,
						freeze_message: __("Creating Sales Invoice..."),
						callback: function (r) {
							if (r.message) {
								frappe.show_alert({
									message: __("Sales Invoice {0} created", [r.message]),
									indicator: "green"
								});
								frappe.set_route("Form", "Sales Invoice", r.message);
							}
						}
					});
				}, __("Actions"));
			}
		}

		// Add Link Runtime Job button
		if (frm.doc.docstatus === 1 && frm.doc.gc_status !== "Closed" && frm.doc.gc_status !== "Cancelled") {
			frm.add_custom_button(__("Link Runtime Job"), function () {
				let d = new frappe.ui.form.MultiSelectDialog({
					doctype: "Runtime Job",
					target: frm,
					setters: {
						from_company: frm.doc.company,
						type: "Out",
						out_type: "GC Invoice"
					},
					add_filters_group: 1,
					get_query() {
						return {
							filters: {
								docstatus: 1,
								type: "Out",
								out_type: "GC Invoice",
								gc_link: ["is", "not set"]
							}
						};
					},
					action(selections) {
						if (selections.length === 0) {
							frappe.msgprint(__("Please select at least one Runtime Job"));
							return;
						}

						frappe.call({
							method: "frappe.client.set_value",
							args: {
								doctype: "Runtime Job",
								name: selections[0],
								fieldname: "gc_link",
								value: frm.doc.name
							},
							callback: function () {
								frm.reload_doc();
								d.dialog.hide();
								frappe.show_alert({
									message: __("Runtime Job linked successfully"),
									indicator: "green"
								});
							}
						});
					}
				});
			}, __("Actions"));
		}

		// Add Initiate Return button
		if (frm.doc.docstatus === 1 && !frm.doc.is_returned && frm.doc.gc_status !== "Cancelled") {
			frm.add_custom_button(__("Initiate Return"), function () {
				frappe.prompt([
					{
						fieldname: "serial_no",
						fieldtype: "Data",
						label: __("Serial No"),
						reqd: 1
					}
				], function (values) {
					frappe.call({
						method: "runtime_task_manager.runtime_task_manager.doctype.gc_task.gc_task.initiate_return",
						args: {
							gc_task_name: frm.doc.name,
							serial_no: values.serial_no
						},
						freeze: true,
						freeze_message: __("Initiating Return..."),
						callback: function (r) {
							if (r.message) {
								frappe.show_alert({
									message: r.message.message,
									indicator: "green"
								});
								frm.reload_doc();
							}
						}
					});
				}, __("Enter Return Serial No"), __("Initiate Return"));
			}, __("Actions"));
		}

		// Add Process Return button
		if (frm.doc.docstatus === 1 && frm.doc.is_returned && frm.doc.return_status === "Unprocessed") {
			frm.add_custom_button(__("Process Return"), function () {
				frappe.confirm(
					__("This will create a Purchase Order for subcontracting. Continue?"),
					function () {
						frappe.call({
							method: "runtime_task_manager.runtime_task_manager.doctype.gc_task.gc_task.process_gc_return",
							args: {
								gc_task_name: frm.doc.name
							},
							freeze: true,
							freeze_message: __("Processing Return..."),
							callback: function (r) {
								if (r.message) {
									frappe.show_alert({
										message: r.message.message,
										indicator: "green"
									});
									if (r.message.purchase_order) {
										frappe.set_route("Form", "Purchase Order", r.message.purchase_order);
									} else {
										frm.reload_doc();
									}
								}
							}
						});
					}
				);
			}, __("Actions"));
		}

		// Add Create Repack button
		if (frm.doc.docstatus === 1 && frm.doc.gc_status !== "Cancelled") {
			frm.add_custom_button(__("Create Repack Entry"), function () {
				frappe.confirm(
					__("This will create a Stock Entry (Repack) with GC Raw Materials. Continue?"),
					function () {
						frappe.call({
							method: "runtime_task_manager.runtime_task_manager.doctype.gc_task.gc_task.create_repack_stock_entry",
							args: {
								gc_task_name: frm.doc.name
							},
							freeze: true,
							freeze_message: __("Creating Repack Entry..."),
							callback: function (r) {
								if (r.message) {
									frappe.show_alert({
										message: __("Stock Entry {0} created", [r.message]),
										indicator: "green"
									});
									frappe.set_route("Form", "Stock Entry", r.message);
								}
							}
						});
					}
				);
			}, __("Actions"));
		}

		// Show payment summary
		if (frm.doc.docstatus === 1) {
			let grand_total = flt(frm.doc.rounded_total) || flt(frm.doc.grand_total);
			let total_paid = flt(frm.doc.rt_total) + flt(frm.doc.si_total);
			let remaining = grand_total - total_paid;

			frm.dashboard.add_indicator(
				__("RT Paid: {0}", [format_currency(frm.doc.rt_total, frm.doc.currency)]),
				frm.doc.rt_total > 0 ? "blue" : "grey"
			);
			frm.dashboard.add_indicator(
				__("SI Paid: {0}", [format_currency(frm.doc.si_total, frm.doc.currency)]),
				frm.doc.si_total > 0 ? "blue" : "grey"
			);
			frm.dashboard.add_indicator(
				__("Remaining: {0}", [format_currency(remaining, frm.doc.currency)]),
				remaining > 0 ? "orange" : "green"
			);

			// Show amount owed if returned
			if (frm.doc.is_returned && frm.doc.amount_owed > 0) {
				frm.dashboard.add_indicator(
					__("Amount Owed: {0}", [format_currency(frm.doc.amount_owed, frm.doc.currency)]),
					"red"
				);
			}
		}
	},

	calculate_totals(frm) {
		let total = 0;
		frm.doc.items.forEach(function (row) {
			total += flt(row.amount);
		});
		frm.set_value("total", total);

		let discount = flt(frm.doc.discount_amount);
		if (flt(frm.doc.discount_percentage)) {
			discount = total * flt(frm.doc.discount_percentage) / 100;
			frm.set_value("discount_amount", discount);
		}

		frm.set_value("grand_total", total - discount);
		frm.set_value("rounded_total", Math.round(total - discount));
	},

	discount_amount(frm) {
		frm.trigger("calculate_totals");
	},

	discount_percentage(frm) {
		frm.trigger("calculate_totals");
	},

	is_returned(frm) {
		if (frm.doc.is_returned && !frm.doc.return_date) {
			frm.set_value("return_date", frappe.datetime.get_today());
			frm.set_value("return_status", "Unprocessed");
		}
	}
});

frappe.ui.form.on("GC Item", {
	qty(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},
	rate(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},
	items_remove(frm) {
		frm.trigger("calculate_totals");
	}
});

frappe.ui.form.on("GC Payment Entry", {
	payment_type(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		// Clear the other field when type changes
		if (row.payment_type === "Payment Entry") {
			frappe.model.set_value(cdt, cdn, "runtime_job", "");
		} else {
			frappe.model.set_value(cdt, cdn, "payment_entry", "");
		}
	},
	payment_entry(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.payment_entry) {
			frappe.db.get_value("Payment Entry", row.payment_entry, ["posting_date", "mode_of_payment"], function (r) {
				if (r) {
					frappe.model.set_value(cdt, cdn, "posting_date", r.posting_date);
					frappe.model.set_value(cdt, cdn, "mode_of_payment", r.mode_of_payment);
				}
			});
		}
	},
	runtime_job(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.runtime_job) {
			frappe.db.get_value("Runtime Job", row.runtime_job, ["posting_date", "amount"], function (r) {
				if (r) {
					frappe.model.set_value(cdt, cdn, "posting_date", r.posting_date);
					frappe.model.set_value(cdt, cdn, "paid_amount", r.amount);
				}
			});
		}
	}
});

function calculate_row_amount(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate));
	frm.trigger("calculate_totals");
}
