app_name = "runtime_task_manager"
app_title = "Runtime Task Manager"
app_publisher = "Sohanur Rahman"
app_description = "Runtime Task Manager"
app_email = "dev.sohanur653@gmail.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "runtime_task_manager",
# 		"logo": "/assets/runtime_task_manager/logo.png",
# 		"title": "Runtime Task Manager",
# 		"route": "/runtime_task_manager",
# 		"has_permission": "runtime_task_manager.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/runtime_task_manager/css/runtime_task_manager.css"
# app_include_js = "/assets/runtime_task_manager/js/runtime_task_manager.js"

# include js, css files in header of web template
# web_include_css = "/assets/runtime_task_manager/css/runtime_task_manager.css"
# web_include_js = "/assets/runtime_task_manager/js/runtime_task_manager.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "runtime_task_manager/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"GC Task": "runtime_task_manager/doctype/gc_task/gc_task.js",
	"Runtime Job": "runtime_task_manager/doctype/runtime_job/runtime_job.js",
	"Sales Invoice": "public/js/sales_invoice.js",
}
doctype_list_js = {
	"GC Task": "runtime_task_manager/doctype/gc_task/gc_task_list.js",
	"Runtime Job": "runtime_task_manager/doctype/runtime_job/runtime_job_list.js",
}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "runtime_task_manager/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "runtime_task_manager.utils.jinja_methods",
# 	"filters": "runtime_task_manager.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "runtime_task_manager.install.before_install"
# after_install = "runtime_task_manager.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "runtime_task_manager.uninstall.before_uninstall"
# after_uninstall = "runtime_task_manager.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "runtime_task_manager.utils.before_app_install"
# after_app_install = "runtime_task_manager.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "runtime_task_manager.utils.before_app_uninstall"
# after_app_uninstall = "runtime_task_manager.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "runtime_task_manager.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Sales Invoice": {
		"validate": "runtime_task_manager.events.sales_invoice.validate",
		"on_submit": "runtime_task_manager.events.sales_invoice.on_submit",
		"on_cancel": "runtime_task_manager.events.sales_invoice.on_cancel"
	}
}

# Scheduled Tasks
# ---------------

scheduler_events = {
	"hourly": [
		"runtime_task_manager.runtime_task_manager.doctype.time_bound_access.time_bound_access.expire_time_bound_access"
	]
}

# Testing
# -------

# before_tests = "runtime_task_manager.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "runtime_task_manager.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "runtime_task_manager.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["runtime_task_manager.utils.before_request"]
# after_request = ["runtime_task_manager.utils.after_request"]

# Job Events
# ----------
# before_job = ["runtime_task_manager.utils.before_job"]
# after_job = ["runtime_task_manager.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"runtime_task_manager.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

# Fixtures
# --------
fixtures = [
	{
		"dt": "Custom Field",
		"filters": [["module", "=", "Runtime Task Manager"]]
	},
	{
		"dt": "Workspace",
		"filters": [["module", "=", "Runtime Task Manager"]]
	},
]
