WITH target_customers AS (
    SELECT id, segment
    FROM customers
    WHERE region = 'JAKARTA'
),
target_orders AS (
    SELECT o.id,
           o.order_number,
           o.created_at,
           tc.segment
    FROM target_customers tc
    JOIN orders o
      ON o.customer_id = tc.id
    WHERE o.created_at >= '2026-01-15 00:00:00'
      AND o.created_at <  '2026-01-22 00:00:00'
),
item_totals AS (
    SELECT oi.order_id,
           SUM(oi.quantity * oi.unit_price) AS total_amount
    FROM target_orders target
    JOIN order_items oi
      ON oi.order_id = target.id
    GROUP BY oi.order_id
),
latest_status AS (
    SELECT ranked.order_id, ranked.status
    FROM (
        SELECT osh.order_id,
               osh.status,
               ROW_NUMBER() OVER (
                   PARTITION BY osh.order_id
                   ORDER BY osh.changed_at DESC, osh.id DESC
               ) AS row_num
        FROM target_orders target
        JOIN order_status_history osh
          ON osh.order_id = target.id
    ) ranked
    WHERE ranked.row_num = 1
)
SELECT target.id AS order_id,
       target.order_number,
       target.segment,
       latest.status AS latest_status,
       totals.total_amount,
       target.created_at
FROM target_orders target
JOIN item_totals totals
  ON totals.order_id = target.id
JOIN latest_status latest
  ON latest.order_id = target.id
ORDER BY target.created_at DESC, target.id DESC
LIMIT 1000;
