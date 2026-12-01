-- ============================================================================
-- PHASE 13: DATA INGESTION & POPULATION SCRIPT (insert_data.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- RDBMS: MySQL 8.0+
--
-- Note: The Python ETL script (python/build_sql_database.py) generates the 6
-- normalized CSV files in data/processed/sql_tables/ and also populates the
-- relational SQL database automatically.
-- ============================================================================

USE srob_dss_db;

SET GLOBAL local_infile = 1;
SET FOREIGN_KEY_CHECKS = 0;

-- 1. Load Countries Dimension (43 rows)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Countries.csv'
INTO TABLE Countries
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(country_id, country_name, is_domestic_uk, region_group);

-- 2. Load Customers Dimension (5,944 rows: Registered + Guest ID 0 + N/A ID -1)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Customers.csv'
INTO TABLE Customers
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(customer_id, primary_country_id, customer_type, customer_loyalty_type,
 @first_purchase_date, @last_purchase_date, total_completed_orders,
 total_gross_revenue, total_cancelled_revenue, total_net_revenue)
SET
    first_purchase_date = NULLIF(@first_purchase_date, ''),
    last_purchase_date  = NULLIF(@last_purchase_date, '');

-- 3. Load Products Dimension (5,131 Canonical SKUs)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Products.csv'
INTO TABLE Products
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(stock_code, canonical_description, stock_code_category, is_merchandise, min_unit_price, max_unit_price);

-- 4. Load Date Calendar Dimension (739 Operating Dates)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Date.csv'
INTO TABLE Date
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(date_key, year, quarter, quarter_label, year_quarter, month, month_name,
 year_month, week_of_year, day_of_month, day_of_week, day_name, is_weekend);

-- 5. Load Invoices Order Header Table (53,628 Unique Invoices)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Invoices.csv'
INTO TABLE Invoices
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(invoice_no, customer_id, country_id, invoice_date_key, invoice_datetime,
 invoice_hour, time_of_day_slot, invoice_status, is_merchandise_invoice,
 total_line_items, invoice_total_quantity, invoice_total_revenue);

-- 6. Load Sales Central Fact Table (1,033,036 Deduplicated Line Items)
LOAD DATA LOCAL INFILE 'data/processed/sql_tables/Sales.csv'
INTO TABLE Sales
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(sale_id, invoice_no, stock_code, customer_id, country_id, date_key,
 quantity, unit_price, revenue, gross_revenue, cancelled_revenue,
 invoice_status, transaction_type, analytics_scope, is_merchandise);

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- POST-LOAD ROW COUNT & FINANCIAL RECONCILIATION VERIFICATION
-- ============================================================================
SELECT 'Countries' AS Table_Name, COUNT(*) AS Row_Count FROM Countries
UNION ALL
SELECT 'Customers', COUNT(*) FROM Customers
UNION ALL
SELECT 'Products', COUNT(*) FROM Products
UNION ALL
SELECT 'Date', COUNT(*) FROM Date
UNION ALL
SELECT 'Invoices', COUNT(*) FROM Invoices
UNION ALL
SELECT 'Sales', COUNT(*) FROM Sales;

-- Verify Commercial Merchandise Revenue Reconciliation (Must equal £18,927,435.65 Net)
SELECT
    analytics_scope,
    invoice_status,
    COUNT(*) AS line_items,
    COUNT(DISTINCT invoice_no) AS unique_invoices,
    ROUND(SUM(gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(revenue), 2) AS net_revenue_gbp
FROM Sales
GROUP BY analytics_scope, invoice_status
ORDER BY analytics_scope;
