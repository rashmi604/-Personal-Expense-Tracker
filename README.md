# FinPulse — Personal Expense Tracker and Budget Analytics Dashboard

**Live Deployed Dashboard:** [https://rashmi604.github.io/-Personal-Expense-Tracker/](https://rashmi604.github.io/-Personal-Expense-Tracker/)  
**GitHub Repository:** [https://github.com/rashmi604/-Personal-Expense-Tracker](https://github.com/rashmi604/-Personal-Expense-Tracker)  
**Formal PDF Report (22 Pages):** [docs/FinPulse_Project_Report_Rashmi_Rajput.pdf](./docs/FinPulse_Project_Report_Rashmi_Rajput.pdf)  
**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)

An end-to-end **College Data Analytics & Visualization Project** uniting a live GitHub Pages interactive web dashboard, an automated Python & Pandas ETL + statistical scoring pipeline, an Oracle SQL & PL/SQL relational database with automated alert triggers, a 14-test verification suite, and a Power BI Desktop star-schema report package.

---

## 1. Project Overview

Personal financial control depends on capturing daily cash inflows and expenses accurately, tracking spending against both overall monthly limits and category-level caps, cleaning messy transaction exports, and synthesizing trends into executive KPIs. **FinPulse** connects four synchronized analytics layers around a canonical 6-month financial dataset (**July 2026 – December 2026**, `90` cleaned transactions).

## 2. Key Improvements & Architectural Highlights

- **Distinct Multi-View Executive UI (`index.html`, `css/styles.css`, `js/`):**
  - Sidebar workspace architecture with **Overview**, **Transactions Ledger**, **Budgets & Goals**, and **Data Lab & IQR** tabs plus **Light / Dark Theme** toggle.
  - **5 KPI Cards** (Income, Expenses, Net Savings + Rate, Monthly Budget Status, Financial Health Score & 3M Forecast).
  - **Smart Budget Banner** distinguishing multi-month period status (`All Months`) from single-month utilization (`Within Budget`, `Near Limit >= 80%`, `Exceeded > 100%`).
  - **4 Custom HTML5 Canvas Charts + Category Bullet Bars** (`Income vs. Expenses & Budget`, `Cumulative Savings Trajectory`, clickable `Category Spend Donut`, `Financial Health Gauge`) with XSS-safe DOM hover tooltips.
  - Full **Add / Edit Transaction Modal**, Delete & Clear All with **Undo** toast, sortable/paginated ledger, **Per-Category Monthly Caps**, **Savings Goal Tracker**, flexible CSV importer (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`), and JSON/CSV/Print exports.
- **Upgraded Python ETL & Analytics (`data_cleaning.py`, `expense_analysis.py`):**
  - Cleans `100` raw rows (`data/raw_transactions.csv`) into `90` verified records: drops `4` invalid rows (`1` bad date, `3` invalid/non-positive amounts), coerces `1` non-standard type (`Credit`), removes `6` duplicates (`3` ID + `3` composite signature), imputes `3` missing categories, and generates `2` deterministic fallback IDs (`TX-AUTO-0001`, `TX-AUTO-0002`).
  - Computes **Tukey 1.5x IQR Outliers**, **Financial Health Score (`0–100`)**, **3-Month Weighted Moving Average Forecast**, **Income Source Breakdown**, and **Category Budget Compliance**, exporting `7` CSVs, `analysis_summary.json`, and `docs/data_quality_report.md`.
- **Oracle SQL & PL/SQL Layer (`database/`):**
  - Normalized tables: `BUDGET`, `CATEGORY_BUDGET`, `EXPENSES`, and `BUDGET_ALERTS_LOG` with `SEQ_BUDGET_ALERT_ID`.
  - Two reporting views (`V_MONTHLY_BUDGET_SUMMARY`, `V_CATEGORY_BUDGET_SUMMARY`), statement-level `TRG_AUDIT_EXPENSE_MUTATION` trigger (preventing `ORA-04091`), `8` analytic SQL queries (`OVER()`, `DENSE_RANK()`, `LAG()`, running cashflow `SUM() OVER`), and PL/SQL procedure `check_monthly_budget`.
- **Power BI Star-Schema Kit (`powerbi/`):**
  - `budget_targets` (`1:*`) and `category_budgets` (`1:*`) connected to `cleaned_transactions`, `14` DAX measures (`dax_measures.dax`), Power Query M ingestion templates (`power_query_setup.m`), Indigo & Teal JSON theme (`theme.json`), and complete build guide (`powerbi_dashboard_guide.md`).

---

## 3. Technologies Used

| Layer | Technologies |
| :--- | :--- |
| **Frontend & Visualization** | HTML5, CSS3 (Grid/Flexbox, Dark/Light CSS Variables, Print CSS), Vanilla JS (ES6+), HTML5 Canvas, `localStorage` |
| **Python ETL & Testing** | Python 3, Pandas (`>=2.0.0`), `unittest`, `sqlite3`, JSON |
| **Database** | Oracle SQL, Oracle PL/SQL (`DBMS_OUTPUT`, Triggers, Sequences), Analytic Window Functions |
| **Business Intelligence** | Microsoft Power BI Desktop, DAX (14 measures), Power Query (M), Custom JSON Theme |
| **Version Control** | Git & GitHub |

---

## 4. Repository Structure

```text
Personal_Expense_Tracker/
├── index.html                          # FinPulse multi-view dashboard UI
├── css/
│   └── styles.css                      # Indigo/Teal Light & Dark responsive theme
├── js/
│   ├── sample-data.js                  # Canonical 90-transaction dataset & category caps
│   ├── charts.js                       # Zero-dependency Canvas charts (Bar, Trend, Donut, Gauge)
│   └── app.js                          # CRUD modal, sorting, pagination, IQR lab, CSV/JSON & Undo
├── data/
│   └── raw_transactions.csv            # 100-row raw CSV with 10 intentional dirty test cases
├── data_cleaning.py                    # Pandas multi-format date, currency, imputation & dedup module
├── expense_analysis.py                 # KPI, health score, forecast, IQR audit & Power BI exporter
├── requirements.txt                    # Python dependencies
├── database/
│   ├── schema.sql                      # BUDGET, CATEGORY_BUDGET, EXPENSES, ALERTS_LOG, Views & Trigger
│   ├── sample_data.sql                 # SET DEFINE OFF; 6 months, 8 category caps, 90 transactions
│   ├── queries.sql                     # 8 analytical queries (DENSE_RANK, LAG, Running Cashflow)
│   ├── budget_check.sql                # PL/SQL procedure check_monthly_budget + category audit
│   └── run_all.sql                     # Master SQL*Plus / SQL Developer (F5) script
├── powerbi/
│   ├── cleaned_transactions.csv        # Exported fact table (90 rows)
│   ├── budget_targets.csv              # Monthly budget dimension (6 rows)
│   ├── category_budgets.csv            # Category budget cap dimension (8 rows)
│   ├── monthly_summary.csv             # Monthly KPIs, cumulative savings & 3-tier status
│   ├── category_summary.csv            # Category totals, median, share & cap compliance
│   ├── income_summary.csv              # Income stream breakdown
│   ├── monthly_category_breakdown.csv  # Month x category pivot table
│   ├── analysis_summary.json           # JSON export of KPIs, IQR audit, score & forecast
│   ├── dax_measures.dax                # 14 reusable Power BI DAX measures
│   ├── power_query_setup.m             # Power Query M scripts for star-schema import
│   ├── theme.json                      # Indigo & Teal Power BI visual theme
│   └── powerbi_dashboard_guide.md      # Power BI Desktop build & verification guide
├── tests/
│   ├── __init__.py
│   └── test_project.py                 # 14 automated unit, cross-layer, SQLite & BI artifact tests
├── docs/
│   ├── project_report.md               # Formal academic report + 90-second viva script
│   ├── data_quality_report.md          # Auto-generated ETL cleaning & Tukey IQR audit report
│   └── screenshots/                    # Verified live browser screenshots of FinPulse
├── FINAL_SUBMISSION_CHECKLIST.md       # Submission QA & execution checklist
├── .gitignore
└── README.md
```

---

## 5. Setup & Execution

### 1. Clone & Install Python Dependencies
```bash
git clone https://github.com/rashmi604/-Personal-Expense-Tracker.git
cd -Personal-Expense-Tracker
pip install -r requirements.txt
```

### 2. Launch the Web Dashboard
Visit the live GitHub Pages deployment at [`https://rashmi604.github.io/-Personal-Expense-Tracker/`](https://rashmi604.github.io/-Personal-Expense-Tracker/), open `index.html` locally in a modern browser, or start a local static server:
```bash
python -m http.server 8000
```
Visit `http://localhost:8000`.

### 3. Run the Python ETL & Analytics Pipeline
```bash
python expense_analysis.py
```

### 4. Run the Automated Test Suite (`14` Tests)
```bash
python -m unittest discover -s tests -v
```

### 5. Run Oracle SQL & PL/SQL Scripts
From the repository root inside Oracle SQL Developer (press **F5**) or SQL*Plus:
```sql
@database/run_all.sql
```

### 6. Open / Build Power BI Report
Follow [`powerbi/powerbi_dashboard_guide.md`](./powerbi/powerbi_dashboard_guide.md) to connect the exported CSVs, apply `powerbi/theme.json`, paste the 14 measures from `powerbi/dax_measures.dax`, and save `powerbi/Personal_Expense_Tracker.pbix`.

---

## 6. Verified Analytical Results (`2026-07` to `2026-12`)

Across the `90` cleaned transactions with a monthly budget of **₹40,000.00** (sum of the 8 category caps):

- **Total Income:** `₹3,84,600.00` (`15` entries — Salary `84.24%`, Freelance `9.36%`, Other Income `3.41%`, Investment `2.99%`)
- **Total Expenses:** `₹2,23,800.00` (`75` entries — average ticket `₹2,984.00`)
- **Total Savings:** `₹1,60,800.00` (**41.81%** savings rate)
- **Financial Health Score:** **90.98 / 100** (Grade `A+`)
- **Next-Month Expense Forecast (3M WMA):** `₹42,055.00` (`Stable` trend)
- **Monthly Budget Compliance:**
  - **Within Budget (< 80%):** `2026-07` (`₹31,350.00`), `2026-09` (`₹31,550.00`)
  - **Near Limit (80%–100%):** `2026-08` (`₹35,500.00`), `2026-11` (`₹37,600.00`)
  - **Exceeded (> 100%):** `2026-10` (`₹43,750.00`, over by `₹3,750.00`), `2026-12` (`₹44,050.00`, over by `₹4,050.00`)
- **Category Cap Overrun:** `Shopping` spent `₹30,900.00` against its 6-month cap of `₹27,000.00` (`114.44%`, driven by festive & year-end purchases flagged as upper-tail outliers above the Tukey IQR fence of `₹5,162.50`).

---

## 7. Dashboard Previews

### Executive Financial Overview
![FinPulse Dashboard Overview](docs/screenshots/dashboard_overview.png)

### Transaction Ledger & Filters
![FinPulse Transaction Ledger](docs/screenshots/dashboard_transactions.png)

### Budgets, Category Caps & Goals
![FinPulse Budgets and Goals](docs/screenshots/dashboard_budgets.png)

### Data Quality Lab & Tukey IQR Outlier Inspector
![FinPulse Data Lab](docs/screenshots/dashboard_datalab.png)

---

**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)  
**GitHub:** [https://github.com/rashmi604/-Personal-Expense-Tracker](https://github.com/rashmi604/-Personal-Expense-Tracker) | **Live App:** [https://rashmi604.github.io/-Personal-Expense-Tracker/](https://rashmi604.github.io/-Personal-Expense-Tracker/)
