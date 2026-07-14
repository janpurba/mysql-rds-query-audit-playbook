SELECT DISTINCT
       o.id AS order_id,
       o.order_number,
       c.segment,
       osh.status AS latest_status,
       (
           SELECT SUM(oi.quantity * oi.unit_price)
           FROM order_items oi
           WHERE oi.order_id = o.id
       ) AS total_amount,
       o.created_at
FROM orders o
JOIN customers c
  ON c.id = o.customer_id
JOIN order_status_history osh
  ON osh.order_id = o.id
WHERE DATE(o.created_at) BETWEEN '2026-01-15' AND '2026-01-21'
  AND UPPER(c.region) = 'JAKARTA'
  AND osh.changed_at = (
      SELECT MAX(osh2.changed_at)
      FROM order_status_history osh2
      WHERE osh2.order_id = o.id
  )
ORDER BY o.created_at DESC, o.id DESC
LIMIT 1000;
