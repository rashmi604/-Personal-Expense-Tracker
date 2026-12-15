# 2-Minute Demo Video Walkthrough Script (Col H Deliverable)

**Presenter:** Rashmi Rajput (`Roll No: 2500320100900` | `Adm No: 2025B01011051`)  
**Target Duration:** ~120 seconds (Screen Recording covering Terminal + GitHub + Jupyter + Streamlit + Live Web + Power BI/Excel)

---

- **0:00 – 0:20 | Problem & Architecture Hook:**  
  Show `README.md` and `docs/diagrams/star_schema_er.png`. Briefly introduce FinPulse (Personal Expense Tracker & Budget Dashboard) and explain how raw messy CSV logs (`108` rows) feed an automated Python ETL pipeline, SQLite/Oracle star schema, Streamlit app, Excel workbook, and live GitHub Pages UI with zero discrepancy.

- **0:20 – 0:40 | ETL & Pipeline Verification in Terminal:**  
  Run `python expense_analysis.py` followed by `python tests/test_pipeline.py`. Show `data/clean/data_quality_log.csv` (`13` rules), `rejected_rows.csv` (`12` quarantined records, zero silent drops), and **`10/10 PASSED`** in `reports/test_results.csv` including uncategorised imputation, refund credits (`₹2,650`), and month-end boundary dates.

- **0:40 – 1:05 | Jupyter EDA & Key Analytical Findings:**  
  Open `notebooks/expense_analysis.ipynb` showing markdown-before-code structure, headline KPIs (**₹3,87,250.00 Income**, **₹2,26,400.00 Expenses**, **₹1,60,850.00 Net Savings / 41.54%**, **Health Score 90.69 A+**), and point out Chart 4 highlighting **October (`₹44,450`)** & **December (`₹44,500`)** budget breaches driven by **Shopping (`114.44%`, `r = 0.9891`)**.

- **1:05 – 1:35 | Interactive Streamlit & Live GitHub Pages UI:**  
  Show `streamlit run app/streamlit_app.py` filtering by Month, Category, Payment Mode, and Refund flag (`is_refund=1`) while KPIs update live; then switch to `https://rashmi604.github.io/-Personal-Expense-Tracker/` demonstrating Overview charts, Transaction Ledger pagination, Category Caps bar view, and Data Quality Lab IQR table.

- **1:35 – 2:00 | SQL / Excel / Power BI & Closing:**  
  Flash `database/budget_check.sql` (Oracle PL/SQL breach procedure + statement trigger), `excel/Personal_Expense_Tracker.xlsx` live `SUMIFS` parity sheet, and `powerbi/powerbi_dashboard_guide.md` 3-page + drill-through model. Mention the SRS document with GitHub repo link and thank the evaluators.
