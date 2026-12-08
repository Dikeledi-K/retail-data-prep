# Retail Data Preparation and Data Sources (Practical Project 1)

**Stream:** DEMAND 2  |  **Assessment:** Individual practical project  |  **Tools:** Python, Pandas, Jupyter Notebook, GitHub

## Project overview
Mzansi Retail Group, a fictional retailer with eight branches across South Africa, has sales data with missing values, duplicate transactions, inconsistent formats and invalid records. This project collects data from three sources (CSV, Excel and JSON), explores it, cleans and validates it, and combines it into a single analysis-ready dataset with defined business KPIs.

## Results at a glance
| Measure | Value |
|---|---|
| Raw sales records | 625 |
| Duplicates removed | 25 |
| Rows removed (missing or invalid) | 27 |
| Values corrected or filled | 136 |
| **Clean records** | **573** |
| Validation checks passed | 8 of 8 |
| Total Revenue (Jan–Oct 2026) | R103,872.75 |
| Average Transaction Value | R181.28 |

## Repository structure
```
retail-data-prep/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                              # original datasets (unchanged)
│   │   ├── sales_transactions.csv        # POS transactions (CSV, 625 rows)
│   │   ├── products.xlsx                 # product catalogue (Excel, 25 rows)
│   │   └── branches.json                 # branch master data (JSON, 8 rows)
│   └── cleaned/
│       ├── retail_sales_cleaned.csv      # final cleaned dataset (573 rows, 19 columns)
│       ├── cleaning_log.csv              # audit trail of each cleaning step
│       ├── rejected_records.csv          # invalid rows removed, for follow-up
│       └── kpi_summary.csv               # calculated KPI values
├── notebooks/
│   └── retail_data_preparation.ipynb     # main notebook, saved with outputs
├── docs/
│   ├── business_problem_statement.md     # Task 1
│   ├── data_sources.md                   # Task 2
│   ├── kpi_dictionary.md                 # Task 5
│   ├── methodology.md                    # Task 6
│   └── notebook_execution_evidence.html  # executed notebook as HTML (execution evidence)
└── scripts/
    ├── generate_data.py                  # creates the raw datasets (seed 42)
    └── build_notebook.py                 # builds the notebook file
```

## How the project tasks are covered
| Task | Marks | Where |
|---|---|---|
| 1. Business problem statement | 5 | [`docs/business_problem_statement.md`](docs/business_problem_statement.md) |
| 2. Data sources and collection | 5 | [`docs/data_sources.md`](docs/data_sources.md), `data/raw/`, `scripts/generate_data.py` |
| 3. Python data exploration | 10 | Notebook sections 1–3 |
| 4. Data cleaning and preparation | 15 | Notebook sections 4–5, `data/cleaned/` |
| 5. Business KPI dictionary | 5 | [`docs/kpi_dictionary.md`](docs/kpi_dictionary.md), notebook section 6 |
| 6. Methodology note | 5 | [`docs/methodology.md`](docs/methodology.md) |
| 7. GitHub submission | 5 | This repository |

## Data cleaning summary
| Problem found | Action taken |
|---|---|
| 25 duplicate transactions | Removed (exact rows and repeated `Transaction_ID`) |
| Prices stored as text (`R45.50`, `R 45,50`) | Converted to numbers with a `clean_price()` function |
| Quantities stored as text (`3 units`) | Number extracted and converted to integer |
| Dates in three formats | Parsed against explicit formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD Month YYYY`) |
| Inconsistent casing and spaces (IDs, payment methods, categories, provinces) | Trimmed and standardised; `GP` → Gauteng, `KZN` → KwaZulu-Natal |
| Missing Customer_ID (30) / Payment_Method (22) | Filled with `GUEST` / `Unknown` |
| Missing Unit_Price (18) | Filled with the product's catalogue list price |
| Missing Quantity or Date | Rows removed (revenue or period cannot be determined) |
| Zero or negative prices (4) | Replaced with the catalogue list price |
| Zero, negative or extreme quantities (9), future dates (2), unknown branch BR99 (3) | Rows removed and saved to `rejected_records.csv` |
| Products, sales and branches in separate files | Merged into one table on `Product_ID` and `Branch_ID` |
| No revenue column | `Total_Sales = Quantity × Unit_Price` created |

## How to run
```bash
git clone <your-repository-url>
cd retail-data-prep
pip install -r requirements.txt
jupyter notebook notebooks/retail_data_preparation.ipynb   # then Run All
```
To recreate the raw data from scratch, run `python scripts/generate_data.py` first. The notebook can also be opened in Google Colab: upload the `data/` folder, or clone the repository in a Colab cell.

## Note on the data
The datasets are synthetic and were generated for learning purposes. Company, customer and transaction details are fictional.
