"""Run the SQLite queries in sql/sqlite/ against a `sales` table.

By default it loads fixtures/synthetic_sales.csv (fictional data) and the
course-scenario parameters: Sprint = product 7, launch 2016-10-10, window to
2016-10-31; comparison product 8. Results go to results/fixture/<name>.csv.

Usage:
  python scripts/run_queries.py
  python scripts/run_queries.py --csv path/to/your_sales.csv --out results/own
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from load_sales import load  # noqa: E402

DEFAULT_PARAMS = {"product_id": 7, "start_date": "2016-10-10", "end_date": "2016-10-31",
                  "product_a": 7, "product_b": 8, "days": 21}


def parse_blocks(text):
    parts = re.split(r"^--\s*name:\s*(\S+)\s*$", text, flags=re.M)
    return [(parts[i], parts[i + 1].strip().rstrip(";")) for i in range(1, len(parts), 2)]


def run_all(con, params=None, out_dir=None):
    params = {**DEFAULT_PARAMS, **(params or {})}
    results = {}
    for sql_file in sorted((ROOT / "sql" / "sqlite").glob("*.sql")):
        for name, sql in parse_blocks(sql_file.read_text(encoding="utf-8")):
            used = set(re.findall(r":(\w+)", re.sub(r"--[^\n]*", "", sql)))
            cur = con.execute(sql, {k: params[k] for k in used})
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            results[name] = [dict(zip(cols, r)) for r in rows]
            if out_dir is not None:
                out_dir.mkdir(parents=True, exist_ok=True)
                with open(out_dir / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh, lineterminator="\n")
                    w.writerow(cols)
                    w.writerows(rows)
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--csv", default=str(ROOT / "fixtures" / "synthetic_sales.csv"))
    p.add_argument("--db", default=str(ROOT / "build" / "ev_sales.sqlite"))
    p.add_argument("--out", default=str(ROOT / "results" / "fixture"))
    a = p.parse_args()
    con = load(a.csv, a.db)
    res = run_all(con, out_dir=Path(a.out))
    for name, rows in res.items():
        print(f"\n## {name} ({len(rows)} rows)")
        for r in rows[:25]:
            print(r)
