-- =====================================================================
-- analysis_queries.sql - Sales & Customer Performance Analysis
-- Resume line: "Queried and analyzed sales and customer records across revenue
-- trends, customer segments, product lines, and monthly performance to create
-- summary tables and executive visual reports."
-- Each "-- @name:" block becomes one summary table (CSV + Excel sheet).
-- =====================================================================

-- @name: executive_summary
-- Year-level headline numbers. (2026 data runs through November.)
SELECT d.Year,
       COUNT(DISTINCT f.InvoiceID)                  AS Invoices,
       COUNT(DISTINCT f.CustomerID)                 AS ActiveCustomers,
       ROUND(SUM(f.Amount), 0)                      AS Revenue,
       ROUND(SUM(f.Amount - f.Cost), 0)             AS GrossProfit,
       ROUND(100.0 * SUM(f.Amount - f.Cost) / SUM(f.Amount), 1) AS GrossMarginPct,
       ROUND(SUM(f.Amount) / COUNT(DISTINCT f.InvoiceID), 0)    AS AvgInvoice
FROM fact_invoice f
JOIN dim_date d ON d.Date = f.InvoiceDate
GROUP BY d.Year
ORDER BY d.Year;

-- @name: monthly_revenue_trend
-- Monthly revenue with month-over-month and year-over-year change.
-- Uses a CTE (WITH ...) and WINDOW FUNCTIONS (LAG) - for running comparisons.
WITH monthly AS (
    SELECT d.YearMonth, d.Year, d.MonthNum, SUM(f.Amount) AS Revenue
    FROM fact_invoice f
    JOIN dim_date d ON d.Date = f.InvoiceDate
    GROUP BY d.YearMonth, d.Year, d.MonthNum
)
SELECT YearMonth,
       ROUND(Revenue, 0) AS Revenue,
       ROUND(100.0 * (Revenue - LAG(Revenue, 1) OVER (ORDER BY YearMonth))
             / LAG(Revenue, 1) OVER (ORDER BY YearMonth), 1)          AS MoM_Pct,
       ROUND(100.0 * (Revenue - LAG(Revenue, 12) OVER (ORDER BY YearMonth))
             / LAG(Revenue, 12) OVER (ORDER BY YearMonth), 1)         AS YoY_Pct,
       ROUND(SUM(Revenue) OVER (PARTITION BY Year ORDER BY YearMonth), 0) AS RevenueYTD
FROM monthly
ORDER BY YearMonth;

-- @name: revenue_by_segment
-- Which customer segments bring the most revenue and margin?
SELECT c.Segment,
       COUNT(DISTINCT c.CustomerID)                         AS Customers,
       ROUND(SUM(f.Amount), 0)                              AS Revenue,
       ROUND(100.0 * SUM(f.Amount) / (SELECT SUM(Amount) FROM fact_invoice), 1) AS ShareOfRevenuePct,
       ROUND(100.0 * SUM(f.Amount - f.Cost) / SUM(f.Amount), 1) AS GrossMarginPct,
       ROUND(SUM(f.Amount) / COUNT(DISTINCT c.CustomerID), 0)   AS RevenuePerCustomer
FROM fact_invoice f
JOIN dim_customer c ON c.CustomerID = f.CustomerID
GROUP BY c.Segment
ORDER BY Revenue DESC;

-- @name: revenue_by_product_line
-- Product line mix, actual margin vs target margin.
SELECT p.ProductLine, p.Category,
       COUNT(*)                                             AS Invoices,
       ROUND(SUM(f.Amount), 0)                              AS Revenue,
       ROUND(100.0 * SUM(f.Amount - f.Cost) / SUM(f.Amount), 1) AS ActualMarginPct,
       ROUND(100.0 * p.TargetMargin, 1)                     AS TargetMarginPct
FROM fact_invoice f
JOIN dim_product_line p ON p.ProductLineID = f.ProductLineID
GROUP BY p.ProductLine, p.Category, p.TargetMargin
ORDER BY Revenue DESC;

-- @name: product_line_by_year
-- Product line growth 2025 vs 2026 (same months only: Jan-Nov) = fair comparison.
SELECT p.ProductLine,
       ROUND(SUM(CASE WHEN d.Year = 2025 THEN f.Amount ELSE 0 END), 0) AS Rev2025_JanNov,
       ROUND(SUM(CASE WHEN d.Year = 2026 THEN f.Amount ELSE 0 END), 0) AS Rev2026_JanNov,
       ROUND(100.0 * (SUM(CASE WHEN d.Year = 2026 THEN f.Amount ELSE 0 END)
                    - SUM(CASE WHEN d.Year = 2025 THEN f.Amount ELSE 0 END))
             / NULLIF(SUM(CASE WHEN d.Year = 2025 THEN f.Amount ELSE 0 END), 0), 1) AS GrowthPct
FROM fact_invoice f
JOIN dim_product_line p ON p.ProductLineID = f.ProductLineID
JOIN dim_date d ON d.Date = f.InvoiceDate
WHERE d.MonthNum <= 11
GROUP BY p.ProductLine
ORDER BY GrowthPct DESC;

-- @name: top_customers
-- Top 15 customers with their rank and cumulative share (Pareto / 80-20 analysis).
WITH cust AS (
    SELECT c.CustomerID, c.CustomerName, c.Segment, c.Region, SUM(f.Amount) AS Revenue,
           COUNT(*) AS Invoices, MAX(f.InvoiceDate) AS LastPurchase
    FROM fact_invoice f
    JOIN dim_customer c ON c.CustomerID = f.CustomerID
    GROUP BY c.CustomerID, c.CustomerName, c.Segment, c.Region
)
SELECT RANK() OVER (ORDER BY Revenue DESC) AS Rank,
       CustomerName, Segment, Region, Invoices, LastPurchase,
       ROUND(Revenue, 0) AS Revenue,
       ROUND(100.0 * SUM(Revenue) OVER (ORDER BY Revenue DESC ROWS UNBOUNDED PRECEDING)
             / SUM(Revenue) OVER (), 1) AS CumulativeSharePct
FROM cust
ORDER BY Revenue DESC
LIMIT 15;

-- @name: customer_segmentation
-- Simple RFM-style tiers: Recency (days since last purchase), Frequency, Monetary.
-- NTILE(4) splits customers into 4 equal groups by revenue.
WITH cust AS (
    SELECT CustomerID,
           julianday('2026-11-30') - julianday(MAX(InvoiceDate)) AS DaysSinceLast,
           COUNT(*) AS Frequency,
           SUM(Amount) AS Monetary
    FROM fact_invoice
    GROUP BY CustomerID
), scored AS (
    SELECT *, NTILE(4) OVER (ORDER BY Monetary DESC) AS RevenueQuartile FROM cust
)
SELECT CASE
         WHEN RevenueQuartile = 1 AND DaysSinceLast <= 90  THEN '1 Champion'
         WHEN RevenueQuartile <= 2 AND DaysSinceLast > 120 THEN '2 At Risk (valuable, gone quiet)'
         WHEN RevenueQuartile <= 2                          THEN '3 Loyal'
         WHEN DaysSinceLast > 180                           THEN '5 Inactive'
         ELSE '4 Occasional'
       END AS CustomerTier,
       COUNT(*) AS Customers,
       ROUND(SUM(Monetary), 0) AS Revenue,
       ROUND(AVG(Frequency), 1) AS AvgInvoices,
       ROUND(AVG(DaysSinceLast), 0) AS AvgDaysSinceLast
FROM scored
GROUP BY CustomerTier
ORDER BY CustomerTier;

-- @name: new_vs_returning
-- New customers = first invoice in that month. Returning = bought before.
WITH first_buy AS (
    SELECT CustomerID, MIN(substr(InvoiceDate, 1, 7)) AS FirstMonth
    FROM fact_invoice GROUP BY CustomerID
)
SELECT substr(f.InvoiceDate, 1, 7) AS YearMonth,
       COUNT(DISTINCT CASE WHEN fb.FirstMonth = substr(f.InvoiceDate, 1, 7) THEN f.CustomerID END) AS NewCustomers,
       COUNT(DISTINCT CASE WHEN fb.FirstMonth < substr(f.InvoiceDate, 1, 7) THEN f.CustomerID END) AS ReturningCustomers
FROM fact_invoice f
JOIN first_buy fb ON fb.CustomerID = f.CustomerID
GROUP BY YearMonth
ORDER BY YearMonth;

-- @name: rep_performance
-- Sales rep scorecard by region.
SELECT r.RepName,
       COUNT(DISTINCT f.CustomerID) AS Customers,
       ROUND(SUM(f.Amount), 0) AS Revenue,
       ROUND(100.0 * SUM(f.Amount - f.Cost) / SUM(f.Amount), 1) AS GrossMarginPct,
       ROUND(100.0 * SUM(CASE WHEN f.PaymentStatus = 'Overdue' THEN f.Amount ELSE 0 END) / SUM(f.Amount), 1) AS OverduePct
FROM fact_invoice f
JOIN dim_sales_rep r ON r.RepID = f.RepID
GROUP BY r.RepName
ORDER BY Revenue DESC;

-- @name: region_segment_matrix
-- Pivot-style table: rows = Region, columns = Segment (like an Excel Pivot Table).
SELECT c.Region,
       ROUND(SUM(CASE WHEN c.Segment = 'Corporate'      THEN f.Amount ELSE 0 END), 0) AS Corporate,
       ROUND(SUM(CASE WHEN c.Segment = 'Education'  THEN f.Amount ELSE 0 END), 0) AS Education,
       ROUND(SUM(CASE WHEN c.Segment = 'Small Business' THEN f.Amount ELSE 0 END), 0) AS SmallBusiness,
       ROUND(SUM(CASE WHEN c.Segment = 'Retail Chain'   THEN f.Amount ELSE 0 END), 0) AS RetailChain,
       ROUND(SUM(CASE WHEN c.Segment = 'Wholesale'      THEN f.Amount ELSE 0 END), 0) AS Wholesale,
       ROUND(SUM(CASE WHEN c.Segment = 'Government' THEN f.Amount ELSE 0 END), 0) AS Government,
       ROUND(SUM(f.Amount), 0) AS Total
FROM fact_invoice f
JOIN dim_customer c ON c.CustomerID = f.CustomerID
GROUP BY c.Region
ORDER BY Total DESC;

-- @name: data_checks
-- Validation: every check should return 0 problems.
SELECT 'Invoices with no matching customer' AS CheckName, COUNT(*) AS Problems
FROM fact_invoice f LEFT JOIN dim_customer c ON c.CustomerID = f.CustomerID WHERE c.CustomerID IS NULL
UNION ALL
SELECT 'Invoices with no matching product line', COUNT(*)
FROM fact_invoice f LEFT JOIN dim_product_line p ON p.ProductLineID = f.ProductLineID WHERE p.ProductLineID IS NULL
UNION ALL
SELECT 'Duplicate invoice IDs', COUNT(*) - COUNT(DISTINCT InvoiceID) FROM fact_invoice
UNION ALL
SELECT 'Negative or zero amounts', COUNT(*) FROM fact_invoice WHERE Amount <= 0
UNION ALL
SELECT 'Invoice before customer start date', COUNT(*)
FROM fact_invoice f JOIN dim_customer c ON c.CustomerID = f.CustomerID WHERE f.InvoiceDate < c.CustomerSince;
