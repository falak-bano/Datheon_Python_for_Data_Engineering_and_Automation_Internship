# Datheon Data Engineering Internship

Python for Data Engineering & Automation Internship (Datheon, 4 weeks).

## Completed Tasks

| Task | Title | Status |
|------|-------|--------|
| 1 | Autonomous Web Scraper & Data Extractor | Done |
| 2 | Automated Data Cleaning & Schema Transformation | Done |

## Database Loader

Loads the cleaned data into SQLite with primary keys, upserts and a single transaction. Run it again and no duplicate rows are created.

```bash
python load_database.py
python verify_database.py
```

- Database: `superstore.db`

## Installation

```bash
pip install pandas requests beautifulsoup4
```

## Task 1: Web Scraper

Scrapes book data from [books.toscrape.com](https://books.toscrape.com) with pagination, retries and logging, then saves CSV and JSON.

```bash
python "web scraper/scraper.py"
```

## Task 2: Data Cleaning

Splits the orders, returns and managers tables, converts dates and numbers, removes duplicates, validates the data and writes a log.

```bash
python clean_data.py
```

- Input: `data/superstore_sales.csv`
- Results: `output/` folder (clean data and `validation_log.csv`)

## Author

Falak Bano
LinkedIn: https://www.linkedin.com/in/falak-bano
