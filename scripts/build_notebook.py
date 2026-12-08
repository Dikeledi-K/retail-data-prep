"""Builds notebooks/retail_data_preparation.ipynb (run once; the notebook is the deliverable)."""
from pathlib import Path
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Practical Project 1: Python Data Preparation and Data Sources
**Company:** Mzansi Retail Group (fictional South African retailer, 8 branches)
**Role:** Junior Data Analyst / Data Engineer
**Goal:** Collect, explore, clean and prepare sales data so it can be trusted for analysis and decision-making.

| Section | Project task |
|---|---|
| 1 | Setup and data import (Task 2 and Task 3) |
| 2 | Python basics: variables, functions, conditionals (Task 3) |
| 3 | Data exploration (Task 3) |
| 4 | Data cleaning and preparation (Task 4) |
| 5 | Combining datasets, Total_Sales, validation and export (Task 4) |
| 6 | KPI calculations (Task 5) |
""")

md("## 1. Setup: import libraries and datasets")
code("""
import json
from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 140)

# Folder locations: find the project folder that contains data/raw,
# whether the notebook is run from the project root or from /notebooks
def find_project_root(start=Path.cwd()):
    for folder in [start, *start.parents]:
        if (folder / "data" / "raw").is_dir():
            return folder
    raise FileNotFoundError(
        "Could not find the data/raw folder. Open this notebook from inside the "
        "retail-data-prep project folder (clone or download the GitHub repository)."
    )

BASE_DIR = find_project_root()
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "cleaned"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

print("pandas version:", pd.__version__)
print("Raw files:", sorted(p.name for p in RAW_DIR.iterdir()))
""")
code("""
# Source 1: point-of-sale transactions (CSV)
sales_raw = pd.read_csv(RAW_DIR / "sales_transactions.csv", dtype=str)

# Source 2: product master / catalogue (Excel)
products_raw = pd.read_excel(RAW_DIR / "products.xlsx", sheet_name="Products")

# Source 3: branch master data (JSON, nested under the "branches" key)
with open(RAW_DIR / "branches.json", encoding="utf-8") as f:
    branches_raw = pd.json_normalize(json.load(f)["branches"])

# Keep untouched copies so before/after comparisons are possible
sales = sales_raw.copy()
products = products_raw.copy()
branches = branches_raw.copy()

print(f"Sales: {sales.shape} | Products: {products.shape} | Branches: {branches.shape}")
""")

md("""
## 2. Python basics: variables, functions and conditional statements
The business rules used later in cleaning are stored as **variables**, reusable logic is written as **functions**, and decisions are made with **if / elif / else** statements.
""")
code("""
# --- Variables: business rules -------------------------------------------
company_name = "Mzansi Retail Group"          # string
number_of_branches = len(branches)             # integer
max_valid_quantity = 50                        # integer: largest believable quantity per line
extraction_date = pd.Timestamp("2026-12-07")   # no sale can be dated after the extract
vat_rate = 0.15                                # float: South African VAT
valid_payment_methods = ["Cash", "Card", "EFT", "SnapScan"]   # list

print(f"{company_name} has {number_of_branches} branches.")
print(f"Max quantity per line: {max_valid_quantity}, VAT: {vat_rate:.0%}")
""")
code("""
# --- Functions with conditional statements --------------------------------
def clean_price(value):
    \"\"\"Convert price text like 'R45.50', 'R 45,50' or '45.5' to a float. Returns NaN if empty.\"\"\"
    if pd.isna(value):
        return np.nan
    text = str(value).replace("R", "").replace(" ", "").strip()
    if "," in text and "." not in text:      # South African decimal comma, e.g. 45,50
        text = text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return np.nan


def classify_basket(total):
    \"\"\"Label a transaction by value (used to demonstrate if/elif/else).\"\"\"
    if total >= 500:
        return "High value"
    elif total >= 100:
        return "Medium value"
    else:
        return "Low value"


def check_quantity(qty):
    \"\"\"Return a validation message for a quantity.\"\"\"
    if pd.isna(qty):
        return "Missing"
    elif qty <= 0:
        return "Invalid: zero or negative"
    elif qty > max_valid_quantity:
        return "Invalid: unrealistically large"
    else:
        return "Valid"


# Quick tests of the functions
for test in ["R45.50", "R 129,99", "36.99", None]:
    print(f"clean_price({test!r:>10}) -> {clean_price(test)}")
for amount in [650, 250, 40]:
    print(f"classify_basket({amount}) -> {classify_basket(amount)}")
for q in [3, -2, 999, np.nan]:
    print(f"check_quantity({q}) -> {check_quantity(q)}")
""")

md("## 3. Data exploration\n### 3.1 First and last five records")
code("sales.head()")
code("sales.tail()")
code("products.head()")
code("branches.head()")

md("### 3.2 Number of rows and columns")
code("""
for name, df in {"Sales": sales, "Products": products, "Branches": branches}.items():
    rows, cols = df.shape
    print(f"{name:<9} rows: {rows:>4}  columns: {cols}")
""")

md("### 3.3 Data types and summary statistics")
code("sales.info()")
code("products.dtypes")
code("sales.describe(include='all').T")
code("products.describe()")
md("""
**Observation:** `Quantity` and `Unit_Price` are stored as text, not numbers, because some values contain words or currency symbols (e.g. `3 units`, `R45.50`, `R 129,99`). `Date` is also text with mixed formats. These must be converted before any calculations.
""")
code("""
# Evidence of inconsistent formats
print("Sample Unit_Price values with text:", sales.loc[sales["Unit_Price"].str.contains("R", na=False), "Unit_Price"].head(5).tolist())
print("Sample Quantity values with text:", sales.loc[sales["Quantity"].str.contains("[a-z]", na=False), "Quantity"].head(3).tolist())
print("Payment_Method spellings:", sorted(sales["Payment_Method"].dropna().unique()))
print("Product category spellings:", sorted(products["Category"].unique()))
print("Province spellings:", branches["Province"].tolist())
print("Date format examples:", sales["Date"].dropna().drop_duplicates().sample(6, random_state=1).tolist())
""")

md("### 3.4 Missing values")
code("""
missing = pd.DataFrame({
    "missing_count": sales.isna().sum(),
    "missing_pct": (sales.isna().mean() * 100).round(2),
})
missing[missing["missing_count"] > 0]
""")
code("""
print("Missing values in products:\\n", products.isna().sum()[lambda s: s > 0])
print("\\nMissing values in branches:\\n", branches.isna().sum()[lambda s: s > 0])
""")

md("### 3.5 Duplicate records")
code("""
exact_dupes = sales.duplicated().sum()
id_dupes = sales["Transaction_ID"].duplicated().sum()
print(f"Exact duplicate rows:          {exact_dupes}")
print(f"Duplicate Transaction_IDs:     {id_dupes}")

# Show one duplicated transaction as evidence
example_id = sales.loc[sales["Transaction_ID"].duplicated(), "Transaction_ID"].iloc[0]
sales[sales["Transaction_ID"] == example_id]
""")

md("""
## 4. Data cleaning and preparation
A cleaning log records how many rows each step changed, which gives an audit trail for validation.
""")
code("""
cleaning_log = []

def log_step(step, description, rows_before, rows_after, values_changed=0):
    cleaning_log.append({
        "Step": step,
        "Description": description,
        "Rows_Before": rows_before,
        "Rows_After": rows_after,
        "Rows_Removed": rows_before - rows_after,
        "Values_Changed": values_changed,
    })

start_rows = len(sales)
print("Starting rows:", start_rows)
""")

md("### 4.1 Correct inconsistent formats and data types")
code("""
before = len(sales)

# Text IDs: remove stray spaces, use upper case
for col in ["Transaction_ID", "Customer_ID", "Branch_ID", "Product_ID"]:
    sales[col] = sales[col].str.strip().str.upper()

# Payment method: one spelling per method
payment_map = {m.lower(): m for m in valid_payment_methods}
sales["Payment_Method"] = sales["Payment_Method"].str.strip().str.lower().map(payment_map)

# Quantity: keep only the number ("3 units" -> 3) and convert to numeric
sales["Quantity"] = pd.to_numeric(sales["Quantity"].str.extract(r"(-?\\d+)")[0], errors="coerce")

# Unit price: remove 'R', spaces and decimal commas using the clean_price() function
price_text_count = sales["Unit_Price"].str.contains(r"R|,", na=False).sum()
sales["Unit_Price"] = sales["Unit_Price"].apply(clean_price)

# Dates: try each known format explicitly so day and month are never swapped
def parse_dates(series):
    parsed = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d %B %Y"]:
        attempt = pd.to_datetime(series, format=fmt, errors="coerce")
        parsed = parsed.fillna(attempt)
    return parsed

raw_dates = sales["Date"].copy()
sales["Date"] = parse_dates(sales["Date"])
unparseable = sales["Date"].isna() & raw_dates.notna()
print("Dates that could not be parsed (impossible dates):", raw_dates[unparseable].tolist())

# Reference data: consistent category and province names
products["Product_ID"] = products["Product_ID"].str.strip().str.upper()
products["Category"] = products["Category"].str.strip().str.title()
province_map = {"GP": "Gauteng", "KZN": "KwaZulu-Natal"}
branches["Province"] = branches["Province"].replace(province_map).str.title()
branches["Province"] = branches["Province"].str.replace("Kwazulu-Natal", "KwaZulu-Natal")
branches["Opened"] = pd.to_datetime(branches["Opened"], errors="coerce")

log_step("Format & types", "Standardised IDs, payment methods, quantities, prices (R / comma), dates, categories, provinces",
         before, len(sales), int(price_text_count))
sales.dtypes
""")
code("""
print("Payment methods now:", sales["Payment_Method"].value_counts(dropna=False).to_dict())
print("Categories now:", sorted(products["Category"].unique()))
print("Provinces now:", branches["Province"].tolist())
""")

md("### 4.2 Remove duplicate records")
code("""
before = len(sales)
sales = sales.drop_duplicates()                                   # identical rows
sales = sales.drop_duplicates(subset="Transaction_ID", keep="first")  # same transaction captured twice
log_step("Duplicates", "Removed duplicate transactions (exact rows and repeated Transaction_IDs)", before, len(sales))
print(f"Removed {before - len(sales)} duplicates; remaining duplicate IDs: {sales['Transaction_ID'].duplicated().sum()}")
""")

md("""
### 4.3 Handle missing values
| Column | Decision | Reason |
|---|---|---|
| Customer_ID | Fill with `GUEST` | Walk-in customers without a loyalty card. The sale is still real revenue. |
| Payment_Method | Fill with `Unknown` | Does not affect revenue; keep the sale. |
| Unit_Price | Fill with the product's list price | The catalogue (Excel source) is the authoritative price. |
| List_Price (product P025) | Fill with the median price actually charged for that product | Catalogue gap; actual sales give a fair estimate. |
| Quantity | Remove row | Revenue cannot be calculated without a quantity, and guessing would distort totals. |
| Date | Remove row | A sale without a date cannot be assigned to a period. |
""")
code("""
before = len(sales)

# Product catalogue gap: use the median price charged for that product
for pid in products.loc[products["List_Price"].isna(), "Product_ID"]:
    median_price = sales.loc[(sales["Product_ID"] == pid) & (sales["Unit_Price"] > 0), "Unit_Price"].median()
    products.loc[products["Product_ID"] == pid, "List_Price"] = round(median_price, 2)
    print(f"{pid} list price filled with median selling price R{median_price:.2f}")

list_price = products.set_index("Product_ID")["List_Price"]

filled = {
    "Customer_ID": int(sales["Customer_ID"].isna().sum()),
    "Payment_Method": int(sales["Payment_Method"].isna().sum()),
    "Unit_Price": int(sales["Unit_Price"].isna().sum()),
}
sales["Customer_ID"] = sales["Customer_ID"].fillna("GUEST")
sales["Payment_Method"] = sales["Payment_Method"].fillna("Unknown")
sales["Unit_Price"] = sales["Unit_Price"].fillna(sales["Product_ID"].map(list_price))

sales = sales.dropna(subset=["Quantity", "Date"])

log_step("Missing values", f"Filled {filled}; dropped rows with no Quantity or Date",
         before, len(sales), int(sum(filled.values())))
print("Values filled:", filled)
print("Rows dropped:", before - len(sales))
print("Missing values remaining:\\n", sales.isna().sum())
""")

md("""
### 4.4 Identify and handle invalid values
Business rules: quantity must be between 1 and 50; unit price must be above zero; the sale date must not be after the data extraction date; the branch must exist in the branch master data.
""")
code("""
sales["Quantity_Check"] = sales["Quantity"].apply(check_quantity)
print(sales["Quantity_Check"].value_counts())

invalid_price = sales["Unit_Price"] <= 0
future_date = sales["Date"] > extraction_date
unknown_branch = ~sales["Branch_ID"].isin(branches["Branch_ID"])
unknown_product = ~sales["Product_ID"].isin(products["Product_ID"])

print(f"\\nZero/negative prices:  {invalid_price.sum()}")
print(f"Future dates:          {future_date.sum()} -> {sales.loc[future_date, 'Date'].dt.date.tolist()}")
print(f"Unknown branches:      {unknown_branch.sum()} -> {sales.loc[unknown_branch, 'Branch_ID'].unique().tolist()}")
print(f"Unknown products:      {unknown_product.sum()}")
""")
code("""
before = len(sales)

# Prices: a price of zero or below is a capture error, so replace it with the list price
sales.loc[invalid_price, "Unit_Price"] = sales.loc[invalid_price, "Product_ID"].map(list_price)

# Rows that cannot be trusted are removed
invalid_rows = (sales["Quantity_Check"] != "Valid") | future_date | unknown_branch | unknown_product
rejected = sales[invalid_rows].copy()
sales = sales[~invalid_rows].drop(columns="Quantity_Check")

log_step("Invalid values", "Replaced zero/negative prices with list price; removed invalid quantities, future dates, unknown branches",
         before, len(sales), int(invalid_price.sum()))
print(f"Prices corrected: {invalid_price.sum()}, rows removed: {before - len(sales)}")
rejected[["Transaction_ID", "Date", "Branch_ID", "Quantity", "Quantity_Check"]]
""")

md("## 5. Combine datasets, create Total_Sales, validate and export\n### 5.1 Combine the CSV, Excel and JSON sources")
code("""
before = len(sales)
retail = (
    sales
    .merge(products, on="Product_ID", how="left", validate="many_to_one")
    .merge(branches, on="Branch_ID", how="left", validate="many_to_one")
)
log_step("Combine sources", "Joined sales (CSV) to products (Excel) and branches (JSON)", before, len(retail))
print("Rows after merge:", len(retail), "| columns:", retail.shape[1])
print("Rows with no product or branch match:", retail[["Product_Name", "Branch_Name"]].isna().any(axis=1).sum())
""")

md("### 5.2 Calculated columns: Total_Sales and supporting fields")
code("""
retail["Quantity"] = retail["Quantity"].astype(int)
retail["Unit_Price"] = retail["Unit_Price"].round(2)
retail["Total_Sales"] = (retail["Quantity"] * retail["Unit_Price"]).round(2)

# Extra fields that make later analysis easier
retail["Month"] = retail["Date"].dt.to_period("M").astype(str)
retail["Basket_Class"] = retail["Total_Sales"].apply(classify_basket)
retail["Discount_Applied"] = np.where(retail["Unit_Price"] < retail["List_Price"], "Yes", "No")

column_order = ["Transaction_ID", "Date", "Month", "Customer_ID", "Branch_ID", "Branch_Name", "City", "Province",
                "Product_ID", "Product_Name", "Category", "Supplier", "Quantity", "Unit_Price", "List_Price",
                "Discount_Applied", "Total_Sales", "Basket_Class", "Payment_Method"]
retail = retail[column_order].sort_values(["Date", "Transaction_ID"]).reset_index(drop=True)
retail.head()
""")

md("### 5.3 Validation checks\nEach check must pass before the data is released. A failed `assert` stops the notebook.")
code("""
checks = {
    "No missing values": retail.isna().sum().sum() == 0,
    "No duplicate Transaction_IDs": retail["Transaction_ID"].is_unique,
    "Quantity between 1 and 50": retail["Quantity"].between(1, max_valid_quantity).all(),
    "Unit_Price above zero": (retail["Unit_Price"] > 0).all(),
    "No future dates": (retail["Date"] <= extraction_date).all(),
    "Total_Sales = Quantity x Unit_Price": np.allclose(retail["Total_Sales"], retail["Quantity"] * retail["Unit_Price"], atol=0.01),
    "Payment methods valid": retail["Payment_Method"].isin(valid_payment_methods + ["Unknown"]).all(),
    "At least 500 records": len(retail) >= 500,
}
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}  {name}")
assert all(checks.values()), "Validation failed"
""")
code("retail.info()")

md("### 5.4 Cleaning summary and export")
code("""
log_df = pd.DataFrame(cleaning_log)
log_df
""")
code("""
retail.to_csv(CLEAN_DIR / "retail_sales_cleaned.csv", index=False, date_format="%Y-%m-%d")
log_df.to_csv(CLEAN_DIR / "cleaning_log.csv", index=False)
rejected.to_csv(CLEAN_DIR / "rejected_records.csv", index=False, date_format="%Y-%m-%d")

print(f"Raw records:      {start_rows}")
print(f"Clean records:    {len(retail)}")
print(f"Records removed:  {start_rows - len(retail)} ({(start_rows - len(retail)) / start_rows:.1%})")
print("Exported:", sorted(p.name for p in CLEAN_DIR.iterdir()))
""")

md("## 6. Business KPIs (calculated from the cleaned data)\nDefinitions are in `docs/kpi_dictionary.md`.")
code("""
total_revenue = retail["Total_Sales"].sum()
total_transactions = retail["Transaction_ID"].nunique()
known_customers = retail.loc[retail["Customer_ID"] != "GUEST", "Customer_ID"]
total_customers = known_customers.nunique()
avg_transaction_value = total_revenue / total_transactions
units_sold = retail["Quantity"].sum()
avg_units_per_txn = units_sold / total_transactions
discount_rate = (retail["Discount_Applied"] == "Yes").mean()
guest_share = (retail["Customer_ID"] == "GUEST").mean()
data_quality_rate = len(retail) / start_rows

kpis = pd.DataFrame({
    "KPI": ["Total Revenue", "Total Transactions", "Total Customers", "Average Transaction Value",
            "Units Sold", "Average Units per Transaction", "Discounted Sales Rate",
            "Guest Transaction Share", "Data Quality Rate"],
    "Value": [f"R{total_revenue:,.2f}", f"{total_transactions:,}", f"{total_customers:,}",
              f"R{avg_transaction_value:,.2f}", f"{units_sold:,}", f"{avg_units_per_txn:.2f}",
              f"{discount_rate:.1%}", f"{guest_share:.1%}", f"{data_quality_rate:.1%}"],
})
kpis
""")
code("""
by_branch = (retail.groupby(["Branch_Name", "Province"])
             .agg(Revenue=("Total_Sales", "sum"), Transactions=("Transaction_ID", "nunique"), Units=("Quantity", "sum"))
             .assign(Avg_Transaction_Value=lambda d: (d["Revenue"] / d["Transactions"]).round(2))
             .sort_values("Revenue", ascending=False))
by_branch["Revenue"] = by_branch["Revenue"].round(2)
by_branch
""")
code("""
by_category = (retail.groupby("Category")
               .agg(Revenue=("Total_Sales", "sum"), Units=("Quantity", "sum"))
               .assign(Revenue_Share=lambda d: (d["Revenue"] / d["Revenue"].sum() * 100).round(1))
               .sort_values("Revenue", ascending=False))
by_category["Revenue"] = by_category["Revenue"].round(2)
by_category
""")
code("""
kpis.to_csv(CLEAN_DIR / "kpi_summary.csv", index=False)

# Final conditional check: flag the weakest branch for management attention
lowest = by_branch["Revenue"].idxmin()[0]
share = by_branch["Revenue"].min() / total_revenue
if share < 0.10:
    print(f"Attention: {lowest} contributes only {share:.1%} of revenue.")
else:
    print(f"All branches contribute at least 10% of revenue (lowest: {lowest}, {share:.1%}).")
""")
md("""
## Conclusion
The three raw sources were explored, cleaned, validated and combined into one analysis-ready table (`data/cleaned/retail_sales_cleaned.csv`). Every validation check passed, and each change is recorded in `cleaning_log.csv`. Rows that were removed are kept in `rejected_records.csv` so the business can follow up on them at source.
""")

nb["cells"] = cells
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = Path(__file__).resolve().parents[1] / "notebooks" / "retail_data_preparation.ipynb"
out.parent.mkdir(exist_ok=True)
nbf.write(nb, out)
print("Wrote", out)
