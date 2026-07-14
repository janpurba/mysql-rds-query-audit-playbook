USE query_audit_lab;

SET @statement = IF(
    (SELECT COUNT(*) FROM information_schema.statistics
      WHERE table_schema = DATABASE()
        AND table_name = 'customers'
        AND index_name = 'idx_customers_region') = 0,
    'CREATE INDEX idx_customers_region ON customers(region, id)',
    'SELECT ''idx_customers_region already exists'''
);
PREPARE migration FROM @statement;
EXECUTE migration;
DEALLOCATE PREPARE migration;

SET @statement = IF(
    (SELECT COUNT(*) FROM information_schema.statistics
      WHERE table_schema = DATABASE()
        AND table_name = 'orders'
        AND index_name = 'idx_orders_customer_created') = 0,
    'CREATE INDEX idx_orders_customer_created ON orders(customer_id, created_at, id)',
    'SELECT ''idx_orders_customer_created already exists'''
);
PREPARE migration FROM @statement;
EXECUTE migration;
DEALLOCATE PREPARE migration;

SET @statement = IF(
    (SELECT COUNT(*) FROM information_schema.statistics
      WHERE table_schema = DATABASE()
        AND table_name = 'order_status_history'
        AND index_name = 'idx_status_order_changed') = 0,
    'CREATE INDEX idx_status_order_changed ON order_status_history(order_id, changed_at DESC, id DESC)',
    'SELECT ''idx_status_order_changed already exists'''
);
PREPARE migration FROM @statement;
EXECUTE migration;
DEALLOCATE PREPARE migration;

ANALYZE TABLE customers, orders, order_items, order_status_history;
