-- Compare equal, non-overlapping 7-day windows from the launch day.
-- This answers "how much did sales fall after the first two weeks?" without
-- mixing partial and full windows. A window that runs past :end_date is
-- labelled partial and its change is not computed.
-- Parameters: :product_id, :start_date (launch day), :end_date (inclusive).

-- name: equal_windows
WITH RECURSIVE calendar(d) AS (
  SELECT date(:start_date)
  UNION ALL
  SELECT date(d, '+1 day') FROM calendar WHERE d < date(:end_date)
),
daily AS (
  SELECT date(sales_transaction_date) AS d, COUNT(customer_id) AS n
  FROM sales
  WHERE product_id = :product_id
    AND date(sales_transaction_date) BETWEEN date(:start_date) AND date(:end_date)
  GROUP BY date(sales_transaction_date)
),
by_window AS (
  SELECT CAST((julianday(c.d) - julianday(date(:start_date))) / 7 AS INTEGER) + 1 AS week_from_launch,
         MIN(c.d) AS window_start,
         MAX(c.d) AS window_end,
         COUNT(*) AS days_covered,
         SUM(COALESCE(daily.n, 0)) AS sales
  FROM calendar AS c LEFT JOIN daily ON daily.d = c.d
  GROUP BY week_from_launch
)
SELECT week_from_launch, window_start, window_end, days_covered,
       CASE WHEN days_covered = 7 THEN 'full' ELSE 'partial' END AS window_status,
       sales,
       CASE WHEN days_covered = 7 AND LAG(days_covered) OVER (ORDER BY week_from_launch) = 7
            THEN ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY week_from_launch))
                       / NULLIF(LAG(sales) OVER (ORDER BY week_from_launch), 0), 2)
       END AS change_vs_prev_window_pct
FROM by_window
ORDER BY week_from_launch;
