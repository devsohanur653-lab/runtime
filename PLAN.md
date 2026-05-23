# PLAN.md — Runtime Task Manager

**Goal:** Implement jewellery Guarantee Card and Reprocess Transfer flows per `Updated Scope & Requirements.pdf`
**App:** `runtime_task_manager`
**Site:** `gc.localhost`
**Status:** Phase 0 partial — schemas exist; business logic pending.

---

## DocType Mapping (Use These Names Everywhere)

| PDF / Legacy Name | App DocType | Notes |
|-------------------|-------------|-------|
| Guarantee Card (GC) | **GC Task** | Parent + child tables (GC Item, GC Payment Entry) |
| Reprocess Transfer (RT) | **Runtime Job** | No child tables in current schema |
| Reprocess Transfer Ledger | **Runtime Job Ledger** | Not created yet |

**Important:** Never use "Guarantee Card" or "Reprocess Transfer" in code/commits — always use GC Task and Runtime Job.

---

## Current Status

```
Done:
├── App scaffold (runtime_task_manager)
├── GC Task + GC Item + GC Payment Entry (schema only)
└── Runtime Job (schema only, 47 fields)

Next:
├── Runtime Job Ledger schema/report
├── GC Task business logic (totals, SI button)
└── Runtime Job validation + form scripts
```

---

## Phase 0: Foundation (Partial)

| # | Task | Status |
|---|------|--------|
| 0.1 | App `runtime_task_manager` created | Done |
| 0.2 | GC Task + GC Item + GC Payment Entry JSON | Done |
| 0.3 | Runtime Job JSON (47 fields) | Done |
| 0.4 | Runtime Job Ledger (design + build) | Pending |
| 0.5 | Desk Workspace: GC Task, Runtime Job, Ledger | Done |
| 0.6 | `hooks.py` doc_events skeleton | Pending |

**Exit Criteria:** User can open all three DocTypes from one workspace; `bench migrate` runs clean.

---

## Phase 1: Core Business Logic (Priority)

### 1A. GC Task (Guarantee Card) — Totals & Payments

| # | Task | Files | Status |
|---|------|-------|--------|
| 1.1 | **SI Total** - Auto-update from linked Sales Invoices | `gc_task.py` | Pending |
| 1.2 | **RT Total** - Auto-update from Runtime Job (GC Invoice type) via `gc_link` | `runtime_job.py`, `hooks.py` | Pending |
| 1.3 | **Grand Total** calculation | `gc_task.py` | Pending |
| 1.4 | **Create Sales Invoice** button - only show when `rt_total != grand_total` | `gc_task.js` | Pending |
| 1.5 | **gc_status** workflow: Open → Partially Paid → Processed → Closed | `gc_task.py` | Pending |
| 1.6 | **Customer** field add (remove Lead) | `gc_task.json` | Pending |
| 1.7 | Link to originating Sales Order / Sales Invoice | `gc_task.py` | Pending |
| 1.8 | Payment child: link Runtime Job ref | `gc_payment_entry.json` | Pending |

**Exit Criteria:** Submit Runtime Job (GC Invoice) → GC Task RT total updates; SI button rule works.

### 1B. Runtime Job (Reprocess Transfer) — Types & Validation

**In Types (informational only, no GL/Stock impact):**
- Cash / Old Gold
- Old Gold Sales Return
- Sales Return (GC Product Return)
- GC Purchase

**Out Types (informational only, no GL/Stock impact):**
- Customer Cash Return
- Vendor Payment
- Expense
- Bank Deposit / Sales Invoice
- Other
- GC Invoice

| # | Task | Files | Status |
|---|------|-------|--------|
| 1.9 | Form scripts: section visibility by `type` / `in_type` / `out_type` | `runtime_job.js` | Pending |
| 1.10 | Validate mandatory fields per type (party, PR, bank, expense) | `runtime_job.py` | Pending |
| 1.11 | Transfer: create/link paired Runtime Job (`linked_transfer`) | `runtime_job.py` | Pending |
| 1.12 | Link to Customer, Supplier, Purchase Receipt | `runtime_job.json` | Pending |
| 1.13 | `gc_link` → GC Task (when out_type = GC Invoice) | `runtime_job.py` | Pending |
| 1.14 | Confirm: In/Out does NOT create GL/Stock entries | tests | Pending |

### 1C. Runtime Job Ledger

| # | Task | Files | Status |
|---|------|-------|--------|
| 1.15 | Ledger report/DocType: all Runtime Job entries | `report/` or DocType | Pending |
| 1.16 | Lead-wise pending balance | query | Pending |
| 1.17 | Company-wise balance for alternate payments | query | Pending |
| 1.18 | Expense outflow tracking | query | Pending |
| 1.19 | Vendor payment with cancelled Purchase Receipt link | `runtime_job.js` | Pending |

**Exit Criteria:** Accounts user sees ledger balances without opening each Runtime Job.

---

## Phase 2: Purchase Reprocessing & Stock

### 2A. Purchase Receipt → Reprocess Flow

| # | Task | Status |
|---|------|--------|
| 2.1 | PR cancel/return dialog: **Normal Return** vs **Reprocess** | Pending |
| 2.2 | Reprocess selected → Runtime Job (in_type = GC Purchase, supplier payable) | Pending |
| 2.3 | Stock Entry Repack create (GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI items) | Pending |
| 2.4 | Same serial number restored to inventory | Pending |

**Flow:**
```
Purchase Receipt → Cancel/Return → Choose Path
                                    ├── Normal Return → Standard process
                                    └── Reprocess → Runtime Job (GC Purchase)
                                                  → Stock Entry Repack
                                                  → Material back to inventory (same serial)
```

### 2B. Serial No Modifications

| # | Task | Status |
|---|------|--------|
| 2.5 | Add custom field: **Melt Date** | Pending |
| 2.6 | Add custom field: **MI Number** (format: MI-{FY}-{price/100}-{month}) | Pending |
| 2.7 | Add custom field: **Last Seen By** (Customer link) | Pending |
| 2.8 | Add custom field: **Shown By** (Employee link) | Pending |
| 2.9 | Add fields: Weight, Purity, Carat, Pcs, SI Link | Pending |

### 2C. GC Task Return Flow

| # | Task | Status |
|---|------|--------|
| 2.10 | Return initiate option on GC Task | Pending |
| 2.11 | Serial no capture at return time | Pending |
| 2.12 | Status: **Unprocessed** (default) → **Processed** | Pending |
| 2.13 | Processed → Create Purchase Order → Subcontracting | Pending |
| 2.14 | Show amount owed by company to customer | Pending |

### 2D. Partial Sales Invoice

| # | Task | Status |
|---|------|--------|
| 2.15 | Create partial SI from GC Task | Pending |
| 2.16 | Remaining weight → Repack entry transfer | Pending |
| 2.17 | Split payment handling | Pending |

**Exit Criteria:** PR reprocess path creates Runtime Job + Repack end-to-end on test data.

---

## Phase 3: Alternative Sales Invoice Settlement (Defer until Phase 1-2 complete)

| # | Task | Status |
|---|------|--------|
| 3.1 | SI flag: alternative settlement | Pending |
| 3.2 | Items: Old gold, Raw materials, Stones/diamonds, Approved valuables | Pending |
| 3.3 | Capture: Weight, purity, carat, pcs, rate, valuation, lot/batch | Pending |
| 3.4 | Auto Purchase entries for old items (inventory + valuation) | Pending |
| 3.5 | Settlement without cash/bank GL impact | Pending |
| 3.6 | Audit / valuation reports | Pending |

---

## Phase 4: Governance & Permissions

### 4A. Dedicated Logs

| # | Task | Status |
|---|------|--------|
| 4.1 | **GC Task Log** DocType | Pending |
| 4.2 | **Runtime Job Log** DocType | Pending |
| 4.3 | Log on submit/cancel/amend/status change/payment link | Pending |

### 4B. Permission Manager

| # | Task | Status |
|---|------|--------|
| 4.4 | Time-bound access UI (hours specify) | Pending |
| 4.5 | Auto-revoke after expiry | Pending |
| 4.6 | GC Task + Runtime Job Ledger specific permissions | Pending |

---

## Phase 5: UI/Client Scripts

| # | Task | Status |
|---|------|--------|
| 5.1 | GC Task form: item row calculations (amount, discount, totals) | Pending |
| 5.2 | GC Task buttons: Create SI, Link Runtime Job, Return, Repack | Pending |
| 5.3 | Runtime Job form: section visibility by type/in_type/out_type | Pending |
| 5.4 | Runtime Job: fetch party/account defaults from company | Pending |
| 5.5 | List views with filters (status, company, party, date) | Pending |

---

## Phase 6: Testing & Migration

| # | Task | Status |
|---|------|--------|
| 6.1 | Unit tests: totals, RT/SI rules, partial SI | Done |
| 6.2 | Integration test: PR reprocess → Runtime Job + Repack | Done |
| 6.3 | Data migration | N/A — no legacy data on site |
| 6.4 | Patch/fixtures: Serial No custom fields, GC items, naming series | Done |

---

## Recommended Work Order (Sequential)

```
1. Runtime Job Ledger           → Accounts team can view balances
2. GC Task payment linking      → si_total/rt_total logic + Create SI button
3. Runtime Job validation + UX  → Form scripts for type-based fields
4. PR reprocess hook            → Runtime Job + Repack creation
5. GC Task Return flow          → Serial capture + PO creation
6. Serial No custom fields      → Melt date, MI number, etc.
7. Logs + Permission Manager    → Audit trail + time-bound access
8. Alternative SI Settlement    → Biggest ERPNext touch (last)
```

---

## Dependency Graph

```
Phase 0 (Schema)
     │
     ▼
Phase 1 (Core Logic)
     │
     ├──────────────────┐
     ▼                  ▼
Phase 2 (Stock/PR)   Phase 4 (Logs)
     │
     ▼
Phase 3 (Alt SI)
```

---

## Bench Commands

Run from bench root: `/Users/sohanurrahman/Desktop/Sohan/frappe_bench/frappe-bench`

```bash
# After any DocType JSON changes
bench --site gc.localhost migrate

# Clear cache
bench --site gc.localhost clear-cache

# Console for testing
bench --site gc.localhost console

# Run tests
bench --site gc.localhost run-tests --app runtime_task_manager
```

---

## Key Files

```
runtime_task_manager/
├── CLAUDE.md                              ← Instructions for Claude Code
├── PLAN.md                                ← This roadmap
├── TASK_LIST.md                           ← Detailed checklist
├── Updated Scope & Requirements.pdf       ← Original requirements
└── runtime_task_manager/
    ├── hooks.py
    └── runtime_task_manager/doctype/
        ├── gc_task/                       ← GC Task (Guarantee Card)
        ├── gc_item/                       ← Child table
        ├── gc_payment_entry/              ← Child table
        └── runtime_job/                   ← Runtime Job (Reprocess Transfer)
```

---

## Open Questions (Confirm with Client)

1. **Runtime Job Ledger:** Report or dedicated DocType?
2. **Item codes:** Exact codes for GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI?
3. **Lead vs Customer:** Remove Lead from GC Task entirely or keep both?
4. **GL exemption:** Confirm NO accounting entries for ALL In/Out Runtime Job types?
5. **Production child tables:** Any missing fields on Runtime Job?

---

*Last updated: 2025-05-22*
