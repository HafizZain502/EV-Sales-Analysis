-- The original Quantifying-Sales-drop.SQL logic translated as literally as
-- possible to SQLite, kept only so tests can show how it differs from
-- 01_sales_drop.sql. Do not use it for reporting:
--   * days with no sales are skipped, so a "7-row" window can span 8+ days;
--   * the first day's change is reported as 0 (COALESCE) instead of unknown;
--   * a previous window of 0 would raise a division error in SQL Server
--     (SQLite returns NULL instead).
-- Parameters: :product_id, :start_date, :end_date

-- name: daily_rolling_as_written
WITH cte AS (
  SELECT date(sales_transaction_date) AS sales_date,
         COUNT(customer_id) AS num_of_sales,
         SUM(COUNT(customer_id)) OVER (ORDER BY date(sales_transaction_date) ROWS UNBOUNDED PRECEDING) AS cumul_sales,
         SUM(COUNT(customer_id)) OVER (ORDER BY date(sales_transaction_date) ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS current_period_sales,
         ROW_NUMBER() OVER (ORDER BY date(sales_transaction_date)) AS rn1
  FROM sales
  WHERE product_id = :product_id
    AND date(sales_transaction_date) >= :start_date
    AND date(sales_transaction_date) <= :end_date
  GROUP BY date(sales_transaction_date)
)
SELECT t1.sales_date, t1.num_of_sales, t1.cumul_sales, t1.current_period_sales,
       ROUND(COALESCE((t1.current_period_sales - t2.current_period_sales) * 1.0 / t2.current_period_sales, 0) * 100, 2) AS growth_percent
FROM cte AS t1
LEFT JOIN cte AS t2 ON t1.rn1 = t2.rn1 + 1
ORDER BY t1.sales_date;
