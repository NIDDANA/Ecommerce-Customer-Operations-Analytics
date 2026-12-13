-- SQLite examples. Run after the Python pipeline creates outputs/ecommerce_analytics.db.

-- 1. Monthly delivered merchandise revenue
SELECT month, orders, ROUND(merchandise_revenue, 2) AS merchandise_revenue
FROM monthly_trends
ORDER BY month;

-- 2. Delivery timing and customer review proxy
SELECT
    delivery_status,
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(AVG(review_score), 2) AS average_review_score
FROM delivery_performance
GROUP BY delivery_status;

-- 3. Customer value distribution by algorithmic RFM segment
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_orders_per_customer,
    ROUND(AVG(monetary), 2) AS avg_merchandise_value
FROM customer_rfm
GROUP BY segment
ORDER BY avg_merchandise_value DESC;

-- 4. Orders with the longest observed delivery lead time
SELECT order_id, ROUND(delivery_days, 1) AS delivery_days, delivery_status, review_score
FROM delivery_performance
ORDER BY delivery_days DESC
LIMIT 20;
