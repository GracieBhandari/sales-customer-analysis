"""
STEP 3 - Executive Excel workbook + report preview image.

Excel part: every SQL summary table becomes a formatted sheet, plus a sheet
built with Excel formulas (SUMIFS + XLOOKUP-style lookups) and a note on how to
build the same view as a Pivot Table.
Preview PNG: a mock-up of the Power BI executive page (real one: powerbi/BUILD_STEPS.md).
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
OUT, DATA = ROOT / "output", ROOT / "data"
TABLES = ["executive_summary", "monthly_revenue_trend", "revenue_by_segment", "revenue_by_product_line",
          "product_line_by_year", "top_customers", "customer_segmentation", "new_vs_returning",
          "rep_performance", "region_segment_matrix", "data_checks"]


def excel():
    path = OUT / "Sales_Customer_Executive_Report.xlsx"
    inv = pd.read_csv(DATA / "invoices.csv")
    cust = pd.read_csv(DATA / "customers.csv")
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for t in TABLES:
            pd.read_csv(OUT / f"{t}.csv").to_excel(xw, sheet_name=t[:31], index=False)
        inv.to_excel(xw, sheet_name="invoices_data", index=False)
        cust.to_excel(xw, sheet_name="customers_data", index=False)

    wb = load_workbook(path)
    blue = PatternFill("solid", fgColor="1F4E79")
    for ws in wb.worksheets:                       # bold white headers + wider columns
        for cell in ws[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), blue
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = 18

    ws = wb.create_sheet("excel_formulas", 0)
    n = len(inv) + 1
    ws["A1"] = "Revenue by customer using SUMIFS, COUNTIFS and XLOOKUP (live Excel formulas)"
    ws["A1"].font = Font(bold=True, size=12)
    for c, h in enumerate(["CustomerID", "Customer Name (XLOOKUP)", "Segment (XLOOKUP)",
                           "Revenue (SUMIFS)", "Invoices (COUNTIFS)", "Avg Invoice"], 1):
        cell = ws.cell(row=3, column=c, value=h); cell.font, cell.fill = Font(bold=True, color="FFFFFF"), blue
    m = len(cust) + 1
    for r, cid in enumerate(cust["CustomerID"], 4):
        ws.cell(row=r, column=1, value=cid)
        ws.cell(row=r, column=2, value=f'=XLOOKUP(A{r},customers_data!$A$2:$A${m},customers_data!$B$2:$B${m},"Not found")')
        ws.cell(row=r, column=3, value=f'=XLOOKUP(A{r},customers_data!$A$2:$A${m},customers_data!$C$2:$C${m},"Not found")')
        ws.cell(row=r, column=4, value=f'=SUMIFS(invoices_data!$F$2:$F${n},invoices_data!$C$2:$C${n},A{r})').number_format = "$#,##0"
        ws.cell(row=r, column=5, value=f'=COUNTIFS(invoices_data!$C$2:$C${n},A{r})')
        ws.cell(row=r, column=6, value=f'=IFERROR(D{r}/E{r},0)').number_format = "$#,##0"
    for col, w in zip("ABCDEF", [12, 30, 16, 16, 16, 14]):
        ws.column_dimensions[col].width = w
    ws["H3"] = "Pivot Table practice:"
    ws["H3"].font = Font(bold=True)
    ws["H4"] = "Select invoices_data > Insert > PivotTable > Rows: CustomerID, Values: Sum of Amount."
    ws["H5"] = "Then compare its totals with column D here. They must match (that's validation)."
    ws["H6"] = "Note: XLOOKUP needs Excel 2021/365. In older Excel use VLOOKUP(A4,customers_data!A:C,2,FALSE)."
    wb.save(path)
    print("Excel:", path)


def preview():
    ex = pd.read_csv(OUT / "executive_summary.csv")
    mt = pd.read_csv(OUT / "monthly_revenue_trend.csv")
    sg = pd.read_csv(OUT / "revenue_by_segment.csv")
    pl = pd.read_csv(OUT / "revenue_by_product_line.csv")
    tc = pd.read_csv(OUT / "top_customers.csv").head(10)
    y26 = ex[ex.Year == 2026].iloc[0]; y25 = ex[ex.Year == 2025].iloc[0]

    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.suptitle("Sales & Customer Performance (preview mock-up, sample data)", fontsize=16, weight="bold", x=0.02, ha="left")
    cards = [("Revenue 2026 YTD", f"${y26.Revenue/1e6:.2f}M"), ("Revenue 2025", f"${y25.Revenue/1e6:.2f}M"),
             ("Gross Margin 2026", f"{y26.GrossMarginPct}%"), ("Active Customers 2026", f"{int(y26.ActiveCustomers)}"),
             ("Avg Invoice 2026", f"${y26.AvgInvoice:,.0f}")]
    for i, (lab, val) in enumerate(cards):
        ax = fig.add_axes([0.02 + i * 0.196, 0.80, 0.18, 0.10]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#EEF3F8", transform=ax.transAxes))
        ax.text(0.5, 0.62, val, ha="center", fontsize=20, weight="bold", color="#1F4E79")
        ax.text(0.5, 0.2, lab, ha="center", fontsize=11, color="#444")

    ax = fig.add_axes([0.05, 0.43, 0.55, 0.30])
    ax.bar(mt.YearMonth, mt.Revenue / 1e3, color=["#9DC3E6" if m.startswith("2025") else "#1F4E79" for m in mt.YearMonth])
    ax.set_title("Monthly revenue ($K): light = 2025, dark = 2026", loc="left")
    ax.tick_params(axis="x", rotation=60, labelsize=8); ax.spines[["top", "right"]].set_visible(False)

    ax = fig.add_axes([0.68, 0.43, 0.29, 0.30])
    ax.barh(sg.Segment[::-1], sg.Revenue[::-1] / 1e6, color="#2E75B6")
    ax.set_title("Revenue by customer segment ($M)", loc="left"); ax.spines[["top", "right"]].set_visible(False)

    ax = fig.add_axes([0.15, 0.06, 0.32, 0.27])
    ax.barh(pl.ProductLine[::-1], pl.Revenue[::-1] / 1e6, color="#5B9BD5")
    ax.set_title("Revenue by product line ($M)", loc="left"); ax.spines[["top", "right"]].set_visible(False)

    ax = fig.add_axes([0.56, 0.06, 0.37, 0.27])
    ax.bar(range(1, 11), tc.Revenue / 1e3, color="#2E75B6")
    ax2 = ax.twinx(); ax2.plot(range(1, 11), tc.CumulativeSharePct, color="#C55A11", marker="o")
    ax2.set_ylim(0, 100); ax2.set_ylabel("Cumulative % of revenue")
    ax.set_title("Top 10 customers ($K) + cumulative share (Pareto)", loc="left")
    ax.set_xticks(range(1, 11)); ax.spines[["top"]].set_visible(False)
    fig.savefig(OUT / "report_preview.png", dpi=110)
    print("Preview:", OUT / "report_preview.png")


if __name__ == "__main__":
    excel(); preview()
