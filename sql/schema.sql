-- =====================================================================
-- schema.sql - Sales & Customer star schema
--
--      dim_customer   dim_product_line   dim_sales_rep
--              \            |             /
--                     fact_invoice  ---- dim_date
-- =====================================================================
DROP TABLE IF EXISTS fact_invoice;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product_line;
DROP TABLE IF EXISTS dim_sales_rep;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_customer (
    CustomerID TEXT PRIMARY KEY, CustomerName TEXT NOT NULL, Segment TEXT,
    Region TEXT, AccountTier TEXT, CustomerSince TEXT, RepID TEXT
);
CREATE TABLE dim_product_line (
    ProductLineID TEXT PRIMARY KEY, ProductLine TEXT NOT NULL, Category TEXT, TargetMargin REAL
);
CREATE TABLE dim_sales_rep (RepID TEXT PRIMARY KEY, RepName TEXT NOT NULL);
CREATE TABLE dim_date (
    Date TEXT PRIMARY KEY, Year INTEGER, Quarter TEXT, MonthNum INTEGER, MonthName TEXT, YearMonth TEXT
);
CREATE TABLE fact_invoice (
    InvoiceID     TEXT PRIMARY KEY,
    InvoiceDate   TEXT REFERENCES dim_date(Date),
    CustomerID    TEXT REFERENCES dim_customer(CustomerID),
    ProductLineID TEXT REFERENCES dim_product_line(ProductLineID),
    RepID         TEXT REFERENCES dim_sales_rep(RepID),
    Amount        REAL CHECK (Amount >= 0),
    Cost          REAL,
    PaymentStatus TEXT
);
CREATE INDEX ix_invoice_date ON fact_invoice(InvoiceDate);      -- speeds up date filters
CREATE INDEX ix_invoice_cust ON fact_invoice(CustomerID);
