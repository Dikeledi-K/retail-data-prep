"""
generate_data.py
----------------
Generates the synthetic raw datasets used in this project for a fictional
South African retailer ("Mzansi Retail Group").

The data is deliberately "dirty" so that the cleaning steps in the notebook
have real problems to solve: missing values, duplicate transactions,
inconsistent formats (dates, text casing, currency strings) and invalid values.

Outputs (written to data/raw/):
    sales_transactions.csv   - point-of-sale transactions   (CSV)
    products.xlsx            - product master / catalogue   (Excel)
    branches.json            - branch master data           (JSON)

Run from the repository root:
    python scripts/generate_data.py
"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
rng = np.random.default_rng(SEED)

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------
# 1. Branches (JSON)
# --------------------------------------------------------------------------
branches = [
    {"Branch_ID": "BR01", "Branch_Name": "Sandton City", "City": "Johannesburg", "Province": "Gauteng", "Opened": "2015-03-01"},
    {"Branch_ID": "BR02", "Branch_Name": "Menlyn Park", "City": "Pretoria", "Province": "GP", "Opened": "2016-07-15"},
    {"Branch_ID": "BR03", "Branch_Name": "V&A Waterfront", "City": "Cape Town", "Province": "Western Cape", "Opened": "2014-11-20"},
    {"Branch_ID": "BR04", "Branch_Name": "Gateway", "City": "Durban", "Province": "KZN", "Opened": "2017-02-10"},
    {"Branch_ID": "BR05", "Branch_Name": "Boardwalk", "City": "Gqeberha", "Province": "Eastern Cape", "Opened": "2018-09-05"},
    {"Branch_ID": "BR06", "Branch_Name": "Mall of the North", "City": "Polokwane", "Province": "limpopo", "Opened": "2019-04-12"},
    {"Branch_ID": "BR07", "Branch_Name": "Riverside Mall", "City": "Mbombela", "Province": "Mpumalanga", "Opened": "2020-08-01"},
    {"Branch_ID": "BR08", "Branch_Name": "Mimosa Mall", "City": "Bloemfontein", "Province": "Free State", "Opened": None},
]
with open(RAW / "branches.json", "w", encoding="utf-8") as f:
    json.dump({"company": "Mzansi Retail Group", "branches": branches}, f, indent=2)

# --------------------------------------------------------------------------
# 2. Products (Excel)
# --------------------------------------------------------------------------
products = [
    ("P001", "White Bread 700g", "Bakery", 18.99),
    ("P002", "Brown Bread 700g", "bakery", 17.49),
    ("P003", "Full Cream Milk 2L", "Dairy", 36.99),
    ("P004", "Cheddar Cheese 900g", "DAIRY", 129.99),
    ("P005", "Plain Yoghurt 1kg", "Dairy", 42.50),
    ("P006", "Maize Meal 10kg", "Groceries", 109.99),
    ("P007", "Long Grain Rice 2kg", "Groceries", 47.99),
    ("P008", "Sunflower Oil 2L", "groceries ", 79.99),
    ("P009", "White Sugar 2.5kg", "Groceries", 54.99),
    ("P010", "Rooibos Tea 80s", "Beverages", 44.99),
    ("P011", "Instant Coffee 200g", "Beverages", 99.99),
    ("P012", "Orange Juice 2L", "beverages", 39.99),
    ("P013", "Cola 2L", "Beverages", 26.99),
    ("P014", "Chicken Braai Pack 2kg", "Meat", 149.99),
    ("P015", "Beef Mince 1kg", "Meat", 119.99),
    ("P016", "Boerewors 1kg", "MEAT", 109.99),
    ("P017", "Bananas 1kg", "Fresh Produce", 24.99),
    ("P018", "Apples 1.5kg", "Fresh produce", 34.99),
    ("P019", "Potatoes 7kg", "Fresh Produce", 69.99),
    ("P020", "Laundry Powder 2kg", "Household", 89.99),
    ("P021", "Dishwashing Liquid 750ml", "Household", 32.99),
    ("P022", "Toilet Paper 18s", "household", 129.99),
    ("P023", "Toothpaste 100ml", "Personal Care", 29.99),
    ("P024", "Bath Soap 4x150g", "Personal Care", 39.99),
    ("P025", "Body Lotion 400ml", "Personal care", None),  # missing price
]
products_df = pd.DataFrame(products, columns=["Product_ID", "Product_Name", "Category", "List_Price"])
products_df["Supplier"] = rng.choice(["Tiger Brands", "Pioneer Foods", "Clover", "Unilever SA", "Local Farms Co-op"], len(products_df))
products_df.to_excel(RAW / "products.xlsx", index=False, sheet_name="Products")
price_lookup = dict(zip(products_df["Product_ID"], products_df["List_Price"]))

# --------------------------------------------------------------------------
# 3. Sales transactions (CSV) - 600 genuine transactions + injected issues
# --------------------------------------------------------------------------
N = 600
start = date(2026, 1, 1)
customers = [f"C{n:04d}" for n in range(1, 181)]
payments = ["Cash", "Card", "EFT", "SnapScan"]


def messy_date(d: date) -> str:
    """Return the date in one of three inconsistent formats."""
    style = rng.choice(["iso", "dmy", "long"], p=[0.6, 0.3, 0.1])
    if style == "iso":
        return d.strftime("%Y-%m-%d")
    if style == "dmy":
        return d.strftime("%d/%m/%Y")
    return d.strftime("%d %B %Y")


rows = []
for i in range(1, N + 1):
    d = start + timedelta(days=int(rng.integers(0, 304)))  # Jan - Oct 2026
    pid = f"P{int(rng.integers(1, 26)):03d}"
    list_price = 89.99 if pd.isna(price_lookup[pid]) else price_lookup[pid]
    # small promotional variation around list price
    unit_price = round(list_price * float(rng.choice([1.0, 1.0, 1.0, 0.9, 0.95])), 2)
    rows.append({
        "Transaction_ID": f"TXN{i:05d}",
        "Date": messy_date(d),
        "Customer_ID": random.choice(customers),
        "Branch_ID": f"BR0{int(rng.integers(1, 9))}",
        "Product_ID": pid,
        "Quantity": int(rng.choice([1, 1, 1, 2, 2, 3, 4, 5, 6])),
        "Unit_Price": unit_price,
        "Payment_Method": random.choice(payments),
    })

sales = pd.DataFrame(rows).astype({"Quantity": "object", "Unit_Price": "object"})

# --- inconsistent formats --------------------------------------------------
idx = rng.choice(sales.index, 40, replace=False)
sales.loc[idx, "Unit_Price"] = [f"R{v:.2f}" for v in sales.loc[idx, "Unit_Price"]]     # currency strings
idx = rng.choice(sales.index, 25, replace=False)
sales.loc[idx, "Unit_Price"] = [f"R {v:,.2f}".replace(".", ",") for v in sales.loc[idx, "Unit_Price"].map(lambda x: float(str(x).replace("R", "")))]  # SA comma decimal
idx = rng.choice(sales.index, 50, replace=False)
sales.loc[idx, "Payment_Method"] = sales.loc[idx, "Payment_Method"].map(lambda s: random.choice([s.lower(), s.upper(), f" {s} "]))
idx = rng.choice(sales.index, 20, replace=False)
sales.loc[idx, "Product_ID"] = sales.loc[idx, "Product_ID"].str.lower()
idx = rng.choice(sales.index, 15, replace=False)
sales.loc[idx, "Branch_ID"] = sales.loc[idx, "Branch_ID"].map(lambda s: f"{s} ")
idx = rng.choice(sales.index, 15, replace=False)
sales.loc[idx, "Quantity"] = sales.loc[idx, "Quantity"].map(lambda q: f"{q} units")

# --- missing values --------------------------------------------------------
for col, n in [("Customer_ID", 30), ("Unit_Price", 18), ("Quantity", 8), ("Payment_Method", 22), ("Date", 5)]:
    idx = rng.choice(sales.index, n, replace=False)
    sales.loc[idx, col] = np.nan

# --- invalid values --------------------------------------------------------
idx = rng.choice(sales.index, 6, replace=False)
sales.loc[idx, "Quantity"] = [-2, -1, 0, -3, 0, -1]                 # negative / zero quantity
idx = rng.choice(sales.index, 3, replace=False)
sales.loc[idx, "Quantity"] = [250, 999, 480]                         # data-entry outliers
idx = rng.choice(sales.index, 4, replace=False)
sales.loc[idx, "Unit_Price"] = [-18.99, 0, -54.99, 0]                # negative / zero price
idx = rng.choice(sales.index, 3, replace=False)
sales.loc[idx, "Date"] = ["2027-03-15", "31/12/2027", "2026-13-45"]  # future + impossible dates
idx = rng.choice(sales.index, 3, replace=False)
sales.loc[idx, "Branch_ID"] = "BR99"                                 # branch that does not exist

# --- duplicate transactions ------------------------------------------------
dupes = sales.sample(25, random_state=SEED)
sales = pd.concat([sales, dupes], ignore_index=True)
sales = sales.sample(frac=1, random_state=SEED).reset_index(drop=True)

sales.to_csv(RAW / "sales_transactions.csv", index=False)
print(f"sales_transactions.csv: {len(sales)} rows")
print(f"products.xlsx:          {len(products_df)} rows")
print(f"branches.json:          {len(branches)} rows")
