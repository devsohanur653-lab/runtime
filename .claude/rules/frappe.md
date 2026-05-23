---
paths:
  - runtime_task_manager/**
---

# Frappe rules (Runtime Task Manager)

- DocTypes live under `runtime_task_manager/runtime_task_manager/doctype/<name>/`
- After editing `*.json`: `bench --site gc.localhost migrate`
- Controller class name = scrubbed DocType name (`GC Task` → `GCTask`)
- Register client script in `hooks.py` → `doctype_js`
- Whitelisted APIs: `@frappe.whitelist()` in `*.py`, call from `frappe.call` in JS
- Use `frappe.utils.flt` for money; never float alone for currency
