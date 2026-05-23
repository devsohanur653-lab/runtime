# Runtime Task Manager - Manual Test Plan (Bangla)

**App:** `runtime_task_manager`
**Site:** `gc.localhost`
**Last Updated:** 2026-05-23

---

## DocType নাম ম্যাপিং

| PDF নাম | App DocType নাম | বাংলা |
|---------|-----------------|-------|
| Guarantee Card (GC) | **GC Task** | গ্যারান্টি কার্ড |
| Reprocess Transfer (RT) | **Runtime Job** | রিপ্রসেস ট্রান্সফার |
| Reprocess Transfer Ledger | **Runtime Job Ledger** | রিপ্রসেস ট্রান্সফার লেজার |

---

## টেস্ট এক্সিকিউশন চেকলিস্ট

### প্রতীক ব্যাখ্যা:
- [ ] = পেন্ডিং (টেস্ট করা হয়নি)
- [x] = পাস (সফলভাবে কাজ করছে)
- [!] = ফেইল (সমস্যা পাওয়া গেছে)
- [?] = স্কিপড/N/A

---

# ১. GC Task (গ্যারান্টি কার্ড) টেস্ট

## ১.১ GC Task তৈরি করা

### টেস্ট কেস GC-001: নতুন GC Task তৈরি
**উদ্দেশ্য:** একটি নতুন GC Task তৈরি করা যায় কিনা যাচাই করা

**পূর্বশর্ত:**
- Customer তৈরি থাকতে হবে
- Item তৈরি থাকতে হবে

**ধাপসমূহ:**
1. Runtime Task Manager workspace এ যান
2. "GC Task" এ ক্লিক করুন → "New" বাটন চাপুন
3. নিম্নলিখিত ফিল্ড পূরণ করুন:
   - Company: `Lakshmi Narain Diamond (India) Pvt. Ltd.`
   - Party Type: `Customer`
   - Party Name: একজন Customer সিলেক্ট করুন
   - Posting Date: আজকের তারিখ
4. Items টেবিলে একটি আইটেম যোগ করুন:
   - Item Code: একটি আইটেম সিলেক্ট করুন
   - Qty: `2`
   - Rate: `50000`
5. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] GC Task সেভ হয়েছে এবং নাম জেনারেট হয়েছে (ফরম্যাট: GC-YYYY-####)
- [ ] Item এর Amount স্বয়ংক্রিয়ভাবে গণনা হয়েছে (2 × 50000 = 100000)
- [ ] Total এবং Grand Total ফিল্ড আপডেট হয়েছে
- [ ] gc_status = "Draft" দেখাচ্ছে
- [ ] paid_status = "Draft" দেখাচ্ছে
- [ ] GC Task Log এ "Created" এন্ট্রি তৈরি হয়েছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-002: আইটেম ক্যালকুলেশন যাচাই
**উদ্দেশ্য:** আইটেম এমাউন্ট সঠিকভাবে গণনা হচ্ছে কিনা

**ধাপসমূহ:**
1. GC-001 এ তৈরি GC Task ওপেন করুন
2. Items টেবিলে আরেকটি আইটেম যোগ করুন:
   - Item Code: অন্য একটি আইটেম
   - Qty: `1`
   - Rate: `75000`
3. প্রথম আইটেমের Qty পরিবর্তন করুন: `2` → `3`
4. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] প্রথম আইটেম Amount = 3 × 50000 = 150000
- [ ] দ্বিতীয় আইটেম Amount = 1 × 75000 = 75000
- [ ] Total = 150000 + 75000 = 225000
- [ ] Grand Total = 225000 (কোন ডিসকাউন্ট নেই)

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-003: ডিসকাউন্ট (পার্সেন্টেজ) যাচাই
**উদ্দেশ্য:** ডিসকাউন্ট পার্সেন্টেজ সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. GC-002 এর GC Task ওপেন করুন
2. Discount Percentage ফিল্ডে `10` লিখুন
3. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Discount Amount = 225000 × 10% = 22500
- [ ] Grand Total = 225000 - 22500 = 202500
- [ ] Rounded Total সঠিক

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-004: ডিসকাউন্ট (এমাউন্ট) যাচাই
**উদ্দেশ্য:** ডিসকাউন্ট এমাউন্ট সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. নতুন GC Task তৈরি করুন
2. একটি আইটেম যোগ করুন (Qty: 1, Rate: 100000)
3. Discount Amount ফিল্ডে `5000` লিখুন
4. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Total = 100000
- [ ] Discount Amount = 5000
- [ ] Grand Total = 100000 - 5000 = 95000

**পর্যবেক্ষণ:** ______________________

---

## ১.২ GC Task সাবমিট করা

### টেস্ট কেস GC-005: GC Task সাবমিট
**উদ্দেশ্য:** GC Task সাবমিট হওয়ার পর সঠিক স্ট্যাটাস দেখাচ্ছে কিনা

**পূর্বশর্ত:**
- GC-001 এ তৈরি GC Task (Draft স্ট্যাটাসে)

**ধাপসমূহ:**
1. GC Task ওপেন করুন
2. "Submit" বাটনে ক্লিক করুন
3. Confirm করুন

**প্রত্যাশিত ফলাফল:**
- [ ] docstatus = 1 (Submitted)
- [ ] gc_status = "Open" (কোন পেমেন্ট নেই বলে)
- [ ] paid_status = "Draft"
- [ ] rt_total = 0
- [ ] si_total = 0
- [ ] "Create Sales Invoice" বাটন দেখাচ্ছে
- [ ] "Link Runtime Job" বাটন দেখাচ্ছে
- [ ] "Initiate Return" বাটন দেখাচ্ছে
- [ ] "Create Repack Entry" বাটন দেখাচ্ছে
- [ ] GC Task Log এ "Submitted" এন্ট্রি তৈরি হয়েছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-006: GC Task ক্যান্সেল
**উদ্দেশ্য:** GC Task ক্যান্সেল করা যায় কিনা

**পূর্বশর্ত:**
- একটি সাবমিটেড GC Task (কোন পেমেন্ট লিংক নেই)

**ধাপসমূহ:**
1. নতুন GC Task তৈরি করুন এবং সাবমিট করুন
2. "Cancel" বাটনে ক্লিক করুন
3. Confirm করুন

**প্রত্যাশিত ফলাফল:**
- [ ] docstatus = 2 (Cancelled)
- [ ] gc_status = "Cancelled"
- [ ] GC Task Log এ "Cancelled" এন্ট্রি তৈরি হয়েছে

**পর্যবেক্ষণ:** ______________________

---

## ১.৩ GC Task পেমেন্ট ও স্ট্যাটাস

### টেস্ট কেস GC-007: Runtime Job (GC Invoice) লিংক করা
**উদ্দেশ্য:** Runtime Job এর মাধ্যমে পেমেন্ট লিংক করলে rt_total আপডেট হচ্ছে কিনা

**পূর্বশর্ত:**
- একটি সাবমিটেড GC Task (Grand Total: 100000)

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন:
   - Type: `Out`
   - Out Type: `GC Invoice`
   - GC Link: উপরের GC Task সিলেক্ট করুন
   - Amount: `30000`
   - Sales Person RT: একজন Sales Person সিলেক্ট করুন
2. Runtime Job সাবমিট করুন
3. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] GC Task এর rt_total = 30000
- [ ] gc_status = "Partially Paid" (30000 < 100000)
- [ ] paid_status = "Partly Paid"
- [ ] Dashboard এ "RT Paid: 30,000" দেখাচ্ছে
- [ ] Dashboard এ "Remaining: 70,000" দেখাচ্ছে
- [ ] "Create Sales Invoice" বাটন দেখাচ্ছে (rt_total ≠ grand_total)

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-008: Sales Invoice তৈরি করা (GC Task থেকে)
**উদ্দেশ্য:** GC Task থেকে Sales Invoice তৈরি করা যায় কিনা

**পূর্বশর্ত:**
- GC-007 এর GC Task (rt_total = 30000, grand_total = 100000)

**ধাপসমূহ:**
1. GC Task ওপেন করুন
2. "Create Sales Invoice" বাটনে ক্লিক করুন
3. Sales Invoice ফর্ম ওপেন হবে - চেক করুন:
   - Customer সঠিক আছে কিনা
   - Items GC Task থেকে এসেছে কিনা
   - custom_gc_task ফিল্ডে GC Task লিংক আছে কিনা
4. Sales Invoice সাবমিট করুন
5. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Sales Invoice তৈরি হয়েছে custom_gc_task লিংক সহ
- [ ] GC Task এর si_total আপডেট হয়েছে (SI Grand Total)
- [ ] gc_status আপডেট হয়েছে
- [ ] GC Task Log এ "Sales Invoice Created" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-009: সম্পূর্ণ পেমেন্ট (Fully Paid)
**উদ্দেশ্য:** সম্পূর্ণ পেমেন্ট হলে gc_status সঠিকভাবে আপডেট হচ্ছে কিনা

**পূর্বশর্ত:**
- একটি GC Task (Grand Total: 100000, rt_total: 0)

**ধাপসমূহ:**
1. Runtime Job তৈরি করুন (Out Type: GC Invoice, Amount: 100000)
2. Runtime Job সাবমিট করুন
3. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] rt_total = 100000
- [ ] rt_total + si_total >= grand_total
- [ ] gc_status = "Processed" (যদি delivery_status != "Delivered")
- [ ] paid_status = "Paid"
- [ ] "Create Sales Invoice" বাটন আর দেখাচ্ছে না

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-010: অতিরিক্ত পেমেন্ট (Over Paid)
**উদ্দেশ্য:** অতিরিক্ত পেমেন্ট হলে paid_status সঠিক দেখাচ্ছে কিনা

**পূর্বশর্ত:**
- একটি GC Task (Grand Total: 100000)

**ধাপসমূহ:**
1. প্রথম Runtime Job তৈরি করুন (Amount: 60000) এবং সাবমিট করুন
2. দ্বিতীয় Runtime Job তৈরি করুন (Amount: 50000) এবং সাবমিট করুন
3. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] rt_total = 110000
- [ ] paid_status = "Over Paid"
- [ ] gc_status = "Processed" বা "Closed"

**পর্যবেক্ষণ:** ______________________

---

## ১.৪ GC Task রিটার্ন

### টেস্ট কেস GC-011: রিটার্ন ইনিশিয়েট করা
**উদ্দেশ্য:** GC Task রিটার্ন শুরু করা যায় কিনা

**পূর্বশর্ত:**
- একটি সাবমিটেড GC Task (কিছু পেমেন্ট সহ)

**ধাপসমূহ:**
1. GC Task ওপেন করুন
2. "Initiate Return" বাটনে ক্লিক করুন
3. Dialog এ Serial No লিখুন: `SN-TEST-001`
4. Confirm করুন
5. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] is_returned = 1 (checked)
- [ ] return_serial_no = "SN-TEST-001"
- [ ] return_date = আজকের তারিখ
- [ ] return_status = "Unprocessed"
- [ ] amount_owed = rt_total + si_total (যতটুকু পেমেন্ট হয়েছে)
- [ ] "Process Return" বাটন দেখাচ্ছে
- [ ] GC Task Log এ "Return Initiated" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস GC-012: রিটার্ন প্রসেস করা
**উদ্দেশ্য:** রিটার্ন প্রসেস করলে Purchase Order তৈরি হচ্ছে কিনা

**পূর্বশর্ত:**
- GC-011 এর GC Task (return_status = "Unprocessed")
- Party Type = Supplier হলে PO তৈরি হবে

**ধাপসমূহ:**
1. GC Task ওপেন করুন (যেটার party_type = Supplier)
2. "Process Return" বাটনে ক্লিক করুন
3. Confirm করুন
4. GC Task রিফ্রেশ করুন

**প্রত্যাশিত ফলাফল:**
- [ ] return_status = "Processed"
- [ ] return_purchase_order ফিল্ডে PO লিংক আছে (যদি Supplier হয়)
- [ ] Purchase Order এ GC Task এর আইটেম আছে
- [ ] GC Task Log এ "Return Processed" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

## ১.৫ GC Task Repack Entry

### টেস্ট কেস GC-013: Repack Stock Entry তৈরি
**উদ্দেশ্য:** GC Task থেকে Repack Stock Entry তৈরি করা যায় কিনা

**পূর্বশর্ত:**
- একটি সাবমিটেড GC Task
- GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI আইটেম সিস্টেমে থাকতে হবে

**ধাপসমূহ:**
1. GC Task ওপেন করুন
2. "Create Repack Entry" বাটনে ক্লিক করুন
3. Stock Entry ফর্ম ওপেন হবে - চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Stock Entry তৈরি হয়েছে (type = "Repack")
- [ ] Source items: GC Task এর আইটেম
- [ ] Target items: GC raw materials (GCGOLD, GCDIAMOND ইত্যাদি)
- [ ] GC Task Log এ "Repack Created" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

# ২. Runtime Job (রিপ্রসেস ট্রান্সফার) টেস্ট

## ২.১ Runtime Job তৈরি (Type: In)

### টেস্ট কেস RT-001: Cash In এন্ট্রি
**উদ্দেশ্য:** Cash In টাইপের Runtime Job তৈরি করা যায় কিনা

**ধাপসমূহ:**
1. Runtime Task Manager workspace এ যান
2. "Runtime Job" → "New" ক্লিক করুন
3. নিম্নলিখিত ফিল্ড পূরণ করুন:
   - From Company: `Lakshmi Narain Diamond (India) Pvt. Ltd.`
   - Type: `In`
   - In Type: `Cash`
   - Amount: `50000`
   - Party Type: `Customer`
   - Party: একজন Customer সিলেক্ট করুন
4. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Runtime Job সেভ হয়েছে (ফরম্যাট: RT-MM-YY-####)
- [ ] Party section visible
- [ ] Old Gold section hidden
- [ ] Sale Return section hidden
- [ ] Expense section hidden
- [ ] Bank section hidden
- [ ] Runtime Job Log এ "Created" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-002: Old Gold In এন্ট্রি
**উদ্দেশ্য:** Old Gold In টাইপের Runtime Job এ সঠিক ফিল্ড দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `In`, In Type: `Old Gold`
3. gross_wt ফিল্ড চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Old Gold section visible
- [ ] gross_wt ফিল্ড mandatory
- [ ] Party section visible

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-003: GC Purchase In এন্ট্রি
**উদ্দেশ্য:** GC Purchase টাইপে Purchase Receipt লিংক mandatory কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `In`, In Type: `GC Purchase`
3. Purchase Receipt ফিল্ড ছাড়া সেভ করার চেষ্টা করুন
4. Purchase Receipt সিলেক্ট করুন
5. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Purchase Receipt ছাড়া সেভ হচ্ছে না (mandatory)
- [ ] Purchase Receipt সিলেক্ট করলে:
  - [ ] Party Type = "Supplier" স্বয়ংক্রিয় সেট হয়েছে
  - [ ] Party = PR এর Supplier
  - [ ] Amount = PR এর Grand Total

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-004: Sale Return (GC Product Return) এন্ট্রি
**উদ্দেশ্য:** Sale Return টাইপে Serial No ফিল্ড mandatory এবং weight fetch হচ্ছে কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `In`, In Type: `Sale Return (GC Product Return)`
3. ln_serial_no ফিল্ড চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Sale Return section visible
- [ ] ln_serial_no ফিল্ড visible
- [ ] gold_wt_fetched, diamond_wt_fetched, stone_wt_fetched ফিল্ড visible

**পর্যবেক্ষণ:** ______________________

---

## ২.২ Runtime Job তৈরি (Type: Out)

### টেস্ট কেস RT-005: GC Invoice Out এন্ট্রি
**উদ্দেশ্য:** GC Invoice টাইপে gc_link mandatory এবং GC Task আপডেট হচ্ছে কিনা

**পূর্বশর্ত:**
- একটি সাবমিটেড GC Task থাকতে হবে

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `GC Invoice`
3. gc_link ছাড়া সেভ করার চেষ্টা করুন
4. gc_link সিলেক্ট করুন
5. Amount এবং Sales Person RT পূরণ করুন
6. Submit করুন
7. GC Task চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] gc_link ছাড়া সেভ হচ্ছে না (mandatory)
- [ ] sales_person_rt mandatory
- [ ] gc_link সিলেক্ট করলে:
  - [ ] Party Type এবং Party স্বয়ংক্রিয় fetch হয়েছে
  - [ ] Remaining amount (grand_total - rt_total - si_total) দেখাচ্ছে
- [ ] Submit করলে GC Task এর rt_total আপডেট হয়েছে
- [ ] Runtime Job Log এ "GC Task Linked" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-006: Customer Cash Return Out এন্ট্রি
**উদ্দেশ্য:** Customer Cash Return টাইপে party mandatory কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `Customer Cash Return`
3. Party ছাড়া সেভ করার চেষ্টা করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Party Type এবং Party mandatory
- [ ] Party ছাড়া সেভ হচ্ছে না

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-007: Vendor Payment Out এন্ট্রি
**উদ্দেশ্য:** Vendor Payment টাইপে party mandatory কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `Vendor Payment`
3. Party Type: `Supplier`, Party: একজন Supplier সিলেক্ট করুন
4. Amount পূরণ করুন
5. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] সঠিকভাবে সেভ হয়েছে
- [ ] Party section এ Supplier দেখাচ্ছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-008: Expense Out এন্ট্রি
**উদ্দেশ্য:** Expense টাইপে expense_head mandatory কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `Expense`
3. expense_head ছাড়া সেভ করার চেষ্টা করুন
4. expense_head সিলেক্ট করুন
5. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Expense section visible
- [ ] expense_head mandatory
- [ ] expense_head ছাড়া সেভ হচ্ছে না

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-009: Bank Deposit / Sales Invoice Out এন্ট্রি
**উদ্দেশ্য:** Bank Deposit টাইপে bank_name mandatory কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `Bank Deposit / Sales Invoice`
3. bank_name ছাড়া সেভ করার চেষ্টা করুন
4. bank_name এবং bank_slip_no পূরণ করুন
5. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Bank section visible
- [ ] bank_name mandatory
- [ ] sales_entry_link ফিল্ড visible (SI লিংক করার জন্য)

**পর্যবেক্ষণ:** ______________________

---

## ২.৩ Runtime Job তৈরি (Type: Transfer)

### টেস্ট কেস RT-010: Company Transfer এন্ট্রি
**উদ্দেশ্য:** Transfer টাইপে paired transfer তৈরি হচ্ছে কিনা

**পূর্বশর্ত:**
- দুইটি Company থাকতে হবে

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Transfer`
3. From Company: `Company A`
4. To Company: `Company B`
5. Amount: `100000`
6. Submit করুন
7. linked_transfer ফিল্ড চেক করুন
8. Paired Runtime Job ওপেন করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Transfer section visible
- [ ] to_company mandatory
- [ ] from_company ≠ to_company (validation)
- [ ] Submit করলে paired Runtime Job তৈরি হয়েছে:
  - [ ] Paired job এর from_company = original এর to_company
  - [ ] Paired job এর to_company = original এর from_company
  - [ ] Paired job এর linked_transfer = original job
  - [ ] দুইটি জব পরস্পর linked
- [ ] Runtime Job Log এ "Transfer Created" এন্ট্রি আছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-011: Transfer Cancel করলে Paired Transfer ও Cancel
**উদ্দেশ্য:** Transfer cancel করলে paired transfer ও cancel হচ্ছে কিনা

**পূর্বশর্ত:**
- RT-010 এ তৈরি Transfer এবং তার Paired Transfer

**ধাপসমূহ:**
1. Original Transfer Runtime Job ওপেন করুন
2. Cancel করুন
3. Paired Runtime Job চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Original job cancelled
- [ ] Paired job also cancelled (docstatus = 2)

**পর্যবেক্ষণ:** ______________________

---

## ২.৪ Runtime Job ভ্যালিডেশন

### টেস্ট কেস RT-012: Cancelled GC Task এ GC Invoice লিংক করা যাবে না
**উদ্দেশ্য:** Cancelled GC Task এ Runtime Job লিংক করলে এরর দেখাচ্ছে কিনা

**পূর্বশর্ত:**
- একটি Cancelled GC Task

**ধাপসমূহ:**
1. নতুন Runtime Job তৈরি করুন
2. Type: `Out`, Out Type: `GC Invoice`
3. gc_link: Cancelled GC Task সিলেক্ট করুন
4. Save করার চেষ্টা করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Validation error দেখাচ্ছে
- [ ] "Cannot link to cancelled GC Task" বা similar মেসেজ

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RT-013: GL/Stock Ledger Impact নেই (Verification)
**উদ্দেশ্য:** Runtime Job Submit করলে GL বা Stock Ledger এ কোন entry হচ্ছে না

**ধাপসমূহ:**
1. একটি Runtime Job তৈরি এবং Submit করুন (যেকোন Type)
2. General Ledger রিপোর্ট চেক করুন
3. Stock Ledger রিপোর্ট চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] General Ledger এ কোন entry নেই
- [ ] Stock Ledger এ কোন entry নেই
- [ ] Runtime Job শুধুমাত্র informational

**পর্যবেক্ষণ:** ______________________

---

# ৩. Runtime Job Ledger রিপোর্ট টেস্ট

### টেস্ট কেস RJL-001: Ledger রিপোর্ট দেখা
**উদ্দেশ্য:** Runtime Job Ledger রিপোর্ট সঠিকভাবে কাজ করছে কিনা

**পূর্বশর্ত:**
- কিছু Runtime Job (In, Out, Transfer) সাবমিট করা থাকতে হবে

**ধাপসমূহ:**
1. Runtime Task Manager workspace এ যান
2. "Runtime Job Ledger" রিপোর্টে ক্লিক করুন
3. Filters সেট করুন:
   - Company: `Lakshmi Narain Diamond (India) Pvt. Ltd.`
   - From Date: গত মাসের প্রথম তারিখ
   - To Date: আজকের তারিখ
4. "Refresh" ক্লিক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] রিপোর্ট লোড হয়েছে
- [ ] কলাম দেখাচ্ছে: Runtime Job, Posting Date, Company, Type, Sub Type, Party Type, Party, GC Task, In Amount, Out Amount, Balance
- [ ] In Amount = Type "In" এর জন্য amount
- [ ] Out Amount = Type "Out" এর জন্য amount
- [ ] Balance = Running balance (In - Out)
- [ ] Summary section এ Total In, Total Out, Net Balance দেখাচ্ছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RJL-002: Party Filter
**উদ্দেশ্য:** Party filter সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. Runtime Job Ledger রিপোর্ট ওপেন করুন
2. Party Type: `Customer`
3. Party: একজন নির্দিষ্ট Customer সিলেক্ট করুন
4. Refresh করুন

**প্রত্যাশিত ফলাফল:**
- [ ] শুধুমাত্র সেই Customer এর entries দেখাচ্ছে
- [ ] Balance সেই Customer এর জন্য সঠিক

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস RJL-003: GC Task Filter
**উদ্দেশ্য:** GC Task filter সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. Runtime Job Ledger রিপোর্ট ওপেন করুন
2. GC Task: একটি GC Task সিলেক্ট করুন
3. Refresh করুন

**প্রত্যাশিত ফলাফল:**
- [ ] শুধুমাত্র সেই GC Task এ linked Runtime Jobs দেখাচ্ছে

**পর্যবেক্ষণ:** ______________________

---

# ৪. Alternative Sales Invoice Settlement টেস্ট

### টেস্ট কেস ASI-001: Alternative Settlement Enable করা
**উদ্দেশ্য:** Sales Invoice এ alternative settlement enable করা যায় কিনা

**ধাপসমূহ:**
1. নতুন Sales Invoice তৈরি করুন
2. Customer সিলেক্ট করুন
3. Items যোগ করুন (Grand Total: 200000)
4. "Is Alternative Settlement" checkbox টিক করুন
5. চেক করুন alternative items section visible হয়েছে কিনা

**প্রত্যাশিত ফলাফল:**
- [ ] custom_is_alternative_settlement = 1
- [ ] "Alternative Items" section visible
- [ ] custom_alternative_total ফিল্ড visible
- [ ] custom_cash_amount ফিল্ড visible

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস ASI-002: Alternative Item (Old Gold) যোগ করা
**উদ্দেশ্য:** Old Gold alternative item যোগ করলে calculation সঠিক হচ্ছে কিনা

**পূর্বশর্ত:**
- ASI-001 এর Sales Invoice (Grand Total: 200000)

**ধাপসমূহ:**
1. Alternative Items টেবিলে একটি row যোগ করুন:
   - Item Type: `Old Gold`
   - Weight: `10` gm
   - Purity: `22`
   - Rate: `5000` (per gm)
2. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Row Amount = 10 × 5000 = 50000
- [ ] custom_alternative_total = 50000
- [ ] custom_cash_amount = 200000 - 50000 = 150000

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস ASI-003: Multiple Alternative Items
**উদ্দেশ্য:** একাধিক alternative item এর total সঠিক হচ্ছে কিনা

**পূর্বশর্ত:**
- ASI-002 এর Sales Invoice

**ধাপসমূহ:**
1. Alternative Items এ আরেকটি row যোগ করুন:
   - Item Type: `Stones/Diamonds`
   - Carat: `2`
   - Rate: `25000` (per carat)
2. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] নতুন Row Amount = 2 × 25000 = 50000
- [ ] custom_alternative_total = 50000 + 50000 = 100000
- [ ] custom_cash_amount = 200000 - 100000 = 100000

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস ASI-004: Alternative Settlement Submit
**উদ্দেশ্য:** Alternative Settlement সহ SI Submit করলে Purchase Receipt তৈরি হচ্ছে কিনা

**পূর্বশর্ত:**
- ASI-003 এর Sales Invoice

**ধাপসমূহ:**
1. Sales Invoice Submit করুন
2. Alternative Items এর purchase_entry ফিল্ড চেক করুন
3. তৈরি হওয়া Purchase Receipt ওপেন করুন

**প্রত্যাশিত ফলাফল:**
- [ ] SI submitted
- [ ] custom_alternative_settlement_status = "Processed"
- [ ] প্রতিটি Alternative Item এ purchase_entry লিংক আছে
- [ ] Purchase Receipt তৈরি হয়েছে:
  - [ ] Supplier: "Alternative Settlement - {Company Name}"
  - [ ] Items: alternative items থেকে (GCGOLD, GCDIAMOND, etc.)

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস ASI-005: Alternative Settlement Cancel
**উদ্দেশ্য:** Alternative Settlement সহ SI Cancel করলে Purchase Receipt ও Cancel হচ্ছে কিনা

**পূর্বশর্ত:**
- ASI-004 এর submitted SI

**ধাপসমূহ:**
1. Sales Invoice Cancel করুন
2. Alternative Items এর purchase_entry ফিল্ড চেক করুন
3. Purchase Receipt চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] SI cancelled
- [ ] Purchase Receipt cancelled (docstatus = 2)
- [ ] purchase_entry ফিল্ড cleared
- [ ] custom_alternative_settlement_status = "Pending"

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস ASI-006: Alternative Settlement Report
**উদ্দেশ্য:** Alternative Settlement Report সঠিকভাবে কাজ করছে কিনা

**পূর্বশর্ত:**
- কিছু Alternative Settlement সহ Sales Invoice submitted থাকতে হবে

**ধাপসমূহ:**
1. Runtime Task Manager workspace এ যান
2. "Alternative Settlement Report" ওপেন করুন
3. Filters সেট করুন এবং Refresh করুন

**প্রত্যাশিত ফলাফল:**
- [ ] রিপোর্ট লোড হয়েছে
- [ ] Sales Invoice, Customer, Item Type, Weight, Purity, Carat, Amount, Purchase Receipt ইত্যাদি কলাম দেখাচ্ছে
- [ ] Settlement Status filter কাজ করছে

**পর্যবেক্ষণ:** ______________________

---

# ৫. Purchase Receipt Reprocess টেস্ট

### টেস্ট কেস PR-001: Purchase Receipt থেকে Reprocess করা
**উদ্দেশ্য:** Cancelled PR থেকে Reprocess করলে Runtime Job এবং Stock Entry তৈরি হচ্ছে কিনা

**পূর্বশর্ত:**
- একটি Purchase Receipt (submitted এবং cancelled)
- GCGOLD, GCDIAMOND, GCSTONE, GCPOLKI items থাকতে হবে

**ধাপসমূহ:**
1. একটি Purchase Receipt তৈরি এবং Submit করুন
2. Purchase Receipt Cancel করুন
3. `create_reprocess_from_pr` API কল করুন (অথবা UI থেকে যদি থাকে)
4. তৈরি হওয়া Runtime Job এবং Stock Entry চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Runtime Job তৈরি হয়েছে:
  - [ ] type = "In"
  - [ ] in_type = "GC Purchase"
  - [ ] purchase_receipt = cancelled PR
  - [ ] amount = PR এর grand_total
  - [ ] party = PR এর supplier
- [ ] Stock Entry তৈরি হয়েছে:
  - [ ] stock_entry_type = "Repack"
  - [ ] Source items: PR এর items
  - [ ] Target items: GC raw materials

**পর্যবেক্ষণ:** ______________________

---

# ৬. Time Bound Access (Permission Manager) টেস্ট

### টেস্ট কেস TBA-001: Time Bound Access তৈরি করা
**উদ্দেশ্য:** Time Bound Access তৈরি করা যায় কিনা

**ধাপসমূহ:**
1. Runtime Task Manager workspace এ যান
2. "Time Bound Access" → "New" ক্লিক করুন
3. নিম্নলিখিত ফিল্ড পূরণ করুন:
   - User: একজন User সিলেক্ট করুন
   - DocType Access: `GC Task`
   - Access Level: `Read and Write`
   - Hours: `8`
   - Reason: "Temporary access for audit"
4. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Time Bound Access সেভ হয়েছে
- [ ] status = "Active"
- [ ] valid_from = now
- [ ] valid_until = now + 8 hours
- [ ] granted_by = current user
- [ ] granted_on = now

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস TBA-002: Access Revoke করা
**উদ্দেশ্য:** Time Bound Access revoke করা যায় কিনা

**পূর্বশর্ত:**
- TBA-001 এ তৈরি Time Bound Access

**ধাপসমূহ:**
1. Time Bound Access ওপেন করুন
2. "Revoke Access" বাটনে ক্লিক করুন (অথবা status = "Revoked" করুন)
3. revoke_reason লিখুন: "Access no longer needed"
4. Save করুন

**প্রত্যাশিত ফলাফল:**
- [ ] status = "Revoked"
- [ ] revoke_reason সেট হয়েছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস TBA-003: Auto Expire (Scheduler)
**উদ্দেশ্য:** Time Bound Access expire হলে status আপডেট হচ্ছে কিনা

**নোট:** এই টেস্ট করতে হলে valid_until manually past date সেট করতে হবে অথবা scheduler run করতে হবে।

**ধাপসমূহ:**
1. একটি Time Bound Access তৈরি করুন (Hours: 1)
2. Database এ valid_until past date সেট করুন (টেস্টিং এর জন্য)
3. Scheduler run করুন: `bench --site gc.localhost execute runtime_task_manager.runtime_task_manager.doctype.time_bound_access.time_bound_access.expire_time_bound_access`
4. Time Bound Access চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] status = "Expired"

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস TBA-004: User Access Check API
**উদ্দেশ্য:** check_user_access API সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. একটি Active Time Bound Access তৈরি করুন
2. Console এ যান: `bench --site gc.localhost console`
3. রান করুন:
```python
from runtime_task_manager.runtime_task_manager.doctype.time_bound_access.time_bound_access import check_user_access
result = check_user_access("user@example.com", "GC Task")
print(result)
```

**প্রত্যাশিত ফলাফল:**
- [ ] has_access = True (যদি active access থাকে)
- [ ] access_level সঠিক
- [ ] valid_until সঠিক

**পর্যবেক্ষণ:** ______________________

---

# ৭. Logs টেস্ট

### টেস্ট কেস LOG-001: GC Task Log তৈরি
**উদ্দেশ্য:** GC Task এর বিভিন্ন action এ log তৈরি হচ্ছে কিনা

**ধাপসমূহ:**
1. GC Task তৈরি করুন → "Created" log চেক করুন
2. GC Task Submit করুন → "Submitted" log চেক করুন
3. Runtime Job লিংক করুন → "Payment Linked" log চেক করুন
4. Return initiate করুন → "Return Initiated" log চেক করুন
5. Return process করুন → "Return Processed" log চেক করুন
6. Sales Invoice তৈরি করুন → "Sales Invoice Created" log চেক করুন
7. GC Task Cancel করুন → "Cancelled" log চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] প্রতিটি action এ log entry তৈরি হয়েছে
- [ ] log এ সঠিক action, user, datetime আছে
- [ ] linked_document_type এবং linked_document সঠিক (যেখানে applicable)

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস LOG-002: Runtime Job Log তৈরি
**উদ্দেশ্য:** Runtime Job এর বিভিন্ন action এ log তৈরি হচ্ছে কিনা

**ধাপসমূহ:**
1. Runtime Job তৈরি করুন → "Created" log চেক করুন
2. Runtime Job Submit করুন → "Submitted" log চেক করুন
3. GC Task লিংক করুন (GC Invoice type) → "GC Task Linked" log চেক করুন
4. Transfer করুন → "Transfer Created" log চেক করুন
5. Runtime Job Cancel করুন → "Cancelled" log চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] প্রতিটি action এ log entry তৈরি হয়েছে
- [ ] log এ সঠিক action, user, datetime আছে

**পর্যবেক্ষণ:** ______________________

---

# ৮. UI/Client Script টেস্ট

### টেস্ট কেস UI-001: GC Task Form Buttons
**উদ্দেশ্য:** GC Task ফর্মে সঠিক বাটন দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. Draft GC Task ওপেন করুন
2. Submit করুন
3. বাটন চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Draft এ: শুধু Save বাটন
- [ ] Submitted এ:
  - [ ] "Create Sales Invoice" বাটন (যদি rt_total ≠ grand_total)
  - [ ] "Link Runtime Job" বাটন
  - [ ] "Initiate Return" বাটন
  - [ ] "Create Repack Entry" বাটন
- [ ] Return initiated পরে: "Process Return" বাটন

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস UI-002: GC Task Dashboard Indicators
**উদ্দেশ্য:** GC Task এ dashboard indicators সঠিক দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. একটি submitted GC Task ওপেন করুন (কিছু পেমেন্ট সহ)
2. Dashboard section চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] "RT Paid: ₹X" indicator দেখাচ্ছে
- [ ] "SI Paid: ₹Y" indicator দেখাচ্ছে
- [ ] "Remaining: ₹Z" indicator দেখাচ্ছে
- [ ] Return হলে "Amount Owed: ₹W" indicator দেখাচ্ছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস UI-003: Runtime Job Section Visibility
**উদ্দেশ্য:** Runtime Job এ type অনুযায়ী সঠিক section দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. নতুন Runtime Job ওপেন করুন
2. Type পরিবর্তন করুন এবং section visibility চেক করুন:
   - Type = "In" → in_type dropdown দেখাচ্ছে
   - Type = "Out" → out_type dropdown দেখাচ্ছে
   - Type = "Transfer" → Transfer section দেখাচ্ছে

**প্রত্যাশিত ফলাফল:**
- [ ] Type = In: Party section visible, Transfer section hidden
- [ ] Type = Out: Party section visible, Transfer section hidden
- [ ] Type = Transfer: Transfer section visible, in_type/out_type hidden
- [ ] In Type = "Old Gold": Old Gold section visible
- [ ] In Type = "Sale Return": Sale Return section visible
- [ ] Out Type = "Expense": Expense section visible
- [ ] Out Type = "Bank Deposit": Bank section visible

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস UI-004: GC Task List View
**উদ্দেশ্য:** GC Task list view এ সঠিক fields এবং indicators দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. GC Task list ওপেন করুন
2. কলাম এবং indicators চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] gc_status কলাম দেখাচ্ছে (colored indicator সহ)
- [ ] paid_status কলাম দেখাচ্ছে
- [ ] grand_total, rt_total, si_total কলাম দেখাচ্ছে
- [ ] is_returned কলাম দেখাচ্ছে
- [ ] Status filter কাজ করছে
- [ ] Payment Status filter কাজ করছে

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস UI-005: Runtime Job List View
**উদ্দেশ্য:** Runtime Job list view এ সঠিক fields এবং formatters দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. Runtime Job list ওপেন করুন
2. কলাম এবং formatters চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] type, in_type, out_type কলাম দেখাচ্ছে
- [ ] amount কলাম দেখাচ্ছে (currency formatted)
- [ ] party_type, party কলাম দেখাচ্ছে
- [ ] gc_link কলাম দেখাচ্ছে
- [ ] Type filter কাজ করছে
- [ ] Status indicators: In=green, Out=orange, Transfer=blue

**পর্যবেক্ষণ:** ______________________

---

# ৯. Workspace টেস্ট

### টেস্ট কেস WS-001: Workspace Navigation
**উদ্দেশ্য:** Runtime Task Manager workspace সঠিকভাবে কাজ করছে কিনা

**ধাপসমূহ:**
1. Desk এ যান
2. Search bar এ "Runtime Task Manager" লিখুন
3. Workspace ওপেন করুন
4. সব shortcuts চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Workspace visible
- [ ] GC Task shortcut কাজ করছে
- [ ] Runtime Job shortcut কাজ করছে
- [ ] Runtime Job Ledger report shortcut কাজ করছে
- [ ] Alternative Settlement Report shortcut কাজ করছে
- [ ] GC Task Log shortcut কাজ করছে
- [ ] Runtime Job Log shortcut কাজ করছে
- [ ] Time Bound Access shortcut কাজ করছে

**পর্যবেক্ষণ:** ______________________

---

# ১০. End-to-End Flow টেস্ট

### টেস্ট কেস E2E-001: Complete GC Task Lifecycle
**উদ্দেশ্য:** একটি সম্পূর্ণ GC Task lifecycle যাচাই করা

**ধাপসমূহ:**
1. **GC Task তৈরি:**
   - Customer: "Test Customer"
   - Items: Gold Ring (Qty: 1, Rate: 100000)
   - Grand Total: 100000
   - Submit করুন

2. **Partial Payment (Runtime Job):**
   - Runtime Job তৈরি করুন (Out Type: GC Invoice, Amount: 40000)
   - GC Link করুন
   - Submit করুন
   - GC Task এ rt_total = 40000, gc_status = "Partially Paid" চেক করুন

3. **Sales Invoice তৈরি:**
   - GC Task থেকে "Create Sales Invoice" ক্লিক করুন
   - SI Grand Total: 60000 (remaining)
   - Submit করুন
   - GC Task এ si_total = 60000 চেক করুন
   - gc_status = "Processed" চেক করুন (rt_total + si_total = grand_total)

4. **Return Initiate (Optional):**
   - "Initiate Return" ক্লিক করুন
   - Serial No লিখুন
   - return_status = "Unprocessed" চেক করুন
   - amount_owed = 100000 চেক করুন

5. **Return Process (Optional):**
   - "Process Return" ক্লিক করুন
   - return_status = "Processed" চেক করুন
   - Purchase Order তৈরি হয়েছে কিনা চেক করুন

**প্রত্যাশিত ফলাফল:**
- [ ] সব ধাপ সফলভাবে সম্পন্ন
- [ ] Status transitions সঠিক
- [ ] Totals সঠিক
- [ ] Logs সঠিক

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস E2E-002: Purchase Reprocess Flow
**উদ্দেশ্য:** Purchase Receipt থেকে Reprocess flow যাচাই করা

**ধাপসমূহ:**
1. **Purchase Receipt তৈরি:**
   - Supplier: "Test Supplier"
   - Items: Gold (Qty: 10gm, Rate: 5000)
   - Grand Total: 50000
   - Submit করুন

2. **PR Cancel করুন:**
   - Cancel করুন

3. **Reprocess করুন:**
   - `create_reprocess_from_pr` API কল করুন

4. **Results চেক করুন:**
   - Runtime Job তৈরি হয়েছে (In Type: GC Purchase)
   - Stock Entry তৈরি হয়েছে (Type: Repack)

**প্রত্যাশিত ফলাফল:**
- [ ] Runtime Job তৈরি হয়েছে সঠিক data সহ
- [ ] Stock Entry তৈরি হয়েছে GC raw materials সহ
- [ ] PR এর serial number preserved

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস E2E-003: Alternative Settlement Flow
**উদ্দেশ্য:** Alternative Settlement সম্পূর্ণ flow যাচাই করা

**ধাপসমূহ:**
1. **Sales Invoice তৈরি:**
   - Customer: "Test Customer"
   - Items: Diamond Ring (Grand Total: 500000)
   - Is Alternative Settlement: Yes

2. **Alternative Items যোগ:**
   - Old Gold: Weight 20gm, Rate 5000 (Amount: 100000)
   - Stones: Carat 5, Rate 20000 (Amount: 100000)
   - Alternative Total: 200000
   - Cash Amount: 300000

3. **Submit করুন:**
   - Purchase Receipt তৈরি হয়েছে কিনা চেক করুন
   - Status = "Processed" চেক করুন

4. **Reports চেক করুন:**
   - Alternative Settlement Report এ entry আছে কিনা

**প্রত্যাশিত ফলাফল:**
- [ ] Alternative totals সঠিক
- [ ] Purchase Receipt তৈরি হয়েছে
- [ ] Inventory updated (old items received)
- [ ] Report এ data আছে

**পর্যবেক্ষণ:** ______________________

---

# ১১. Edge Cases টেস্ট

### টেস্ট কেস EDGE-001: Zero Amount GC Task
**উদ্দেশ্য:** Zero grand_total এর GC Task handle হচ্ছে কিনা

**ধাপসমূহ:**
1. GC Task তৈরি করুন কোন item ছাড়া
2. Save করার চেষ্টা করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Validation error অথবা grand_total = 0 accept

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস EDGE-002: Same Company Transfer
**উদ্দেশ্য:** Same company তে transfer করলে error দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. Runtime Job তৈরি করুন (Type: Transfer)
2. From Company = To Company সেট করুন
3. Save করার চেষ্টা করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Validation error: "From Company and To Company cannot be same"

**পর্যবেক্ষণ:** ______________________

---

### টেস্ট কেস EDGE-003: Disabled User Time Bound Access
**উদ্দেশ্য:** Disabled user এর জন্য Time Bound Access তৈরি করলে error দেখাচ্ছে কিনা

**ধাপসমূহ:**
1. একজন User disable করুন
2. সেই user এর জন্য Time Bound Access তৈরি করার চেষ্টা করুন

**প্রত্যাশিত ফলাফল:**
- [ ] Validation error: "User is disabled"

**পর্যবেক্ষণ:** ______________________

---

# টেস্ট সামারি

## টেস্ট এক্সিকিউশন সামারি

| বিভাগ | মোট টেস্ট | পাস | ফেইল | স্কিপড |
|-------|-----------|-----|------|--------|
| GC Task Creation | 4 | | | |
| GC Task Submit/Cancel | 2 | | | |
| GC Task Payment & Status | 4 | | | |
| GC Task Return | 2 | | | |
| GC Task Repack | 1 | | | |
| Runtime Job In | 4 | | | |
| Runtime Job Out | 5 | | | |
| Runtime Job Transfer | 2 | | | |
| Runtime Job Validation | 2 | | | |
| Runtime Job Ledger | 3 | | | |
| Alternative Settlement | 6 | | | |
| PR Reprocess | 1 | | | |
| Time Bound Access | 4 | | | |
| Logs | 2 | | | |
| UI/Client Scripts | 5 | | | |
| Workspace | 1 | | | |
| E2E Flows | 3 | | | |
| Edge Cases | 3 | | | |
| **মোট** | **54** | | | |

## সমস্যা/বাগ লগ

| # | টেস্ট কেস | সমস্যার বিবরণ | Priority | Status |
|---|-----------|--------------|----------|--------|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

## টেস্টার তথ্য

- **টেস্টার নাম:** ______________________
- **টেস্ট তারিখ:** ______________________
- **সিস্টেম/ব্রাউজার:** ______________________
- **মন্তব্য:** ______________________

---

*এই ডকুমেন্টটি Runtime Task Manager app এর manual testing এর জন্য তৈরি করা হয়েছে।*
