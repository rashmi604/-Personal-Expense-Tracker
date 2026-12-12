// ============================================================================
// Power Query (M) Data Ingestion Scripts for FinPulse Power BI Star Schema
// Replace ProjectFolder parameter with your local path to Personal_Expense_Tracker\powerbi
// ============================================================================

// --- Query 1: cleaned_transactions (Fact Table) ---
let
    Source = Csv.Document(File.Contents(ProjectFolder & "\cleaned_transactions.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"transaction_id", type text},
        {"date", type date},
        {"year_month", type text},
        {"month_name", type text},
        {"type", type text},
        {"category", type text},
        {"description", type text},
        {"amount", Currency.Type}
    })
in
    TypedColumns

// --- Query 2: budget_targets (Month Dimension) ---
let
    Source = Csv.Document(File.Contents(ProjectFolder & "\budget_targets.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"budget_id", Int64.Type},
        {"budget_month", type text},
        {"month_name", type text},
        {"budget_limit", Currency.Type}
    })
in
    TypedColumns

// --- Query 3: category_budgets (Category Dimension) ---
let
    Source = Csv.Document(File.Contents(ProjectFolder & "\category_budgets.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"category_budget_id", Int64.Type},
        {"category", type text},
        {"monthly_limit", Currency.Type}
    })
in
    TypedColumns
