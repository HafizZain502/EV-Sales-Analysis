"""Write a small, deterministic, FICTIONAL sales table for testing the SQL.

This is not the course dataset and its numbers are not findings. Daily counts are
written out by hand so every expected value in the tests can be checked on paper.

Product 7 ("Sprint" in the course scenario) launches 2016-10-10 and has 22 days
of sales through 2016-10-31, with no sales on 2016-10-19 (a missing day).
Product 8 (a later variant) launches 2017-02-15 and has 21 days of sales.

Usage: python scripts/make_fixture.py  -> fixtures/synthetic_sales.csv
"""
import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PRODUCT_7_DAILY = [10, 12, 14, 16, 18, 20, 22,   # days 1-7   (week 1 = 112)
                   20, 18, 0, 16, 14, 12, 10,    # days 8-14  (week 2 = 90, day 10 missing)
                   9, 8, 8, 7, 7, 6, 6,          # days 15-21 (week 3 = 51)
                   5]                            # day 22 (2016-10-31, outside 3 full weeks)
PRODUCT_8_DAILY = [6, 6, 7, 7, 8, 8, 9,
                   9, 9, 10, 10, 10, 11, 11,
                   11, 12, 12, 12, 13, 13, 13]
LAUNCH = {7: date(2016, 10, 10), 8: date(2017, 2, 15)}
MODEL = {7: ("Sprint", 499.99), 8: ("Sprint Limited Edition", 699.99)}
GENDERS = ["F", "M"]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45+"]
REGIONS = ["North", "South", "East", "West"]
COLUMNS = ["customer_id", "product_id", "model", "base_price", "sales_transaction_date",
           "gender", "age_group", "region"]


def rows():
    customer_id = 1
    for product_id, daily in ((7, PRODUCT_7_DAILY), (8, PRODUCT_8_DAILY)):
        for day_index, n in enumerate(daily):
            day = LAUNCH[product_id] + timedelta(days=day_index)
            for k in range(n):
                ts = f"{day.isoformat()} {9 + k % 10:02d}:{(k * 7) % 60:02d}:00"
                yield [customer_id, product_id, MODEL[product_id][0], MODEL[product_id][1], ts,
                       GENDERS[customer_id % 2], AGE_GROUPS[customer_id % 4],
                       REGIONS[(customer_id // 2) % 4]]
                customer_id += 1


def write(path=ROOT / "fixtures" / "synthetic_sales.csv"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows(rows())
    return path


if __name__ == "__main__":
    p = write()
    print("Wrote", p.relative_to(ROOT))
