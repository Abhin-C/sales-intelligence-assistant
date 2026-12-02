-- PostgreSQL schema (also created automatically by SQLAlchemy on backend start)
CREATE TABLE IF NOT EXISTS customers (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id       SERIAL PRIMARY KEY,
    name     VARCHAR(150) NOT NULL UNIQUE,
    category VARCHAR(100) NOT NULL DEFAULT 'General'
);

CREATE TABLE IF NOT EXISTS orders (
    id           SERIAL PRIMARY KEY,
    order_id     VARCHAR(50)   NOT NULL UNIQUE,
    order_date   DATE          NOT NULL,
    order_month  VARCHAR(7)    NOT NULL,            -- 'YYYY-MM'
    customer_id  INTEGER       NOT NULL REFERENCES customers(id),
    product_id   INTEGER       NOT NULL REFERENCES products(id),
    quantity     INTEGER       NOT NULL CHECK (quantity > 0),
    unit_price   NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    total_amount NUMERIC(14,2) NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_orders_month    ON orders(order_month);
CREATE INDEX IF NOT EXISTS ix_orders_customer ON orders(customer_id);
CREATE INDEX IF NOT EXISTS ix_orders_product  ON orders(product_id);
