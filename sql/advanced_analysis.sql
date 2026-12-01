-- ============================================================================
-- PHASE 13 & 14: ADVANCED BUSINESS & OPERATIONAL SQL QUERIES (advanced_analysis.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Covers Questions Q21, Q22, Q23, Q24, Q25, Q26
-- SQL Techniques: Pareto 80/20 Window Cumulative Sums, Self-Join Market Basket
--                 Affinity, Operational Write-Off Audit, Non-Merchandise Audit
-- ============================================================================

USE srob_dss_db;

-- ----------------------------------------------------------------------------
-- Q21: Pareto 80/20 Product Concentration Analysis — What percentage of active
--      products generates 80% of the company's Net Merchandise Revenue?
-- (Demonstrates multi-level Window Functions: ROW_NUMBER, COUNT OVER, SUM OVER)
-- ----------------------------------------------------------------------------
WITH ProductNet AS (
    SELECT
        stock_code,
        ROUND(SUM(revenue), 2) AS net_rev_gbp
    FROM Sales
    WHERE is_merchandise = 1
      AND analytics_scope IN ('Sales', 'Returns')
    GROUP BY stock_code
    HAVING SUM(revenue) > 0
),
ProductPareto AS (
    SELECT
        stock_code,
        net_rev_gbp,
        ROW_NUMBER() OVER (ORDER BY net_rev_gbp DESC) AS sku_rank,
        COUNT(*) OVER () AS total_positive_skus,
        SUM(net_rev_gbp) OVER (ORDER BY net_rev_gbp DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_net_rev,
        SUM(net_rev_gbp) OVER () AS total_company_net_rev
    FROM ProductNet
),
ParetoBands AS (
    SELECT
        *,
        (sku_rank * 100.0 / total_positive_skus) AS cumulative_sku_pct,
        (running_net_rev * 100.0 / total_company_net_rev) AS cumulative_rev_pct,
        CASE
            WHEN (running_net_rev * 100.0 / total_company_net_rev) <= 80.0 THEN 'Class A (Top ~80% Revenue Drivers)'
            WHEN (running_net_rev * 100.0 / total_company_net_rev) <= 95.0 THEN 'Class B (Next 15% Revenue Contributors)'
            ELSE 'Class C (Bottom 5% Long-Tail SKUs)'
        END AS abc_pareto_class
    FROM ProductPareto
)
SELECT
    abc_pareto_class,
    COUNT(*) AS sku_count,
    ROUND(COUNT(*) * 100.0 / MAX(total_positive_skus), 2) AS pct_of_all_active_skus,
    ROUND(SUM(net_rev_gbp), 2) AS class_net_revenue_gbp,
    ROUND(SUM(net_rev_gbp) * 100.0 / MAX(total_company_net_rev), 2) AS pct_of_total_net_revenue
FROM ParetoBands
GROUP BY abc_pareto_class
ORDER BY abc_pareto_class;

-- ----------------------------------------------------------------------------
-- Q22: Pareto 80/20 Customer Concentration Analysis — How much of Registered
--      Customer Net Revenue is concentrated in the Top 5%, Top 10%, and Top 20%
--      of buyers?
-- ----------------------------------------------------------------------------
WITH CustomerNet AS (
    SELECT
        customer_id,
        ROUND(SUM(revenue), 2) AS net_rev_gbp
    FROM Sales
    WHERE customer_id > 0
      AND is_merchandise = 1
      AND analytics_scope IN ('Sales', 'Returns')
    GROUP BY customer_id
    HAVING SUM(revenue) > 0
),
CustomerRanked AS (
    SELECT
        customer_id,
        net_rev_gbp,
        ROW_NUMBER() OVER (ORDER BY net_rev_gbp DESC) AS cust_rank,
        COUNT(*) OVER () AS total_positive_customers,
        SUM(net_rev_gbp) OVER () AS total_reg_net_rev
    FROM CustomerNet
),
CustomerTiers AS (
    SELECT
        *,
        CASE
            WHEN (cust_rank * 100.0 / total_positive_customers) <= 5.0  THEN '1. Top 5% VIP Customers'
            WHEN (cust_rank * 100.0 / total_positive_customers) <= 10.0 THEN '2. Top 6% - 10% Customers'
            WHEN (cust_rank * 100.0 / total_positive_customers) <= 20.0 THEN '3. Top 11% - 20% Customers'
            WHEN (cust_rank * 100.0 / total_positive_customers) <= 50.0 THEN '4. Middle 21% - 50% Customers'
            ELSE '5. Bottom 50% Customers'
        END AS concentration_tier
    FROM CustomerRanked
)
SELECT
    concentration_tier,
    COUNT(*) AS customer_count,
    ROUND(SUM(net_rev_gbp), 2) AS tier_net_revenue_gbp,
    ROUND(SUM(net_rev_gbp) * 100.0 / MAX(total_reg_net_rev), 2) AS share_of_registered_net_rev_pct,
    ROUND(AVG(net_rev_gbp), 2) AS avg_revenue_per_customer_gbp
FROM CustomerTiers
GROUP BY concentration_tier
ORDER BY concentration_tier;

-- ----------------------------------------------------------------------------
-- Q23: Market Basket / Product Affinity Analysis — Which pairs of products are
--      most frequently purchased together on the same completed order?
-- (Demonstrates Self-Join on Invoice lines with stock_code_A < stock_code_B)
-- ----------------------------------------------------------------------------
WITH TopSKULines AS (
    -- Scope to top 200 most frequent products for fast basket pairing
    SELECT DISTINCT s.invoice_no, s.stock_code
    FROM Sales s
    INNER JOIN (
        SELECT stock_code
        FROM Sales
        WHERE is_merchandise = 1 AND invoice_status = 'Completed'
        GROUP BY stock_code
        ORDER BY COUNT(DISTINCT invoice_no) DESC
        LIMIT 200
    ) top_p ON s.stock_code = top_p.stock_code
    WHERE s.is_merchandise = 1
      AND s.invoice_status = 'Completed'
)
SELECT
    a.stock_code AS product_a_code,
    pa.canonical_description AS product_a_name,
    b.stock_code AS product_b_code,
    pb.canonical_description AS product_b_name,
    COUNT(DISTINCT a.invoice_no) AS co_purchased_orders
FROM TopSKULines a
INNER JOIN TopSKULines b ON a.invoice_no = b.invoice_no AND a.stock_code < b.stock_code
INNER JOIN Products pa   ON a.stock_code = pa.stock_code
INNER JOIN Products pb   ON b.stock_code = pb.stock_code
GROUP BY a.stock_code, pa.canonical_description, b.stock_code, pb.canonical_description
ORDER BY co_purchased_orders DESC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- Q24: Non-Merchandise & Accounting Fee Breakdown — What is the exact financial
--      impact of Postage, Dotcom Postage, Manual Adjustments, Amazon Fees,
--      Bank Charges, and Bad Debt ('B') in the Finance Audit scope?
-- ----------------------------------------------------------------------------
SELECT
    p.stock_code,
    p.canonical_description AS fee_description,
    p.stock_code_category,
    COUNT(*) AS transaction_rows,
    COUNT(DISTINCT s.invoice_no) AS unique_invoices,
    ROUND(SUM(s.gross_revenue), 2) AS completed_charges_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_credits_gbp,
    ROUND(SUM(s.revenue), 2) AS net_financial_impact_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.analytics_scope = 'Finance'
GROUP BY p.stock_code, p.canonical_description, p.stock_code_category
ORDER BY ABS(SUM(s.revenue)) DESC;

-- ----------------------------------------------------------------------------
-- Q25: Warehouse Operations Inventory Write-Off Audit — Which products have the
--      largest negative-quantity warehouse damage/loss write-offs?
-- ----------------------------------------------------------------------------
SELECT
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(*) AS writeoff_events,
    SUM(s.quantity) AS total_units_written_off
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.analytics_scope = 'Operations'
  AND s.transaction_type = 'Warehouse_Damage_WriteOff'
GROUP BY p.stock_code, p.canonical_description
ORDER BY total_units_written_off ASC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- Q26: International Export Market Growth & Strategic Classification
--      (Comparing 2010 vs 2011 Net Revenue, Orders, and AOV for Non-UK Markets)
-- ----------------------------------------------------------------------------
WITH ExportMarkets AS (
    SELECT
        co.country_name,
        co.region_group,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS total_completed_orders,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_customers,
        ROUND(SUM(CASE WHEN d.year = 2010 THEN s.revenue ELSE 0 END), 2) AS net_rev_2010_gbp,
        ROUND(SUM(CASE WHEN d.year = 2011 THEN s.revenue ELSE 0 END), 2) AS net_rev_2011_gbp,
        ROUND(SUM(s.revenue), 2) AS lifetime_net_rev_gbp,
        ROUND(
            SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
            2
        ) AS aov_gbp
    FROM Sales s
    INNER JOIN Countries co ON s.country_id = co.country_id
    INNER JOIN Date d       ON s.date_key = d.date_key
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
      AND co.is_domestic_uk = 0
    GROUP BY co.country_name, co.region_group
)
SELECT
    country_name,
    region_group,
    total_completed_orders,
    unique_customers,
    net_rev_2010_gbp,
    net_rev_2011_gbp,
    lifetime_net_rev_gbp,
    ROUND((net_rev_2011_gbp - net_rev_2010_gbp) * 100.0 / NULLIF(net_rev_2010_gbp, 0), 2) AS yoy_growth_2011_pct,
    aov_gbp,
    CASE
        WHEN lifetime_net_rev_gbp >= 100000 AND total_completed_orders >= 100 THEN 'Strong Established Export Market'
        WHEN lifetime_net_rev_gbp >= 20000 AND net_rev_2011_gbp > net_rev_2010_gbp THEN 'Growing / Potential Export Market'
        ELSE 'Small / Opportunistic Export Market'
    END AS market_classification
FROM ExportMarkets
ORDER BY lifetime_net_rev_gbp DESC;
