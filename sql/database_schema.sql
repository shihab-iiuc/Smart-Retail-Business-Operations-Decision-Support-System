-- ============================================================================
-- PHASE 12 & 13: MYSQL RELATIONAL DATABASE SCHEMA BLUEPRINT
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Database Engine: MySQL 8.0+ (InnoDB, utf8mb4)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS srob_dss_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE srob_dss_db;

-- Disable foreign key checks temporarily during clean schema recreation
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS Sales;
DROP TABLE IF EXISTS Invoices;
DROP TABLE IF EXISTS Customers;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Countries;
DROP TABLE IF EXISTS Date;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 1. DIMENSION TABLE: Countries (43 unique countries/regions)
-- ============================================================================
CREATE TABLE Countries (
    country_id INT NOT NULL PRIMARY KEY COMMENT 'Surrogate Primary Key (1..43)',
    country_name VARCHAR(100) NOT NULL UNIQUE COMMENT 'Standardized Country Name from dataset',
    is_domestic_uk TINYINT(1) NOT NULL DEFAULT 0 COMMENT '1 = United Kingdom, 0 = International Export',
    region_group VARCHAR(50) NOT NULL DEFAULT 'Europe' COMMENT 'Macro geographic region grouping'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 2. DIMENSION TABLE: Customers (5,942 Registered + 0=Guest + -1=N/A Adjustment)
-- ============================================================================
CREATE TABLE Customers (
    customer_id INT NOT NULL PRIMARY KEY COMMENT '0=Guest, -1=Internal Adjustment N/A, >0=Registered Customer ID',
    primary_country_id INT NOT NULL COMMENT 'FK to Countries(country_id)',
    customer_type VARCHAR(20) NOT NULL COMMENT 'Registered, Guest, or N/A',
    customer_loyalty_type VARCHAR(20) NOT NULL COMMENT 'Repeat (>=2 orders), One-Time (1 order), Guest, Return-Only, N/A',
    first_purchase_date DATE NULL COMMENT 'Date of earliest completed merchandise order',
    last_purchase_date DATE NULL COMMENT 'Date of latest completed merchandise order',
    total_completed_orders INT NOT NULL DEFAULT 0 COMMENT 'Count of distinct completed merchandise invoices',
    total_gross_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00 COMMENT 'Lifetime Gross Merchandise Revenue (GBP)',
    total_cancelled_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00 COMMENT 'Lifetime Cancelled Merchandise Revenue (GBP)',
    total_net_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00 COMMENT 'Lifetime Net Merchandise Revenue (GBP)',
    CONSTRAINT fk_customers_country
        FOREIGN KEY (primary_country_id) REFERENCES Countries(country_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_customers_loyalty (customer_loyalty_type),
    INDEX idx_customers_type (customer_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 3. DIMENSION TABLE: Products (5,131 Canonical Normalized StockCodes)
-- ============================================================================
CREATE TABLE Products (
    stock_code VARCHAR(30) NOT NULL PRIMARY KEY COMMENT 'Normalized uppercase CanonicalStockCode',
    canonical_description VARCHAR(255) NOT NULL COMMENT 'Single canonical product name (BR-07)',
    stock_code_category VARCHAR(50) NOT NULL COMMENT 'Product, Postage, Marketplace_Fee, Bad_Debt, etc.',
    is_merchandise TINYINT(1) NOT NULL DEFAULT 1 COMMENT '1 = Physical Retail Merchandise, 0 = Fee/Adjustment (BR-06)',
    min_unit_price DECIMAL(12, 4) NOT NULL DEFAULT 0.0000 COMMENT 'Minimum observed unit price (GBP)',
    max_unit_price DECIMAL(12, 4) NOT NULL DEFAULT 0.0000 COMMENT 'Maximum observed unit price (GBP)',
    INDEX idx_products_merch (is_merchandise),
    INDEX idx_products_category (stock_code_category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 4. DIMENSION TABLE: Date (Calendar Dimension: 2009-12-01 to 2011-12-09)
-- ============================================================================
CREATE TABLE Date (
    date_key DATE NOT NULL PRIMARY KEY COMMENT 'Calendar Date YYYY-MM-DD',
    year INT NOT NULL COMMENT 'Calendar Year (2009, 2010, 2011)',
    quarter INT NOT NULL COMMENT 'Calendar Quarter (1..4)',
    quarter_label CHAR(2) NOT NULL COMMENT 'Q1..Q4',
    year_quarter CHAR(7) NOT NULL COMMENT 'YYYY-Q# (e.g. 2010-Q4)',
    month INT NOT NULL COMMENT 'Calendar Month (1..12)',
    month_name VARCHAR(10) NOT NULL COMMENT 'Short Month Name (Jan..Dec)',
    year_month CHAR(7) NOT NULL COMMENT 'Chronological Sort Key YYYY-MM',
    week_of_year INT NOT NULL COMMENT 'ISO Week of Year (1..52)',
    day_of_month INT NOT NULL COMMENT 'Day of Month (1..31)',
    day_of_week INT NOT NULL COMMENT 'ISO Day of Week (1=Monday..7=Sunday)',
    day_name VARCHAR(15) NOT NULL COMMENT 'Full Day Name (Monday..Sunday)',
    is_weekend TINYINT(1) NOT NULL DEFAULT 0 COMMENT '1 = Saturday/Sunday, 0 = Weekday',
    INDEX idx_date_year_month (year, month),
    INDEX idx_date_year_quarter (year_quarter),
    INDEX idx_date_yearmonth (year_month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 5. ORDER HEADER TABLE: Invoices (53,628 Unique Invoices)
-- ============================================================================
CREATE TABLE Invoices (
    invoice_no VARCHAR(20) NOT NULL PRIMARY KEY COMMENT 'Unique Invoice Number (C-prefix = Cancelled)',
    customer_id INT NOT NULL COMMENT 'FK to Customers(customer_id)',
    country_id INT NOT NULL COMMENT 'FK to Countries(country_id)',
    invoice_date_key DATE NOT NULL COMMENT 'FK to Date(date_key)',
    invoice_datetime DATETIME NOT NULL COMMENT 'Exact Invoice Timestamp',
    invoice_hour TINYINT NOT NULL COMMENT 'Hour of Day (0..23)',
    time_of_day_slot VARCHAR(30) NOT NULL COMMENT 'Morning, Afternoon, Evening',
    invoice_status VARCHAR(30) NOT NULL COMMENT 'Completed, Cancelled, Inventory_Adjustment, Accounting_Adjustment',
    is_merchandise_invoice TINYINT(1) NOT NULL DEFAULT 1 COMMENT '1 if invoice contains retail merchandise',
    total_line_items INT NOT NULL DEFAULT 0 COMMENT 'Count of line items on invoice',
    invoice_total_quantity INT NOT NULL DEFAULT 0 COMMENT 'Total unit quantity on invoice',
    invoice_total_revenue DECIMAL(14, 2) NOT NULL DEFAULT 0.00 COMMENT 'Net revenue value of invoice (GBP)',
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

-- ============================================================================
-- 6. CENTRAL FACT TABLE: Sales (1,033,036 Deduplicated Line Items)
-- ============================================================================
CREATE TABLE Sales (
    sale_id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT 'Surrogate Fact Line Item Primary Key',
    invoice_no VARCHAR(20) NOT NULL COMMENT 'FK to Invoices(invoice_no)',
    stock_code VARCHAR(30) NOT NULL COMMENT 'FK to Products(stock_code)',
    customer_id INT NOT NULL COMMENT 'Star-Schema FK to Customers(customer_id)',
    country_id INT NOT NULL COMMENT 'Star-Schema FK to Countries(country_id)',
    date_key DATE NOT NULL COMMENT 'Star-Schema FK to Date(date_key)',
    quantity INT NOT NULL COMMENT 'Signed Item Quantity',
    unit_price DECIMAL(12, 4) NOT NULL COMMENT 'Unit Selling Price in GBP',
    revenue DECIMAL(14, 4) NOT NULL COMMENT 'Signed Line Revenue = Quantity * UnitPrice',
    gross_revenue DECIMAL(14, 4) NOT NULL DEFAULT 0.0000 COMMENT 'Positive revenue for Completed sales else 0',
    cancelled_revenue DECIMAL(14, 4) NOT NULL DEFAULT 0.0000 COMMENT 'Absolute cancelled value for Cancelled rows else 0',
    invoice_status VARCHAR(30) NOT NULL COMMENT 'Completed, Cancelled, Inventory_Adjustment, Accounting_Adjustment',
    transaction_type VARCHAR(40) NOT NULL COMMENT 'Normal_Sale, Guest_Sale, Customer_Return, Guest_Return, etc.',
    analytics_scope VARCHAR(20) NOT NULL COMMENT 'Sales, Returns, Operations, Finance',
    is_merchandise TINYINT(1) NOT NULL DEFAULT 1 COMMENT '1 = Physical Retail Merchandise, 0 = Fee/Adjustment',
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
