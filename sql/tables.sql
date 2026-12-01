-- ============================================================================
-- PHASE 13: SQL TABLE CREATION SCRIPT (tables.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- RDBMS: MySQL 8.0+
-- ============================================================================

USE srob_dss_db;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS Sales;
DROP TABLE IF EXISTS Invoices;
DROP TABLE IF EXISTS Customers;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Countries;
DROP TABLE IF EXISTS Date;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Countries Dimension Table (43 rows)
CREATE TABLE Countries (
    country_id INT NOT NULL PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE,
    is_domestic_uk TINYINT(1) NOT NULL DEFAULT 0,
    region_group VARCHAR(50) NOT NULL DEFAULT 'Europe'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Customers Dimension Table (5,944 rows: 5,942 Registered + 0=Guest + -1=N/A)
CREATE TABLE Customers (
    customer_id INT NOT NULL PRIMARY KEY,
    primary_country_id INT NOT NULL,
    customer_type VARCHAR(20) NOT NULL,
    customer_loyalty_type VARCHAR(20) NOT NULL,
    first_purchase_date DATE NULL,
    last_purchase_date DATE NULL,
    total_completed_orders INT NOT NULL DEFAULT 0,
    total_gross_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00,
    total_cancelled_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00,
    total_net_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00,
    CONSTRAINT fk_customers_country
        FOREIGN KEY (primary_country_id) REFERENCES Countries(country_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_customers_loyalty (customer_loyalty_type),
    INDEX idx_customers_type (customer_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Products Dimension Table (5,131 Canonical SKUs)
CREATE TABLE Products (
    stock_code VARCHAR(30) NOT NULL PRIMARY KEY,
    canonical_description VARCHAR(255) NOT NULL,
    stock_code_category VARCHAR(50) NOT NULL,
    is_merchandise TINYINT(1) NOT NULL DEFAULT 1,
    min_unit_price DECIMAL(12, 4) NOT NULL DEFAULT 0.0000,
    max_unit_price DECIMAL(12, 4) NOT NULL DEFAULT 0.0000,
    INDEX idx_products_merch (is_merchandise),
    INDEX idx_products_category (stock_code_category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Date Calendar Dimension Table (739 Calendar Dates: 2009-12-01..2011-12-09)
CREATE TABLE Date (
    date_key DATE NOT NULL PRIMARY KEY,
    year INT NOT NULL,
    quarter INT NOT NULL,
    quarter_label CHAR(2) NOT NULL,
    year_quarter CHAR(7) NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(10) NOT NULL,
    year_month CHAR(7) NOT NULL,
    week_of_year INT NOT NULL,
    day_of_month INT NOT NULL,
    day_of_week INT NOT NULL,
    day_name VARCHAR(15) NOT NULL,
    is_weekend TINYINT(1) NOT NULL DEFAULT 0,
    INDEX idx_date_year_month (year, month),
    INDEX idx_date_year_quarter (year_quarter),
    INDEX idx_date_yearmonth (year_month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Invoices Order Header Table (53,628 Unique Invoices)
CREATE TABLE Invoices (
    invoice_no VARCHAR(20) NOT NULL PRIMARY KEY,
    customer_id INT NOT NULL,
    country_id INT NOT NULL,
    invoice_date_key DATE NOT NULL,
    invoice_datetime DATETIME NOT NULL,
    invoice_hour TINYINT NOT NULL,
    time_of_day_slot VARCHAR(30) NOT NULL,
    invoice_status VARCHAR(30) NOT NULL,
    is_merchandise_invoice TINYINT(1) NOT NULL DEFAULT 1,
    total_line_items INT NOT NULL DEFAULT 0,
    invoice_total_quantity INT NOT NULL DEFAULT 0,
    invoice_total_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00,
    CONSTRAINT fk_invoices_customer
        FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_invoices_country
        FOREIGN KEY (country_id) REFERENCES Countries(country_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_invoices_date
        FOREIGN KEY (invoice_date_key) REFERENCES Date(date_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_invoices_status (invoice_status),
    INDEX idx_invoices_date (invoice_date_key),
    INDEX idx_invoices_customer (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Sales Central Line-Item Fact Table (1,033,036 Deduplicated Rows)
CREATE TABLE Sales (
    sale_id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    invoice_no VARCHAR(20) NOT NULL,
    stock_code VARCHAR(30) NOT NULL,
    customer_id INT NOT NULL,
    country_id INT NOT NULL,
    date_key DATE NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12, 4) NOT NULL,
    revenue DECIMAL(14, 4) NOT NULL,
    gross_revenue DECIMAL(14, 4) NOT NULL DEFAULT 0.0000,
    cancelled_revenue DECIMAL(14, 4) NOT NULL DEFAULT 0.0000,
    invoice_status VARCHAR(30) NOT NULL,
    transaction_type VARCHAR(40) NOT NULL,
    analytics_scope VARCHAR(20) NOT NULL,
    is_merchandise TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT fk_sales_invoice
        FOREIGN KEY (invoice_no) REFERENCES Invoices(invoice_no)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_sales_product
        FOREIGN KEY (stock_code) REFERENCES Products(stock_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_sales_country
        FOREIGN KEY (country_id) REFERENCES Countries(country_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_sales_date
        FOREIGN KEY (date_key) REFERENCES Date(date_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_sales_merch_status (is_merchandise, invoice_status),
    INDEX idx_sales_scope (analytics_scope),
    INDEX idx_sales_date (date_key),
    INDEX idx_sales_product (stock_code),
    INDEX idx_sales_customer (customer_id),
    INDEX idx_sales_country (country_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
