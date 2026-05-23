# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime, add_to_date, get_datetime


class TimeBoundAccess(Document):
	def validate(self):
		self.set_valid_dates()
		self.validate_user()

	def set_valid_dates(self):
		"""Set valid_from and valid_until based on hours"""
		if not self.valid_from:
			self.valid_from = now_datetime()

		self.valid_until = add_to_date(self.valid_from, hours=self.hours)

	def validate_user(self):
		"""Validate user exists and is enabled"""
		if self.user:
			user_doc = frappe.get_doc("User", self.user)
			if not user_doc.enabled:
				frappe.throw(_("User {0} is disabled").format(self.user))

	def after_insert(self):
		"""Set status to Active after insert"""
		self.db_set("status", "Active", update_modified=False)

	def check_and_expire(self):
		"""Check if access has expired and update status"""
		if self.status == "Active" and get_datetime(self.valid_until) < now_datetime():
			self.db_set("status", "Expired", update_modified=False)
			return True
		return False


@frappe.whitelist()
def revoke_access(name, reason=None):
	"""Revoke time-bound access"""
	doc = frappe.get_doc("Time Bound Access", name)

	if doc.status != "Active":
		frappe.throw(_("Access is already {0}").format(doc.status))

	doc.db_set("status", "Revoked", update_modified=False)
	if reason:
		doc.db_set("revoke_reason", reason, update_modified=False)

	frappe.msgprint(_("Access revoked successfully"))
	return True


@frappe.whitelist()
def check_user_access(user, doctype, docname=None):
	"""Check if user has valid time-bound access"""
	filters = {
		"user": user,
		"doctype_access": doctype,
		"status": "Active"
	}

	if docname:
		filters["document_name"] = ["in", [docname, None, ""]]

	access_records = frappe.get_all(
		"Time Bound Access",
		filters=filters,
		fields=["name", "access_level", "valid_until"]
	)

	now = now_datetime()
	for record in access_records:
		if get_datetime(record.valid_until) > now:
			return {
				"has_access": True,
				"access_level": record.access_level,
				"valid_until": record.valid_until
			}

	return {"has_access": False}


def expire_time_bound_access():
	"""Scheduler function to expire old access records"""
	now = now_datetime()

	# Get all active records that have expired
	expired = frappe.get_all(
		"Time Bound Access",
		filters={
			"status": "Active",
			"valid_until": ["<", now]
		},
		pluck="name"
	)

	for name in expired:
		frappe.db.set_value("Time Bound Access", name, "status", "Expired", update_modified=False)

	if expired:
		frappe.db.commit()

	return len(expired)
