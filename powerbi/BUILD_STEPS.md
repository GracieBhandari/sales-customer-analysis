# Build the Sales & Customer report in Power BI Desktop (about 45 minutes)

> Uses the synthetic sample sales data in this repo.

## 1. Load data
**Get data > Text/CSV**: load `customers.csv`, `product_lines.csv`, `sales_reps.csv`, `invoices.csv`
from the `data` folder. Rename the queries `Customers`, `ProductLines`, `SalesReps`, `Invoices`.
Optional: replace the Invoices query with `power_query_invoices.m` to practise Merge and conditional columns.
*Alternative:* connect to the SQL database instead. Install the SQLite ODBC driver, then Get data > ODBC.
At work this would be **Get data > SQL Server**, and you could paste a query from `sql/analysis_queries.sql`
into the "SQL statement" box under Advanced options.

## 2. Date table + model
1. New table: paste `Date` from `dax_measures.dax` > Mark as date table > sort Month by Month Num.
2. Model view relationships (one-to-many, single direction):
   `Customers[CustomerID]` → `Invoices[CustomerID]`,
   `ProductLines[ProductLineID]` → `Invoices[ProductLineID]`,
   `SalesReps[RepID]` → `Invoices[RepID]`,
   `Date[Date]` → `Invoices[InvoiceDate]`.

## 3. Measures
Create a `_Measures` table (Enter data) and paste the measures from `dax_measures.dax`.

## 4. Page 1: "Executive Summary"
| Visual | Fields |
|---|---|
| Cards | Revenue, Revenue YoY %, Gross Margin %, Active Customers, Avg Invoice Value |
| Line and clustered column chart | X: Date[Year-Month], Columns: Revenue, Line: Revenue 3M Rolling Avg |
| Bar chart | Customers[Segment] by Revenue (tooltip: Segment Share %) |
| Donut or bar | ProductLines[ProductLine] by Revenue |
| Matrix | Rows: Customers[Region], Columns: Customers[Segment], Values: Revenue (same as the SQL pivot) |
| Slicers | Date[Year], Customers[Region], SalesReps[RepName] |

## 5. Page 2: "Customers"
- Table: CustomerName, Segment, Revenue, Customer Rank, Cumulative Revenue %, Days Since Last Purchase.
  Filters pane: **Top N** = 15 by Revenue.
- Combo chart for Pareto: columns = Revenue, line = Cumulative Revenue %.
- **Drill-through:** make a "Customer Detail" page, add CustomerName to the Drill-through well,
  then right-click any customer on page 2 > Drill through.

## 6. Page 3: "Product Lines"
Clustered bar: ProductLine with Gross Margin % and Target Margin %. Card: Margin vs Target (pts).

## 7. Validate
Revenue for 2025 in Power BI must equal `executive_summary.csv` (2025 row). Check one segment against
the Excel `revenue_by_segment` sheet. If all three tools agree, the model is right.

## 8. Executive-friendly touches
- Use the `Report Title` measure as a dynamic title (Format > Title > fx).
- Add **Bookmarks** for "2025 vs 2026" views, and keep colors consistent (one blue theme).
- Add a text box with 3 written insights; executives read text before charts.
