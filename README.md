# FinPulse — Personal Expense Tracker & Budget Dashboard

[![Live Dashboard](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0D9488?style=for-the-badge)](https://rashmi604.github.io/-Personal-Expense-Tracker/)
[![Repository](https://img.shields.io/badge/GitHub-Repository-4F46E5?style=for-the-badge)](https://github.com/rashmi604/-Personal-Expense-Tracker)
[![Pipeline Tests](https://img.shields.io/badge/Pipeline%20Tests-10%2F10%20PASS-16A34A?style=for-the-badge)](reports/test_results.csv)
[![FinPulse CI](https://github.com/rashmi604/-Personal-Expense-Tracker/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)

**B.Tech 2nd-Year Data Analytics Capstone (Project No. 9 · Domain: Banking and Finance)**  
**Author:** Rashmi Rajput | **Roll No:** `2500320100900` | **Admission No:** `2025B01011051` | **Email:** `rashmi.25b01011051@abes.ac.in`

---

## 1. Problem Statement
Individuals tracking daily personal inflows and expenditures in manual spreadsheets frequently suffer from uncategorised transactions, refund accounting errors, month-end boundary date mismatches, and duplicate entries that distort true monthly cashflow. Because flat monthly spending limits lack category-level visibility and automated threshold alerts, overspending in discretionary categories is typically discovered only after monthly savings targets are missed. This project delivers a unified, reproducible analytics pipeline connecting Python data cleaning, relational Oracle and SQLite databases with automated PL/SQL budget alerts, interactive Streamlit/web dashboards, Excel cross-checks, and Power BI visual reporting over one reconciled dataset.

---

## 2. Key Results (`2026-07` to `2026-12` Verified Figures)
| Metric | Verified Result | Audit / Insight |
| :--- | :--- | :--- |
| **Data Audit (Zero Silent Drops)** | **`108` Raw -> `96` Clean + `12` Quarantined** | Logged via `13` transformation rules in [`data_quality_log.csv`](data/clean/data_quality_log.csv) |
| **Total Income** | **`₹3,87,250.00`** (`17` inflows) | Led by Salary (`83.67%`) + Freelance (`9.30%`) + `₹2,650.00` Refunds |
| **Total Expenses** | **`₹2,26,400.00`** (`79` outflows) | Avg ticket `₹2,865.82`; Housing & Rent = `35.78%` (`₹81,000.00`) |
| **Net Savings & Rate** | **`₹1,60,850.00` (`41.54%`)** | Exceeds `20%` benchmark across every month (`35.04%`–`47.19%`) |
| **Monthly Budget Compliance** | **`94.33%` Period Used (`₹40k/mo`)** | **2 Exceeded (`2026-10` ₹44,450, `2026-12` ₹44,500)**, 2 Near Limit, 2 Within |
| **Discretionary Overrun Driver** | **`Shopping`: `₹30,900` vs `₹27,000` Cap** | **`114.44%`** utilization; Pearson **`r = 0.9891`** with monthly total spend |
| **Payment Channel Mix** | **Bank `₹81,000` · UPI `₹67,450` (36 tx)** | Credit Card `₹56,700` (21 tx), Debit Card `₹16,700`, Cash `₹4,550` |
| **Financial Health & Forecast** | **`90.69 / 100 (Grade A+)`** | 3-month WMA forecasts **`₹42,555.00`** for Jan 2027 (`Stable`) |
| **Edge-Case & Parity Tests** | **`10 / 10 PASSED`** | Uncategorised imputed, 2 refunds tagged, 6 month-ends verified, Python == SQL |

---

## 3. Folder Structure
```text
Personal_Expense_Tracker/
├── app/
│   └── streamlit_app.py                  # Interactive Streamlit dashboard (4 KPIs, 3 charts, filters)
├── css/ & js/ & index.html               # Live GitHub Pages FinPulse 4-view SPA web dashboard
├── data/
│   ├── raw/                              # Fixed-seed (seed=42) messy CSV inputs (108 tx rows)
│   ├── clean/                            # Star Schema CSVs (fact + 4 dims) + data_quality_log.csv + rejected_rows.csv
│   └── expense_tracker.db                # Rebuilt SQLite star-schema relational database
├── database/                             # Oracle 19c/21c schema, queries, PL/SQL trigger & procedure
├── docs/
│   ├── SRS_Personal_Expense_Tracker.md   # Separate SRS (with .pdf & GitHub link per HCL requirement)
│   ├── project_definition.md             # Problem statement, 4 objectives, 6 business questions (P1)
│   ├── synopsis.md                       # 1-page project synopsis & 6-week plan (P2)
│   ├── data_dictionary.md & .csv         # Excel-pasteable Star Schema Data Dictionary (P5)
│   ├── excel_guide.md & viva_guide.md    # Power Query/Pivot guide (P14) & Viva 10 Q&As (P18)
│   ├── demo_video_guide.md               # 2-minute walkthrough script
│   ├── project_report.md                 # Formal P17 report (also PDF in docs/ & root)
│   ├── diagrams/                         # star_schema_er.drawio & star_schema_er.png
│   └── screenshots/                      # Live Chrome renders of all 4 web views
├── excel/
│   └── Personal_Expense_Tracker.xlsx     # 8-sheet Excel workbook with dynamic SUMIFS cross-checks
├── notebooks/
│   └── expense_analysis.ipynb            # Executed Jupyter notebook (markdown before every code cell)
├── powerbi/                              # Star-schema CSVs, 16 DAX measures, M script, 3-page guide
├── reports/
│   ├── kpis.json                         # Machine-readable verified KPI snapshot
│   ├── chart_1..4_*.png                  # 4 high-DPI Matplotlib analytical charts
│   ├── sql_q1..q7_*.csv                  # CSV exports from all 7 SQLite star-schema queries
│   └── test_results.csv                  # Automated P15 pipeline test output (10/10 PASS)
├── sql/
│   ├── schema.sql & queries.sql          # SQLite Star Schema DDL (PK/FK/CHECK) & 7 queries (LAG, CASE)
├── src/
│   ├── generate_data.py                  # Seed=42 synthetic generator (P4)
│   ├── clean_data.py                     # Zero-silent-drop cleaner + data_quality_log.csv (P6)
│   ├── run_sql.py                        # SQLite loader & CSV exporter (P8)
│   └── analyze_kpis.py                   # KPI/IQR/WMA engine + chart generator + asset sync (P9)
├── tests/
│   └── test_pipeline.py                  # Automated 10-case parity & edge-case suite (P15)
├── FINAL_SUBMISSION_CHECKLIST.md         # P20 evaluator compliance audit
└── requirements.txt
```

---

## 4. How to Run in 5 Steps
1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Generate Raw Data & Run Auditable Cleaning (`P4` & `P6`):**
   ```bash
   python src/generate_data.py
   python src/clean_data.py
   ```
3. **Build SQLite Star Schema & Execute Analytics (`P8` & `P9`):**
   ```bash
   python src/run_sql.py
   python src/analyze_kpis.py
   ```
4. **Verify Data Quality, Parity & Edge Cases (`P15`):**
   ```bash
   python tests/test_pipeline.py
   ```
5. **Launch Interactive Dashboards (`P10` & `P11`):**
   ```bash
   streamlit run app/streamlit_app.py
   # Or open notebooks/expense_analysis.ipynb in Jupyter / open index.html in browser
   ```

---

## 5. Data Source & Assumptions
- **Data Source:** Deterministic synthetic household ledger (`SEED = 42` in `src/generate_data.py`) engineered around `ABES_2ndYearBTechDataAnalystProjectList.xlsx` Project No. 9 (`Personal Expense Tracker and Budget Dashboard`, Banking & Finance), injecting realistic defects plus verified edge cases (`uncategorised expenses`, `refund entries`, `month-end boundary dates`).
- **Assumptions:**
  1. All amounts are denominated in INR (`₹`) and enforced strictly `> 0` in the clean fact table; negative/zero amounts (`TX-9903`, `TX-9905`) are quarantined to `rejected_rows.csv`.
  2. Verified refund credits (`TX-2026` ₹1,450, `TX-2061` ₹1,200) are coerced to `type = "Income"`, `category = "Other Income"`, and tagged `is_refund = 1`.
  3. Monthly budget ceiling is `₹40,000.00/month` (`₹2,40,000.00` over 6 months), matching the sum of the 8 expense category monthly caps.
  4. Three-tier compliance thresholds: `Within Budget` (`< 80%`), `Near Limit` (`80%–100%`), `Exceeded` (`> 100%`).
  5. Next-month spending forecast (`₹42,555.00`) uses a 3-month weighted moving average (`0.2, 0.3, 0.5`).

---

## 6. AI Usage Transparency
AI assistance was used responsibly to scaffold project documentation (`SRS`, `Synopsis`, `Data Dictionary`, `Viva Guide`), generate deterministic ETL test skeletons, and format HTML/PDF/PPTX presentation layouts; all synthetic parameters, SQL constraints, cleaning logic, DAX formulas, chart designs, and numerical assertions were verified directly by script execution (`tests/test_pipeline.py`: `10/10 PASSED`) and visual inspection.

---

## 7. Live Demo & Repository Links
- **Live Interactive Dashboard (GitHub Pages):** [https://rashmi604.github.io/-Personal-Expense-Tracker/](https://rashmi604.github.io/-Personal-Expense-Tracker/)
- **Source Repository (GitHub):** [https://github.com/rashmi604/-Personal-Expense-Tracker](https://github.com/rashmi604/-Personal-Expense-Tracker)
- **Key Documents:** [SRS PDF](docs/SRS_Personal_Expense_Tracker.pdf) · [Project Report PDF](docs/FinPulse_Project_Report_Rashmi_Rajput.pdf) · [Presentation PPTX](docs/FinPulse_Presentation_Rashmi_Rajput.pptx)
- **Engineering Guides:** [Architecture](docs/ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Security Policy](SECURITY.md)
