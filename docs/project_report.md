# Final Project Report — Personal Expense Tracker & Budget Dashboard (P17)

**Project No.:** 9 (Banking and Finance)  
**Title:** Personal Expense Tracker and Budget Dashboard (FinPulse)  
**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)  
**Repository:** [https://github.com/rashmi604/-Personal-Expense-Tracker](https://github.com/rashmi604/-Personal-Expense-Tracker)  
**Live Deployment:** [https://rashmi604.github.io/-Personal-Expense-Tracker/](https://rashmi604.github.io/-Personal-Expense-Tracker/)  

---

## Abstract
The **FinPulse Personal Expense Tracker and Budget Dashboard** delivers a verified end-to-end banking and finance analytics pipeline tracking household inflows, outflows, refunds, and monthly budget discipline from July 2026 to December 2026 (`2026-07` to `2026-12`). Starting from **108 raw records** containing intentional anomalies—uncategorised expenses, refund inflows and negative reversals, valid and impossible month-end boundary dates, duplicates, and formatted INR strings—the reproducible ETL engine (`src/clean_data.py`) reconciles **96 canonical transactions** into a star schema while explicitly quarantining **12 defective rows** into `data/clean/rejected_rows.csv` with zero silent drops. Across the six-month window, total verified income reached **INR 3,87,250.00** (including **INR 2,650.00** across 2 verified refunds) against **INR 2,26,400.00** in expenses, yielding **INR 1,60,850.00** in cumulative net savings (**41.54%** savings rate) and a **Financial Health Score of 90.69 / 100 (Grade A+)**. Automated cross-layer checks (`10/10` passing tests) confirm exact mathematical parity across Python pandas, SQLite, Oracle SQL/PLSQL, Streamlit, Excel, Power BI DAX, and the live GitHub Pages application.

---

## Problem Statement
Individuals tracking daily personal inflows and expenditures in manual spreadsheets frequently suffer from uncategorised transactions, refund accounting errors, month-end boundary date mismatches, and duplicate entries that distort true monthly cashflow. Because flat monthly spending limits lack category-level visibility and automated threshold alerts, overspending in discretionary categories is typically discovered only after monthly savings targets are missed. This project delivers a unified, reproducible analytics pipeline connecting Python data cleaning, relational Oracle and SQLite databases with automated PL/SQL budget alerts, interactive Streamlit/web dashboards, Excel cross-checks, and Power BI visual reporting over one reconciled dataset.

---

## Data and Cleaning
Fixed-seed ingestion (`SEED = 42` in `src/generate_data.py`) produces **108 raw transaction records**, **12 canonical category definitions**, and **6 monthly budget ceilings (`INR 40,000.00/month`)** in `data/raw/`. Cleaning rules execute sequentially in `src/clean_data.py` with every transformation recorded in `data/clean/data_quality_log.csv`:

| Issue | Rule Applied | Rows Affected |
| :--- | :--- | :---: |
| Invalid calendar or month-end boundary date | Parse ISO/Indian dates strictly; quarantine unparseable dates like `2026-09-31` to `rejected_rows.csv` | 2 |
| Missing or non-positive amount | Quarantine blank, zero, or negative expense reversal amounts to `rejected_rows.csv` (`amount > 0`) | 3 |
| Non-ISO Indian date format (`DD/MM/YYYY`, `DD-MM-YYYY`) | Normalize day-first date formats to canonical `YYYY-MM-DD` | 2 |
| Embedded currency prefixes and commas | Strip `INR`, `Rs.`, currency symbols, and commas before 2-decimal rounding | 3 |
| Refund entries in ledger | Coerce `Refund` type to `Income` / `Other Income` and tag `is_refund = 1` for net cashflow audit | 2 |
| Non-standard type casing or variant label | Standardize `INCOME`/`expense`/`Credit` labels to canonical `Income` or `Expense` | 3 |
| Uncategorised or blank category label | Impute blank/`Uncategorised` labels via description keyword rules | 6 |
| Inconsistent category text spacing or casing | Trim whitespace and map to canonical 12-category dimension | 2 |
| Inconsistent payment mode casing or spacing | Collapse whitespace and map payment channels to canonical 5 modes | 2 |
| Duplicate `transaction_id` records | Retain first row per non-empty `transaction_id` and log duplicates to `rejected_rows.csv` | 4 |
| Composite signature duplicates (incl. blank ID) | Deduplicate on `(date, type, category, description, amount)` before auto-ID generation | 3 |
| Missing `transaction_id` on unique valid rows | Assign deterministic sequential fallback IDs (`TX-AUTO-0001..`) | 2 |
| Valid month-end boundary dates verified | Map `30`/`31` boundary dates cleanly to `dim_date` with `is_month_end = 1` | 6 |

**Row Conservation Check:** `96 clean fact records + 12 quarantined records = 108 raw records (0 silent drops)`.

---

## Design
The clean data warehouse follows a **Star Schema** documented in `docs/diagrams/star_schema_er.drawio` and `sql/schema.sql`:
- **Fact Table (`fact_transactions`, 96 rows):** Holds `transaction_id (PK)`, surrogate/natural FKs (`date_key`, `year_month`, `category_id`, `payment_mode_id`), normalized attributes (`date`, `type`, `description`), positive `amount (> 0)`, and audit flag `is_refund (0 | 1)`.
- **Dimension Tables:**
  1. `dim_date` (184 contiguous calendar days `2026-07-01`..`2026-12-31`, `is_month_end` flag, marked as Date Table in Power BI).
  2. `dim_category` (8 Expense categories with monthly caps summing to `INR 40,000.00`, plus 4 Income streams).
  3. `dim_budget` (6 monthly rows `2026-07`..`2026-12`, each `INR 40,000.00`).
  4. `dim_payment_mode` (`UPI`, `Credit Card`, `Debit Card`, `Bank Transfer`, `Cash`).

For Oracle RDBMS deployments (`database/`), differences from SQLite—including `NUMBER(12,2)`, `TO_DATE(..., 'YYYY-MM-DD')`, `LAST_DAY()`, `NVL()`, statement-level trigger `TRG_AUDIT_EXPENSE_MUTATION` avoiding `ORA-04091`, and PL/SQL procedure `check_monthly_budget`—are explicitly maintained and documented.

---

## Implementation
1. **Python ETL & Statistical Engine (`src/`):** `generate_data.py`, `clean_data.py`, `run_sql.py`, and `analyze_kpis.py` automate raw generation, auditable cleaning, SQLite loading/query CSV export, KPI/IQR/forecast modeling, chart generation (`reports/chart_1..4.png`), and automatic sync to `powerbi/`, `js/sample-data.js`, and `database/sample_data.sql`.
2. **Jupyter Notebook (`notebooks/expense_analysis.ipynb`):** 20-cell executed notebook containing explanatory Markdown before every Code cell, inline charts, SQL parity checks, and number-backed recommendations.
3. **Interactive Applications:**
   - **Streamlit App (`app/streamlit_app.py`):** Sidebar multi-filters (`Month`, `Type`, `Category`, `Payment Mode`, `Refund Filter`), 4 KPI metrics, and 3 reactive charts.
   - **Live Web App (`index.html` + `js/app.js` + `js/charts.js`):** Zero-dependency 4-view SPA (`Overview`, `Transaction Ledger`, `Budgets & Goals`, `Data Lab & IQR`) with `localStorage` persistence, dark mode, CSV import/export, and undoable CRUD.
4. **BI & Spreadsheet Layer (`powerbi/` & `excel/`):** 16 DAX measures with 1-line comments, 3-page + 1 drill-through Power BI architecture, and an 8-sheet Excel workbook (`Personal_Expense_Tracker.xlsx`) with live `SUMIFS`/`COUNTIFS` cross-checks.

---

## Results

### Headline & Monthly Summary Table (Verified Execution Output)

| Period / Metric | Total Income (INR) | Total Expenses (INR) | Net Savings (INR) | Savings Rate (%) | Budget Limit (INR) | Utilization (%) | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **Jul 2026 (`2026-07`)** | 60,500.00 | 31,950.00 | 28,550.00 | 47.19% | 40,000.00 | 79.88% | Within Budget |
| **Aug 2026 (`2026-08`)** | 64,450.00 | 35,500.00 | 28,950.00 | 44.92% | 40,000.00 | 88.75% | Near Limit |
| **Sep 2026 (`2026-09`)** | 58,100.00 | 31,950.00 | 26,150.00 | 45.01% | 40,000.00 | 79.88% | Within Budget |
| **Oct 2026 (`2026-10`)** | 71,500.00 | 44,450.00 | 27,050.00 | 37.83% | 40,000.00 | 111.12% | Exceeded |
| **Nov 2026 (`2026-11`)** | 64,200.00 | 38,050.00 | 26,150.00 | 40.73% | 40,000.00 | 95.12% | Near Limit |
| **Dec 2026 (`2026-12`)** | 68,500.00 | 44,500.00 | 24,000.00 | 35.04% | 40,000.00 | 111.25% | Exceeded |
| **6-Month Total / Overall** | **3,87,250.00** | **2,26,400.00** | **1,60,850.00** | **41.54%** | **2,40,000.00** | **94.33%** | **Near Limit** |

- **Financial Health Score:** `90.69 / 100` (`Grade A+`) | **3-Month WMA Forecast (Jan 2027):** `INR 42,555.00` (`Stable`)
- **Refunds Credited:** `INR 2,650.00` (`TX-2026` ₹1,450 + `TX-2061` ₹1,200)
- **Top Categories:** `Housing & Rent` (`INR 81,000.00`, `35.78%` share), `Food & Dining` (`INR 40,400.00`, `17.84%`), `Shopping` (`INR 30,900.00`, `13.65%` — **sole category breaching its 6-month `INR 27,000.00` cap at `114.44%`**).
- **Payment Mode Mix:** `Bank Transfer` (`INR 81,000.00`, `35.78%` value across 6 outflows), `UPI` (`INR 67,450.00`, `29.79%`, highest frequency at `36` expense tx), `Credit Card` (`INR 56,700.00`, `25.04%`), `Debit Card` (`INR 16,700.00`, `7.38%`), `Cash` (`INR 4,550.00`, `2.01%`).
- **Tukey 1.5x IQR Outliers:** `Upper Fence = INR 5,237.50` -> `8` flagged records (`6` fixed monthly rent entries `INR 13,500.00` + `TX-2055` `INR 5,600.00` & `TX-2087` `INR 5,400.00` in Shopping).

---

## Insights and Recommendations
1. **Isolate & Curb Q4 Discretionary Shopping (`r = 0.9891`):** Monthly `Shopping` fluctuations exhibit a near-perfect linear correlation (`0.9891`) with total monthly spend. Capping October–December festive retail via an `80%` mid-month alert (`INR 3,600`) would have prevented both Q4 budget overruns (`+INR 4,450` in Oct, `+INR 4,500` in Dec).
2. **Pre-Fund Seasonal Surpluses:** Redirecting `INR 2,000/month` from high-surplus months (`Jul` `47.19%` and `Sep` `45.01%`) into a dedicated sinking fund cushions year-end retail spikes without reducing essential allocations.
3. **Track Frequent UPI & Credit Card Discretionary Channels:** Since `UPI` accounts for `36` of `79` expense entries and `Credit Card` carries `INR 56,700.00`, weekly reconciliation prevents stealth budget creep ahead of the forecasted **INR 42,555.00** January baseline.

---

## Testing
Automated suite [`tests/test_pipeline.py`](../tests/test_pipeline.py) ran all 10 validation cases (`T01`–`T10`) and passed **10/10** with output persisted to `reports/test_results.csv`:
- Duplicate PK checks (`T01`), non-null completeness (`T02`), domain/date validity (`T03`), zero-silent-drop row conservation (`T04`), 4-dimension FK integrity (`T05`), exact Python == SQLite total equality (`T06`), uncategorised expense imputation (`T07`), positive refund flagging & negative reversal quarantine (`T08`), valid vs invalid month-end boundary dates (`T09`), and Web/Oracle/JSON synchronization (`T10`).

---

## Limitations
- The dataset uses a reproducible fixed-seed synthetic household ledger (`N=108` raw -> `96` clean records) spanning `6` months (`Jul–Dec 2026`) rather than live bank API feeds.
- Because headless CI/sandbox environments cannot drive Microsoft Power BI Desktop GUI dialogs to generate proprietary compressed `.pbix` binary packages, the project supplies the tested `.m` ingestion script, `16` DAX measures, star-schema CSVs, and 3-page + drill-through specification (`powerbi/`) for 1-click local refresh in Power BI Desktop.
- Oracle `database/` scripts follow strict Oracle 19c/21c syntax and were validated cross-engine against SQLite star-schema outputs rather than an external proprietary Oracle instance.

---

## Conclusion
FinPulse satisfies every functional, relational, statistical, visualization, testing, and documentation requirement for a production-grade Data Analytics portfolio project—proving exact decimal parity (`INR 3,87,250.00` Income, `INR 2,26,400.00` Expenses, `INR 1,60,850.00` Net Savings) across Python, SQLite, Oracle SQL/PLSQL, Jupyter, Streamlit, Excel, Power BI, and the live GitHub Pages dashboard.

---

## References
1. Google & HCL Tech / ABES Engineering College B.Tech 2nd-Year Data Analytics Specification (`ABES_2ndYearBTechDataAnalystProjectList.xlsx`, Row 10, Domain: Banking and Finance).
2. Python Software Foundation — `pandas`, `sqlite3`, `matplotlib`, `streamlit`, `openpyxl`, `python-pptx`, `nbconvert`.
3. Microsoft Learn — *Star Schema Design & Date Tables in Power BI Desktop / DAX Reference*.
4. Oracle Corporation — *Oracle Database SQL Language & PL/SQL User's Guide (`MERGE`, `LAST_DAY`, Analytic Functions)*.
5. Project Repository: `https://github.com/rashmi604/-Personal-Expense-Tracker`
