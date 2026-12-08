# Task 6: Methodology Note

**Data collection.** Three sources were used to represent the retailer's systems: point-of-sale transactions (CSV, 625 records), the product catalogue (Excel, 25 products) and branch master data (JSON, 8 branches). The data was generated with a seeded Python script, so results can be reproduced, and realistic quality problems were added on purpose.

**Exploration.** Each file was loaded with Pandas and inspected using `head()`, `tail()`, `shape`, `info()` and `describe()`. Missing values were counted per column, duplicates were checked by full row and by Transaction ID, and text values were listed to expose inconsistent formats.

**Cleaning.** IDs and payment methods were trimmed and standardised. Quantities and prices were converted from text (for example `3 units`, `R 45,50`) to numbers, and dates were parsed against three explicit formats so day and month could not be swapped. Duplicates were removed. Missing customers became `GUEST`, missing payment methods `Unknown` and missing prices the catalogue list price. Rows without a quantity or date were removed. Business rules then removed zero, negative or extreme quantities, future dates and unknown branches, and replaced zero or negative prices with the list price.

**Transformation.** Sales were merged with products and branches, and `Total_Sales` (Quantity × Unit_Price), `Month`, `Basket_Class` and `Discount_Applied` were added.

**Validation.** Automated checks confirmed there were no missing values or duplicate IDs, that all values were valid, and that `Total_Sales` was calculated correctly. Every step was recorded in a cleaning log. The final dataset of 573 records was exported to CSV.
