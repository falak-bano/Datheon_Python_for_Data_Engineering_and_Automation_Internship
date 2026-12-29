"""Check the loaded database. Run after load_database.py."""
import sqlite3
from pathlib import Path

CHECKS = {
    "order items loaded": "SELECT COUNT(*) FROM order_items",
    "broken foreign keys": "SELECT COUNT(*) FROM pragma_foreign_key_check",
    "integrity check": "PRAGMA integrity_check",
}
REPORTS = {
    "Sales by region": """SELECT o.region, ROUND(SUM(i.sales), 2)
        FROM orders o JOIN order_items i USING (order_id)
        GROUP BY o.region ORDER BY 2 DESC""",
    "Profit by category": """SELECT p.category, ROUND(SUM(i.profit), 2)
        FROM order_items i JOIN products p USING (product_id)
        GROUP BY p.category ORDER BY 2 DESC""",
}

conn = sqlite3.connect(Path(__file__).parent / "superstore.db")
for name, sql in CHECKS.items():
    print(f"{name}: {conn.execute(sql).fetchone()[0]}")
for name, sql in REPORTS.items():
    print(f"\n{name}")
    for label, value in conn.execute(sql):
        print(f"  {label}: {value}")
conn.close()
