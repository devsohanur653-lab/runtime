# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class RuntimeJobLog(Document):
	pass


def create_runtime_job_log(runtime_job, action, old_status=None, new_status=None, details=None,
						   linked_document_type=None, linked_document=None):
	"""Create a log entry for Runtime Job actions"""
	log = frappe.new_doc("Runtime Job Log")
	log.runtime_job = runtime_job
	log.action = action
	log.action_date = now_datetime()
	log.user = frappe.session.user
	log.old_status = old_status
	log.new_status = new_status
	log.details = details
	log.linked_document_type = linked_document_type
	log.linked_document = linked_document
	log.flags.ignore_permissions = True
	log.insert()
	return log.name
