"""Load the cleaned Superstore data into SQLite using upserts in one transaction.

Run from the repository folder: python load_database.py
"""
import csv
import sqlite3
from pathlib import Path

BASE = Path(__file__).parent
DB_PATH = BASE / "superstore.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY, customer_name TEXT NOT NULL, segment TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY, category TEXT NOT NULL, sub_category TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS managers (
    region TEXT PRIMARY KEY, person TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL, ship_date TEXT NOT NULL,
    ship_mode TEXT NOT NULL, customer_id TEXT NOT NULL REFERENCES customers,
    country TEXT, city TEXT, state TEXT, postal_code TEXT,
    region TEXT NOT NULL REFERENCES managers, returned TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS order_items (
    row_id INTEGER PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders,
    product_id TEXT NOT NULL REFERENCES products, product_name TEXT NOT NULL,
    sales REAL NOT NULL, quantity INTEGER NOT NULL, discount REAL NOT NULL,
    profit REAL NOT NULL);
"""

# table -> (primary key, columns); parents come before children
TABLES = {
    "customers": ("customer_id", ["customer_id", "customer_name", "segment"]),
    "products": ("product_id", ["product_id", "category", "sub_category"]),
    "managers": ("region", ["region", "person"]),
    "orders": ("order_id", ["order_id", "order_date", "ship_date", "ship_mode",
                            "customer_id", "country", "city", "state",
                            "postal_code", "region", "returned"]),
    "order_items": ("row_id", ["row_id", "order_id", "product_id", "product_name",
                               "sales", "quantity", "discount", "profit"]),
}


def read_csv(name):
    """Read a cleaned CSV, turning headers like 'Sub-Category' into 'sub_category'."""
    with open(BASE / "output" / name, newline="", encoding="utf-8") as f:
        return [{k.lower().replace(" ", "_").replace("-", "_"): v for k, v in row.items()}
                for row in csv.DictReader(f)]


def upsert(conn, table, rows):
    """Insert rows; if the primary key already exists, update that row."""
    key, cols = TABLES[table]
    updates = ", ".join(f"{c}=excluded.{c}" for c in cols if c != key)
    sql = (f"INSERT INTO {table} ({', '.join(cols)}) "
           f"VALUES ({', '.join(':' + c for c in cols)}) "
           f"ON CONFLICT({key}) DO UPDATE SET {updates}")
    conn.executemany(sql, rows)


def main():
    orders = read_csv("orders_clean.csv")
    managers = read_csv("managers_clean.csv")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    try:
        with conn:  # commits on success, rolls everything back on any error
            for table in TABLES:
                upsert(conn, table, managers if table == "managers" else orders)
        for table in TABLES:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
