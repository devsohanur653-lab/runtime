# CLAUDE.md — Runtime Task Manager

Frappe/ERPNext custom app for jewellery **Guarantee Card** and **Reprocess Transfer** flows (PDF: `Updated Scope & Requirements.pdf`).

## DocType names (mandatory)

Never use legacy names in new code, commits, or docs:

| Legacy (PDF) | Use in app |
|--------------|------------|
| Guarantee Card | **GC Task** |
| Reprocess Transfer | **Runtime Job** |
| Reprocess Transfer Ledger | **Runtime Job Ledger** (not built yet) |

Child tables: **GC Item**, **GC Payment Entry** (under GC Task only). Runtime Job has **no** child tables in current schema.

## Bench commands

Run from bench root: `/Users/sohanurrahman/Desktop/Sohan/frappe_bench/frappe-bench`

```bash
bench --site gc.localhost migrate
bench --site gc.localhost clear-cache
bench --site gc.localhost console
bench --site gc.localhost run-tests --app runtime_task_manager
```

After DocType JSON changes: always `migrate` on `gc.localhost`.

## Project layout

```
apps/runtime_task_manager/
├── CLAUDE.md              ← you are here
├── PLAN.md                ← execution plan (check every session)
├── TASK_LIST.md           ← full checklist with [ ] items
├── Updated Scope & Requirements.pdf
└── runtime_task_manager/
    ├── hooks.py
    └── runtime_task_manager/doctype/
        ├── gc_task/       # GC Task (+ gc_task.js)
        ├── gc_item/
        ├── gc_payment_entry/
        └── runtime_job/   # Runtime Job (+ runtime_job.js)
```

## Conventions

- Module: **Runtime Task Manager**
- Submittable DocTypes: GC Task, Runtime Job
- In/Out **Runtime Job** entries must **not** post to GL or Stock Ledger unless explicitly scoped in task
- Prefer server logic in `*.py` (`validate`, `on_submit`); client scripts only for UX (show/hide, row calc)
- Minimal diffs; match existing Frappe patterns in this app
- Do not rename GC Task / Runtime Job back to legacy names

## What is done

- App scaffold, GC Task + children (schema), Runtime Job (schema)
- Basic `gc_task.py`: item amounts, totals, `paid_status` from payment child rows
- `gc_link` on Runtime Job → **GC Task**

## What is not done

See `PLAN.md` phases. Priority: Runtime Job Ledger → GC Task RT/SI linking → PR reprocess → stock repack → logs/permissions.

## Workflow for Claude Code

1. Read `PLAN.md` and `TASK_LIST.md` at session start
2. Work **one phase or one numbered task** at a time
3. After changes: `bench --site gc.localhost migrate`
4. Mark completed items in `TASK_LIST.md` (`[ ]` → `[x]`)
5. Do not implement Alternative SI settlement (Phase 3) before Phase 1–2 unless user asks

## Constraints

- **Must:** use DocType names GC Task, Runtime Job
- **Must:** keep ERPNext as dependency; no breaking standard SI/PE without hooks
- **Must not:** add unrelated DocTypes or refactor ERPNext core
- **Must not:** commit secrets or site_config passwords
- **Must not:** migrate legacy Guarantee Card / Reprocess Transfer data (fresh site only)

## Open questions (ask user before assuming)

1. Runtime Job Ledger: report vs DocType?
2. Item codes for GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI
3. Remove Lead from GC Task `party_type` entirely?
4. Production child tables on Runtime Job?

@TASK_LIST.md
@PLAN.md
