-- ============================================================================
-- PHASE 13 & 14: SALES & GEOGRAPHIC BUSINESS ANALYSIS QUERIES (sales_analysis.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Covers Questions Q01, Q02, Q05, Q07, Q08, Q09, Q11, Q12
-- SQL Techniques: SELECT, WHERE, GROUP BY, HAVING, ORDER BY, JOIN, CASE,
--                 CTEs (WITH), Window Functions (LAG, SUM OVER, RANK)
-- ============================================================================

USE srob_dss_db;

-- ----------------------------------------------------------------------------
-- Q01: What is total company revenue (Gross, Cancelled, and Net Realized
--      Merchandise Revenue vs. Full Ledger Reconciliation)?
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN analytics_scope IN ('Sales', 'Returns') THEN '1. Core Retail Merchandise (Sales + Returns)'
        WHEN analytics_scope = 'Finance' THEN '2. Non-Merchandise Fees & Bad Debt (Postage/Manual/Amazon/B)'
        ELSE '3. Internal Warehouse Inventory Adjustments (£0 Write-Offs)'
    END AS business_layer,
    COUNT(*) AS line_item_rows,
    COUNT(DISTINCT invoice_no) AS unique_invoices,
    ROUND(SUM(gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(revenue), 2) AS net_revenue_gbp
FROM Sales
GROUP BY
    CASE
        WHEN analytics_scope IN ('Sales', 'Returns') THEN '1. Core Retail Merchandise (Sales + Returns)'
        WHEN analytics_scope = 'Finance' THEN '2. Non-Merchandise Fees & Bad Debt (Postage/Manual/Amazon/B)'
        ELSE '3. Internal Warehouse Inventory Adjustments (£0 Write-Offs)'
    END
ORDER BY business_layer;

-- ----------------------------------------------------------------------------
-- Q02 & Q09: What are monthly sales, Month-over-Month (MoM) growth %,
--            and cumulative running total revenue across the 25 months?
-- (Demonstrates CTE + LAG() Window Function + Running Total SUM() OVER())
-- ----------------------------------------------------------------------------
WITH MonthlySales AS (
    SELECT
        d.year_month,
        d.year,
        d.month,
        d.month_name,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS active_customers,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Date d ON s.date_key = d.date_key
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY d.year_month, d.year, d.month, d.month_name
)
SELECT
    year_month,
    completed_orders,
    active_customers,
    gross_revenue_gbp,
    cancelled_revenue_gbp,
    net_revenue_gbp,
    LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month) AS prev_month_net_rev_gbp,
    ROUND(
        (net_revenue_gbp - LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month)) * 100.0
        / NULLIF(LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_net_growth_pct,
    ROUND(
        SUM(net_revenue_gbp) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS cumulative_running_net_rev_gbp
FROM MonthlySales
ORDER BY year_month;

-- ----------------------------------------------------------------------------
-- Q05: Which countries generate the most revenue, and what is their market share %
--      and Average Order Value (AOV)?
-- (Demonstrates JOIN, GROUP BY, HAVING, Window SUM() for % share, RANK())
-- ----------------------------------------------------------------------------
WITH CountryMetrics AS (
    SELECT
        co.country_name,
        co.region_group,
        co.is_domestic_uk,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_customers,
        SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Countries co ON s.country_id = co.country_id
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY co.country_name, co.region_group, co.is_domestic_uk
    HAVING SUM(s.gross_revenue) > 0
)
SELECT
    RANK() OVER (ORDER BY net_revenue_gbp DESC) AS revenue_rank,
    country_name,
    region_group,
    completed_orders,
    unique_customers,
    gross_revenue_gbp,
    cancelled_revenue_gbp,
    net_revenue_gbp,
    ROUND(net_revenue_gbp * 100.0 / SUM(net_revenue_gbp) OVER (), 2) AS pct_of_company_net_rev,
    ROUND(gross_revenue_gbp / NULLIF(completed_orders, 0), 2) AS aov_gbp
FROM CountryMetrics
ORDER BY net_revenue_gbp DESC;

-- ----------------------------------------------------------------------------
-- Q07: What is the company-wide and annual Average Order Value (AOV) and
--      Average Basket Size (Units per Order)?
-- ----------------------------------------------------------------------------
SELECT
    d.year,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS total_completed_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS total_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS total_gross_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS total_net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS gross_aov_gbp,
    ROUND(
        SUM(s.revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS net_aov_gbp,
    ROUND(
        SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) * 1.0
        / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        1
    ) AS avg_units_per_order
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year
ORDER BY d.year;

-- ----------------------------------------------------------------------------
-- Q08: What is the order cancellation rate (by Invoice Count and by Revenue Value)
--      across each calendar year and quarter?
-- ----------------------------------------------------------------------------
SELECT
    d.year_quarter,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_invoices,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_invoices,
    COUNT(DISTINCT s.invoice_no) AS total_commercial_invoices,
    ROUND(
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) * 100.0
        / NULLIF(COUNT(DISTINCT s.invoice_no), 0),
        2
    ) AS invoice_cancellation_rate_pct,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(
        SUM(s.cancelled_revenue) * 100.0 / NULLIF(SUM(s.gross_revenue), 0),
        2
    ) AS revenue_cancellation_loss_pct
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year_quarter
ORDER BY d.year_quarter;

-- ----------------------------------------------------------------------------
-- Q11: What is Quarterly Revenue and Quarter-over-Quarter (QoQ) Growth %?
-- ----------------------------------------------------------------------------
WITH QuarterlySales AS (
    SELECT
        d.year_quarter,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Date d ON s.date_key = d.date_key
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY d.year_quarter
)
SELECT
    year_quarter,
    completed_orders,
    gross_revenue_gbp,
    net_revenue_gbp,
    LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter) AS prev_quarter_net_rev_gbp,
    ROUND(
        (net_revenue_gbp - LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter)) * 100.0
        / NULLIF(LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter), 0),
        2
    ) AS qoq_net_growth_pct
FROM QuarterlySales
ORDER BY year_quarter;

-- ----------------------------------------------------------------------------
-- Q12: Which Days of the Week and Hours of the Day are peak operating periods?
-- ----------------------------------------------------------------------------
SELECT
    d.day_of_week,
    d.day_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.revenue) * 100.0 / SUM(SUM(s.revenue)) OVER (), 2) AS pct_of_weekly_net_rev
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.day_of_week, d.day_name
ORDER BY d.day_of_week;
