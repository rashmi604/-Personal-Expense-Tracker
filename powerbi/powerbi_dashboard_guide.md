# Power BI Desktop Build Guide — Model (P12) & 3-Page Report + Drill-Through (P13)

**Author:** Rashmi Rajput (`Roll No: 2500320100900` | `Adm No: 2025B01011051`)  
**Dataset Source:** `data/clean/` (synced automatically to `powerbi/` CSVs via `src/analyze_kpis.py`)

---

## Part 1: Power BI Model Setup Click-by-Click (P12)

### Step 1 — Load Cleaned Star-Schema CSVs
1. Open **Microsoft Power BI Desktop**.
2. Go to **Home → Get Data → Text/CSV** (or paste [`power_query_setup.m`](./power_query_setup.m) via Blank Query) and load these five canonical files from `data/clean/` (or `powerbi/`):
   - `fact_transactions.csv` *(Fact table — 96 cleaned records)*
   - `dim_date.csv` *(Calendar Date Dimension — 184 dates from `2026-07-01` to `2026-12-31`)*
   - `dim_category.csv` *(Category Dimension — 12 categories + monthly caps)*
   - `dim_budget.csv` *(Monthly Budget Dimension — 6 months × ₹40,000 limit)*
   - `dim_payment_mode.csv` *(Payment Channel Dimension — UPI, Credit Card, Debit Card, Bank Transfer, Cash)*
3. In **Power Query Editor**, verify column types (`date` as Date, `amount`/`budget_limit`/`monthly_budget_cap` as Decimal/Currency, integer keys as Whole Number), then click **Close & Apply**.

### Step 2 — Mark `dim_date` as Date Table (Required P12 Step)
1. Switch to **Data View** (left icon bar).
2. Select **`dim_date`** in the Data pane.
3. On the top ribbon, open **Table tools → Mark as date table → Mark as date table**.
4. In the dialog, choose **`date`** (unique contiguous daily values across `2026-07-01`–`2026-12-31`), verify validation passes, and click **OK**.
5. Select `dim_date[month_name]` → **Column tools → Sort by column** → select `dim_date[year_month]`. Repeat for `dim_budget[month_name]` → sort by `dim_budget[year_month]`.

### Step 3 — Configure Star-Schema Relationships
Open **Model View** (bottom-left icon) and confirm/create these four **`1 : *` (One-to-Many), Single cross-filter direction** active relationships pointing strictly from Dimension to Fact:
1. `dim_date[date_key]` (`1`) ──► `fact_transactions[date_key]` (`*`)
2. `dim_category[category_id]` (`1`) ──► `fact_transactions[category_id]` (`*`)
3. `dim_budget[year_month]` (`1`) ──► `fact_transactions[year_month]` (`*`)
4. `dim_payment_mode[payment_mode_id]` (`1`) ──► `fact_transactions[payment_mode_id]` (`*`)

### Step 4 — Create DAX Measures with 1-Line Explanations
Right-click `fact_transactions` → **New measure** and add the 16 measures from [`powerbi/dax_measures.dax`](./dax_measures.dax):

| Measure | One-Line Explanation | Baseline Value |
| :--- | :--- | :--- |
| `Total Income` | Sums all valid cash inflow amounts including credited refunds. | `₹3,87,250.00` |
| `Total Expenses` | Sums all valid expense outflows in the active filter context. | `₹2,26,400.00` |
| `Net Savings` | Computes net surplus remaining as Total Income minus Total Expenses. | `₹1,60,850.00` |
| `Savings Rate %` | Expresses net savings as a safe percentage of total income using `DIVIDE`. | `41.54%` |
| `Refunds Credited` | Sums only inflow rows tagged `is_refund = 1` for separate refund visibility. | `₹2,650.00` |
| `Expense Tx Count` | Counts expense outflow records in the active slicer selection. | `79` |
| `Average Expense Ticket` | Computes mean spend per expense transaction. | `₹2,865.82` |
| `Period Budget Target` | Sums monthly budget ceilings across the selected months in `dim_budget`. | `₹2,40,000.00` |
| `Budget Variance` | Measures remaining headroom (`Period Budget Target - Total Expenses`). | `+₹13,600.00` |
| `Budget Utilization %` | Divides `Total Expenses` by `Period Budget Target` for compliance gauge/KPI. | `94.33%` |
| `Budget Status` | Returns `Exceeded` (>100%), `Near Limit` (>=80%), or `Within Budget`. | `Near Limit` (Overall) |
| `Cumulative Net Savings` | Accumulates net savings chronologically across `dim_date`. | `₹1,60,850.00` (Dec) |
| `Category Period Cap` | Scales category monthly caps by active month count for cap auditing. | `₹2,40,000.00` |
| `Category Cap Variance` | Computes `Category Period Cap - Total Expenses` to spot overruns (`Shopping`: `-₹3,900.00`). | `+₹13,600.00` |
| `MoM Expense Growth %` | Calculates month-over-month spending growth using prior month in `dim_budget`. | `+39.12%` (Oct) |
| `Month-End Spend` | Isolates spending executed strictly on calendar month-end dates (`is_month_end = 1`). | `₹2,150.00` |

---

## Part 2: 3-Page Report Layout + 1 Drill-Through & Formatting Tips (P13)

Load [`powerbi/theme.json`](./theme.json) via **View → Themes → Browse for themes** before placing visuals.

### Slicers Shared Across Pages (Sync Slicers)
- **Month Slicer** (`dim_budget[month_name]`): Horizontal tile or dropdown.
- **Category Slicer** (`dim_category[category]`): Dropdown with Multi-Select.
- **Payment Channel Slicer** (`dim_payment_mode[payment_mode]`): Dropdown.

### Page 1: Executive Overview
- **Top Strip (5 KPI Cards):** `[Total Income]` (`₹3,87,250`), `[Total Expenses]` (`₹2,26,400`), `[Net Savings]` (`₹1,60,850`), `[Savings Rate %]` (`41.54%`), `[Budget Utilization %]` (`94.33%`).
- **Clustered Column & Line Chart (Monthly Cashflow & Budget):** Axis = `dim_budget[month_name]`, Column Values = `[Total Income]` & `[Total Expenses]`, Line / Reference = `[Period Budget Target]` (`₹40,000`). *Answers: Which months exceeded the monthly budget? (`Oct 2026` ₹44,450 and `Dec 2026` ₹44,500).*
- **Area Chart (Cumulative Savings Trajectory):** Axis = `dim_date[month_name]`, Values = `[Cumulative Net Savings]`. *Answers: Is net wealth compounding consistently? (Yes, reaching `₹1,60,850`).*
- **KPI Card / Banner:** `[Budget Status]` with conditional color rules.

### Page 2: Category & Payment Channel Analysis
- **Clustered Bar Chart (Category Spend vs. Category Cap):** Y-axis = `dim_category[category]`, Values = `[Total Expenses]` vs `[Category Period Cap]`. *Answers: Which categories overshoot allocated caps? (`Shopping` at `114.44%`, `Housing & Rent` at `100.0%`).*
- **Donut Chart (Expense Share by Payment Channel):** Legend = `dim_payment_mode[payment_mode]`, Values = `[Total Expenses]`. *Answers: Which payment channels carry the highest outflow value and volume? (`Bank Transfer` ₹81,000; `UPI` 36 expense tx totaling ₹67,450).*
- **Column Chart (Income Sources Breakdown):** X-axis = `dim_category[category]` (filtered to `Income`), Y-axis = `[Total Income]`. *Answers: How reliant is household inflow on `Salary` (`83.67%`) vs `Freelance` (`9.30%`)?*
- **Matrix Table (Month × Category Heatmap):** Rows = `dim_category[category]`, Columns = `dim_budget[month_name]`, Values = `[Total Expenses]` with light background conditional color scale.

### Page 3: Budget Breaches, Refunds & Anomaly Audit
- **Waterfall / Combo Column Chart (MoM Variance & Shopping Surge):** X-axis = `dim_budget[month_name]`, Values = `[MoM Expense Growth %]` and `Total Expenses` filtered by `Shopping`. *Highlights Oct `+39.12%` surge driven by `Shopping` (`₹8,800`).*
- **2 Dedicated Audit KPI Cards:** `[Refunds Credited]` (`₹2,650.00`) and `[Month-End Spend]` (`₹2,150.00`).
- **Scatter Plot / Table (Outliers > ₹5,237.50):** Filters expenses above Tukey's `Q3 + 1.5*IQR` fence (`6` Rent rows `₹13,500` + `2` Shopping peaks `₹5,600` & `₹5,400`).
- **Audit Table (Refund & Month-End Boundary Entries):** Displays `transaction_id`, `date`, `category`, `payment_mode`, `is_refund`, `is_month_end`, `amount`.

### Drill-Through Page: `Transaction Details Drill-Through`
1. Create a 4th hidden/drill-through page named **`Transaction Details`**.
2. Drag **`dim_category[category]`** and **`dim_budget[year_month]`** into the **Drill through fields** well in the Visualizations pane (keep **Cross-report** off, **Used as category**).
3. Power BI automatically inserts a **Back button** (`←`) in the top-left corner.
4. Add a full **Table Visual** displaying `transaction_id`, `date`, `type`, `payment_mode`, `description`, `amount`, and `is_refund`. Right-clicking any category bar (e.g., `Shopping`) or month bar (`Oct 2026`) on Pages 1–3 lets evaluators drill down to the exact underlying rows (`TX-2055`, `TX-2087`, refunds, and month-end rows).

---

## Part 3: Readable Colour & Visual Formatting Tips (P13)
- **Use a Unified Semantic Palette:** `#4F46E5` (Indigo) for Neutral Spend / Primary UI, `#0D9488` (Teal) strictly for Income / Healthy Savings, `#D97706` (Amber) for Caution (`80%–100%`), and `#E11D48` (Crimson) strictly for Budget Breaches (`>100%`). Avoid rainbow palettes.
- **Maintain Contrast (>= 4.5:1):** Render text in `#0F172A` on clean `#FFFFFF` cards (`#F8FAFC` subtle canvas), keeping conditional fill tints soft (`#FFE4E6` background for exceeded badges with `#9F1239` text).
- **Declutter Gridlines & Labels:** Disable unnecessary Y-axis titles when the chart title includes `(INR)`, set dotted horizontal gridlines to `#E2E8F0` (`40%` opacity), and enable data labels on KPI bars rounded cleanly (`₹44.5k`).
- **Align Cards on an 8px Grid:** Snap KPI cards to equal heights (`120px`) with `16px` gutter spacing and round card corners to `8px–12px` with subtle `#E2E8F0` borders instead of heavy drop shadows.
