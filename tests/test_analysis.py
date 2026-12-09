"""Run after run_all.py:  python -m pytest -q"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"


def q(sql):
    con = sqlite3.connect(OUT / "sales.db")
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def test_all_data_checks_pass():
    checks = pd.read_csv(OUT / "data_checks.csv")
    assert (checks["Problems"] == 0).all(), checks


def test_segment_total_equals_grand_total():
    seg = pd.read_csv(OUT / "revenue_by_segment.csv")["Revenue"].sum()
    total = q("SELECT ROUND(SUM(Amount),0) FROM fact_invoice")[0][0]
    assert abs(seg - total) <= len(pd.read_csv(OUT / "revenue_by_segment.csv"))  # rounding only


def test_yearly_summary_matches_monthly_trend():
    ex = pd.read_csv(OUT / "executive_summary.csv").set_index("Year")["Revenue"]
    mt = pd.read_csv(OUT / "monthly_revenue_trend.csv")
    mt["Year"] = mt["YearMonth"].str[:4].astype(int)
    by_year = mt.groupby("Year")["Revenue"].sum()
    for y in ex.index:
        assert abs(ex[y] - by_year[y]) < 15


def test_pareto_is_increasing_and_ranked():
    tc = pd.read_csv(OUT / "top_customers.csv")
    assert tc["CumulativeSharePct"].is_monotonic_increasing
    assert tc["Revenue"].is_monotonic_decreasing


def test_ytd_resets_each_year():
    mt = pd.read_csv(OUT / "monthly_revenue_trend.csv").set_index("YearMonth")
    assert mt.loc["2026-01", "RevenueYTD"] == mt.loc["2026-01", "Revenue"]


def test_region_pivot_total_matches():
    m = pd.read_csv(OUT / "region_segment_matrix.csv")
    segs = ["Corporate", "Education", "SmallBusiness", "RetailChain", "Wholesale", "Government"]
    assert (abs(m[segs].sum(axis=1) - m["Total"]) <= 6).all()
