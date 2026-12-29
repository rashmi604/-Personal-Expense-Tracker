# Changelog

All notable engineering milestones and releases for **FinPulse Personal Expense Tracker & Budget Dashboard** are documented in this file.

---

## [2.0.0] - 2026-12-15
### Added
- Fixed-seed synthetic data generator (`src/generate_data.py`, `SEED = 42`, `108` raw transactions with deliberate edge cases).
- Auditable Pandas ETL pipeline (`src/clean_data.py`) producing 5 Star-Schema tables in `data/clean/` with `data_quality_log.csv` (`13` rules) and `rejected_rows.csv` (`12` quarantined rows, zero silent drops).
- SQLite star schema (`sql/schema.sql`, `sql/queries.sql`) and CSV exporter (`src/run_sql.py`) with `JOIN`, `GROUP BY`, `CASE`, and `LAG()` queries.
- Executed 20-cell Jupyter Notebook (`notebooks/expense_analysis.ipynb`) with Markdown explanations before every code cell.
- Interactive Streamlit app (`app/streamlit_app.py`) with sidebar multi-filters, 4 KPI metrics, 3 charts, CSV download button, and Tukey `1.5x IQR` outlier inspector.
- 8-sheet Excel workbook (`excel/Personal_Expense_Tracker.xlsx`) with live `SUMIFS`/`COUNTIFS` reconciliation and Power BI 3-page + drill-through specification (`powerbi/`).
- Automated validation suite (`tests/test_pipeline.py`, `tests/test_project.py`), separate SRS PDF with GitHub URL, 13-slide PPTX presentation, and 21-page HCL executive PDF report.

## [1.0.0] - 2026-12-12
### Added
- Initial live GitHub Pages SPA (`index.html`, `css/styles.css`, `js/app.js`, `js/charts.js`) with Dark/Light themes, undoable CRUD, and browser `localStorage`.
- Initial Oracle SQL/PL-SQL schema, budget breach alert trigger (`TRG_AUDIT_EXPENSE_MUTATION`), and stored procedure (`check_monthly_budget`).
