# Copyright (c) 2026, Sohanur Rahman and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class GCTaskLog(Document):
	pass


def create_gc_task_log(gc_task, action, old_status=None, new_status=None, details=None,
					   linked_document_type=None, linked_document=None):
	"""Create a log entry for GC Task actions"""
	log = frappe.new_doc("GC Task Log")
	log.gc_task = gc_task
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
