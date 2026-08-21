# Synthetic Fraud Test Data — Spec

_Draft — please flag anything that's off before treating this as final._

## Overview

Synthetic, fully fictional test data covering three fraud categories — Procurement, Pension, and Paper (document) fraud — for general testing purposes (no specific downstream system or model named). Delivered as three separate CSV files plus this spec, saved to `C:\Users\aps_a\blackhat\TRS-Agent`.

## Goals

- Provide realistic-looking, labeled test data for each of the three fraud categories.
- Each category gets its own file with fields natural to that domain (procurement ≠ pension ≠ paper fraud), rather than forcing a single shared schema.
- Data spans the last 3 months (2026-05-18 through 2026-08-18) with varied dates.

## Non-goals

- Not tied to a specific detection model, pipeline, or the TRS-Agent system's actual schema (none was specified) — this is general-purpose test data.
- Not intended to be statistically rigorous enough for formal model benchmarking (no purpose/rigor requirement was given).

## Data volume & fraud rate

- ~300 records per category (within the requested 200–500 range).
- ~10% of records per file are labeled fraudulent (`is_fraud = TRUE`), the rest legitimate.
- Every record — fraud or not — has a plausible, complete set of fields; fraud isn't visually obvious except through the label and pattern columns.

## Entities

All names, companies, IDs, account numbers, and other identifiers are entirely fictional (generated via Faker), with no resemblance to real people, organizations, or real-world identifiers.

## Files & schema

### 1. `procurement_fraud.csv`

| Column | Description |
|---|---|
| record_id | Unique ID |
| date | Invoice/transaction date (last 3 months) |
| vendor_name, vendor_id | Fictional vendor |
| department | Requesting department |
| po_number, invoice_number | Fictional reference numbers |
| item_description | What was purchased |
| quantity, unit_price, invoice_amount | Line-item and total amounts |
| approver_name | Fictional internal approver |
| payment_method | ACH / Check / Wire |
| is_fraud | TRUE/FALSE |
| fraud_pattern | Empty if legitimate; one of the patterns below if fraudulent |
| notes | Short free-text context |

**Fraud patterns used** (standard procurement fraud typologies): bid_rigging, shell_vendor, duplicate_invoice, invoice_splitting, kickback, ghost_vendor.

### 2. `pension_fraud.csv`

| Column | Description |
|---|---|
| record_id | Unique ID |
| date | Record/payment date (last 3 months) |
| beneficiary_name, beneficiary_id | Fictional beneficiary |
| date_of_birth, retirement_date | Fictional dates |
| status | active / deceased / suspended |
| monthly_benefit_amount | Stated benefit |
| payment_date, payment_amount | Actual disbursement |
| bank_account_last4 | Fictional, last 4 digits only |
| employer_name | Fictional prior employer |
| is_fraud | TRUE/FALSE |
| fraud_pattern | Empty if legitimate; one of the patterns below if fraudulent |
| notes | Short free-text context |

**Fraud patterns used**: ghost_beneficiary, unreported_death, overstated_benefit, double_dipping, identity_theft.

### 3. `paper_fraud.csv`

| Column | Description |
|---|---|
| record_id | Unique ID |
| date | Submission date (last 3 months) |
| document_type | invoice / contract / ID / check / deed / application |
| document_id | Fictional reference number |
| submitted_by | Fictional submitter name |
| department | Receiving department |
| signature_present | TRUE/FALSE |
| signature_match_score | 0–100 (fictional match confidence) |
| amount | Dollar amount if applicable, blank otherwise |
| review_status | approved / rejected / pending |
| is_fraud | TRUE/FALSE |
| fraud_pattern | Empty if legitimate; one of the patterns below if fraudulent |
| notes | Short free-text context |

**Fraud patterns used**: forged_signature, altered_amount, altered_date, duplicate_submission, fabricated_document.

## Success criteria

- Three CSV files exist in `C:\Users\aps_a\blackhat\TRS-Agent`, each ~300 rows, valid CSV, openable in Excel/pandas.
- Each file has a working `is_fraud` label and `fraud_pattern` column for the ~10% fraudulent rows.
- Dates fall within the last 3 months and are varied (not clustered on one day).

## Open questions & assumptions

- **Purpose was left general** ("just want to create test data") — assumed no specific detection model or the TRS-Agent's real schema needs to be matched. If TRS-Agent expects specific field names, this will need remapping.
- **Fraud rate assumed at ~10%** as recommended (realistic imbalance) — adjust if a different rate is needed.
- **Record count assumed at 300/category** (middle of the 200–500 "small" range you approved) — say the word if you want a different count.
- **Fraud patterns are standard textbook typologies**, not scenarios specific to your organization — flag if you want particular patterns emphasized or removed.
