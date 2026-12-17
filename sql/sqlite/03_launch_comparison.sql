-- Compare two products by day since each one's own launch.
-- The original ../../Launch-date-Assumption.SQL joined the two products on the
-- same calendar date, which compares one product's launch weeks with the other
-- product's unrelated days. Its CTE bodies were also never committed.
-- Here each product's day 1 is its first recorded sale.
-- Parameters: :product_a, :product_b, :days (window length, e.g. 21).

-- name: launch_comparison
WITH launch AS (
  SELECT product_id, MIN(date(sales_transaction_date)) AS launch_date
  FROM sales WHERE product_id IN (:product_a, :product_b)
  GROUP BY product_id
),
daily AS (
  SELECT s.product_id,
         CAST(julianday(date(s.sales_transaction_date)) - julianday(l.launch_date) AS INTEGER) + 1 AS day_since_launch,
         COUNT(*) AS n
  FROM sales AS s JOIN launch AS l ON l.product_id = s.product_id
  GROUP BY s.product_id, day_since_launch
),
days(day_since_launch) AS (
  SELECT 1 UNION ALL SELECT day_since_launch + 1 FROM days WHERE day_since_launch < :days
)
SELECT d.day_since_launch,
       COALESCE(a.n, 0) AS sales_a,
       SUM(COALESCE(a.n, 0)) OVER (ORDER BY d.day_since_launch) AS cumul_a,
       COALESCE(b.n, 0) AS sales_b,
       SUM(COALESCE(b.n, 0)) OVER (ORDER BY d.day_since_launch) AS cumul_b,
       (SELECT launch_date FROM launch WHERE product_id = :product_a) AS launch_a,
       (SELECT launch_date FROM launch WHERE product_id = :product_b) AS launch_b
FROM days AS d
LEFT JOIN daily AS a ON a.day_since_launch = d.day_since_launch AND a.product_id = :product_a
LEFT JOIN daily AS b ON b.day_since_launch = d.day_since_launch AND b.product_id = :product_b
ORDER BY d.day_since_launch;
