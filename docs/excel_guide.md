# Excel Power Query, PivotTable & Cross-Check Guide (P14)

**Workbook Delivered:** [Personal_Expense_Tracker.xlsx](../excel/Personal_Expense_Tracker.xlsx)  
**Target Data Source:** `data/raw/raw_transactions.csv` -> `data/clean/fact_transactions.csv`

---

## 1. Step-by-Step Power Query Data Cleaning in Excel
To reproduce the automated Python ETL pipeline directly inside Excel:

1. **Import Raw CSV:** Go to **Data → Get Data → From File → From Text/CSV**, select `data/raw/raw_transactions.csv`, and click **Transform Data** to open Power Query Editor.
2. **Trim & Clean Whitespace / Text Casing:**
   - Select `category`, `payment_mode`, and `description`.
   - Click **Transform → Format → Trim**, then **Clean**.
   - Select `type`, replace values (`INCOME` / `Credit` -> `Income`; `expense` -> `Expense`; `Refund` -> tag helper column `is_refund = 1` and replace type with `Income`, category `Other Income`).
3. **Strip Currency Text & Replace Errors on `amount`:**
   - Duplicate `amount` or transform directly: **Transform → Replace Values** replacing `INR`, `Rs.`, `₹`, and `,` with empty strings.
   - Change data type to **Decimal Number**.
   - **Replace Errors** (`Data -> Transform -> Replace Errors`) with `null`, then filter out `amount <= 0` or `amount is null` to a separate `Rejected_Audit` query (do **not** silently discard).
4. **Parse Mixed Date Formats & Month-End Dates:**
   - Select `date` column → **Add Column / Transform → Parse Date** using `Using Locale` (`English (India)` for `DD/MM/YYYY` and `YYYY-MM-DD`).
   - Route error dates (like `2026-09-31` and `2026-13-40`) via **Keep Errors** into `Rejected_Audit`, then filter **Remove Errors** on the clean query.
5. **Handle Uncategorised Items:**
   - Add a conditional column (`if category = null or category = "" or category = "Uncategorised"`) mapping keywords like `"Rent"` → `"Housing & Rent"`, `"Groceries"` → `"Food & Dining"`, `"Pharmacy"` → `"Healthcare"`, `"Cab"` / `"Fuel"` → `"Transportation"`, etc.
6. **Remove Duplicates Safely:**
   - Select `transaction_id` (excluding blank IDs) → **Home → Remove Rows → Remove Duplicates**.
   - Then select (`date`, `type`, `category`, `description`, `amount`) → **Remove Duplicates** to eliminate blank-ID duplicates (`(BLANK)` duplicates), and load the final table to Excel sheet `Cleaned_Fact`.

---

## 2. PivotTables & Dashboard Sheet with Slicers
In [Personal_Expense_Tracker.xlsx](../excel/Personal_Expense_Tracker.xlsx) (sheet `KPI_Summary`), create 4 PivotTables from the `Cleaned_Fact` table:

| PivotTable | Rows | Columns / Filter | Values | Analytical Question Answered |
| :--- | :--- | :--- | :--- | :--- |
| **PT1: Monthly Budget Status** | `year_month` | `type` | `Sum of amount` | What is monthly Income, Expense, Net Savings & Budget Variance? |
| **PT2: Category Spend Matrix** | `category` | Filter: `type = "Expense"` | `Sum of amount`, `Count of transaction_id` | Which categories consume the largest share and breach caps? |
| **PT3: Payment Channel Mix** | `payment_mode` | Filter: `type = "Expense"` | `Sum of amount` (`% of Column Total`) | How is outflow split across UPI, Credit Card, Bank Transfer, Debit & Cash? |
| **PT4: Refund & Month-End Audit** | `date`, `transaction_id` | `is_refund` | `Sum of amount` | Which refunds (`is_refund=1`) and valid month-end rows affected balances? |

**Adding Interactive Slicers:**
- Click any PivotTable → **PivotTable Analyze → Insert Slicer**.
- Select **`year_month`**, **`category`**, **`payment_mode`**, and **`type`**.
- Right-click each slicer → **Report Connections** and check all 4 PivotTables so one slicer click updates the entire `KPI_Summary` Excel sheet simultaneously.

---

## 3. Exact Excel Cross-Check Formulas (Python == SQL == Excel Parity)
Every total in sheet `KPI_Summary` is cross-checked dynamically using structured formulas against `Cleaned_Fact` (`N=96` rows, rows 2–97, where `D=year_month`, `F=type`, `H=category`, `L=amount`, `M=is_refund`):

- **Total Income (`INR 3,87,250.00`):**
  ```excel
  =SUMIFS(Cleaned_Fact!L2:L97, Cleaned_Fact!F2:F97, "Income")
  ```
- **Total Expenses (`INR 2,26,400.00`):**
  ```excel
  =SUMIFS(Cleaned_Fact!L2:L97, Cleaned_Fact!F2:F97, "Expense")
  ```
- **Net Savings (`INR 1,60,850.00`) & Savings Rate (`41.54%`):**
  ```excel
  =Total_Income - Total_Expenses
  =IFERROR(Net_Savings / Total_Income, 0)
  ```
- **Total Refunds Credited (`INR 2,650.00`):**
  ```excel
  =SUMIFS(Cleaned_Fact!L2:L97, Cleaned_Fact!M2:M97, 1)
  ```
- **Monthly Expense Check (e.g., `2026-10`):**
  ```excel
  =SUMIFS(Cleaned_Fact!L2:L97, Cleaned_Fact!D2:D97, "2026-10", Cleaned_Fact!F2:F97, "Expense")
  ```
- **Row Conservation Audit (`96 + 12 = 108`):**
  ```excel
  =COUNTA(Cleaned_Fact!A2:A97) + COUNTA(Rejected_Rows!A2:A13)
  ```
