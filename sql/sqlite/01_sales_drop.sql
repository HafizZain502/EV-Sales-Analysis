-- Daily sales, 7-day rolling volume and day-over-day change for one product.
-- SQLite translation of ../../Quantifying-Sales-drop.SQL (SQL Server), with fixes:
--   * a dated calendar, so days with no sales appear as 0 instead of vanishing;
--     "ROWS BETWEEN 6 PRECEDING" then really means 7 calendar days;
--   * days_in_window and window_status label the first six days as partial;
--   * NULLIF guards the percentage against a zero previous window
--     (the original divided by t2.current_period_sales with no guard);
--   * the first day has no previous window, so its change is NULL, not 0.
-- Parameters: :product_id, :start_date (launch day), :end_date (inclusive).

-- name: daily_rolling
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
filled AS (
  SELECT c.d AS sales_date,
         COALESCE(daily.n, 0) AS num_of_sales,
         CASE WHEN daily.n IS NULL THEN 1 ELSE 0 END AS no_sales_recorded
  FROM calendar AS c LEFT JOIN daily ON daily.d = c.d
),
w AS (
  SELECT sales_date, num_of_sales, no_sales_recorded,
         ROW_NUMBER() OVER (ORDER BY sales_date) AS day_number,
         SUM(num_of_sales) OVER (ORDER BY sales_date ROWS UNBOUNDED PRECEDING) AS cumul_sales,
         SUM(num_of_sales) OVER (ORDER BY sales_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling_7d_sales,
         COUNT(*) OVER (ORDER BY sales_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS days_in_window
  FROM filled
)
SELECT sales_date, day_number, num_of_sales, no_sales_recorded, cumul_sales,
       rolling_7d_sales, days_in_window,
       CASE WHEN days_in_window < 7 THEN 'partial window' ELSE 'full 7 days' END AS window_status,
       LAG(rolling_7d_sales) OVER (ORDER BY sales_date) AS prev_rolling_7d_sales,
       ROUND(100.0 * (rolling_7d_sales - LAG(rolling_7d_sales) OVER (ORDER BY sales_date))
             / NULLIF(LAG(rolling_7d_sales) OVER (ORDER BY sales_date), 0), 2) AS change_vs_prev_day_pct
FROM w
ORDER BY sales_date;
