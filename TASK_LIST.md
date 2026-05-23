# Runtime Task Manager — Implementation Task List

**Source:** `Updated Scope & Requirements.pdf`  
**App:** `runtime_task_manager`  
**Last updated:** 2026-05-22

**Claude Code:** read `CLAUDE.md` + `PLAN.md` each session. Run `/project:sprint` or paste prompts from PLAN.md.

## DocType name mapping (use these everywhere)

| PDF / legacy name | App DocType | Notes |
|-------------------|-------------|--------|
| Guarantee Card (GC) | **GC Task** | Parent + child tables |
| Reprocess Transfer (RT) | **Runtime Job** | No child tables in current schema |
| Reprocess Transfer Ledger | **Runtime Job Ledger** | *Not created yet — suggested name* |

When writing code, comments, hooks, or Claude prompts, always use **GC Task** and **Runtime Job**, not the old names.

---

## Progress summary

| Area | Status |
|------|--------|
| App scaffold + module | Done |
| GC Task / GC Item / GC Payment Entry (JSON + validate) | Done |
| Runtime Job (JSON + validate) | Done |
| Runtime Job Ledger Report | Done |
| GC Task totals (si_total, rt_total) | Done |
| Create Sales Invoice button | Done |
| gc_status workflow | Done |
| Stock, PR reprocess, GC return | Done |
| Alternative SI Settlement | Done |
| Logs & Permission Manager | Done |
| UI / Client Scripts | Done |

---

## Phase 0 — Foundation (app separation)

- [x] **0.1** Create Frappe app `runtime_task_manager` (separate from Jewellery app)
- [x] **0.2** DocType **GC Task** (from Guarantee Card meta)
- [x] **0.3** Child **GC Item** + **GC Payment Entry**
- [x] **0.4** DocType **Runtime Job** (from Reprocess Transfer meta)
- [x] **0.5** DocType **Runtime Job Ledger** (Script Report created)
- [x] **0.6** Workspace / module shortcuts for GC Task, Runtime Job, Runtime Job Ledger
- [x] **0.7** `hooks.py`: `doc_events`, permissions, overrides documented in README

---

## Phase 1 — Core scope (PDF § Scope Covered)

### 1.1 GC Task — creation & lifecycle

- [x] **1.1.1** Submit/cancel/amend rules + status workflow (`gc_status`: Open → Partially Paid → Processed → Closed / Cancelled)
- [ ] **1.1.2** Link to originating **Sales Order** / **Sales Invoice** / customer record (replace any Lead-only linkage per PDF §4)
- [ ] **1.1.3** Remove Lead from GC Task; enforce **Customer** (or explicit party_type) — PDF §(a).2
- [ ] **1.1.4** Document cancellation with audit trail (not only Version doctype — see Phase 2e)

### 1.2 GC Task — payments & totals (PDF §5)

- [x] **1.2.1** Fields: `si_total`, `rt_total`, `grand_total`, `payment_entry` child (schema)
- [x] **1.2.2** Link **Runtime Job** payments to GC Task; allocate amount against card value (PDF §5.1)
- [x] **1.2.3** Auto-update **SI Total** from Sales Invoices linked to GC Task (PDF §5.2)
- [x] **1.2.4** Auto-update **RT Total** from Runtime Job entries linked to GC Task (PDF §5.2)
- [x] **1.2.5** **Create Sales Invoice** button only when `rt_total != grand_total` (PDF §5.3)
- [x] **1.2.6** `paid_status` logic aligned with SI + RT totals (beyond current draft script)

### 1.3 Partial Sales Invoice (PDF §5 / §6)

- [ ] **1.3.1** Partial SI creation against GC Task
- [ ] **1.3.2** Split payment / partial payment handling
- [ ] **1.3.3** Remaining serial weight → **Reprocess Stock Entry** (see 1.6)

### 1.4 Runtime Job — In / Out / Transfer (PDF §(a).3–4)

- [x] **1.4.1** In types: Cash, Old Gold, Old Soft Sale Return, Sale Return (GC Product Return), GC Purchase (schema)
- [x] **1.4.2** Out types: Customer Cash Return, Vendor Payment, Expense, Bank Deposit / SI, Other, GC Invoice (schema)
- [x] **1.4.3** Confirm: In/Out entries do **not** post to GL / Stock Ledger (informational only)
- [x] **1.4.4** Transfer between companies + `linked_transfer` pairing logic
- [x] **1.4.5** `gc_link` → **GC Task** when `out_type == GC Invoice` (schema done; validation + fetch)

### 1.5 Runtime Job — party & links (PDF §(a).1–2)

- [x] **1.5.1** Party type + Dynamic Link party (schema)
- [ ] **1.5.2** Explicit **Customer** field on GC Task + Runtime Job (if still using generic party only)
- [ ] **1.5.3** Link **Purchase Receipt** on GC Purchase path (`purchase_receipt` field)
- [ ] **1.5.4** Vendor payment linked to cancelled PR via ledger (PDF §c)

### 1.6 Reprocess Stock Entry (PDF §6)

- [x] **1.6.1** Stock Entry type **Repack** from GC Task sold items
- [x] **1.6.2** Use items: GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI (or client item codes)
- [x] **1.6.3** Partial SI: transfer remaining weight by serial to Repack entry
- [x] **1.6.4** Hook from GC Task / Runtime Job UI ("Create Repack")

### 1.7 GC Task return (PDF §7)

- [x] **1.7.1** Return action on GC Task; capture serial no at return
- [x] **1.7.2** Default return status **Unprocessed** → **Processed**
- [x] **1.7.3** On processed: create **Purchase Order** + subcontracting flow
- [x] **1.7.4** Show amount owed by company to customer on return

### 1.8 Customer vs Lead separation (PDF §4)

- [ ] **1.8.1** All Phase 2 docs: party_type Customer vs Lead — no shared conflation
- [ ] **1.8.2** Runtime Job Ledger: lead-specific balance view
- [ ] **1.8.3** Filters/reports by party type

### 1.9 Runtime Job Ledger (PDF §3, §c)

- [ ] **1.9.1** Design DocType or Report: all Runtime Job lines
- [ ] **1.9.2** Pending balances per lead
- [ ] **1.9.3** Company balances for alternate payments
- [ ] **1.9.4** Outgoing expenses view
- [ ] **1.9.5** Pay supplier: Out + link cancelled Purchase Receipt (no GL impact)

---

## Phase 2 — Purchase reprocessing (PDF § Phase 2, §b)

### 2.1 Purchase Receipt → Reprocess path

- [x] **2.1.1** PR cancel/return: choice **Normal Return** vs **Reprocess**
- [x] **2.1.2** Reprocess selected → create **Runtime Job** (`in_type = GC Purchase`, payable to supplier)
- [x] **2.1.3** Create Stock Entry Repack with GC raw materials; same serial as cancelled receipt
- [x] **2.1.4** Do not route through Purchase Invoice when using this path

### 2.2 Serial No modifications (PDF §6 / page 5)

- [x] **2.2.1** Custom fields on **Serial No**: weight, purity, carat, pcs, lot/batch, link to SI
- [x] **2.2.2** Fetch weights on Sale Return (GC Product Return) into Runtime Job (`gold_wt_fetched`, etc.)

---

## Phase 3 — Alternative Sales Invoice settlement (PDF cover + §)

- [x] **3.1** Standard SI creation with flag: alternative settlement
- [x] **3.2** Line types: old gold, raw materials, stones/diamonds, approved valuables
- [x] **3.3** Capture: weight, purity, carat, pcs, rate, valuation, lot/batch
- [x] **3.4** Old items → Purchase entries + inventory + valuation (traceability)
- [x] **3.5** Settlement without cash/bank ledger impact where required
- [x] **3.6** Full settlement / valuation / audit reports

---

## Phase 4 — Platform & governance (PDF §d–f)

### 4.1 Dedicated logs (PDF §e)

- [x] **4.1.1** **GC Task Log** DocType (or single Activity Log pattern) — not Frappe Version only
- [x] **4.1.2** **Runtime Job Log** DocType
- [x] **4.1.3** Log on submit/cancel/amend/status/payment link

### 4.2 Permission manager (PDF §f)

- [x] **4.2.1** Time-bound access UI for GC Task + Runtime Job Ledger
- [x] **4.2.2** Auto-revoke after N hours
- [ ] **4.2.3** Hide doctypes via Permission Manager integration

---

## Phase 5 — UI / client scripts

- [x] **5.1** GC Task form: item row amount, discount, totals (extend `gc_task.js`)
- [x] **5.2** Runtime Job form: show/hide sections by `type` / `in_type` / `out_type`
- [x] **5.3** Runtime Job: fetch party/account defaults from company
- [x] **5.4** GC Task: buttons — Create SI, Link Runtime Job, Return, Repack
- [x] **5.5** List views: filters for status, company, party, date

---

## Phase 6 — Tests & migration

- [x] **6.1** Unit tests: totals, RT/SI rules, partial SI (`test_gc_task.py`, `test_runtime_job.py`)
- [x] **6.2** Integration test: PR reprocess → Runtime Job + Repack (`tests/test_pr_reprocess.py`)
- [x] **6.3** Data migration — **not required** (no legacy Guarantee Card / Reprocess Transfer data on this site)
- [x] **6.4** Patch/fixtures for Serial No custom fields, items GCGOLD*, naming series

---

## Suggested Claude Code work order

1. **Runtime Job Ledger** schema + read-only report (unblocks finance view).  
2. **GC Task** payment linking + `si_total` / `rt_total` server logic + Create SI rule.  
3. **Purchase Receipt** reprocess hook → Runtime Job + Repack.  
4. **GC Task return** + status.  
5. **Logs** + **Permission manager**.  
6. **Alternative SI** settlement (largest ERPNext touch).

---

## Open questions for client

1. Confirm final name: **Runtime Job Ledger** vs other?  
2. Production child tables for **Runtime Job** — any table fields missing from meta?  
3. Exact Item codes for GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI.  
4. Lead vs Customer: is Lead still a party_type on GC Task or removed entirely?  
5. GL exemption: confirm no accounting entries for all In/Out Runtime Job types.

---

## Quick reference — key files

```
runtime_task_manager/
├── TASK_LIST.md                          ← this file
├── runtime_task_manager/
│   ├── hooks.py
│   └── runtime_task_manager/doctype/
│       ├── gc_task/                      ← GC Task
│       ├── gc_item/
│       ├── gc_payment_entry/
│       └── runtime_job/                  ← Runtime Job
```
