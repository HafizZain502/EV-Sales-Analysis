# Investigating an Electric Scooter Sales Decline

**Question.** A new scooter model, the Sprint, sold well in its first two weeks and then slowed. How large was the drop, measured fairly, and does the timing of the launch explain it?

**Context.** This is a SQL case study from a bluetick.ai course. The company, Zoom Electric, is the course's fictional scenario, and this is not client work. The original queries were written for SQL Server against the course database. That database was not published here.

**What the original analysis reported (historical, not re-verified).** The original write-up reported a drop of about 20% after the first two weeks. It suggested a second-half-of-year launch as a possible factor and reviewed email open and click rates. None of these figures can be re-run from this repository because the course data is not included. Treat them as unverified.

**What this repository now shows.** The original queries have been rebuilt as tested SQLite queries that measure the drop in a way that holds up:

- a dated calendar, so a day with no sales counts as 0 instead of silently disappearing;
- equal, non-overlapping 7-day windows from launch, with partial windows labelled and left out of comparisons;
- percentage changes guarded against a zero denominator;
- products compared by day since each one's own launch, not by calendar date.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/equal-windows-fixture-dark.svg">
  <img alt="Bar chart on fictional test data: units sold in 7-day windows from launch. Week 1 has 112, week 2 has 90 (down 19.6%), week 3 has 51 (down 43.3%). Week 4 covers only one day with 5 units and is flagged as partial and not compared." src="assets/equal-windows-fixture-light.svg" width="720">
</picture>

The chart uses **fictional** data from [scripts/make_fixture.py](scripts/make_fixture.py) to show the method. It is not evidence about the real product.

| Window (fixture) | Dates | Days | Units | Change vs previous |
|---|---|---|---|---|
| Week 1 | 2016-10-10 to 10-16 | 7 | 112 | n/a |
| Week 2 | 2016-10-17 to 10-23 | 7 | 90 | -19.64% |
| Week 3 | 2016-10-24 to 10-30 | 7 | 51 | -43.33% |
| Week 4 | 2016-10-31 | 1 | 5 | not compared (partial) |

## What was wrong with the original drop calculation

[Quantifying-Sales-drop.SQL](Quantifying-Sales-drop.SQL) compares a rolling 7-row total with the previous day's total. Run on the fixture through a literal translation ([sql/sqlite/90_original_logic.sql](sql/sqlite/90_original_logic.sql)), it shows three problems:

1. **Missing days vanish.** The fixture has no sales on 2016-10-19. The original query skips that date, so the 7-row window ending 2016-10-20 spans eight calendar days. It totals 130 units, where the true 7-day figure is 114.
2. **Unknown becomes zero.** The first day has no previous window, and `COALESCE(..., 0)` reports its change as 0%.
3. **Zero denominator.** If the previous window had no sales, SQL Server raises a divide-by-zero error. The rebuilt query returns NULL.

The original window also runs from 2016-10-10 to 2016-10-31, which is 22 days rather than three weeks. The rebuilt version reports that extra day as a partial week. Finally, the launch comparison in [Launch-date-Assumption.SQL](Launch-date-Assumption.SQL) joined the two products on the same calendar date, which lines up one product's launch weeks with unrelated days of the other. [sql/sqlite/03_launch_comparison.sql](sql/sqlite/03_launch_comparison.sql) aligns them by day since launch instead.

## Reproduce

Python 3 (tested on 3.14.6) with SQLite from the standard library (3.53.2).

```bash
pip install -r requirements.txt
python scripts/run_queries.py      # loads the fixture, writes results/fixture/*.csv
python scripts/make_chart.py       # redraws assets/
python -m pytest -q                # 9 known-answer tests
```

To run on your own copy of the course table, export it to CSV in the shape described in [docs/input-contract.md](docs/input-contract.md), then run:

```bash
python scripts/run_queries.py --csv path/to/sales.csv --out results/own
```

| File | What it does |
|---|---|
| [sql/sqlite/01_sales_drop.sql](sql/sqlite/01_sales_drop.sql) | Daily units, 7-day rolling total, partial-window labels, guarded change |
| [sql/sqlite/02_equal_windows.sql](sql/sqlite/02_equal_windows.sql) | Week 1, 2, 3 totals from launch |
| [sql/sqlite/03_launch_comparison.sql](sql/sqlite/03_launch_comparison.sql) | Two products by day since launch |
| [sql/sqlite/04_weekly_trend.sql](sql/sqlite/04_weekly_trend.sql) | Monday-start weeks, partial weeks labelled |
| [sql/sqlite/05_segments.sql](sql/sqlite/05_segments.sql) | Units by gender and age group, region, price |

## Limits

- The course data is not in this repository. Its rights belong to the course provider, so it is not redistributed. No result about the real Sprint scooter has been re-verified.
- [Email-Analysis.SQL](Email-Analysis.SQL) cannot be rebuilt, because its CTE bodies were never committed. Open and click rates are therefore not reproduced.
- A segment-contribution breakdown of the drop is not shown. It would need the real data.
- Even on real data, a fall after launch week can come from early demand being used up, from stock limits or from seasonality. A launch-date comparison between two products cannot separate these.

## Original files

The original SQL Server queries are kept unchanged: [Quantifying-Sales-drop.SQL](Quantifying-Sales-drop.SQL), [Launch-date-Assumption.SQL](Launch-date-Assumption.SQL), [Email-Analysis.SQL](Email-Analysis.SQL), [Weekly-trend.SQL](Weekly-trend.SQL), [Demographic-analysis.SQL](Demographic-analysis.SQL) and [Sales-price-relation.SQL](Sales-price-relation.SQL). Each one mixes notes with code, so they are reference material rather than runnable scripts.

Author: Hafiz Zain Waheed ([zainwaheed.com](https://zainwaheed.com/)).
