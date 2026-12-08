# Task 2: Data Sources and Collection

## Data sources available to a retail company

| # | Data source | Description | Example data | Typical format |
|---|---|---|---|---|
| 1 | **Point-of-sale (POS) system** | Tills at each branch record every sale as it happens. This is the main source of transaction data. | Transaction ID, date, product, quantity, price, payment method | CSV export, database table |
| 2 | **Product master / inventory system (ERP)** | The central catalogue that defines each product and its official price, and tracks stock levels. | Product ID, name, category, list price, supplier, stock on hand | Excel, database table |
| 3 | **Branch / store master data** | Reference data describing each store, maintained by head office. | Branch ID, name, city, province, opening date | JSON (API), Excel |
| 4 | **Customer relationship management (CRM) / loyalty programme** | Customer details collected when shoppers sign up for a loyalty card. Links purchases to customers. | Customer ID, age group, location, loyalty tier, sign-up date | Database, CSV |
| 5 | **E-commerce website and mobile app** | Online orders and web analytics from the company's digital channels. | Online order ID, delivery address, website visits, basket abandonment | JSON (API), web logs |
| 6 | **Supplier and procurement records** | Purchase orders and deliveries from suppliers, used for cost and margin analysis. | Supplier ID, cost price, delivery dates, order quantities | Excel, EDI files |
| 7 | **External / open data** | Public data that adds context to internal sales. | Stats SA consumer price index, public holidays, weather, load-shedding schedules | CSV, API (JSON) |
| 8 | **Customer feedback and social media** | Unstructured opinions about products and service. | Survey scores, reviews, social media comments | Text, JSON (API) |

Sources can also be grouped as **internal vs external** (1–6 internal; 7–8 mostly external) and **structured vs unstructured** (1–7 structured; 8 unstructured).

## Datasets used in this project

The company's real systems are not available, so the datasets were **generated** with a reproducible Python script (`scripts/generate_data.py`, fixed random seed 42). Data-quality problems were built in on purpose so the cleaning process has real issues to fix.

| File | Source simulated | Format | Records | Built-in quality problems |
|---|---|---|---|---|
| `data/raw/sales_transactions.csv` | POS system | **CSV** | 625 (600 unique + 25 duplicates) | Missing values, duplicates, mixed date formats, prices stored as `R45.50` and `R 45,50`, quantities as `3 units`, inconsistent casing and spaces, negative/zero/extreme quantities, zero/negative prices, future and impossible dates, a non-existent branch ID |
| `data/raw/products.xlsx` | Product master (ERP) | **Excel** | 25 | Inconsistent category casing (`DAIRY`, `bakery`, `groceries `), one missing list price |
| `data/raw/branches.json` | Branch master data | **JSON** | 8 | Province abbreviations (`GP`, `KZN`), lower-case values, one missing opening date |

Three file formats (CSV, Excel and JSON) are used, which exceeds the minimum of two. The sales file has 625 records, which exceeds the minimum of 500. After cleaning, 573 valid records remain.
