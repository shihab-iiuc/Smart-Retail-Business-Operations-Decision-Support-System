-- ============================================================================
-- PHASE 13 & 14: PRODUCT & MERCHANDISING ANALYSIS QUERIES (product_analysis.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Covers Questions Q03, Q04, Q10, Q18, Q19, Q20, Q21
-- SQL Techniques: Ranking (RANK, DENSE_RANK), CTEs, 4-Quadrant Matrix via
--                 Subqueries/Medians, YoY Decline Detection, HAVING Filters
-- ============================================================================

USE srob_dss_db;

-- ----------------------------------------------------------------------------
-- Q03: Which Top 20 products generate the most Net Realized Revenue?
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY SUM(s.revenue) DESC) AS revenue_rank,
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_customers,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(s.quantity) AS net_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END), 0),
        2
    ) AS avg_selling_price_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
ORDER BY net_revenue_gbp DESC
LIMIT 20;

-- ----------------------------------------------------------------------------
-- Q04: Which Top 20 products sell the most Net Units (High-Volume SKUs)?
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY SUM(s.quantity) DESC) AS volume_rank,
    p.stock_code,
    p.canonical_description AS product_name,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(CASE WHEN s.invoice_status = 'Cancelled' THEN ABS(s.quantity) ELSE 0 END) AS cancelled_units,
    SUM(s.quantity) AS net_units_sold,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END), 0),
        2
    ) AS avg_selling_price_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
ORDER BY net_units_sold DESC
LIMIT 20;

-- ----------------------------------------------------------------------------
-- Q10: Which major products (2010 Net Revenue >= £10,000) experienced the
--      steepest sales decline in 2011 vs. 2010?
-- ----------------------------------------------------------------------------
WITH ProductYearly AS (
    SELECT
        p.stock_code,
        p.canonical_description AS product_name,
        ROUND(SUM(CASE WHEN d.year = 2010 THEN s.revenue ELSE 0 END), 2) AS net_rev_2010_gbp,
        ROUND(SUM(CASE WHEN d.year = 2011 THEN s.revenue ELSE 0 END), 2) AS net_rev_2011_gbp,
        SUM(CASE WHEN d.year = 2010 THEN s.quantity ELSE 0 END) AS net_units_2010,
        SUM(CASE WHEN d.year = 2011 THEN s.quantity ELSE 0 END) AS net_units_2011
    FROM Sales s
    INNER JOIN Products p ON s.stock_code = p.stock_code
    INNER JOIN Date d     ON s.date_key = d.date_key
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
      AND d.year IN (2010, 2011)
    GROUP BY p.stock_code, p.canonical_description
)
SELECT
    stock_code,
    product_name,
    net_rev_2010_gbp,
    net_rev_2011_gbp,
    ROUND(net_rev_2011_gbp - net_rev_2010_gbp, 2) AS yoy_revenue_drop_gbp,
    ROUND((net_rev_2011_gbp - net_rev_2010_gbp) * 100.0 / NULLIF(net_rev_2010_gbp, 0), 2) AS yoy_decline_pct,
    net_units_2010,
    net_units_2011
FROM ProductYearly
WHERE net_rev_2010_gbp >= 10000
  AND net_rev_2011_gbp < net_rev_2010_gbp
ORDER BY yoy_revenue_drop_gbp ASC
LIMIT 20;

-- ----------------------------------------------------------------------------
-- Q18: How do products distribute across the 4-Quadrant Product Performance
--      Matrix (High/Low Revenue x High/Low Volume)?
-- (Uses NTILE(2) median split across active merchandise SKUs with positive net sales)
-- ----------------------------------------------------------------------------
WITH ProductTotals AS (
    SELECT
        p.stock_code,
        p.canonical_description AS product_name,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Products p ON s.stock_code = p.stock_code
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY p.stock_code, p.canonical_description
    HAVING SUM(s.revenue) > 0 AND SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) > 0
),
ProductMedianBuckets AS (
    SELECT
        stock_code,
        product_name,
        completed_orders,
        gross_units_sold,
        gross_revenue_gbp,
        net_revenue_gbp,
        NTILE(2) OVER (ORDER BY net_revenue_gbp ASC) AS rev_half,
        NTILE(2) OVER (ORDER BY gross_units_sold ASC) AS vol_half
    FROM ProductTotals
),
ProductQuadrants AS (
    SELECT
        *,
        CASE
            WHEN rev_half = 2 AND vol_half = 2 THEN '1. High Revenue / High Volume (Core Stars)'
            WHEN rev_half = 2 AND vol_half = 1 THEN '2. High Revenue / Low Volume (Premium Anchors)'
            WHEN rev_half = 1 AND vol_half = 2 THEN '3. Low Revenue / High Volume (Traffic / Basket Builders)'
            ELSE '4. Low Revenue / Low Volume (Long-Tail / Rationalize)'
        END AS product_quadrant
    FROM ProductMedianBuckets
)
SELECT
    product_quadrant,
    COUNT(*) AS sku_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_active_skus,
    SUM(gross_units_sold) AS total_gross_units,
    ROUND(SUM(net_revenue_gbp), 2) AS total_net_revenue_gbp,
    ROUND(SUM(net_revenue_gbp) * 100.0 / SUM(SUM(net_revenue_gbp)) OVER (), 2) AS pct_of_net_revenue,
    ROUND(AVG(net_revenue_gbp / NULLIF(gross_units_sold, 0)), 2) AS avg_unit_price_gbp
FROM ProductQuadrants
GROUP BY product_quadrant
ORDER BY product_quadrant;

-- ----------------------------------------------------------------------------
-- Q19: Which active products (Gross Revenue >= £5,000) suffer from the highest
--      cancellation / return loss rates?
-- ----------------------------------------------------------------------------
SELECT
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue) * 100.0 / NULLIF(SUM(s.gross_revenue), 0), 2) AS cancellation_loss_pct
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
HAVING SUM(s.gross_revenue) >= 5000
   AND SUM(s.cancelled_revenue) > 0
ORDER BY cancellation_loss_pct DESC
LIMIT 20;

-- ----------------------------------------------------------------------------
-- Q20: Which products are the bottom-performing "Dead Stock" candidates
--      (active SKUs with the lowest positive Net Revenue and <= 5 orders)?
-- ----------------------------------------------------------------------------
SELECT
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
HAVING SUM(s.revenue) > 0
   AND COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) <= 5
ORDER BY net_revenue_gbp ASC, gross_units_sold ASC
LIMIT 20;
