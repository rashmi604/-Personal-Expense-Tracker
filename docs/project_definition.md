# Project Definition & KPI Specification (P1)

**Project No.:** 9 (Banking and Finance)  
**Project Title:** Personal Expense Tracker and Budget Dashboard (FinPulse)  
**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)  
**GitHub Repository:** `https://github.com/rashmi604/-Personal-Expense-Tracker`  
**Live Deployed Dashboard:** `https://rashmi604.github.io/-Personal-Expense-Tracker/`

---

## 1. Problem Statement (3 Sentences)

Individuals tracking daily personal inflows and expenditures in manual spreadsheets frequently suffer from uncategorised transactions, refund accounting errors, month-end boundary date mismatches, and duplicate entries that distort true monthly cashflow. Because flat monthly spending limits lack category-level visibility and automated threshold alerts, overspending in discretionary categories is typically discovered only after monthly savings targets are missed. This project delivers a unified, reproducible analytics pipeline connecting Python data cleaning, relational Oracle and SQLite databases with automated PL/SQL budget alerts, interactive Streamlit/web dashboards, Excel cross-checks, and Power BI visual reporting over one reconciled dataset.

---

## 2. Four Measurable Objectives

1. **Automated Data Cleaning & Auditability:** Clean 100% of raw transaction logs (`data/raw/`) using a deterministic Python pipeline (`src/clean_data.py`), handling uncategorised expenses, refund entries, month-end boundary dates, duplicates, and corrupted records while logging every rule in `data/clean/data_quality_log.csv` with zero silent row drops.
2. **Cross-Layer Numerical Reconciliation:** Enforce exact `0.00%` variance between Python pandas KPIs (`reports/kpis.json`), SQLite/Oracle relational query outputs (`sql/` and `database/`), Excel formulas, and browser/Streamlit dashboards across all 6 evaluation months (`2026-07` to `2026-12`).
3. **Automated Budget Breach Detection:** Flag every month exceeding the `₹40,000.00` monthly spending ceiling and every category exceeding its monthly budget cap using both SQL conditional queries (`CASE`) and Oracle PL/SQL stored procedure `check_monthly_budget`.
4. **Interactive Multi-Tool Visualization & Verification:** Deliver interactive Streamlit (`app/streamlit_app.py`), live GitHub Pages (`index.html`), Excel, and Power BI 3-page dashboard artifacts with slicers, category pie/donut breakdowns, and monthly spending trend lines verified by automated pipeline tests (`tests/test_pipeline.py`).

---

## 3. Six Business Questions Answered

1. **Monthly Cashflow & Savings Rate:** How do monthly Total Income, Total Expenses, Net Savings, and Savings Rate (%) evolve across the six-month window (`Jul–Dec 2026`)?
2. **Budget Ceiling Compliance:** Which months remain *Within Budget* (`< 80%`), enter *Near Limit* (`80%–100%`), or *Exceed* (`> 100%`) the `₹40,000.00` monthly spending threshold?
3. **Category Spend Drivers & Cap Overruns:** Which expense categories contribute the largest share of spending, and which discretionary categories breach their monthly/period budget caps?
4. **Month-over-Month Trend & Velocity:** What is the Month-over-Month (`MoM`) expense delta (`₹` and `%`) computed via SQL `LAG()`, and what is the 3-month weighted moving average spend forecast?
5. **Payment Channel & Refund Impact:** How are outflows distributed across payment channels (`UPI`, `Credit Card`, `Bank Transfer`, `Debit Card`), and how do verified refund entries impact net cashflow?
6. **Outlier & Data Quality Impact:** Which upper-tail transactions are flagged by Tukey's `1.5 × IQR` rule, and how many raw anomalies were repaired or quarantined before analytics?

---

## 4. Core KPI Definitions

- **Total Income:** `SUM(amount)` where `type = 'Income'` (includes Salary, Freelance, Investment, Other Income, and verified positive Refunds).
- **Total Expenses:** `SUM(amount)` where `type = 'Expense'`.
- **Net Savings:** `Total Income - Total Expenses`.
- **Savings Rate (%):** `ROUND((Net Savings / NULLIF(Total Income, 0)) * 100, 2)`.
- **Budget Utilization (%):** `ROUND((Monthly Expenses / Monthly Budget Limit) * 100, 2)`.
- **Three-Tier Budget Status:** `'Within Budget'` (`< 80%`), `'Near Limit'` (`80%–100%`), `'Exceeded'` (`> 100%`).
