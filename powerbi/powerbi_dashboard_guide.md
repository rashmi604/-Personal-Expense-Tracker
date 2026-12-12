# Power BI Dashboard Build Guide (FinPulse Star Schema)

**Author:** Rashmi Rajput (`@rashmi604`)  
This folder contains the cleaned Power BI CSV tables, Power Query M ingestion templates, 14 reusable DAX measures, and custom Indigo & Teal theme for building the **FinPulse Personal Expense Tracker & Budget Dashboard** in **Microsoft Power BI Desktop**.

---

## 1. Datasets Exported by `expense_analysis.py`

| File | Model Role | Description |
| :--- | :--- | :--- |
| `cleaned_transactions.csv` | Fact Table | 90 cleaned transactions (`2026-07` to `2026-12`) across 8 expense + 4 income categories |
| `budget_targets.csv` | Date/Month Dimension | Monthly budget ceiling (`₹40,000.00` per month across 6 months) |
| `category_budgets.csv` | Category Dimension | Monthly cap per expense category (`Housing & Rent` through `Entertainment`) |
| `monthly_summary.csv` | Pre-Aggregated Reference | Monthly income, expenses, savings, cumulative balance, 3-tier status & MoM deltas |
| `category_summary.csv` | Pre-Aggregated Reference | Category totals, averages, medians, share %, and category-budget utilization |
| `income_summary.csv` | Pre-Aggregated Reference | Income source contribution (`Salary`, `Freelance`, `Investment`, `Other Income`) |
| `monthly_category_breakdown.csv` | Matrix Reference | Month-by-category expense matrix |
| `analysis_summary.json` | JSON Summary | Cleaning audit, Tukey 1.5x IQR flags, Financial Health Score & 3M WMA forecast |

---

## 2. Step-by-Step Power BI Desktop Setup

1. Open **Microsoft Power BI Desktop**.
2. Click **Home -> Get Data -> Text/CSV** (or create a `ProjectFolder` parameter and use [`power_query_setup.m`](./power_query_setup.m)) to import:
   - `cleaned_transactions.csv`
   - `budget_targets.csv`
   - `category_budgets.csv`
3. Verify column types in **Power Query Editor**, then click **Close & Apply**.
4. In **Data View**, apply chronological sort:
   - `budget_targets[month_name]` -> **Sort by column** -> `budget_targets[budget_month]`
   - `cleaned_transactions[month_name]` -> **Sort by column** -> `cleaned_transactions[year_month]`
5. In **Model View**, configure the star-schema relationships:
   - `budget_targets[budget_month]` (`1`) -> `cleaned_transactions[year_month]` (`*`), **Single** direction, Active
   - `category_budgets[category]` (`1`) -> `cleaned_transactions[category]` (`*`), **Single** direction, Active

---

## 3. Applying Custom Theme & 14 DAX Measures

1. Click **View -> Themes -> Browse for themes** and load [`powerbi/theme.json`](./theme.json) (FinPulse Indigo `#4F46E5` & Teal `#0D9488`).
2. Create the 14 measures defined in [`powerbi/dax_measures.dax`](./dax_measures.dax) inside `cleaned_transactions`:
   - **KPIs:** `Total Income` (`₹3,84,600.00`), `Total Expenses` (`₹2,23,800.00`), `Total Savings` (`₹1,60,800.00`), `Savings Rate %` (`41.81%`), `Monthly Budget` (`₹40,000.00`), `Average Expense Ticket` (`₹2,984.00`)
   - **Budget & Trend:** `Budget Variance` (`+₹16,200.00` period), `Budget Utilization %` (`93.25%`), `Budget Status`, `Cumulative Net Savings`, `Category Budget Cap`, `Category Budget Variance`, `MoM Expense Growth %`, `Expense Transaction Count` (`75`)

---

## 4. Recommended 14-Visual Executive Layout (`1920 × 1080`)

### Row 1: Header & Slicers
- **Title Text Box:** `FinPulse — Personal Expense Tracker & Budget Analytics`
- **Slicer 1 (Dropdown):** `budget_targets[month_name]` (`Period`)
- **Slicer 2 (Dropdown):** `cleaned_transactions[category]` (`Category`)

### Row 2: Five Executive KPI Cards
1. `Total Income` (`₹3,84,600.00`)
2. `Total Expenses` (`₹2,23,800.00`)
3. `Total Savings` (`₹1,60,800.00`)
4. `Savings Rate %` (`41.81%`)
5. `Budget Utilization %` (`93.25%`)

### Row 3: Cashflow & Cumulative Savings Trends
1. **Clustered Column Chart:** Monthly Income vs. Expenses (`X: budget_targets[month_name]`, `Y: [Total Income], [Total Expenses]`)
2. **Line & Area Chart:** Cumulative Net Savings vs. Monthly Budget (`X: budget_targets[month_name]`, `Y: [Cumulative Net Savings]`)
3. **Combo Line Chart:** Monthly Expenses vs. Budget Ceiling (`[Total Expenses]` vs `[Monthly Budget]` dashed `#E11D48`)

### Row 4: Category Mix, Budget Variance & Detailed Table
1. **Donut Chart:** Category-Wise Expense Share (`cleaned_transactions[category]`, `[Total Expenses]`)
2. **Clustered Bar Chart:** Category Actual vs. Category Budget Cap (`category_budgets[category]`, `[Total Expenses]`, `[Category Budget Cap]`)
3. **Matrix / Summary Table:** Category, `[Total Expenses]`, `[Category Budget Cap]`, `[Category Budget Variance]`, `[Budget Utilization %]`, sorted descending by `[Total Expenses]`.

---

## 5. Save & Verification Targets

Save your report as `powerbi/Personal_Expense_Tracker.pbix` and confirm unfiltered metrics match Python & Oracle SQL:
- **Total Income:** `₹3,84,600.00`
- **Total Expenses:** `₹2,23,800.00`
- **Total Savings:** `₹1,60,800.00` (`41.81%`)
- **Months Exceeded (> ₹40,000):** `Oct 2026` (`₹43,750.00`), `Dec 2026` (`₹44,050.00`)
- **Months Near Limit (>= 80%):** `Aug 2026` (`₹35,500.00`), `Nov 2026` (`₹37,600.00`)
- **Category Exceeding Cap:** `Shopping` (`₹30,900.00` vs `₹27,000.00` 6-month cap)
