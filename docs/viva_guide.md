# Code Explanation & Viva Preparation Guide (P18)

**Project:** Personal Expense Tracker and Budget Dashboard (FinPulse)  
**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Adm No: 2025B01011051`)

---

## Part 1: Plain-English Code Walkthrough (Pipeline Architecture)

1. **`src/generate_data.py` (Fixed-Seed Synthetic Dataset Generator — P4):**
   - Locks `SEED = 42` so every execution produces identical data (`108` raw transactions across `2026-07-01` to `2026-12-31`, `12` category definitions, `6` monthly budgets).
   - Deliberately injects real-world defects: blank/`Uncategorised` categories, `Refund` inflows (`INR 1,450` and `INR 1,200`), a negative reversal (`-450`), a zero amount (`0`), invalid calendar boundary (`2026-09-31`), impossible month (`2026-13-40`), mixed `DD/MM/YYYY` Indian dates, currency prefixes (`INR`, `Rs.`, `₹`), and duplicate transaction IDs/composite rows.

2. **`src/clean_data.py` (Auditable ETL Cleaner — P6, Zero Silent Drops):**
   - Reads `data/raw/*.csv` completely as strings (`dtype=str`) so leading zeroes or malformed text aren't silently broken by pandas on load.
   - Parses dates strictly (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`), quarantining invalid dates like `2026-09-31` and `2026-13-40` to `rejected_rows.csv`.
   - Strips currency symbols and enforces `amount > 0`, quarantining blank, zero, or negative amounts.
   - Handles `Refund` rows cleanly by coercing `type = "Income"`, `category = "Other Income"`, and setting `is_refund = 1`.
   - Imputes `Uncategorised` or blank categories using deterministic merchant description keyword rules.
   - Deduplicates first on non-empty `transaction_id`, then on composite signature `(date, type, category, description, amount)` before assigning `TX-AUTO-` IDs—making sure `(BLANK)` composite duplicates are caught cleanly.
   - Builds 5 star-schema CSV tables (`fact_transactions.csv` with `96` rows + `dim_date` `184` days + `dim_category` `12` rows + `dim_budget` `6` rows + `dim_payment_mode` `5` rows) and writes `data_quality_log.csv` proving `96 + 12 = 108`.

3. **`src/run_sql.py` + `sql/schema.sql` + `sql/queries.sql` (Relational Engine — P7/P8):**
   - Enables SQLite foreign key enforcement (`PRAGMA foreign_keys = ON;`), executes DDL with `PRIMARY KEY`, `FOREIGN KEY`, and `CHECK` constraints, loads all 5 CSVs in dimension-first order, and runs all 7 queries (`JOIN`, `GROUP BY`, `CASE`, `LAG()`, `OVER()`), exporting `sql_q1_*.csv` through `sql_q7_*.csv` into `reports/`.

4. **`src/analyze_kpis.py` (KPI Engine, Statistical Modeling & Multi-Layer Sync — P9):**
   - Reads `data/clean/*.csv`, computes headline KPIs (`Total Income ₹3,87,250.00`, `Total Expenses ₹2,26,400.00`, `Net Savings ₹1,60,850.00`, `Savings Rate 41.54%`, `Health Score 90.69 Grade A+`), Pearson correlation (`r = 0.9891` between `Shopping` and total spend), Tukey `1.5 × IQR` outliers (`> ₹5,237.50`, `8` flags), and 3-month Weighted Moving Average forecast (`₹42,555.00`).
   - Saves `reports/kpis.json`, 4 publication PNG charts, `star_schema_er.png`, and automatically synchronizes `powerbi/*.csv`, `js/sample-data.js`, and `database/sample_data.sql` so all tools report identical numbers.

5. **`tests/test_pipeline.py` (Automated Verification Suite — P15):**
   - Runs 10 deterministic checks verifying PK uniqueness, non-null required columns, domain bounds, row conservation (`96 + 12 = 108`), FK integrity, Python == SQL parity, and the 3 Row-10 edge cases (`uncategorised`, `refunds`, `month-end boundaries`), writing `reports/test_results.csv`.

---

## Part 2: 10 Viva Questions & Model Answers

**Q1. Why do you have both `rejected_rows.csv` and `data_quality_log.csv` instead of simply calling `df.dropna()`?**  
*Answer:* Silently dropping malformed financial rows via `dropna()` violates auditability (`P6`). Exporting all `12` quarantined rows with explicit reasons alongside the `13`-rule summary log proves `96 clean + 12 rejected = 108 raw`—zero silent data loss.

**Q2. How did you handle `Refund` entries and negative reversals in the ledger?**  
*Answer:* Valid positive refund inflows (`TX-2026` ₹1,450 and `TX-2061` ₹1,200 = ₹2,650 total) are standardized to `type='Income'`, `category='Other Income'`, and `is_refund=1` so net cashflow reflects returned money while allowing refund-only audits. Meanwhile, unvalidated negative reversal `TX-9903` (`-450`) is quarantined in `rejected_rows.csv` to enforce `amount > 0`.

**Q3. How are month-end boundary dates tested and verified?**  
*Answer:* Six valid boundary entries (`2026-07-31`, `2026-08-31`, `2026-09-30`, `2026-10-31`, `2026-11-30`, `2026-12-31`) parse cleanly and join to `dim_date` where `is_month_end = 1` (using Python `is_month_end` / Oracle `LAST_DAY()`), whereas impossible dates like `2026-09-31` (`TX-9902`) and `2026-13-40` (`TX-9904`) are rejected cleanly.

**Q4. Why did you model the cleaned dataset as a Star Schema instead of one flat table?**  
*Answer:* A normalized star schema separates measures (`fact_transactions`) from lookup attributes (`dim_date`, `dim_category`, `dim_budget`, `dim_payment_mode`), preventing update anomalies, enabling zero-gap Power BI `Mark as Date Table` time intelligence over `184` contiguous days, and enforcing relational `FK` integrity.

**Q5. Which months exceeded the monthly budget ceiling, and what caused those overruns?**  
*Answer:* Out of 6 months (`₹40,000/month` ceiling), **October 2026 (`₹44,450.00`, `111.12%`)** and **December 2026 (`₹44,500.00`, `111.25%`)** exceeded budget. `Shopping` was the sole category exceeding its cumulative 6-month cap (`₹30,900` vs `₹27,000` cap = `114.44%`), surging during Q4 (`Pearson r = 0.9891` with monthly total spend).

**Q6. What SQL differences exist between SQLite (`sql/`) and Oracle Database (`database/`) in this project?**  
*Answer:* SQLite uses `strftime('%Y-%m', date)`, `COALESCE()`, `TEXT`/`INTEGER`, and triggers aren't needed for views; Oracle uses `TO_DATE(..., 'YYYY-MM-DD')`, `LAST_DAY()`, `NVL()`, `NUMBER(12,2)`, `DENSE_RANK() OVER (...)`, PL/SQL `check_monthly_budget` procedure, `SET DEFINE OFF;` (to preserve `&` in `Housing & Rent`), and statement-level trigger `TRG_AUDIT_EXPENSE_MUTATION` avoiding `ORA-04091`.

**Q7. How does Tukey's `1.5 × IQR` rule behave on this dataset?**  
*Answer:* Across the `79` clean expenses, `Q1 = ₹1,300.00` and `Q3 = ₹2,875.00`, giving `IQR = ₹1,575.00` and `Upper Fence = ₹5,237.50`. That isolates `8` records: the `6` recurring monthly `Housing & Rent` transfers (`₹13,500.00`) plus `2` true discretionary anomalies in `Shopping` (`TX-2055` at `₹5,600.00` in Oct and `TX-2087` at `₹5,400.00` in Dec).

**Q8. How did you deduplicate rows that also had missing `transaction_id` values?**  
*Answer:* If `TX-AUTO-` IDs were assigned before composite deduplication, a duplicate row with a blank ID would get a new unique ID and slip through! Therefore `src/clean_data.py` deduplicates non-empty `transaction_id`s first, then deduplicates `(date, type, category, description, amount)` signatures across remaining rows *before* minting `TX-AUTO-0001`.

**Q9. How do you guarantee Python, SQLite, Excel, Power BI, and the Web UI show the exact same numbers?**  
*Answer:* Single source of truth: `src/analyze_kpis.py` reads directly from `data/clean/` and automatically regenerates `powerbi/*.csv`, `js/sample-data.js`, and `database/sample_data.sql`, while `tests/test_pipeline.py` (`T06` & `T10`) programmatically asserts exact decimal equality (`₹3,87,250.00` Income, `₹2,26,400.00` Expenses).

**Q10. How is the Next-Month Expense Forecast calculated, and what does it warn for January 2027?**  
*Answer:* It uses a 3-month Weighted Moving Average with recency weights `(0.2 × Oct + 0.3 × Nov + 0.5 × Dec)`: `0.2(44,450) + 0.3(38,050) + 0.5(44,500) = ₹42,555.00` (`Stable` trend)—warning that unless `Shopping` spend is capped early, January will also exceed the `₹40,000.00` monthly ceiling.
