# Project 2: Sales & Customer Performance Analysis (SQL, Excel, Power BI)

> **Note:** This is a rebuild of an earlier project, recreated with synthetic sample data. All data is fictional.
> Project scope:
> *"Queried and analyzed sales and customer records across revenue trends, customer segments,
> product lines, and monthly performance to create summary tables and executive visual reports."*
> The data is **synthetic** and themed on a business-to-business retailer
> (electronics, furniture, office supplies, appliances, software subscriptions, accessories).

## What it does
```
CSV files ──> SQLite database ──> 11 SQL analysis queries ──> summary tables ──> Excel executive workbook
(customers,   (star schema:        (trend, MoM/YoY, segment,   (CSV)            + Power BI report
 invoices...)  fact + 4 dims)       product line, top customers,                  (DAX + Power Query)
                                    RFM tiers, rep scorecard, checks)
```
SQL is the main skill here. Python is only used to run the SQL and write the Excel file.

## Report layout preview
![Report layout preview](output/report_preview.png)

*Layout preview generated from the project's query results (Python/matplotlib). The Power BI build steps and DAX measures are in the `powerbi/` folder.*

## Folder structure
```
sales-customer-analysis/
├── run_all.py
├── requirements.txt
├── scripts/
│   ├── 01_generate_sample_data.py        # synthetic customers, product lines, reps, invoices
│   ├── 02_build_database_and_analyze.py  # loads SQLite, runs every query, saves CSVs
│   └── 03_excel_report_and_preview.py    # Excel workbook (SUMIFS/XLOOKUP sheet) + preview PNG
├── sql/
│   ├── schema.sql                        # star schema with keys, CHECK constraint, indexes
│   └── analysis_queries.sql              # JOIN, GROUP BY, CASE, CTE, LAG, RANK, NTILE, running totals
├── powerbi/
│   ├── BUILD_STEPS.md                    # click-by-click report build (3 pages)
│   ├── dax_measures.dax                  # YoY, MoM, YTD, RANKX, Pareto, new customers...
│   └── power_query_invoices.m            # typing, filtering, merge, conditional column
├── tests/test_analysis.py                # 6 reconciliation tests
├── data/                                 # created by step 1
└── output/                               # sales.db, 11 CSVs, Excel workbook, preview PNG
```

## Install, run, test
```bash
pip install -r requirements.txt
python run_all.py
python -m pytest -q          # expect: 6 passed
```
Open `output/Sales_Customer_Executive_Report.xlsx` and `output/report_preview.png`.
To run SQL by hand: open `output/sales.db` in **DB Browser for SQLite** (free) > Execute SQL tab >
paste any query from `sql/analysis_queries.sql`.

## Practise: change something and re-run
- Add `AND c.Region = 'West'` in a WHERE clause and compare results.
- Change `LIMIT 15` to `LIMIT 5` in `top_customers`.
- In `customer_segmentation`, change 90 days to 60 and see how many "Champions" remain.
