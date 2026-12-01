-- ============================================================================
-- PHASE 13: ANALYTICAL SQL VIEWS (views.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Purpose: Provide governed, read-only analytical views for BI, Excel, and
--          executive reporting (satisfying FR-010 and NFR-007).
-- ============================================================================

USE srob_dss_db;

-- ----------------------------------------------------------------------------
-- VIEW 1: vw_commercial_sales
-- Combines Sales Fact with Date, Products, Customers, and Countries for
-- physical retail merchandise transactions (is_merchandise = 1, Sales + Returns).
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_commercial_sales;
CREATE VIEW vw_commercial_sales AS
SELECT
    s.sale_id,
    s.invoice_no,
    s.date_key,
    d.year,
    d.quarter,
    d.quarter_label,
    d.year_quarter,
    d.month,
    d.month_name,
    d.year_month,
    d.week_of_year,
    d.day_of_month,
    d.day_of_week,
    d.day_name,
    d.is_weekend,
    i.invoice_datetime,
    i.invoice_hour,
    i.time_of_day_slot,
    s.stock_code,
    p.canonical_description AS product_name,
    s.customer_id,
    c.customer_type,
    c.customer_loyalty_type,
    s.country_id,
    co.country_name,
    co.is_domestic_uk,
    co.region_group,
    s.quantity,
    s.unit_price,
    s.revenue,
    s.gross_revenue,
    s.cancelled_revenue,
    s.invoice_status,
    s.transaction_type,
    s.analytics_scope
FROM Sales s
INNER JOIN Date d       ON s.date_key = d.date_key
INNER JOIN Products p   ON s.stock_code = p.stock_code
INNER JOIN Customers c  ON s.customer_id = c.customer_id
INNER JOIN Countries co ON s.country_id = co.country_id
INNER JOIN Invoices i   ON s.invoice_no = i.invoice_no
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns');

-- ----------------------------------------------------------------------------
-- VIEW 2: vw_monthly_sales_kpi
-- Pre-aggregates monthly Gross Revenue, Cancelled Revenue, Net Revenue,
-- Orders, Active Registered Customers, Units Sold, and AOV.
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_monthly_sales_kpi;
CREATE VIEW vw_monthly_sales_kpi AS
SELECT
    d.year,
    d.month,
    d.month_name,
    d.year_month,
    d.year_quarter,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS active_registered_customers,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(s.quantity) AS net_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS average_order_value_gbp,
    ROUND(
        SUM(s.cancelled_revenue) * 100.0 / NULLIF(SUM(s.gross_revenue), 0),
        2
    ) AS cancellation_rate_revenue_pct
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year, d.month, d.month_name, d.year_month, d.year_quarter;

-- ----------------------------------------------------------------------------
-- VIEW 3: vw_product_performance
-- Summarizes product-level Gross/Net Revenue, Units, Orders, Customers, ASP,
-- and Cancellation Rate % for all active retail merchandise SKUs.
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_product_performance;
CREATE VIEW vw_product_performance AS
SELECT
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_registered_buyers,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(CASE WHEN s.invoice_status = 'Cancelled' THEN ABS(s.quantity) ELSE 0 END) AS cancelled_units,
    SUM(s.quantity) AS net_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END), 0),
        2
    ) AS avg_selling_price_gbp,
    ROUND(
        SUM(s.cancelled_revenue) * 100.0 / NULLIF(SUM(s.gross_revenue), 0),
        2
    ) AS cancellation_loss_pct
FROM Products p
INNER JOIN Sales s ON p.stock_code = s.stock_code
WHERE p.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description;

-- ----------------------------------------------------------------------------
-- VIEW 4: vw_customer_performance
-- Summarizes registered customer purchasing activity, AOV, and Recency days
-- relative to the deterministic snapshot date '2011-12-10'.
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_customer_performance;
CREATE VIEW vw_customer_performance AS
SELECT
    c.customer_id,
    co.country_name,
    co.region_group,
    c.customer_loyalty_type,
    MIN(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS first_order_date,
    MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS last_order_date,
    DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders_frequency,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_purchased,
    ROUND(SUM(s.gross_revenue), 2) AS gross_monetary_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_monetary_gbp,
    ROUND(SUM(s.revenue), 2) AS net_monetary_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS customer_aov_gbp
FROM Customers c
INNER JOIN Countries co ON c.primary_country_id = co.country_id
INNER JOIN Sales s      ON c.customer_id = s.customer_id
WHERE c.customer_id > 0
  AND s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_id, co.country_name, co.region_group, c.customer_loyalty_type;

-- ----------------------------------------------------------------------------
-- VIEW 5: vw_country_performance
-- Summarizes geographic performance by country across Revenue, Orders,
-- Registered Customers, AOV, and Cancellation Rate.
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_country_performance;
CREATE VIEW vw_country_performance AS
SELECT
    co.country_id,
    co.country_name,
    co.is_domestic_uk,
    co.region_group,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS active_registered_customers,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS average_order_value_gbp
FROM Countries co
INNER JOIN Sales s ON co.country_id = s.country_id
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY co.country_id, co.country_name, co.is_domestic_uk, co.region_group;
