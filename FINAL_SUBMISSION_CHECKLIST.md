# Final Submission & Evaluator Checklist (P20 & HCL Tech Audit)

**Student:** Rashmi Rajput (`Roll No: 2500320100900` | `Admission No: 2025B01011051` | `rashmi.25b01011051@abes.ac.in`)  
**Project:** No. 9 — Personal Expense Tracker and Budget Dashboard (`FinPulse`)  
**Domain:** Banking and Finance

---

## 1. HCL Tech Mandatory Requirements Check
| Requirement | Artifact Delivered | Status | Verification Evidence |
| :--- | :--- | :---: | :--- |
| **Create a Python IPYNB file** | `notebooks/expense_analysis.ipynb` | PASS | 20 cells executed via `nbconvert`; Markdown cell before every Code cell; insights cite verified numbers. |
| **Create a separate SRS file** | `docs/SRS_Personal_Expense_Tracker.md` & `.pdf` | PASS | Includes `FR1..FR10`, `NFR1..NFR6` w/ measurement metrics, data requirements, acceptance criteria. |
| **Add GitHub repo link to SRS** | Inside `docs/SRS_Personal_Expense_Tracker.md` & `.pdf` | PASS | `https://github.com/rashmi604/-Personal-Expense-Tracker` appears in header & Section 1.3. |
| **Include all Excel Right-Corner / Col H details** | Across `src/`, `sql/`, `app/`, `powerbi/`, `excel/`, `tests/` | PASS | Clean CSV (`data/clean/`), SQL/Star Schema, Power BI 3-page DAX guide, Streamlit app, Excel workbook, P15 tests, demo guide. |
| **Create a PowerPoint presentation** | `docs/FinPulse_Presentation_Rashmi_Rajput.pptx` | PASS | Multi-slide visual deck with embedded ER diagram, EDA charts, live screenshots, SRS & GitHub links. |
| **Upload the code on GitHub** | `https://github.com/rashmi604/-Personal-Expense-Tracker` | PASS | Pushed cleanly to `main` branch + deployed on GitHub Pages. |

---

## 2. Prompts P1–P20 & Excel Must-Submit Verification
| Item | Required Deliverable | Status | Actual Project File(s) |
| :--- | :--- | :---: | :--- |
| **P1** | 3-sentence problem, 4 objectives, 6 business questions | PASS | `docs/project_definition.md` |
| **P2** | 1-page Synopsis w/ exact headings & 6-week plan | PASS | `docs/synopsis.md` |
| **P3** | Separate SRS (`FR1..FR10`, `NFR1..NFR6`, Acceptance) | PASS | `docs/SRS_Personal_Expense_Tracker.md` & `.pdf` |
| **P4** | Fixed-seed synthetic generator -> `data/raw/` | PASS | `src/generate_data.py` (`seed=42`, `108` rows) |
| **P5** | Data Dictionary pasteable table & CSV | PASS | `docs/data_dictionary.md`, `docs/data_dictionary.csv` |
| **P6** | Python cleaner -> `data/clean/` + `data_quality_log.csv` (no silent drops) | PASS | `src/clean_data.py` (`96` clean + `12` rejected = `108`) |
| **P7** | Star Schema DDL (`PK`/`FK`/`CHECK`), Oracle diffs, ER diagram | PASS | `sql/schema.sql`, `database/schema.sql`, `docs/diagrams/star_schema_er.drawio` & `.png` |
| **P8** | SQLite loader & 7 query CSV exports (`JOIN`, `GROUP BY`, `CASE`, `LAG`) | PASS | `src/run_sql.py`, `sql/queries.sql`, `reports/sql_q1..q7_*.csv` |
| **P9** | `reports/kpis.json` + 4 PNG charts w/ documented assumptions | PASS | `src/analyze_kpis.py`, `reports/kpis.json`, `reports/chart_1..4_*.png` |
| **P10** | Jupyter notebook (MD before every Code cell) | PASS | `notebooks/expense_analysis.ipynb` |
| **P11** | Streamlit app (`app/streamlit_app.py`) w/ sidebar filters, 4 KPIs, 3 charts, caption | PASS | `app/streamlit_app.py` (smoke-tested cleanly) |
| **P12–P13** | Power BI Star Schema, Mark Date Table, DAX (1-line explanations), 3-page + 1 drill-through | PASS* | `powerbi/dax_measures.dax`, `power_query_setup.m`, `powerbi_dashboard_guide.md` *(Note 1)* |
| **P14** | Excel Power Query steps, Pivots, Slicers & `SUMIFS` cross-checks | PASS | `docs/excel_guide.md`, `excel/Personal_Expense_Tracker.xlsx` |
| **P15** | `tests/test_pipeline.py` (keys, nulls, ranges, Python==SQL, FKs, Row 10 edge cases) -> CSV | PASS | `tests/test_pipeline.py`, `reports/test_results.csv` (`10/10 PASS`) |
| **P16** | `README.md` (verified facts only, 5-step run, AI usage, demo link) | PASS | `README.md` |
| **P17** | Final Report (all 11 required headings, verified numbers only) | PASS | `docs/project_report.md` & `docs/FinPulse_Project_Report_Rashmi_Rajput.pdf` |
| **P18** | Line-by-line explanation + 10 viva Q&As | PASS | `docs/viva_guide.md` |
| **Sheet 3 / Col H** | 2-min demo walkthrough guide | PASS | `docs/demo_video_guide.md` *(Note 2)* |

### Honest Evaluator Notes
1. **Microsoft Power BI `.pbix` Binary:** Since proprietary compressed `.pbix` VertiPaq archives require saving interactively inside Microsoft Power BI Desktop GUI, all tested star-schema CSVs, `power_query_setup.m`, `16` DAX measures, `theme.json`, and step-by-step instructions (`powerbi/powerbi_dashboard_guide.md`) are prepared so Rashmi can open Power BI Desktop, click **Transform Data / Import**, **Mark `dim_date` as Date Table**, and click **File → Save As → `powerbi/Personal_Expense_Tracker.pbix`** in ~2 minutes before zipping/uploading if `.pbix` GUI binary is needed.
2. **2-Minute Demo Video Recording (`.mp4`):** Screen capture of the presenter's voice/screen is recorded interactively by the student using `docs/demo_video_guide.md` as the step-by-step teleprompter.
