USE query_audit_lab;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE order_status_history;
TRUNCATE TABLE order_items;
TRUNCATE TABLE orders;
TRUNCATE TABLE customers;

LOAD DATA INFILE '/var/lib/mysql-files/customers.csv'
INTO TABLE customers
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
(id, customer_name, segment, region, created_at);

LOAD DATA INFILE '/var/lib/mysql-files/orders.csv'
INTO TABLE orders
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
(id, customer_id, order_number, created_at);

LOAD DATA INFILE '/var/lib/mysql-files/order_items.csv'
INTO TABLE order_items
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
(id, order_id, product_id, quantity, unit_price);

LOAD DATA INFILE '/var/lib/mysql-files/order_status_history.csv'
INTO TABLE order_status_history
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
(id, order_id, status, changed_at);

SET FOREIGN_KEY_CHECKS = 1;
ANALYZE TABLE customers, orders, order_items, order_status_history;
