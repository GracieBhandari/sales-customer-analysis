"""
STEP 2 - Build the SQL database and run every analysis query.

The analysis itself is SQL (sql/analysis_queries.sql). Python is only the
"runner" that loads CSVs into SQLite and saves each query result.
You can also open output/sales.db in DB Browser for SQLite and run the
queries by hand.
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT, SQL = ROOT / "data", ROOT / "output", ROOT / "sql"
OUT.mkdir(exist_ok=True)
DB = OUT / "sales.db"


def date_table(start="2025-01-01", end="2026-12-31"):
    d = pd.DataFrame({"Date": pd.date_range(start, end)})
    d["Year"] = d.Date.dt.year
    d["Quarter"] = "Q" + d.Date.dt.quarter.astype(str)
    d["MonthNum"] = d.Date.dt.month
    d["MonthName"] = d.Date.dt.strftime("%b")
    d["YearMonth"] = d.Date.dt.strftime("%Y-%m")
    d["Date"] = d.Date.dt.strftime("%Y-%m-%d")
    return d


def split_queries(text):
    out, name, buf = {}, None, []
    for line in text.splitlines():
        if line.startswith("-- @name:"):
            if name: out[name] = "\n".join(buf)
            name, buf = line.split(":", 1)[1].strip(), []
        elif name:
            buf.append(line)
    if name: out[name] = "\n".join(buf)
    return out


def main():
    if DB.exists(): DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((SQL / "schema.sql").read_text())
    for csv, table in [("customers.csv", "dim_customer"), ("product_lines.csv", "dim_product_line"),
                       ("sales_reps.csv", "dim_sales_rep"), ("invoices.csv", "fact_invoice")]:
        pd.read_csv(DATA / csv).to_sql(table, con, if_exists="append", index=False)
    date_table().to_sql("dim_date", con, if_exists="append", index=False)

    for name, q in split_queries((SQL / "analysis_queries.sql").read_text()).items():
        df = pd.read_sql_query(q, con)
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n=== {name} ===\n{df.head(10).to_string(index=False)}")
    con.close()


if __name__ == "__main__":
    main()
