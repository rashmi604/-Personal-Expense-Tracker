# FinPulse System Architecture & Cross-Layer Parity

This document describes how **FinPulse (Personal Expense Tracker & Budget Dashboard)** keeps Python analytics, SQLite/Oracle relational schemas, Streamlit, Excel formulas, Power BI DAX, and the GitHub Pages SPA synchronized over one canonical dataset.

---

## 1. End-to-End Data Flow

```text
[src/generate_data.py (SEED=42)]
        │  108 raw rows + 12 categories + 6 budgets
        ▼
[data/raw/*.csv]
        │
        ▼
[src/clean_data.py] ──► [data/clean/rejected_rows.csv] (12 invalid/duplicate rows)
        │           ──► [data/clean/data_quality_log.csv] (13 audit rules)
        │  96 canonical facts + 4 dimensions
        ▼
[data/clean/*.csv]
   ├──► [src/run_sql.py] ──► [data/expense_tracker.db] ──► [reports/sql_q1..q7_*.csv]
   ├──► [src/analyze_kpis.py] ──► [reports/kpis.json] + [reports/chart_1..4_*.png]
   │        ├──► [powerbi/*.csv] & [powerbi/analysis_summary.json]
   │        ├──► [js/sample-data.js] (GitHub Pages SPA)
   │        └──► [database/sample_data.sql] (Oracle 11g-23c)
   ├──► [app/streamlit_app.py] (Interactive filtering & IQR audit)
   ├──► [notebooks/expense_analysis.ipynb] (Executed 20-cell EDA notebook)
   └──► [excel/Personal_Expense_Tracker.xlsx] (Dynamic SUMIFS verification)
```

---

## 2. Single-Source-of-Truth Contract

1. **Zero Silent Drops:** Every raw row in `data/raw/raw_transactions.csv` (`N = 108`) resolves either into `fact_transactions.csv` (`96`) or `rejected_rows.csv` (`12`).
2. **Refund & Boundary Convention:** Valid refund credits (`TX-2026`, `TX-2061`) are standardized to `type = 'Income'`, `category = 'Other Income'`, and tagged `is_refund = 1`. Valid calendar month-ends map cleanly to `dim_date.is_month_end = 1`.
3. **Automated Reconciliation:** Running `python tests/test_pipeline.py` enforces exact `0.00` INR variance across Pandas, SQLite, Web JS, and Oracle SQL inserts (`10/10 PASS`).
