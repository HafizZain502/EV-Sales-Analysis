-- SQLite translations of ../../Demographic-analysis.SQL and ../../Sales-price-relation.SQL.
-- Each sales row is one scooter sold, so COUNT(customer_id) counts units.

-- name: sales_by_demographic
SELECT product_id, model, gender, age_group, COUNT(customer_id) AS num_of_sales
FROM sales
GROUP BY product_id, model, gender, age_group
ORDER BY product_id, gender, age_group;

-- name: sales_by_region
SELECT region, COUNT(customer_id) AS num_of_sales
FROM sales
GROUP BY region
ORDER BY num_of_sales DESC, region;

-- name: sales_by_price
SELECT product_id, model, base_price, COUNT(customer_id) AS num_of_sales
FROM sales
GROUP BY product_id, model, base_price
ORDER BY product_id;
