// ============================================================================
// Power Query (M) Data Ingestion Scripts for FinPulse Star Schema (P12)
// Replace CleanDataFolder with your absolute path to:
//   Personal_Expense_Tracker\data\clean
// Example: "C:\Users\r6751\OneDrive\Desktop\DV-Project\Personal_Expense_Tracker\data\clean"
// ============================================================================

// --- Fact Table: fact_transactions ---
let
    Source = Csv.Document(File.Contents(CleanDataFolder & "\fact_transactions.csv"), [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"transaction_id", type text},
        {"date_key", Int64.Type},
        {"date", type date},
        {"year_month", type text},
        {"month_name", type text},
        {"type", type text},
        {"category_id", Int64.Type},
        {"category", type text},
        {"payment_mode_id", Int64.Type},
        {"payment_mode", type text},
        {"description", type text},
        {"amount", Currency.Type},
        {"is_refund", Int64.Type}
    })
in
    TypedColumns

// --- Dimension 1: dim_date (Mark as Date Table on [date]) ---
let
    Source = Csv.Document(File.Contents(CleanDataFolder & "\dim_date.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"date_key", Int64.Type},
        {"date", type date},
        {"year_month", type text},
        {"month_name", type text},
        {"year", Int64.Type},
        {"quarter", type text},
        {"month_num", Int64.Type},
        {"day_of_month", Int64.Type},
        {"day_name", type text},
        {"is_month_end", Int64.Type}
    })
in
    TypedColumns

// --- Dimension 2: dim_category ---
let
    Source = Csv.Document(File.Contents(CleanDataFolder & "\dim_category.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"category_id", Int64.Type},
        {"category", type text},
        {"category_type", type text},
        {"monthly_budget_cap", Currency.Type}
    })
in
    TypedColumns

// --- Dimension 3: dim_budget ---
let
    Source = Csv.Document(File.Contents(CleanDataFolder & "\dim_budget.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"budget_id", Int64.Type},
        {"year_month", type text},
        {"month_name", type text},
        {"budget_limit", Currency.Type}
    })
in
    TypedColumns

// --- Dimension 4: dim_payment_mode ---
let
    Source = Csv.Document(File.Contents(CleanDataFolder & "\dim_payment_mode.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"payment_mode_id", Int64.Type},
        {"payment_mode", type text}
    })
in
    TypedColumns
