# One-Page Project Synopsis (P2)

**Project Title:** Personal Expense Tracker and Budget Dashboard (FinPulse)  
**Domain:** Banking and Finance | **Author:** Rashmi Rajput (`2500320100900`)  
**GitHub Repository:** `https://github.com/rashmi604/-Personal-Expense-Tracker`  
**Live App:** `https://rashmi604.github.io/-Personal-Expense-Tracker/`

---

## 1. Problem
Personal transaction logs exported from bank apps or manual sheets often contain uncategorised expenses, refund entries, month-end boundary dates, missing values, and duplicate rows. Without a clean pipeline and budget threshold alerts, individuals fail to reconcile monthly totals or detect category-level overspending on time.

## 2. Objectives
- Clean raw multi-format transaction CSVs into a star-schema dataset (`data/clean/`) with an explicit data-quality audit log.
- Model cleaned tables in SQLite and Oracle SQL with primary/foreign keys, analytical window queries (`LAG`), and a PL/SQL budget breach procedure.
- Build interactive dashboards in **Streamlit**, **Power BI**, **Excel**, and **HTML/JS** ensuring monthly totals match the cleaned source identically.
- Validate all data quality rules, key test cases, and cross-tool totals via automated Python tests (`tests/test_pipeline.py`).

## 3. Scope (In / Out)
- **In Scope:** Synthetic fixed-seed 6-month financial ledger (`Jul–Dec 2026`), pandas ETL cleaning & outlier detection, SQLite & Oracle SQL scripts, Jupyter EDA notebook, Streamlit app, Excel Power Query/Pivot dashboard, Power BI 3-page design & `.pbix` guide, automated tests, SRS, PPTX, and formal report.
- **Out of Scope:** Live bank/UPI API integration, real-time payment gateway webhooks, and multi-user authentication.

## 4. Data Source
Self-generated synthetic multi-table dataset created with a fixed random seed (`src/generate_data.py`, `seed=42`) stored in `data/raw/` (`raw_transactions.csv`, `raw_budgets.csv`, `raw_categories.csv`), intentionally seeded with uncategorised expenses, refund entries, month-end boundary dates (`2026-07-31`..`2026-12-31` and invalid `2026-09-31`), duplicates, and formatting errors.

## 5. Tools
**Python 3.14** (`pandas`, `matplotlib`, `seaborn`, `streamlit`, `jupyter`, `openpyxl`, `sqlite3`, `python-pptx`), **Oracle SQL & PL/SQL**, **Microsoft Power BI Desktop (DAX & Power Query)**, **Microsoft Excel**, **draw.io**, and **Git / GitHub Pages**.

## 6. Deliverables
Problem statement & KPI definitions (`P1`), Synopsis (`P2`), SRS with GitHub link (`P3`), Data Dictionary (`P5`), ER / Star-Schema Diagram (`.drawio` + PNG), Cleaning & Analysis Scripts + `.ipynb` Notebook, SQLite & Oracle SQL scripts, Streamlit Dashboard (`app/streamlit_app.py`), Excel Workbook, Power BI 3-page guide/kit, Test Suite (`reports/test_results.csv`), README, PPTX Presentation, Final Report PDF, and Demo Walkthrough.

## 7. Six-Week Execution Plan

| Week | Phase | Key Activities & Outputs |
| :--- | :--- | :--- |
| **Week 1** | Problem, SRS & Design | Finalize problem statement, 6 business questions, synopsis, SRS (`FR1..`/`NFR1..`), and star-schema ER diagram |
| **Week 2** | Data Generation & ETL | Build fixed-seed raw generator (`data/raw/`), data dictionary, cleaning pipeline (`data/clean/`), and `data_quality_log.csv` |
| **Week 3** | Database & SQL Layer | Implement SQLite DDL/queries (`sql/`), Oracle DDL/PLSQL (`database/`), and verify SQL-vs-Python reconciliation |
| **Week 4** | EDA & Jupyter Notebook | Generate `reports/kpis.json`, 4 Matplotlib PNG charts, and complete executed `notebooks/expense_analysis.ipynb` |
| **Week 5** | BI & Interactive Apps | Build `app/streamlit_app.py`, Excel Pivot/Slicer workbook, Power BI 3-page DAX model, and live GitHub Pages sync |
| **Week 6** | Testing, PPTX & Review | Run `tests/test_pipeline.py` (`reports/test_results.csv`), compile PPTX, final PDF report, viva Q&A, and GitHub push |

## 8. Expected Outcome
A fully reconciled, zero-defect financial analytics suite where Python, SQLite/Oracle SQL, Excel, Streamlit, and Power BI report identical monthly and category KPIs, highlight budget breaches via PL/SQL and visual alerts, and pass 100% of automated pipeline tests.
