"""Load a sales CSV into SQLite as table `sales`.

Works with the synthetic fixture or with your own export of the course table,
as long as it has the columns in docs/input-contract.md. Timestamps must be
ISO 8601 ('YYYY-MM-DD' or 'YYYY-MM-DD HH:MM:SS') so SQLite date() can read them.

Usage: python scripts/load_sales.py [--csv fixtures/synthetic_sales.csv] [--db build/ev_sales.sqlite]
"""
import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["customer_id", "product_id", "sales_transaction_date"]
TYPES = {"customer_id": "INTEGER", "product_id": "INTEGER", "base_price": "REAL",
         "sales_transaction_date": "TEXT"}


def load(csv_path, db_path):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            raise ValueError(f"missing required columns: {missing}")
        con.execute("DROP TABLE IF EXISTS sales")
        cols = ", ".join(f"{c} {TYPES.get(c, 'TEXT')}" for c in header)
        con.execute(f"CREATE TABLE sales ({cols})")
        con.executemany(f"INSERT INTO sales VALUES ({','.join('?' * len(header))})", reader)
    bad = con.execute("SELECT COUNT(*) FROM sales WHERE date(sales_transaction_date) IS NULL").fetchone()[0]
    if bad:
        raise ValueError(f"{bad} rows have a sales_transaction_date SQLite cannot parse")
    con.commit()
    return con


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", default=str(ROOT / "fixtures" / "synthetic_sales.csv"))
    p.add_argument("--db", default=str(ROOT / "build" / "ev_sales.sqlite"))
    a = p.parse_args()
    con = load(a.csv, a.db)
    print(con.execute("SELECT COUNT(*) FROM sales").fetchone()[0], "rows loaded into", a.db)
