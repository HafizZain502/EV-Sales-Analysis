-- Weekly sales for one product, weeks starting on Monday.
-- The original ../../Weekly-trend.SQL used DATEPART(week, ...), whose numbering
-- depends on SQL Server's DATEFIRST setting and restarts each January. A
-- week_start date avoids both problems. Weeks with fewer than 7 days inside the
-- product's sales range are labelled partial.
-- Parameter: :product_id

-- name: weekly_trend
WITH bounds AS (
  SELECT MIN(date(sales_transaction_date)) AS first_day, MAX(date(sales_transaction_date)) AS last_day
  FROM sales WHERE product_id = :product_id
),
s AS (
  SELECT date(sales_transaction_date, '-6 days', 'weekday 1') AS week_start
  FROM sales WHERE product_id = :product_id
)
SELECT s.week_start,
       COUNT(*) AS num_of_sales,
       CASE WHEN s.week_start < b.first_day OR date(s.week_start, '+6 days') > b.last_day
            THEN 'partial' ELSE 'full' END AS week_status
FROM s CROSS JOIN bounds AS b
GROUP BY s.week_start
ORDER BY s.week_start;
