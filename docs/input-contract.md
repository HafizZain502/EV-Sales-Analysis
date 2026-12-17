# Input contract for the SQLite queries

The original course data was not published with this repository, so the queries
are tested on a fictional fixture. To run them on real data, export one table
`sales` with these columns (names as used by the original SQL Server queries):

| Column | Type | Required by | Notes |
|---|---|---|---|
| `customer_id` | integer | all queries | One row per scooter sold; counted as units |
| `product_id` | integer | all queries | 7 = Sprint and 8 = Sprint Limited Edition in the course scenario |
| `sales_transaction_date` | text, ISO 8601 | time queries | `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`, read with SQLite `date()` |
| `model` | text | `05_segments.sql` | Product name |
| `base_price` | number | `05_segments.sql` | List price per unit |
| `gender` | text | `05_segments.sql` | As recorded in the source |
| `age_group` | text | `05_segments.sql` | As recorded in the source |
| `region` | text | `05_segments.sql` | As recorded in the source |

The original queries read `model`, `base_price`, `gender`, `age_group` and
`region` straight from `dbo.sales`. If your source keeps them in separate
customer or product tables, join them into one `sales` export first.

## Time rules

- **Launch day** is a parameter (`start_date`, default `2016-10-10`, taken from
  the original query). The original window ended on `2016-10-31`, which is 22
  days, one more than three full weeks. `02_equal_windows.sql` therefore reports
  weeks 1-3 as full and the single day of week 4 as partial.
- **Missing days.** Every calendar day from launch to `end_date` is generated.
  A day with no sales counts as 0 and is flagged `no_sales_recorded = 1`. That is
  only correct if the export is complete. If whole days of data are missing
  from the source, the flag cannot tell a quiet day from a gap in the data.
- **Partial windows.** The first six rolling windows contain fewer than 7 days
  and are labelled `partial window`. Do not compare them with full windows.
- **Weeks** start on Monday (`week_start`). This replaces `DATEPART(week, ...)`,
  whose numbering depends on SQL Server's `DATEFIRST` setting.
- **Time zone.** Dates are taken as stored. No time zone conversion is applied.

## Not reproduced

`Email-Analysis.SQL` cannot be rebuilt. Its four CTE bodies say "Query same as
previous ones" and were never committed, and the email table schema is not
documented in this repository. Its open-rate and click-rate formulas divide by
`sent - bounces`. Any rebuild should guard that with `NULLIF(..., 0)`.
