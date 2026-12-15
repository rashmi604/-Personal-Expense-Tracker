# Data Quality & Analytical Verification Report

Generated deterministically by `src/clean_data.py` & `src/analyze_kpis.py`.

## 1. Cleaning & Audit Log (`data/clean/data_quality_log.csv`)

| issue                                               | rule_applied                                                                                           |   rows_affected |
|:----------------------------------------------------|:-------------------------------------------------------------------------------------------------------|----------------:|
| Invalid calendar or month-end boundary date         | Parse ISO/Indian dates strictly; quarantine unparseable dates like 2026-09-31 to rejected_rows.csv     |               2 |
| Missing or non-positive amount                      | Quarantine blank, zero, or negative expense reversal amounts to rejected_rows.csv (enforce amount > 0) |               3 |
| Non-ISO Indian date format (DD/MM/YYYY, DD-MM-YYYY) | Normalize day-first date formats to canonical YYYY-MM-DD                                               |               2 |
| Embedded currency prefixes and commas               | Strip INR, Rs., currency symbols, and commas before 2-decimal rounding                                 |               3 |
| Refund entries in ledger                            | Coerce Refund type to Income/Other Income and tag is_refund=1 for net cashflow audit                   |               2 |
| Non-standard type casing or variant label           | Standardize INCOME/expense/Credit labels to canonical Income or Expense                                |               3 |
| Uncategorised or blank category label               | Impute blank/Uncategorised labels via description keyword rules                                        |               6 |
| Inconsistent category text spacing or casing        | Trim whitespace and map to canonical 12-category dimension                                             |               2 |
| Inconsistent payment mode casing or spacing         | Collapse whitespace and map payment channels to canonical 5 modes                                      |               2 |
| Duplicate transaction_id records                    | Retain first row per non-empty transaction_id and log duplicates to rejected_rows.csv                  |               4 |
| Composite signature duplicates (incl. blank ID)     | Deduplicate on (date, type, category, description, amount) before auto-ID generation                   |               3 |
| Missing transaction_id on unique valid rows         | Assign deterministic sequential fallback IDs (TX-AUTO-0001..)                                          |               2 |
| Valid month-end boundary dates verified             | Map 30/31 boundary dates cleanly to dim_date with is_month_end=1                                       |               6 |

- **Quarantined / Rejected Rows (`data/clean/rejected_rows.csv`):** 12 (0 silent drops)
- **Final Clean Fact Rows (`data/clean/fact_transactions.csv`):** 96

## 2. Verified Headline KPIs

- **Total Income:** INR 387,250.00 (includes INR 2,650.00 across 2 verified refund entries)
- **Total Expenses:** INR 226,400.00
- **Net Savings:** INR 160,850.00 (41.54%)
- **Financial Health Score:** 90.69/100 (Grade `A+`)
- **Next-Month Forecast (3M WMA):** INR 42,555.00 (Stable)
- **Tukey 1.5x IQR Outliers (> INR 5,237.50):** 8 ({'Housing & Rent': 6, 'Shopping': 2})
