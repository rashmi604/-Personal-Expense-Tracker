# Data Dictionary — Personal Expense Tracker Star Schema (P5)

Paste-ready Excel / Markdown Data Dictionary for `data/clean/` tables (`fact_transactions`, `dim_date`, `dim_category`, `dim_budget`, `dim_payment_mode`, and `data_quality_log`).

| table | column | type | description | example/rule |
| :--- | :--- | :--- | :--- | :--- |
| fact_transactions | transaction_id | VARCHAR(20) / TEXT | Unique transaction primary key | `TX-2001`, or `TX-AUTO-0001` if blank |
| fact_transactions | date_key | INTEGER | Surrogate integer date foreign key (`YYYYMMDD`) | `20260731`; must exist in `dim_date.date_key` |
| fact_transactions | date | DATE / TEXT | Normalized transaction posting date | `2026-07-31`; parses ISO, `DD/MM/YYYY`, `DD-MM-YYYY` |
| fact_transactions | year_month | CHAR(7) / TEXT | Month foreign key (`YYYY-MM`) | `2026-07`; must exist in `dim_budget.year_month` |
| fact_transactions | month_name | VARCHAR(12) | Human-readable short month label | `Jul 2026` |
| fact_transactions | type | VARCHAR(10) | Normalized cashflow direction | `Income` or `Expense` (`Refund` coerced to `Income`) |
| fact_transactions | category_id | INTEGER | Category dimension foreign key | `1..12`; must exist in `dim_category.category_id` |
| fact_transactions | category | VARCHAR(50) | Standardized category name | `Food & Dining`; blanks imputed via keywords |
| fact_transactions | payment_mode_id | INTEGER | Payment channel dimension foreign key | `1..5`; must exist in `dim_payment_mode` |
| fact_transactions | payment_mode | VARCHAR(30) | Payment method used for transaction | `UPI`, `Credit Card`, `Debit Card`, `Bank Transfer`, `Cash` |
| fact_transactions | description | VARCHAR(200) | Short merchant or transaction memo | `Supermarket Monthly Groceries`; non-empty |
| fact_transactions | amount | DECIMAL(12,2) | Positive monetary amount in INR | `13500.00`; strictly `> 0` (`₹`/`INR` stripped) |
| fact_transactions | is_refund | INTEGER (0/1) | Flag indicating verified refund/cashback credit | `1` for refund entries, `0` otherwise |
| dim_date | date_key | INTEGER | Date dimension primary key (`YYYYMMDD`) | `20260930` (unique across `2026-07-01..2026-12-31`) |
| dim_date | date | DATE / TEXT | ISO calendar date | `2026-09-30` |
| dim_date | year_month | CHAR(7) | Year-month grouping key | `2026-09` |
| dim_date | month_name | VARCHAR(12) | Display month name | `Sep 2026` |
| dim_date | year | INTEGER | Four-digit calendar year | `2026` |
| dim_date | quarter | VARCHAR(6) | Calendar quarter label | `Q3`, `Q4` |
| dim_date | month_num | INTEGER | Numeric month (`1..12`) | `9` |
| dim_date | day_of_month | INTEGER | Numeric day (`1..31`) | `30` |
| dim_date | day_name | VARCHAR(12) | Weekday name | `Wednesday` |
| dim_date | is_month_end | INTEGER (0/1) | Month-end boundary flag (`30`/`31` check) | `1` on last day of month, `0` otherwise |
| dim_category | category_id | INTEGER | Category dimension primary key | `1` to `12` |
| dim_category | category | VARCHAR(50) | Canonical unique category label | `Shopping` |
| dim_category | category_type | VARCHAR(10) | Category direction (`Income` or `Expense`) | `Expense` |
| dim_category | monthly_budget_cap | DECIMAL(12,2) | Monthly spending limit (`0` for Income cats) | `4500.00` for `Shopping` (`>= 0`) |
| dim_budget | budget_id | INTEGER | Monthly budget dimension primary key | `1` to `6` |
| dim_budget | year_month | CHAR(7) | Unique month key (`YYYY-MM`) | `2026-10` |
| dim_budget | month_name | VARCHAR(12) | Month display label | `Oct 2026` |
| dim_budget | budget_limit | DECIMAL(12,2) | Total monthly spending ceiling (`> 0`) | `40000.00` |
| dim_payment_mode | payment_mode_id | INTEGER | Payment channel primary key | `1` to `5` |
| dim_payment_mode | payment_mode | VARCHAR(30) | Standardized payment channel name | `UPI` |
| data_quality_log | issue | VARCHAR(100) | Name of raw data quality anomaly detected | `Uncategorised or blank category label` |
| data_quality_log | rule_applied | VARCHAR(200) | One-line transformation/cleaning rule applied | `Impute blank/Uncategorised labels via description keyword rules` |
| data_quality_log | rows_affected | INTEGER | Exact count of rows modified/removed/flagged | `6` |
