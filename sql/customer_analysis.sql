-- ============================================================================
-- PHASE 13 & 14: CUSTOMER & RFM BUSINESS ANALYSIS QUERIES (customer_analysis.sql)
-- Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
-- Covers Questions Q06, Q13, Q14, Q15, Q16, Q17, Q18
-- SQL Techniques: CTEs, NTILE(5) Window Functions, CASE Segmentation,
--                 Subqueries, HAVING, Cohort Retention Analysis
-- ============================================================================

USE srob_dss_db;

-- ----------------------------------------------------------------------------
-- Q06: Who are the Top 20 highest-value registered customers by Net Revenue?
-- ----------------------------------------------------------------------------
SELECT
    DENSE_RANK() OVER (ORDER BY SUM(s.revenue) DESC) AS customer_rank,
    c.customer_id,
    co.country_name,
    c.customer_loyalty_type,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    MIN(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS first_order_date,
    MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS last_order_date,
    DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(
        SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0),
        2
    ) AS customer_aov_gbp
FROM Sales s
INNER JOIN Customers c  ON s.customer_id = c.customer_id
INNER JOIN Countries co ON c.primary_country_id = co.country_id
WHERE s.customer_id > 0
  AND s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_id, co.country_name, c.customer_loyalty_type
ORDER BY net_revenue_gbp DESC
LIMIT 20;

-- ----------------------------------------------------------------------------
-- Q13: How does revenue split between Repeat Customers, One-Time Customers,
--      and Guest Checkout Orders (Two-Tier Rule BR-05 & BR-09)?
-- ----------------------------------------------------------------------------
SELECT
    c.customer_type,
    c.customer_loyalty_type,
    COUNT(DISTINCT CASE WHEN s.customer_id > 0 THEN s.customer_id END) AS unique_registered_customers,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.revenue) * 100.0 / SUM(SUM(s.revenue)) OVER (), 2) AS share_of_total_net_rev_pct
FROM Sales s
INNER JOIN Customers c ON s.customer_id = c.customer_id
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_type, c.customer_loyalty_type
ORDER BY net_revenue_gbp DESC;

-- ----------------------------------------------------------------------------
-- Q14 & Q15: SQL RFM (Recency, Frequency, Monetary) Scoring & 6-Tier
--            Customer Segmentation Summary (VIP, Loyal, Potential Loyal,
--            New, At Risk, Lost)
-- (Demonstrates Multi-Stage CTEs + NTILE(5) Window Functions + CASE Rules)
-- ----------------------------------------------------------------------------
WITH CustomerRFMBase AS (
    SELECT
        s.customer_id,
        DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS frequency_orders,
        ROUND(SUM(s.revenue), 2) AS monetary_net_gbp,
        ROUND(SUM(s.gross_revenue), 2) AS monetary_gross_gbp
    FROM Sales s
    WHERE s.customer_id > 0
      AND s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY s.customer_id
    HAVING COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) >= 1
       AND SUM(s.revenue) > 0
),
CustomerRFMScores AS (
    SELECT
        customer_id,
        recency_days,
        frequency_orders,
        monetary_net_gbp,
        -- Higher R_Score (5) = Lower recency_days (ordered most recently)
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
        -- Higher F_Score (5) = Higher frequency_orders
        NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net_gbp ASC, customer_id ASC) AS f_score,
        -- Higher M_Score (5) = Higher monetary_net_gbp
        NTILE(5) OVER (ORDER BY monetary_net_gbp ASC, frequency_orders ASC, customer_id ASC) AS m_score
    FROM CustomerRFMBase
),
CustomerSegments AS (
    SELECT
        customer_id,
        recency_days,
        frequency_orders,
        monetary_net_gbp,
        r_score,
        f_score,
        m_score,
        (r_score + f_score + m_score) AS rfm_total_score,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'VIP'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal'
            WHEN r_score <= 2 AND (f_score >= 4 OR m_score >= 4) THEN 'At Risk'
            WHEN r_score >= 4 AND f_score = 1 THEN 'New'
            WHEN r_score >= 3 AND (f_score >= 2 OR m_score >= 2) THEN 'Potential Loyal'
            ELSE 'Lost'
        END AS rfm_segment
    FROM CustomerRFMScores
)
SELECT
    rfm_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency_orders), 2) AS avg_frequency_orders,
    ROUND(AVG(monetary_net_gbp), 2) AS avg_monetary_net_gbp,
    ROUND(SUM(monetary_net_gbp), 2) AS segment_total_net_rev_gbp,
    ROUND(SUM(monetary_net_gbp) * 100.0 / SUM(SUM(monetary_net_gbp)) OVER (), 2) AS pct_of_registered_net_rev
FROM CustomerSegments
GROUP BY rfm_segment
ORDER BY segment_total_net_rev_gbp DESC;

-- ----------------------------------------------------------------------------
-- Q16: Which high-value customers (Net Spend > £5,000 and >= 5 Orders) are
--      currently At-Risk / Inactive (Recency > 90 days since last order)?
-- ----------------------------------------------------------------------------
SELECT
    c.customer_id,
    co.country_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS last_order_date,
    DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS days_inactive_recency,
    ROUND(SUM(s.revenue), 2) AS lifetime_net_revenue_gbp
FROM Sales s
INNER JOIN Customers c  ON s.customer_id = c.customer_id
INNER JOIN Countries co ON c.primary_country_id = co.country_id
WHERE s.customer_id > 0
  AND s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_id, co.country_name
HAVING COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) >= 5
   AND SUM(s.revenue) >= 5000
   AND DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) > 90
ORDER BY lifetime_net_revenue_gbp DESC
LIMIT 25;

-- ----------------------------------------------------------------------------
-- Q17: What is the Year-over-Year Customer Retention Rate % (how many 2010
--      active registered buyers returned to place an order in 2011)?
-- (Demonstrates Subquery / CTE Set Intersection)
-- ----------------------------------------------------------------------------
WITH BuyersByYear AS (
    SELECT DISTINCT
        s.customer_id,
        MAX(CASE WHEN d.year = 2009 THEN 1 ELSE 0 END) AS bought_2009,
        MAX(CASE WHEN d.year = 2010 THEN 1 ELSE 0 END) AS bought_2010,
        MAX(CASE WHEN d.year = 2011 THEN 1 ELSE 0 END) AS bought_2011
    FROM Sales s
    INNER JOIN Date d ON s.date_key = d.date_key
    WHERE s.customer_id > 0
      AND s.is_merchandise = 1
      AND s.invoice_status = 'Completed'
    GROUP BY s.customer_id
)
SELECT
    SUM(bought_2010) AS active_customers_2010,
    SUM(bought_2011) AS active_customers_2011,
    SUM(CASE WHEN bought_2010 = 1 AND bought_2011 = 1 THEN 1 ELSE 0 END) AS retained_2010_to_2011_customers,
    SUM(CASE WHEN bought_2010 = 0 AND bought_2009 = 0 AND bought_2011 = 1 THEN 1 ELSE 0 END) AS newly_acquired_2011_customers,
    ROUND(
        SUM(CASE WHEN bought_2010 = 1 AND bought_2011 = 1 THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(bought_2010), 0),
        2
    ) AS annual_customer_retention_rate_pct
FROM BuyersByYear;
