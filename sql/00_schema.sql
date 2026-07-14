DROP DATABASE IF EXISTS query_audit_lab;
CREATE DATABASE query_audit_lab;
USE query_audit_lab;

CREATE TABLE customers (
    id BIGINT PRIMARY KEY,
    customer_name VARCHAR(120) NOT NULL,
    segment VARCHAR(30) NOT NULL,
    region VARCHAR(30) NOT NULL,
    created_at DATETIME NOT NULL
) ENGINE=InnoDB;

CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    order_number VARCHAR(40) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL,
    INDEX idx_orders_customer (customer_id)
) ENGINE=InnoDB;

CREATE TABLE order_items (
    id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(19, 2) NOT NULL,
    INDEX idx_items_order (order_id)
) ENGINE=InnoDB;

CREATE TABLE order_status_history (
    id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    status VARCHAR(30) NOT NULL,
    changed_at DATETIME NOT NULL,
    INDEX idx_status_order (order_id)
) ENGINE=InnoDB;
