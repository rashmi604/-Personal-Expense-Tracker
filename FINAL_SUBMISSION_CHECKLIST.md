# Final Submission Checklist

**Project:** FinPulse — Personal Expense Tracker and Budget Analytics Dashboard  
**Student Name:** Rashmi Rajput  
**Roll Number:** `2500320100900`  
**Admission Number:** `2025B01011051`  
**Email Address:** `rashmi.25b01011051@abes.ac.in`  
**GitHub Repository:** `https://github.com/rashmi604/-Personal-Expense-Tracker.git`  
**Live Deployed URL:** `https://rashmi604.github.io/-Personal-Expense-Tracker/`  
**Branch:** `main`

---

## 1. Deliverable Inventory Check

### Frontend (`index.html`, `css/`, `js/`)
- [x] `index.html` — Multi-view workspace (`Overview`, `Transactions`, `Budgets & Goals`, `Data Lab & IQR`), Add/Edit modal, Light/Dark toggle, and Undo toast.
- [x] `css/styles.css` — Custom Indigo/Teal Light & Dark theme, responsive sidebar/grid breakpoints, print styles, and `tabular-nums`.
- [x] `js/sample-data.js` — Canonical 90-transaction dataset (`2026-07` to `2026-12`), `₹40,000.00` monthly budget, `₹2,00,000.00` savings goal, and 8 per-category caps.
- [x] `js/charts.js` — 4 theme-aware HTML5 Canvas visualizations (`Cashflow Grouped Bar`, `Cumulative Savings Trajectory`, clickable `Category Donut`, `Financial Health Gauge`) with XSS-safe tooltips.
- [x] `js/app.js` — Full Add/Edit/Delete CRUD with Undo, column sorting, pagination, per-category budgets, flexible CSV import/cleaning, CSV/JSON/Print export, and `localStorage` persistence.

### Python ETL & Analytics (`data_cleaning.py`, `expense_analysis.py`, `data/`)
- [x] `requirements.txt` — `pandas>=2.0.0`
- [x] `data/raw_transactions.csv` — `100` raw rows with 10 real-world dirty cases (`4` dropped, `1` coerced type, `6` duplicates removed, `3` imputed categories, `2` missing IDs -> `90` clean rows).
- [x] `data_cleaning.py` — Multi-format date parser, currency prefix stripping (`INR`, `Rs.`, `₹`, `$`), type inference, keyword category imputation, deterministic `TX-AUTO-` IDs, and deduplication.
- [x] `expense_analysis.py` — 7 Power BI CSV exports, `analysis_summary.json`, dynamic `docs/data_quality_report.md`, Tukey 1.5x IQR audit, Financial Health Score (`90.98/100`), and 3M WMA forecast (`₹42,055.00`).

### Oracle SQL & PL/SQL (`database/`)
- [x] `database/schema.sql` — `BUDGET`, `CATEGORY_BUDGET`, `EXPENSES`, `BUDGET_ALERTS_LOG`, `SEQ_BUDGET_ALERT_ID`, `V_MONTHLY_BUDGET_SUMMARY`, `V_CATEGORY_BUDGET_SUMMARY`, and statement-level trigger `TRG_AUDIT_EXPENSE_MUTATION`.
- [x] `database/sample_data.sql` — `SET DEFINE OFF;` + `6` monthly budgets + `8` category caps + `90` transactions.
- [x] `database/queries.sql` — 8 analytical queries (`OVER()`, `DENSE_RANK()`, `LAG()`, running cashflow balance, category budget variance).
- [x] `database/budget_check.sql` — PL/SQL procedure `check_monthly_budget(p_month)` checking monthly and category-level caps.
- [x] `database/run_all.sql` — Single-step SQL Developer (F5) / SQL*Plus execution runner.

### Power BI Assets (`powerbi/`)
- [x] `powerbi/cleaned_transactions.csv` (`90` rows), `budget_targets.csv` (`6` rows), `category_budgets.csv` (`8` rows)
- [x] `powerbi/monthly_summary.csv`, `category_summary.csv`, `income_summary.csv`, `monthly_category_breakdown.csv`, `analysis_summary.json`
- [x] `powerbi/dax_measures.dax` — 14 formatted DAX measures
- [x] `powerbi/power_query_setup.m` — Star-schema Power Query M ingestion script
- [x] `powerbi/theme.json` — Indigo & Teal Power BI visual theme
- [x] `powerbi/powerbi_dashboard_guide.md` — Complete Power BI Desktop build & verification guide

### Automated Tests & Documentation (`tests/`, `README.md`, `docs/`)
- [x] `tests/test_project.py` — 14 `unittest` checks covering ETL edge cases, 90-row `JS == CSV == SQL` parity, `sqlite3` equivalence, SQL standards, and Power BI artifacts.
- [x] `docs/FinPulse_Project_Report_Rashmi_Rajput.pdf` — Formal 22-page academic PDF report with Cover Page, TOC, Vector Architecture Diagrams, 7 Matplotlib EDA charts, 4 live GitHub Pages screenshots, and Appendices A–D.
- [x] `README.md`, `docs/project_report.md`, `docs/data_quality_report.md` — Authored for Rashmi Rajput (`2500320100900`).
- [x] `docs/screenshots/` — Live browser screenshots of redesigned FinPulse dashboard.

---

## 2. Post-Download Final Local Steps (If Running Fresh on New Machine)

1. Run Python verification once Python 3.10+ & Pandas are installed:
   ```bash
   pip install -r requirements.txt
   python expense_analysis.py
   python -m unittest discover -s tests -v
   ```
2. Build & save `powerbi/Personal_Expense_Tracker.pbix` in Microsoft Power BI Desktop using [`powerbi/powerbi_dashboard_guide.md`](powerbi/powerbi_dashboard_guide.md), `powerbi/power_query_setup.m`, `powerbi/dax_measures.dax`, and `powerbi/theme.json`.
3. Optionally execute `@database/run_all.sql` on Oracle SQL Developer / SQL*Plus / Oracle Live SQL (`SET DEFINE OFF; SET SERVEROUTPUT ON;`).
