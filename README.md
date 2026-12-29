# Superstore Data Cleaning Pipeline

Cleans and validates `data/superstore_sales.csv` using Python and pandas.

## Run
    pip install -r requirements.txt
    python clean_data.py

## What it does
- Splits the three tables stored in one CSV (orders, regional managers, returns)
- Converts numbers (strips currency symbols and commas) and dates (to YYYY-MM-DD)
- Restores leading zeros in postal codes; missing codes stay blank
- Removes duplicate order lines (same values apart from Row ID) and duplicate returns
- Validates required fields, allowed categories, value ranges and date order

## Outputs (`output/`)
| File | Content |
|---|---|
| orders_clean.csv | Valid order lines with a Returned flag |
| returns_clean.csv | Unique returned orders |
| managers_clean.csv | Manager for each region |
| rejected_rows.csv | Rows that failed validation, with reasons |
| validation_log.csv | Count of rows affected by each step and check |

## Assumption
Two order lines that differ only in Row ID are treated as duplicates.
