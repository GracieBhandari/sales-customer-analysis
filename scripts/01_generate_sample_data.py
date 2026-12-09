"""
STEP 1 - Generate SAMPLE sales & customer data (SAMPLE DATA).

Themed on a business-to-business retailer: customers (companies, schools, agencies)
buy electronics, furniture, office supplies, appliances, software subscriptions and accessories.
This is synthetic data, not any company's real records.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)
DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(parents=True, exist_ok=True)

REGIONS = ["West", "East", "Central", "South"]
SEGMENTS = {"Corporate": 1.6, "Education": 1.1, "Small Business": 0.7, "Retail Chain": 1.0,
            "Wholesale": 1.3, "Government": 1.2}   # relative spend
PRODUCT_LINES = [  # id, name, category, avg invoice, margin
    ("P1", "Software Subscriptions", "Recurring", 2400, 0.55),
    ("P2", "Office Supplies", "Consumables", 500, 0.35),
    ("P3", "Office Furniture", "Durables", 6000, 0.30),
    ("P4", "Electronics", "Durables", 3500, 0.22),
    ("P5", "Appliances", "Durables", 4000, 0.25),
    ("P6", "Accessories", "Consumables", 300, 0.40),
]
REPS = [("R1", "Jordan Lee"), ("R2", "Casey Morgan"), ("R3", "Taylor Reed"), ("R4", "Riley Shah")]
A = ["Pacific", "Harbor", "Summit", "Coastal", "Orange", "Valley", "Metro", "Golden", "Bayview", "Canyon"]
B = {"Corporate": ["Group", "Holdings", "Corporation"],
     "Education": ["School District", "College", "Academy"],
     "Small Business": ["Studio", "Consulting", "Design Co"],
     "Retail Chain": ["Stores", "Outlets", "Market"],
     "Wholesale": ["Distributors", "Wholesale", "Trading Co"],
     "Government": ["Civic Center", "County Offices", "City Hall"]}


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"  wrote {name}: {len(rows)} rows")


def main():
    write("product_lines.csv", ["ProductLineID", "ProductLine", "Category", "TargetMargin"],
          [[p[0], p[1], p[2], p[4]] for p in PRODUCT_LINES])
    write("sales_reps.csv", ["RepID", "RepName"], [list(r) for r in REPS])

    customers = []
    for i in range(1, 121):
        seg = random.choice(list(SEGMENTS))
        first = date(2025, 1, 1) + timedelta(days=random.randint(-900, 600))
        customers.append([f"CU{i:04d}", f"{random.choice(A)} {random.choice(B[seg])} {i:03d}", seg,
                          random.choice(REGIONS), random.choice(["Key Account", "Standard"]) if random.random() < 0.3 else "Standard",
                          first.isoformat(), random.choice(REPS)[0]])
    write("customers.csv", ["CustomerID", "CustomerName", "Segment", "Region", "AccountTier",
                            "CustomerSince", "RepID"], customers)

    invoices, n = [], 0
    # a few big customers buy a lot (realistic 80/20 pattern)
    weights = [random.paretovariate(2.2) * SEGMENTS[c[2]] * (3 if c[4] == "Key Account" else 1) for c in customers]
    for day in range((date(2026, 11, 30) - date(2025, 1, 1)).days + 1):
        d = date(2025, 1, 1) + timedelta(days=day)
        if d.weekday() >= 5:
            continue
        growth = 1.0 + 0.12 * (d.year - 2025)                          # ~12% more business in 2026
        season = 1.35 if d.month in (10, 11, 12) else 1.0             # Q4 holiday peak
        for _ in range(random.choices([5, 6, 7, 8], [2, 4, 3, 1])[0]):
            if random.random() > 0.8 * growth * season / 1.35:
                continue
            c = random.choices(customers, weights)[0]
            if date.fromisoformat(c[5]) > d:
                continue                                                # not a customer yet
            p = random.choices(PRODUCT_LINES, [15, 30, 10, 25, 10, 10])[0]
            amount = round(max(150, random.gauss(p[3], p[3] * 0.3)), 2)
            cost = round(amount * (1 - p[4] + random.uniform(-0.06, 0.06)), 2)
            n += 1
            invoices.append([f"INV{n:06d}", d.isoformat(), c[0], p[0], c[6], amount, cost,
                             random.choices(["Paid", "Open", "Overdue"], [85, 10, 5])[0]])
    write("invoices.csv", ["InvoiceID", "InvoiceDate", "CustomerID", "ProductLineID", "RepID",
                           "Amount", "Cost", "PaymentStatus"], invoices)


if __name__ == "__main__":
    print("Generating sample sales data...")
    main()
