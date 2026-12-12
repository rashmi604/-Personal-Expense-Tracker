# Project Report: FinPulse — Personal Expense Tracker and Budget Analytics

**Project Title:** FinPulse — Personal Expense Tracker and Budget Analytics Dashboard  
**Domain:** Data Analytics, Data Visualization, Web Application Engineering & Oracle DBMS  
**Student Name:** Rashmi Rajput  
**Roll Number:** `2500320100900`  
**Admission Number:** `2025B01011051`  
**Email Address:** `rashmi.25b01011051@abes.ac.in`  
**GitHub Repository:** `https://github.com/rashmi604/-Personal-Expense-Tracker`  
**Live Deployed Dashboard:** `https://rashmi604.github.io/-Personal-Expense-Tracker/`

---

## Abstract

Effective personal finance management requires combining structured transaction capture, defensive data cleaning, relational budget auditing, and visual decision support. **FinPulse** implements a unified four-layer Data Analytics architecture around a 6-month personal finance dataset (**July 2026 – December 2026**, `90` cleaned records): (1) a responsive multi-view browser dashboard (`index.html`, `css/styles.css`, `js/`) featuring Light/Dark modes, 4 HTML5 Canvas charts, per-category budget bars, Transaction Add/Edit/Delete with Undo, and an in-browser CSV Data Lab; (2) a Python and Pandas ETL pipeline (`data_cleaning.py`, `expense_analysis.py`) handling mixed date formats, currency prefixes, type coercion, keyword category imputation, deterministic fallback IDs, Tukey 1.5x IQR outlier detection, composite Financial Health Scoring, and 3-month weighted moving-average forecasting; (3) an Oracle SQL & PL/SQL layer (`database/`) with normalized monthly and category budgets, automated alert logging via a statement-level trigger, reporting views, window-function analytics (`DENSE_RANK()`, `LAG()`, running cashflow), and stored procedure auditing; and (4) a Power BI star-schema package (`powerbi/`) with 14 DAX measures, Power Query M ingestion scripts, and custom visual theme. Across all layers, total income is **₹3,84,600.00**, total expenses are **₹2,23,800.00**, and net savings reach **₹1,60,800.00** (**41.81%** savings rate).

---

## 1. Introduction & Problem Statement

Individuals managing multi-category monthly expenses across digital wallets, cards, and UPI frequently encounter:
1. **Dirty & Fragmented Transaction Data:** Exported logs contain inconsistent date formats (`DD/MM/YYYY` vs `YYYY-MM-DD`), embedded currency strings (`₹`, `INR`), missing category labels, duplicate records, and non-positive reversal/corrupted entries.
2. **Coarse Budget Visibility:** Flat monthly spending limits hide *which* discretionary category caused an overrun (for example, festive shopping surges vs. fixed housing costs).
3. **Disconnected Analytics Stack:** Front-end trackers, Python cleaning scripts, relational SQL databases, and BI dashboards often operate on unsynchronized numbers.

FinPulse resolves these gaps through a single synchronized analytical pipeline and automated cross-layer verification tests.

---

## 2. System Architecture

1. **Interactive Web Application Layer (`index.html`, `css/styles.css`, `js/`):**
   - Sidebar navigation across **Overview**, **Transactions**, **Budgets & Goals**, and **Data Lab & IQR**.
   - Persists transactions, monthly budget, per-category caps, savings goal, and theme preference in `localStorage`.
2. **Python ETL & Statistical Modeling Layer (`data_cleaning.py`, `expense_analysis.py`):**
   - Cleans `100` raw CSV rows (`data/raw_transactions.csv`) into `90` canonical records, generates `7` structured CSV datasets + `analysis_summary.json` into `powerbi/`, and writes `docs/data_quality_report.md`.
3. **Oracle SQL & PL/SQL Database Layer (`database/`):**
   - `schema.sql` creates `BUDGET`, `CATEGORY_BUDGET`, `EXPENSES`, `BUDGET_ALERTS_LOG`, `SEQ_BUDGET_ALERT_ID`, `V_MONTHLY_BUDGET_SUMMARY`, `V_CATEGORY_BUDGET_SUMMARY`, and statement-level trigger `TRG_AUDIT_EXPENSE_MUTATION`.
   - `queries.sql` runs 8 analytical SQL queries; `budget_check.sql` executes PL/SQL monthly + category cap audits.
4. **Business Intelligence Layer (`powerbi/`):**
   - Star-schema model linking `budget_targets` (`1:*`) and `category_budgets` (`1:*`) to `cleaned_transactions`, backed by 14 DAX measures (`dax_measures.dax`) and Indigo/Teal theme (`theme.json`).

---

## 3. Data Cleaning & Statistical Methodology

### 3.1 Cleaning Audit (`100` Raw Rows -> `90` Clean Rows)
- **Invalid Date & Amount Removal (`4` dropped):** `1` corrupted calendar date (`2026-13-40`), `1` missing amount, `1` negative reversal (`-450`), and `1` zero-amount row (`0`).
- **Date & Currency Normalization:** Parsed ISO (`YYYY-MM-DD`) alongside Indian `DD/MM/YYYY` (`18/08/2026`) and `DD-MM-YYYY` (`09-11-2026`) formats; stripped `₹`, `INR`, commas, and whitespace.
- **Type Coercion & Category Imputation:** Standardized `1` non-standard type (`"Credit"` -> `"Income"`); imputed `3` empty categories via description keywords (`Transportation`, `Healthcare`, `Freelance`).
- **Deduplication & Fallback IDs:** Removed `3` duplicate-ID rows and `3` composite signature duplicates; deterministically assigned `TX-AUTO-0001` and `TX-AUTO-0002` to unique rows lacking IDs.

### 3.2 Tukey 1.5x IQR Outlier Detection
Across `75` cleaned expense entries:
- $Q_1 = ₹1,350.00$, $Q_3 = ₹2,875.00$, $\text{IQR} = ₹1,525.00$
- $\text{Upper Fence} = Q_3 + 1.5 \times \text{IQR} = ₹5,162.50$
- **8 Flagged Records:** `6` recurring monthly `Housing & Rent` entries (`₹13,500.00` each) plus `2` seasonal `Shopping` spikes (`TX-2052`: `₹5,600.00` in Oct; `TX-2081`: `₹5,400.00` in Dec). All 8 represent legitimate expenditures and are retained—directly explaining both October and December budget overruns.

### 3.3 Financial Health Score (`90.98 / 100`, Grade `A+`) & Forecast
- **Savings Rate Pillar (`35/35`):** `41.81%` overall savings rate achieves full credit.
- **Monthly Budget Compliance (`25.55/30`):** Evaluates monthly adherence across all 3 status tiers.
- **Category Cap Discipline (`17.50/20`):** 7 of 8 categories remained within their 6-month cap (`Shopping` exceeded).
- **Expense Stability (`12.93/15`):** Measures low month-to-month spending volatility.
- **3-Month Weighted Moving Average Forecast:** Projects next-month spending at **₹42,055.00** (`Stable` trend).

---

## 4. Empirical Results (`2026-07` to `2026-12`)

### 4.1 Monthly Cashflow & Budget Compliance (`₹40,000.00` / month)

| Month | Income (₹) | Expenses (₹) | Savings (₹) | Cumulative Savings (₹) | Utilization | Budget Status |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| Jul 2026 | 60,500.00 | 31,350.00 | 29,150.00 | 29,150.00 | 78.38% | Within Budget |
| Aug 2026 | 63,000.00 | 35,500.00 | 27,500.00 | 56,650.00 | 88.75% | Near Limit |
| Sep 2026 | 58,100.00 | 31,550.00 | 26,550.00 | 83,200.00 | 78.88% | Within Budget |
| Oct 2026 | 70,300.00 | 43,750.00 | 26,550.00 | 1,09,750.00 | 109.38% | Exceeded |
| Nov 2026 | 64,200.00 | 37,600.00 | 26,600.00 | 1,36,350.00 | 94.00% | Near Limit |
| Dec 2026 | 68,500.00 | 44,050.00 | 24,450.00 | 1,60,800.00 | 110.12% | Exceeded |
| **Total** | **3,84,600.00** | **2,23,800.00** | **1,60,800.00** | **1,60,800.00** | **93.25%** | **2 Over / 2 Near** |

### 4.2 Expense Category Summary vs. 6-Month Category Caps

| Category | Count | Total Spend (₹) | Share % | 6-Mo Cap (₹) | Variance (₹) | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| Housing & Rent | 6 | 81,000.00 | 36.19% | 81,000.00 | 0.00 | Near Limit (100%) |
| Food & Dining | 16 | 38,250.00 | 17.09% | 42,000.00 | +3,750.00 | Near Limit |
| Shopping | 11 | 30,900.00 | 13.81% | 27,000.00 | -3,900.00 | **Exceeded** |
| Utilities & Bills | 12 | 22,800.00 | 10.19% | 24,000.00 | +1,200.00 | Near Limit |
| Transportation | 12 | 19,800.00 | 8.85% | 21,000.00 | +1,200.00 | Near Limit |
| Education | 6 | 12,650.00 | 5.65% | 18,000.00 | +5,350.00 | Within Budget |
| Entertainment | 6 | 10,350.00 | 4.62% | 15,000.00 | +4,650.00 | Within Budget |
| Healthcare | 6 | 8,050.00 | 3.60% | 12,000.00 | +3,950.00 | Within Budget |

---

## 5. Automated Testing & Verification

The `tests/test_project.py` suite contains `14` automated `unittest` checks validating:
- Multi-format date parsing (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`), currency stripping, type coercion, and composite deduplication before auto-ID generation.
- Exact `90/90` transaction parity plus monthly and category budget parity across `js/sample-data.js`, `powerbi/*.csv`, and `database/sample_data.sql`.
- In-memory `sqlite3` equivalence for all core analytical SQL queries (`OVER()`, `LAG()`, running cashflow, category budget overruns).
- Defensive Oracle SQL standards (`SET DEFINE OFF;`, trigger, alert log) and Power BI JSON/DAX/M artifacts.

---

## 6. 90-Second Viva Presentation Script

- **[0:00–0:20] Overview:** *"I built **FinPulse**, an end-to-end Personal Expense Tracker and Budget Analytics system spanning four synchronized layers: a multi-view HTML/CSS/Canvas dashboard, a Python/Pandas ETL and scoring pipeline, an Oracle SQL/PLSQL database, and a Power BI star-schema package."*
- **[0:20–0:45] Data Quality & Outliers:** *"Starting from 100 messy raw transactions in `raw_transactions.csv`, Python removes 4 corrupted/non-positive entries, parses mixed Indian date formats and currency prefixes, coerces types, imputes 3 missing categories, deduplicates 6 repeats, and assigns deterministic fallback IDs—leaving 90 verified rows. Tukey's 1.5x IQR audit flags 8 upper-tail costs above ₹5,162.50: 6 fixed rent entries and 2 seasonal shopping spikes."*
- **[0:45–1:10] Analytical Findings:** *"Across July to December 2026, income totaled ₹3,84,600, expenses totaled ₹2,23,800, and net savings reached ₹1,60,800—a 41.81% savings rate and 90.98/100 Financial Health Score. While overall spending stayed under the 6-month limit, discretionary Shopping exceeded its ₹27,000 category cap by ₹3,900, pushing October and December over the ₹40,000 monthly ceiling."*
- **[1:10–1:30] SQL, Power BI & Testing:** *"Oracle automates alerts using a statement-level trigger, views, `LAG()` MoM trends, and `check_monthly_budget`, Power BI brings 14 DAX measures into a 2-dimension star model, and 14 automated tests enforce cross-layer parity."*
