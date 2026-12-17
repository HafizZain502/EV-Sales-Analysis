"""Known-answer tests for the SQLite queries, run on the fictional fixture.

Expected values are worked out by hand from the daily counts written in
scripts/make_fixture.py (product 7: 10,12,14,16,18,20,22 | 20,18,0,16,14,12,10 |
9,8,8,7,7,6,6 | 5).
"""
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from load_sales import load  # noqa: E402
from make_fixture import PRODUCT_7_DAILY, write  # noqa: E402
from run_queries import run_all  # noqa: E402


@pytest.fixture(scope="module")
def res(tmp_path_factory):
    d = tmp_path_factory.mktemp("ev")
    csv_path = write(d / "synthetic_sales.csv")
    con = load(csv_path, d / "ev.sqlite")
    return run_all(con)


def test_fixture_is_unchanged():
    # The committed fixture must match the generator, so README numbers stay valid.
    committed = (ROOT / "fixtures" / "synthetic_sales.csv").read_text()
    regenerated = write(Path(__file__).parent / "_tmp_fixture.csv").read_text()
    (Path(__file__).parent / "_tmp_fixture.csv").unlink()
    assert committed == regenerated


def test_calendar_fills_missing_day(res):
    rows = res["daily_rolling"]
    assert len(rows) == 22                       # 2016-10-10 .. 2016-10-31 inclusive
    day10 = rows[9]
    assert day10["sales_date"] == "2016-10-19"
    assert day10["num_of_sales"] == 0 and day10["no_sales_recorded"] == 1
    assert [r["num_of_sales"] for r in rows] == PRODUCT_7_DAILY


def test_rolling_window_and_partial_labels(res):
    rows = res["daily_rolling"]
    assert [r["window_status"] for r in rows[:7]] == ["partial window"] * 6 + ["full 7 days"]
    assert rows[6]["rolling_7d_sales"] == 112    # days 1-7
    assert rows[13]["rolling_7d_sales"] == 90    # days 8-14
    assert rows[20]["rolling_7d_sales"] == 51    # days 15-21
    assert rows[0]["change_vs_prev_day_pct"] is None
    assert rows[1]["change_vs_prev_day_pct"] == pytest.approx(120.0)   # 22 vs 10
    assert rows[9]["change_vs_prev_day_pct"] == pytest.approx(-10.94)  # 114 vs 128


def test_equal_windows(res):
    w = res["equal_windows"]
    assert [(r["sales"], r["window_status"]) for r in w] == [
        (112, "full"), (90, "full"), (51, "full"), (5, "partial")]
    assert w[1]["change_vs_prev_window_pct"] == pytest.approx(-19.64)  # (90-112)/112
    assert w[2]["change_vs_prev_window_pct"] == pytest.approx(-43.33)  # (51-90)/90
    assert w[3]["change_vs_prev_window_pct"] is None                    # partial window


def test_original_logic_differs_on_missing_day(res):
    orig = {r["sales_date"]: r for r in res["daily_rolling_as_written"]}
    assert "2016-10-19" not in orig               # the zero day disappears
    assert len(orig) == 21
    # On 2016-10-20 the original 7-row window covers 2016-10-13..2016-10-20 (8 days)
    assert orig["2016-10-20"]["current_period_sales"] == 16 + 18 + 20 + 22 + 20 + 18 + 16
    fixed = {r["sales_date"]: r for r in res["daily_rolling"]}
    assert fixed["2016-10-20"]["rolling_7d_sales"] == 114
    assert orig["2016-10-10"]["growth_percent"] == 0   # unknown reported as 0


def test_zero_denominator_returns_null():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE sales (customer_id INTEGER, product_id INTEGER, model TEXT, "
                "base_price REAL, sales_transaction_date TEXT, gender TEXT, age_group TEXT, region TEXT)")
    # No sales for 7 days, then one sale on day 8 -> previous window is 0.
    con.execute("INSERT INTO sales VALUES (1, 7, 'Sprint', 499.99, '2016-10-17 10:00:00', 'F', '25-34', 'North')")
    rows = run_all(con, {"start_date": "2016-10-10", "end_date": "2016-10-17"})["daily_rolling"]
    assert rows[-1]["prev_rolling_7d_sales"] == 0
    assert rows[-1]["change_vs_prev_day_pct"] is None


def test_launch_alignment(res):
    rows = res["launch_comparison"]
    assert len(rows) == 21
    assert rows[0]["launch_a"] == "2016-10-10" and rows[0]["launch_b"] == "2017-02-15"
    assert rows[-1]["cumul_a"] == 253 and rows[-1]["cumul_b"] == 207


def test_weekly_trend_labels_partial_week(res):
    w = res["weekly_trend"]
    assert [(r["week_start"], r["num_of_sales"], r["week_status"]) for r in w] == [
        ("2016-10-10", 112, "full"), ("2016-10-17", 90, "full"),
        ("2016-10-24", 51, "full"), ("2016-10-31", 5, "partial")]


def test_segment_totals_match(res):
    assert sum(r["num_of_sales"] for r in res["sales_by_region"]) == 258 + 207
    price = {r["product_id"]: r["num_of_sales"] for r in res["sales_by_price"]}
    assert price == {7: 258, 8: 207}
