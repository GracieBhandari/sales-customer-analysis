// =====================================================================
// Power Query (M) - Invoices query   
// Home > Transform data > New Source > Blank Query > Advanced Editor > paste.
// Shows: typing, a MERGE (= SQL join), a custom column, and a conditional column.
// Create the Customers and ProductLines queries first (Get data > Text/CSV).
// =====================================================================
let
    Folder = "C:\Projects\sales-customer-analysis\data\",
    Source = Csv.Document(File.Contents(Folder & "invoices.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"InvoiceDate", type date}, {"Amount", Currency.Type}, {"Cost", Currency.Type}}),

    // Remove rows that would break totals (blank IDs or non-positive amounts)
    Filtered = Table.SelectRows(Typed, each [InvoiceID] <> "" and [Amount] > 0),
    NoDupes = Table.Distinct(Filtered, {"InvoiceID"}),

    // Custom column: profit per invoice
    AddProfit = Table.AddColumn(NoDupes, "GrossProfit", each [Amount] - [Cost], Currency.Type),

    // Conditional column: invoice size band
    AddBand = Table.AddColumn(AddProfit, "SizeBand", each
        if [Amount] >= 20000 then "Large (20K+)"
        else if [Amount] >= 5000 then "Medium (5K-20K)"
        else "Small (<5K)", type text),

    // MERGE example (Home > Merge Queries): bring ProductLine name in, like a LEFT JOIN.
    // In a proper star schema you would NOT need this (the relationship does it);
    // it is here so you can practise Merge.
    Merged = Table.NestedJoin(AddBand, {"ProductLineID"}, ProductLines, {"ProductLineID"}, "PL", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "PL", {"Category"}, {"ProductCategory"})
in
    Expanded
