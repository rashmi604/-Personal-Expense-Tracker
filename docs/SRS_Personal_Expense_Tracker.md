# Software Requirements Specification (SRS) — Personal Expense Tracker and Budget Dashboard

**Document ID:** SRS-PET-2026-09  
**Project Title:** Personal Expense Tracker and Budget Dashboard (FinPulse)  
**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)  
**GitHub Repository:** [https://github.com/rashmi604/-Personal-Expense-Tracker](https://github.com/rashmi604/-Personal-Expense-Tracker)  
**Live Web Deployment:** [https://rashmi604.github.io/-Personal-Expense-Tracker/](https://rashmi604.github.io/-Personal-Expense-Tracker/)

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and acceptance requirements for the **Personal Expense Tracker and Budget Dashboard (FinPulse)**—an end-to-end Data Analytics system built in Python, SQLite/Oracle SQL & PL/SQL, Streamlit, Excel, Power BI, and HTML5/JavaScript.

### 1.2 Scope
The system ingests synthetic/sample raw expense transaction logs from `data/raw/`, resolves data quality anomalies (uncategorised expenses, refund entries, month-end boundary dates, duplicates, invalid amounts/dates, and casing noise), loads a star-schema relational database, runs analytical queries and PL/SQL budget breach audits, renders interactive dashboards (Streamlit, GitHub Pages, Excel, Power BI), and verifies mathematical parity through automated tests (`tests/test_pipeline.py`).

### 1.3 Repository Reference
All source code, schemas, notebooks, test suites, presentations, and documentation referenced in this SRS are hosted at:  
`https://github.com/rashmi604/-Personal-Expense-Tracker`

---

## 2. Overall Description

### 2.1 Target Users
- **Primary Individual / Student User:** Captures income and expense records, reviews monthly spending against budgets, and inspects category overruns.
- **Data Analyst / Evaluator:** Audits the reproducible ETL cleaning log (`data_quality_log.csv`), verifies SQL/PLSQL parity, inspects Jupyter notebook findings, and validates test case execution (`reports/test_results.csv`).

### 2.2 Assumptions
1. All monetary transactions are denominated in Indian Rupees (INR / ₹) with two decimal places of precision.
2. Clean fact transactions carry strictly positive `amount > 0` values; verified refunds are tagged with `is_refund = 1` and mapped to `Income` / `Other Income`, while negative/corrupted expense amounts are quarantined in `data/clean/rejected_rows.csv` with explicit audit reasons.
3. Monthly budget ceiling defaults to `₹40,000.00/month`, equal to the sum of the eight canonical category monthly caps.

### 2.3 Constraints
1. The system operates on local CSV files, SQLite (`data/expense_tracker.db`), Oracle SQL scripts (`database/`), and browser `localStorage` without requiring paid cloud servers or live bank API credentials.
2. Every script executes deterministically (`seed=42`) using standard Python 3 libraries (`pandas`, `matplotlib`, `streamlit`, `openpyxl`, `sqlite3`) and zero-CDN client-side JavaScript.

---

## 3. Functional Requirements

| ID | Requirement Description | Priority |
| :--- | :--- | :--- |
| **FR1** | **Synthetic Raw Data Generation:** Generate fixed-seed (`seed=42`) raw CSVs (`raw_transactions.csv`, `raw_budgets.csv`, `raw_categories.csv`) into `data/raw/` injecting uncategorised expenses, refund entries, month-end boundary dates (`30`/`31` and invalid `2026-09-31`), duplicates, missing values, and currency strings. | High |
| **FR2** | **Automated Cleaning & Imputation:** Clean raw inputs into `data/clean/` (`fact_transactions.csv` and star dimensions), imputing blank categories via keyword rules, normalizing refund entries, parsing ISO and Indian dates, and generating fallback `TX-AUTO-` IDs. | High |
| **FR3** | **Full Audit Logging (Zero Silent Drops):** Record every cleaning rule count in `data/clean/data_quality_log.csv` (`issue, rule_applied, rows_affected`) and export invalid/corrupted rows with rejection reasons to `data/clean/rejected_rows.csv`. | High |
| **FR4** | **Star-Schema Relational Load & SQL Execution:** Build `data/expense_tracker.db` from `sql/schema.sql`, load `data/clean/*.csv`, execute all 7 queries in `sql/queries.sql` (including `JOIN`, `GROUP BY`, `CASE`, `LAG()`), and export results as CSVs to `reports/`. | High |
| **FR5** | **Oracle SQL & PL/SQL Budget Breach Audit:** Provide Oracle DDL, views (`V_MONTHLY_BUDGET_SUMMARY`, `V_CATEGORY_BUDGET_SUMMARY`), trigger (`TRG_AUDIT_EXPENSE_MUTATION`), and procedure `check_monthly_budget` flagging `WITHIN BUDGET`, `NEAR LIMIT`, and `EXCEEDED`. | High |
| **FR6** | **KPI Computation & Static Charts:** Compute KPIs into `reports/kpis.json` and generate 4 publication PNG charts (monthly trend, payment mode breakdown, category breakdown, problem area Shopping/outliers) in `reports/`. | High |
| **FR7** | **Jupyter Notebook EDA:** Provide an executed notebook (`notebooks/expense_analysis.ipynb`) with markdown reasoning before every code cell and number-cited recommendations. | Medium |
| **FR8** | **Interactive Streamlit Dashboard:** Provide `app/streamlit_app.py` reading `data/clean/fact_transactions.csv` with sidebar filters (Month, Category, Type, Payment Mode, Refund), 4 KPI tiles, 3 reactive charts, and source caption. | High |
| **FR9** | **Web Dashboard & BI Support:** Maintain the live GitHub Pages web app (`index.html`) supporting Add/Edit/Delete with Undo and category caps, alongside Power BI 3-page DAX guide and Excel Power Query/Pivot workbook. | Medium |
| **FR10** | **Automated Pipeline Testing:** Execute `tests/test_pipeline.py` verifying uniqueness, non-nulls, value ranges, Python-vs-SQL parity, fact-to-dimension referential integrity, and Row-10 edge cases, exporting `reports/test_results.csv`. | High |

---

## 4. Non-Functional Requirements

| ID | Requirement Description | How Measured / Verified |
| :--- | :--- | :--- |
| **NFR1** | **Cross-Layer Numerical Accuracy** | Automated assertion in `tests/test_pipeline.py` proving Python Income, Expense, and Monthly totals equal SQLite SQL query totals within `0.00` INR tolerance (`0.0%` discrepancy). |
| **NFR2** | **Referential Integrity** | Automated test confirming 100% of `fact_transactions` foreign keys (`date_key`, `category_id`, `year_month`, `payment_mode_id`) resolve to valid dimension rows (`0` orphan rows). |
| **NFR3** | **Reproducibility & Determinism** | Running `generate_data.py -> clean_data.py -> run_sql.py -> analyze_kpis.py` twice in sequence produces identical row counts, IDs, and KPI hashes (`seed=42`). |
| **NFR4** | **Traceability (Zero Silent Loss)** | Sum of `cleaned_rows + quarantined_rows + duplicates_removed` equals exact `raw_rows` count audited in `data_quality_log.csv`. |
| **NFR5** | **UI Responsiveness & Accessibility** | Live GitHub Pages dashboard renders at `1440×980` and mobile widths with `0` console/page errors and accessible contrast (`>= 4.5:1`), verified in Chrome. |
| **NFR6** | **Pipeline Execution Performance** | Full ETL cleaning, SQL loading, KPI calculation, chart export, and 10+ automated pipeline tests complete in under `10 seconds` on standard desktop hardware. |

---

## 5. Data Requirements

- **Raw Layer (`data/raw/`):** `raw_transactions.csv` (108 raw records), `raw_categories.csv` (12 categories), `raw_budgets.csv` (6 monthly limits).
- **Cleaned Star Schema (`data/clean/`):**
  - **Fact:** `fact_transactions.csv` (96 clean rows: `transaction_id`, `date_key`, `date`, `year_month`, `month_name`, `type`, `category_id`, `category`, `payment_mode_id`, `payment_mode`, `description`, `amount`, `is_refund`).
  - **Dimensions:** `dim_date.csv` (184 calendar days `2026-07-01`..`2026-12-31`), `dim_category.csv` (12 rows), `dim_budget.csv` (6 rows), `dim_payment_mode.csv` (5 channels).
  - **Audit Logs:** `data_quality_log.csv` and `rejected_rows.csv`.

---

## 6. Acceptance Criteria (Mapped to Project Specification)

1. **Monthly Totals Match Source:** Monthly Income, Expenses, and Net Savings match across `data/clean/fact_transactions.csv`, `reports/kpis.json`, `reports/sql_q1_*.csv`, Excel `SUMIFS`, Power BI DAX, and the live web/Streamlit UIs.
2. **Budget Breach Flagged by PL/SQL:** Oracle `check_monthly_budget` and SQL `CASE` queries explicitly flag every month exceeding `₹40,000.00` and warning-level months (`>= 80%`).
3. **Key Test Cases Handled Cleanly:** Uncategorised expenses are keyword-imputed, refund entries are flagged (`is_refund=1`) and reconciled accurately, and month-end boundary dates (`Jul 31`, `Aug 31`, `Sep 30`, `Oct 31`, `Nov 30`, `Dec 31`) map cleanly while invalid `2026-09-31` is quarantined.
4. **Visuals & Deliverables Complete:** Category pie/donut chart, monthly spending trend line, interactive slicers, drill-through design, `.ipynb` notebook, `.pptx` slides, SRS with GitHub link, and passing `reports/test_results.csv` are all verified.
