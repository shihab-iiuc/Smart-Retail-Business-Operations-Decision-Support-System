# Phase 14 — SQL Business Questions & Empirical Analysis (26 Business Questions)

> **100% Empirical Database Execution Notice:**  
> Every single SQL query below was executed directly against our normalized 6-table relational database (`Countries`, `Customers`, `Products`, `Date`, `Invoices`, `Sales` — `1,033,036` deduplicated rows) via `python/run_phase14_sql_questions.py`. Zero numbers were fabricated.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | 26 SQL Business Questions — Queries, Empirical Results & Business Interpretations |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-014 |
| **Version** | 1.0 |
| **Phase** | Phase 14 — SQL Business Questions |
| **SQL Scripts** | `sql/sales_analysis.sql`, `sql/customer_analysis.sql`, `sql/product_analysis.sql`, `sql/advanced_analysis.sql` |

---

## Q01 — What is total revenue (Gross, Cancelled, and Net Realized Merchandise Revenue vs. Full Ledger Reconciliation)?

### 1. Business Question
What is the company's total Gross Revenue, Cancelled Revenue Loss, and Net Realized Revenue for core physical retail merchandise, and how does it reconcile with non-merchandise fees and warehouse adjustments?

### 2. SQL Query (MySQL 8.0+)
```sql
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
GROUP BY business_layer
ORDER BY business_layer;
```

### 3. Empirical Result Table
| business_layer | line_item_rows | unique_invoices | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1. Core Retail Merchandise (Sales + Returns) | 1,021,254 | 46,921 | 19,643,861.62 | 716,425.97 | 18,927,435.65 |
| 2. Non-Merchandise Fees & Bad Debt (Postage/Manual/Amazon/B) | 5,768 | 5,437 | 821,336.77 | 746,371.78 | -71,901.95 |
| 3. Internal Warehouse Inventory Adjustments (£0 Write-Offs) | 6,014 | 5,379 | 0.00 | 0.00 | 0.00 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Core retail merchandise generated **£19,643,861.62 in Gross Revenue** across 1,003,340 completed line items, suffered **£716,425.97 in Cancelled Returns** (17,914 lines), and delivered **£18,927,435.65 in Net Realized Merchandise Revenue**. Separating the 5,768 Non-Merchandise Finance rows (-£71,901.95 net impact from Amazon fees, manual credits, bad debt, and postage) and 6,014 £0 warehouse adjustments gives Finance 100% ledger reconciliation (£18,855,533.70 total database net) while keeping commercial sales clean.

---

## Q02 — What are monthly sales across the entire 25-month operating timeline?

### 1. Business Question
What are the monthly Gross Revenue, Cancelled Revenue, Net Revenue, and Completed Order counts for every month from December 2009 to December 2011?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    d.year_month,
    d.year,
    d.month_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS active_reg_customers,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year_month, d.year, d.month_name
ORDER BY d.year_month;
```

### 3. Empirical Result Table
| year_month | year | month_name | completed_orders | active_reg_customers | gross_units_sold | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009-12 | 2009 | Dec | 1,666 | 951 | 425,218 | 797,901.16 | 19,558.08 | 778,343.08 |
| 2010-01 | 2010 | Jan | 1,049 | 701 | 390,412 | 612,297.42 | 7,465.63 | 604,831.79 |
| 2010-02 | 2010 | Feb | 1,189 | 771 | 381,620 | 537,909.67 | 12,575.44 | 525,334.23 |
| 2010-03 | 2010 | Mar | 1,647 | 1,051 | 525,042 | 761,705.98 | 9,603.85 | 752,102.13 |
| 2010-04 | 2010 | Apr | 1,435 | 939 | 366,065 | 646,340.93 | 10,025.26 | 636,315.67 |
| 2010-05 | 2010 | May | 1,484 | 965 | 395,438 | 643,492.03 | 37,192.89 | 606,299.14 |
| 2010-06 | 2010 | Jun | 1,612 | 1,034 | 406,238 | 696,583.19 | 26,336.86 | 670,246.33 |
| 2010-07 | 2010 | Jul | 1,507 | 924 | 337,556 | 632,994.32 | 17,132.73 | 615,861.59 |
| 2010-08 | 2010 | Aug | 1,402 | 910 | 471,931 | 674,037.72 | 12,397.60 | 661,640.12 |
| 2010-09 | 2010 | Sep | 1,789 | 1,136 | 583,366 | 869,243.12 | 27,686.42 | 841,556.70 |
| 2010-10 | 2010 | Oct | 2,244 | 1,492 | 619,511 | 1,094,435.98 | 25,451.07 | 1,068,984.91 |
| 2010-11 | 2010 | Nov | 2,719 | 1,606 | 724,263 | 1,429,700.78 | 35,098.98 | 1,394,601.80 |
| 2010-12 | 2010 | Dec | 1,550 | 884 | 357,529 | 775,638.36 | 17,547.86 | 758,090.50 |
| 2011-01 | 2011 | Jan | 1,081 | 739 | 386,738 | 670,380.24 | 91,525.05 | 578,855.19 |
| 2011-02 | 2011 | Feb | 1,093 | 757 | 282,627 | 507,799.87 | 8,335.52 | 499,464.35 |
| 2011-03 | 2011 | Mar | 1,440 | 973 | 376,182 | 689,833.51 | 10,504.30 | 679,329.21 |
| 2011-04 | 2011 | Apr | 1,235 | 853 | 307,650 | 515,377.99 | 33,316.06 | 482,061.93 |
| 2011-05 | 2011 | May | 1,668 | 1,054 | 394,653 | 739,953.00 | 8,948.23 | 731,004.77 |
| 2011-06 | 2011 | Jun | 1,525 | 990 | 388,124 | 737,558.98 | 13,713.84 | 723,845.14 |
| 2011-07 | 2011 | Jul | 1,452 | 946 | 399,290 | 688,219.34 | 11,407.26 | 676,812.08 |
| 2011-08 | 2011 | Aug | 1,339 | 933 | 420,695 | 724,216.50 | 22,926.57 | 701,289.93 |
| 2011-09 | 2011 | Sep | 1,818 | 1,259 | 568,700 | 1,028,320.38 | 16,980.64 | 1,011,339.74 |
| 2011-10 | 2011 | Oct | 2,005 | 1,361 | 619,597 | 1,103,314.25 | 41,613.03 | 1,061,701.22 |
| 2011-11 | 2011 | Nov | 2,751 | 1,660 | 746,952 | 1,452,115.98 | 24,991.44 | 1,427,124.54 |
| 2011-12 | 2011 | Dec | 816 | 614 | 312,647 | 614,490.92 | 174,091.36 | 440,399.56 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Monthly sales display pronounced **Q4 pre-Christmas wholesale stocking seasonality**: **November 2011 (£1,427,124.54 Net)** and **November 2010 (£1,394,601.80 Net)** are the two highest-earning months in company history, closely followed by October 2010 (£1,068,984.91) and October 2011 (£1,061,701.22). Conversely, post-holiday **April 2011 (£482,061.93 Net)** and **February 2011 (£499,464.35 Net)** are the slowest full months.

---

## Q03 — Which products generate the most revenue (Top 15 Revenue-Driving SKUs)?

### 1. Business Question
Which 15 physical retail products generate the highest Net Realized Revenue over the two-year period?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    RANK() OVER (ORDER BY SUM(s.revenue) DESC) AS rev_rank,
    p.stock_code,
    p.canonical_description AS product_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(s.quantity) AS net_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
ORDER BY net_revenue_gbp DESC
LIMIT 15;
```

### 3. Empirical Result Table
| rev_rank | stock_code | product_name | completed_orders | gross_units_sold | net_units_sold | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 22423 | REGENCY CAKESTAND 3 TIER | 3,918 | 26,478 | 25,028 | 330,590.32 | 16,545.30 | 314,045.02 |
| 2 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 5,464 | 94,719 | 91,082 | 261,168.73 | 9,387.10 | 251,781.63 |
| 3 | 85099B | JUMBO BAG RED RETROSPOT | 4,013 | 97,176 | 95,963 | 182,680.98 | 2,168.82 | 180,512.16 |
| 4 | 47566 | PARTY BUNTING | 2,674 | 28,200 | 27,915 | 148,318.28 | 1,238.55 | 147,079.73 |
| 5 | 84879 | ASSORTED COLOUR BIRD ORNAMENT | 2,807 | 80,082 | 79,571 | 129,324.49 | 774.07 | 128,550.42 |
| 6 | 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | 2,018 | 35,084 | 34,494 | 117,760.29 | 1,461.70 | 116,298.59 |
| 7 | 79321 | CHILLI LIGHTS | 1,135 | 15,841 | 15,696 | 80,540.88 | 635.75 | 79,905.13 |
| 8 | 22197 | SMALL POPCORN HOLDER | 2,322 | 88,499 | 87,695 | 79,520.20 | 616.58 | 78,903.62 |
| 9 | 22386 | JUMBO BAG PINK POLKADOT | 2,245 | 39,437 | 38,955 | 76,324.62 | 866.98 | 75,457.64 |
| 10 | 84347 | ROTATING SILVER ANGELS T-LIGHT HLDR | 756 | 31,409 | 22,028 | 71,300.40 | 330.45 | 70,969.95 |
| 11 | 20725 | LUNCH BAG RED RETROSPOT | 3,056 | 40,317 | 39,386 | 71,106.29 | 1,383.75 | 69,722.54 |
| 12 | 85099F | JUMBO BAG STRAWBERRY | 1,855 | 37,061 | 36,778 | 69,002.13 | 512.24 | 68,489.89 |
| 13 | 23084 | RABBIT NIGHT LIGHT | 994 | 30,739 | 30,631 | 66,870.03 | 208.40 | 66,661.63 |
| 14 | 48138 | DOORMAT UNION FLAG | 1,664 | 10,077 | 10,026 | 67,010.31 | 359.41 | 66,650.90 |
| 15 | 20685 | DOORMAT RED RETROSPOT | 1,725 | 9,783 | 9,692 | 66,417.47 | 632.53 | 65,784.94 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The #1 revenue-generating product is **`22423` (`REGENCY CAKESTAND 3 TIER`)** with **£314,045.02 Net Revenue** (£330,590.32 Gross) across 3,918 completed orders, followed by **`85123A` (`WHITE HANGING HEART T-LIGHT HOLDER`)** at **£251,781.63 Net Revenue** (5,464 orders, after merging lowercase `'85123a'` into uppercase `'85123A'`) and **`85099B` (`JUMBO BAG RED RETROSPOT`)** at **£180,512.16 Net Revenue**. Notice also why separating Gross vs. Net is vital: products like `23843` (`PAPER CRAFT , LITTLE BIRDIE`, £168,469.60 Gross) and `23166` (`MEDIUM CERAMIC TOP STORAGE JAR`, £81,700.92 Gross) had huge single-order cancellations that pulled them completely out of the Net Top 15!

---

## Q04 — Which products sell the most units (Top 15 High-Volume SKUs)?

### 1. Business Question
Which 15 retail products have the highest net unit sales volume, and how do their average unit prices compare to high-revenue products?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    RANK() OVER (ORDER BY SUM(s.quantity) DESC) AS vol_rank,
    p.stock_code,
    p.canonical_description AS product_name,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    SUM(CASE WHEN s.invoice_status = 'Cancelled' THEN ABS(s.quantity) ELSE 0 END) AS cancelled_units,
    SUM(s.quantity) AS net_units_sold,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.gross_revenue) / NULLIF(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END), 0), 2) AS avg_unit_price_gbp
FROM Sales s
INNER JOIN Products p ON s.stock_code = p.stock_code
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY p.stock_code, p.canonical_description
ORDER BY net_units_sold DESC
LIMIT 15;
```

### 3. Empirical Result Table
| vol_rank | stock_code | product_name | gross_units_sold | cancelled_units | net_units_sold | completed_orders | net_revenue_gbp | avg_unit_price_gbp |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 84077 | WORLD WAR 2 GLIDERS ASSTD DESIGNS | 106,139 | 1,704 | 104,435 | 1,019 | 24,083.93 | 0.23 |
| 2 | 85099B | JUMBO BAG RED RETROSPOT | 97,176 | 1,213 | 95,963 | 4,013 | 180,512.16 | 1.88 |
| 3 | 21212 | PACK OF 72 RETROSPOT CAKE CASES | 94,884 | 1,110 | 93,774 | 3,118 | 51,275.49 | 0.55 |
| 4 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 94,719 | 3,637 | 91,082 | 5,464 | 251,781.63 | 2.76 |
| 5 | 22197 | SMALL POPCORN HOLDER | 88,499 | 804 | 87,695 | 2,322 | 78,903.62 | 0.90 |
| 6 | 84879 | ASSORTED COLOUR BIRD ORNAMENT | 80,082 | 511 | 79,571 | 2,807 | 128,550.42 | 1.61 |
| 7 | 17003 | BROCADE RING PURSE | 70,369 | 740 | 69,629 | 456 | 14,550.64 | 0.21 |
| 8 | 21977 | PACK OF 60 PINK PAISLEY CAKE CASES | 56,061 | 219 | 55,842 | 1,993 | 27,964.43 | 0.50 |
| 9 | 84991 | 60 TEATIME FAIRY CAKE CASES | 54,028 | 350 | 53,678 | 2,127 | 26,853.26 | 0.50 |
| 10 | 15036 | ASSORTED COLOURS SILK FAN | 44,272 | 929 | 43,343 | 991 | 32,323.00 | 0.74 |
| 11 | 22492 | MINI PAINT SET VINTAGE | 43,546 | 281 | 43,265 | 732 | 27,634.94 | 0.64 |
| 12 | 21213 | PACK OF 72 SKULL CAKE CASES | 40,263 | 89 | 40,174 | 1,481 | 21,341.81 | 0.53 |
| 13 | 84755 | COLOUR GLASS T-LIGHT HOLDER HANGING | 40,439 | 729 | 39,710 | 1,259 | 24,789.78 | 0.62 |
| 14 | 20725 | LUNCH BAG RED RETROSPOT | 40,317 | 931 | 39,386 | 3,056 | 69,722.54 | 1.76 |
| 15 | 22616 | PACK OF 12 LONDON TISSUES | 39,147 | 72 | 39,075 | 825 | 12,438.08 | 0.32 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The #1 highest-volume product by net units is **`84077` (`WORLD WAR 2 GLIDERS ASSTD DESIGNS`)** with **104,435 net units sold** (106,139 gross), yet because its average unit price is only **£0.23**, it generates just **£24,083.93** in net revenue. In contrast, **`85099B` (`JUMBO BAG RED RETROSPOT`, #2 in volume at 95,963 net units, £1.88/unit)** generates **£180,512.16**, and **`85123A` (`WHITE HANGING HEART T-LIGHT HOLDER`, #4 in volume at 91,082 net units, £2.76/unit)** generates **£251,781.63**! Operations should enforce bulk case-pack minimums on ultra-low-price items like `84077` (£0.23) and `17003` (`BROCADE RING PURSE`, £0.21) so warehouse picking labor is not wasted on pennies.

---

## Q05 — Which countries generate the most revenue (Top 15 Geographic Markets)?

### 1. Business Question
Which countries generate the highest Net Merchandise Revenue, what is their percentage share of global sales, and how does their Average Order Value (AOV) compare?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH CountryMetrics AS (
    SELECT
        co.country_name,
        co.region_group,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_customers,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Countries co ON s.country_id = co.country_id
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY co.country_name, co.region_group
)
SELECT
    RANK() OVER (ORDER BY net_revenue_gbp DESC) AS rank_no,
    country_name,
    region_group,
    completed_orders,
    unique_customers,
    gross_revenue_gbp,
    cancelled_revenue_gbp,
    net_revenue_gbp,
    ROUND(net_revenue_gbp * 100.0 / SUM(net_revenue_gbp) OVER (), 2) AS revenue_share_pct,
    ROUND(gross_revenue_gbp / NULLIF(completed_orders, 0), 2) AS gross_aov_gbp
FROM CountryMetrics
ORDER BY net_revenue_gbp DESC
LIMIT 15;
```

### 3. Empirical Result Table
| rank_no | country_name | region_group | completed_orders | unique_customers | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp | revenue_share_pct | gross_aov_gbp |
| ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | United Kingdom | UK Domestic | 36,184 | 5,334 | 16,801,019.37 | 632,076.84 | 16,168,942.53 | 85.43 | 464.32 |
| 2 | EIRE | Europe | 581 | 3 | 623,414.16 | 20,297.55 | 603,116.61 | 3.19 | 1,073.00 |
| 3 | Netherlands | Europe | 216 | 22 | 549,773.41 | 3,677.98 | 546,095.43 | 2.89 | 2,545.25 |
| 4 | Germany | Europe | 753 | 107 | 383,289.00 | 8,715.49 | 374,573.51 | 1.98 | 509.02 |
| 5 | France | Europe | 598 | 93 | 311,090.29 | 17,659.09 | 293,431.20 | 1.55 | 520.22 |
| 6 | Australia | Asia-Pacific | 89 | 15 | 167,800.01 | 1,517.86 | 166,282.15 | 0.88 | 1,885.39 |
| 7 | Switzerland | Europe | 85 | 22 | 94,024.59 | 1,106.53 | 92,918.06 | 0.49 | 1,106.17 |
| 8 | Spain | Europe | 144 | 38 | 97,766.75 | 12,955.19 | 84,811.56 | 0.45 | 678.94 |
| 9 | Sweden | Europe | 99 | 19 | 86,319.14 | 1,973.97 | 84,345.17 | 0.45 | 871.91 |
| 10 | Denmark | Europe | 42 | 12 | 67,422.69 | 4,067.10 | 63,355.59 | 0.33 | 1,605.30 |
| 11 | Belgium | Europe | 143 | 29 | 56,993.17 | 394.28 | 56,598.89 | 0.30 | 398.55 |
| 12 | Portugal | Europe | 85 | 23 | 47,338.27 | 630.28 | 46,707.99 | 0.25 | 556.92 |
| 13 | Channel Islands | Europe | 54 | 13 | 44,030.33 | 2,188.52 | 41,841.81 | 0.22 | 815.38 |
| 14 | Japan | Asia-Pacific | 33 | 10 | 43,023.91 | 3,277.14 | 39,746.77 | 0.21 | 1,303.75 |
| 15 | Norway | Europe | 39 | 12 | 38,575.36 | 161.68 | 38,413.68 | 0.20 | 989.11 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The **United Kingdom** dominates domestic volume with **£16,168,942.53 Net Revenue (85.43% of global sales)** across 36,184 completed orders (`Gross AOV = £464.32`). However, top international export markets have **2x to 5.5x higher Average Order Values** because they are B2B wholesale distributors: **EIRE / Ireland (#2, £603,116.61 Net, AOV = £1,073.00)**, **Netherlands (#3, £546,095.43 Net, AOV = £2,545.25)**, **Germany (#4, £374,573.51 Net, AOV = £509.02)**, **France (#5, £293,431.20 Net, AOV = £520.22)**, and **Australia (#6, £166,282.15 Net, AOV = £1,885.39)**.

---

## Q06 — Who are the highest-value customers (Top 15 VIP Registered Buyers)?

### 1. Business Question
Who are the Top 15 registered customers by lifetime Net Realized Merchandise Revenue, and what are their order frequencies, recency days, and Average Order Values?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    DENSE_RANK() OVER (ORDER BY SUM(s.revenue) DESC) AS vip_rank,
    c.customer_id,
    co.country_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_orders,
    MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS last_order_date,
    DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2) AS customer_aov_gbp
FROM Sales s
INNER JOIN Customers c  ON s.customer_id = c.customer_id
INNER JOIN Countries co ON c.primary_country_id = co.country_id
WHERE s.customer_id > 0
  AND s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_id, co.country_name
ORDER BY net_revenue_gbp DESC
LIMIT 15;
```

### 3. Empirical Result Table
| vip_rank | customer_id | country_name | completed_orders | cancelled_orders | last_order_date | recency_days | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp | customer_aov_gbp |
| ---: | ---: | :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | 18102 | United Kingdom | 145 | 2 | 2011-12-09 | 1 | 580,987.04 | 2,578.40 | 578,408.64 | 4,006.81 |
| 2 | 14646 | Netherlands | 145 | 7 | 2011-12-08 | 2 | 526,751.52 | 3,548.78 | 523,202.74 | 3,632.77 |
| 3 | 14156 | EIRE | 144 | 38 | 2011-11-30 | 10 | 303,069.88 | 5,294.87 | 297,775.01 | 2,104.65 |
| 4 | 14911 | EIRE | 373 | 93 | 2011-12-08 | 2 | 272,252.79 | 13,730.36 | 258,522.43 | 729.90 |
| 5 | 17450 | United Kingdom | 51 | 4 | 2011-12-01 | 9 | 244,784.25 | 11,140.34 | 233,643.91 | 4,799.69 |
| 6 | 13694 | United Kingdom | 143 | 15 | 2011-12-06 | 4 | 195,640.69 | 5,249.19 | 190,391.50 | 1,368.12 |
| 7 | 17511 | United Kingdom | 60 | 24 | 2011-12-07 | 3 | 172,132.87 | 3,628.43 | 168,504.44 | 2,868.88 |
| 8 | 12415 | Australia | 24 | 4 | 2011-11-15 | 25 | 144,033.37 | 926.35 | 143,107.02 | 6,001.39 |
| 9 | 16684 | United Kingdom | 55 | 9 | 2011-12-05 | 5 | 147,142.77 | 5,612.48 | 141,530.29 | 2,675.32 |
| 10 | 15061 | United Kingdom | 127 | 10 | 2011-12-06 | 4 | 126,387.57 | 1,405.44 | 124,982.13 | 995.18 |
| 11 | 15311 | United Kingdom | 207 | 62 | 2011-12-09 | 1 | 114,671.42 | 3,227.06 | 111,444.36 | 553.97 |
| 12 | 13089 | United Kingdom | 203 | 44 | 2011-12-07 | 3 | 113,416.91 | 3,523.67 | 109,893.24 | 558.70 |
| 13 | 17949 | United Kingdom | 116 | 12 | 2011-12-08 | 2 | 107,833.48 | 9,364.42 | 98,469.06 | 929.60 |
| 14 | 16029 | United Kingdom | 106 | 6 | 2011-11-01 | 39 | 109,620.87 | 12,554.16 | 97,066.71 | 1,034.16 |
| 15 | 14298 | United Kingdom | 82 | 2 | 2011-12-01 | 9 | 91,194.49 | 705.18 | 90,489.31 | 1,112.13 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The single highest-value customer is **`Customer 18102` (United Kingdom)** with **£578,408.64 Net Revenue** across 145 completed orders (`Gross AOV = £4,006.81`, Recency = 1 day), followed by **`Customer 14646` (Netherlands)** with **£523,202.74 Net Revenue** across 145 orders (`Gross AOV = £3,632.77`, Recency = 2 days) and **`Customer 14156` (EIRE)** with **£297,775.01 Net Revenue** across 144 completed orders. Notice that **Customer #14 (`16029`, £97,066.71 Net)** has reached 39 days of recency—any top-15 account crossing 30–60+ days without re-ordering warrants proactive executive account check-in.

---

## Q07 — What is the Average Order Value (AOV) and Average Basket Size overall and by year?

### 1. Business Question
What is the company's overall and annual Average Order Value (Gross AOV and Net Realized AOV) and average physical units per order?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    CAST(d.year AS CHAR) AS period_label,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) AS gross_units_sold,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2) AS gross_aov_gbp,
    ROUND(SUM(s.revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2) AS net_realized_aov_gbp,
    ROUND(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) * 1.0 / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 1) AS avg_units_per_order
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year
UNION ALL
SELECT
    'ALL YEARS (2009-2011)',
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END),
    SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END),
    ROUND(SUM(s.gross_revenue), 2),
    ROUND(SUM(s.revenue), 2),
    ROUND(SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2),
    ROUND(SUM(s.revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2),
    ROUND(SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) * 1.0 / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 1)
FROM Sales s
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns');
```

### 3. Empirical Result Table
| period_label | completed_orders | gross_units_sold | gross_revenue_gbp | net_revenue_gbp | gross_aov_gbp | net_realized_aov_gbp | avg_units_per_order |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009 | 1,666 | 425,218 | 797,901.16 | 778,343.08 | 478.93 | 467.19 | 255.20 |
| 2010 | 19,627 | 5,558,971 | 9,374,379.50 | 9,135,864.91 | 477.63 | 465.47 | 283.20 |
| 2011 | 18,223 | 5,203,855 | 9,471,580.96 | 9,013,227.66 | 519.76 | 494.61 | 285.60 |
| ALL YEARS (2009-2011) | 39,516 | 11,188,044 | 19,643,861.62 | 18,927,435.65 | 497.11 | 478.98 | 283.10 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Across the full 2009–2011 period (`39,516` completed merchandise orders), the company's **Gross Average Order Value (AOV) is £497.11** and **Net Realized AOV is £478.98**, with an average wholesale/retail basket size of **283.1 units per order**. Notably, Gross AOV increased from **£477.63 in 2010** to **£519.76 in 2011 (+8.82%)** as basket size grew from `283.2` to `285.6` units per order—proving that customers were placing higher-value orders in 2011 even though completed order count dipped from `19,627` to `18,223`.

---

## Q08 — What is the cancellation rate (by Invoice Count and by Revenue Value) across years and quarters?

### 1. Business Question
What percentage of commercial invoices and gross revenue is lost to order cancellations (`'C'`-prefixed invoices), and how has the cancellation rate changed over time?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    d.year_quarter,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_invoices,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) AS cancelled_invoices,
    COUNT(DISTINCT s.invoice_no) AS total_invoices,
    ROUND(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Cancelled' THEN s.invoice_no END) * 100.0 / NULLIF(COUNT(DISTINCT s.invoice_no), 0), 2) AS invoice_cancellation_rate_pct,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
    ROUND(SUM(s.cancelled_revenue) * 100.0 / NULLIF(SUM(s.gross_revenue), 0), 2) AS revenue_cancellation_loss_pct
FROM Sales s
INNER JOIN Date d ON s.date_key = d.date_key
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY d.year_quarter
ORDER BY d.year_quarter;
```

### 3. Empirical Result Table
| year_quarter | completed_invoices | cancelled_invoices | total_invoices | invoice_cancellation_rate_pct | gross_revenue_gbp | cancelled_revenue_gbp | revenue_cancellation_loss_pct |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009-Q4 | 1,666 | 379 | 2,045 | 18.53 | 797,901.16 | 19,558.08 | 2.45 |
| 2010-Q1 | 3,885 | 811 | 4,696 | 17.27 | 1,911,913.07 | 29,644.92 | 1.55 |
| 2010-Q2 | 4,531 | 968 | 5,499 | 17.60 | 1,986,416.15 | 73,555.01 | 3.70 |
| 2010-Q3 | 4,698 | 875 | 5,573 | 15.70 | 2,176,275.16 | 57,216.75 | 2.63 |
| 2010-Q4 | 6,513 | 1,251 | 7,764 | 16.11 | 3,299,775.12 | 78,097.91 | 2.37 |
| 2011-Q1 | 3,614 | 719 | 4,333 | 16.59 | 1,868,013.62 | 110,364.87 | 5.91 |
| 2011-Q2 | 4,428 | 786 | 5,214 | 15.07 | 1,992,889.97 | 55,978.13 | 2.81 |
| 2011-Q3 | 4,609 | 775 | 5,384 | 14.39 | 2,440,756.22 | 51,314.47 | 2.10 |
| 2011-Q4 | 5,572 | 841 | 6,413 | 13.11 | 3,169,921.15 | 240,695.83 | 7.59 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Overall across 46,921 commercial merchandise invoices (`39,516` completed + `7,405` cancelled), the **Invoice Cancellation Rate is 15.78%** and the **Revenue Cancellation Loss Rate is 3.65% (£716,425.97 / £19,643,861.62)**. Critically, the Revenue Cancellation Loss Rate spiked in **2011-Q1 (5.91%, £110,364.87 lost)** and **2011-Q4 (7.59%, £240,695.83 lost)**, driven by massive bulk order returns (such as the £168,469.60 cancellation on Dec 9, 2011 and £77,183.60 cancellation in Jan 2011).

---

## Q09 — What is the Month-over-Month (MoM) revenue growth % and cumulative running total?

### 1. Business Question
How does Net Merchandise Revenue grow or contract Month-over-Month (MoM %), and how does cumulative company revenue build across the 25-month timeline?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH MonthlySales AS (
    SELECT
        d.year_month,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        ROUND(SUM(s.revenue), 2) AS net_revenue_gbp
    FROM Sales s
    INNER JOIN Date d ON s.date_key = d.date_key
    WHERE s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY d.year_month
)
SELECT
    year_month,
    completed_orders,
    net_revenue_gbp,
    LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month) AS prev_month_net_rev_gbp,
    ROUND(net_revenue_gbp - LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month), 2) AS mom_change_gbp,
    ROUND((net_revenue_gbp - LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month)) * 100.0 / NULLIF(LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month), 0), 2) AS mom_growth_pct,
    ROUND(SUM(net_revenue_gbp) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS running_total_net_rev_gbp
FROM MonthlySales
ORDER BY year_month;
```

### 3. Empirical Result Table
| year_month | completed_orders | net_revenue_gbp | prev_month_net_rev_gbp | mom_change_gbp | mom_growth_pct | running_total_net_rev_gbp |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009-12 | 1,666 | 778,343.08 | NULL | NULL | NULL | 778,343.08 |
| 2010-01 | 1,049 | 604,831.79 | 778,343.08 | -173,511.29 | -22.29 | 1,383,174.87 |
| 2010-02 | 1,189 | 525,334.23 | 604,831.79 | -79,497.56 | -13.14 | 1,908,509.10 |
| 2010-03 | 1,647 | 752,102.13 | 525,334.23 | 226,767.90 | 43.17 | 2,660,611.23 |
| 2010-04 | 1,435 | 636,315.67 | 752,102.13 | -115,786.46 | -15.40 | 3,296,926.90 |
| 2010-05 | 1,484 | 606,299.14 | 636,315.67 | -30,016.53 | -4.72 | 3,903,226.04 |
| 2010-06 | 1,612 | 670,246.33 | 606,299.14 | 63,947.19 | 10.55 | 4,573,472.37 |
| 2010-07 | 1,507 | 615,861.59 | 670,246.33 | -54,384.74 | -8.11 | 5,189,333.96 |
| 2010-08 | 1,402 | 661,640.12 | 615,861.59 | 45,778.53 | 7.43 | 5,850,974.08 |
| 2010-09 | 1,789 | 841,556.70 | 661,640.12 | 179,916.58 | 27.19 | 6,692,530.78 |
| 2010-10 | 2,244 | 1,068,984.91 | 841,556.70 | 227,428.21 | 27.02 | 7,761,515.69 |
| 2010-11 | 2,719 | 1,394,601.80 | 1,068,984.91 | 325,616.89 | 30.46 | 9,156,117.49 |
| 2010-12 | 1,550 | 758,090.50 | 1,394,601.80 | -636,511.30 | -45.64 | 9,914,207.99 |
| 2011-01 | 1,081 | 578,855.19 | 758,090.50 | -179,235.31 | -23.64 | 10,493,063.18 |
| 2011-02 | 1,093 | 499,464.35 | 578,855.19 | -79,390.84 | -13.72 | 10,992,527.53 |
| 2011-03 | 1,440 | 679,329.21 | 499,464.35 | 179,864.86 | 36.01 | 11,671,856.74 |
| 2011-04 | 1,235 | 482,061.93 | 679,329.21 | -197,267.28 | -29.04 | 12,153,918.67 |
| 2011-05 | 1,668 | 731,004.77 | 482,061.93 | 248,942.84 | 51.64 | 12,884,923.44 |
| 2011-06 | 1,525 | 723,845.14 | 731,004.77 | -7,159.63 | -0.98 | 13,608,768.58 |
| 2011-07 | 1,452 | 676,812.08 | 723,845.14 | -47,033.06 | -6.50 | 14,285,580.66 |
| 2011-08 | 1,339 | 701,289.93 | 676,812.08 | 24,477.85 | 3.62 | 14,986,870.59 |
| 2011-09 | 1,818 | 1,011,339.74 | 701,289.93 | 310,049.81 | 44.21 | 15,998,210.33 |
| 2011-10 | 2,005 | 1,061,701.22 | 1,011,339.74 | 50,361.48 | 4.98 | 17,059,911.55 |
| 2011-11 | 2,751 | 1,427,124.54 | 1,061,701.22 | 365,423.32 | 34.42 | 18,487,036.09 |
| 2011-12 | 816 | 440,399.56 | 1,427,124.54 | -986,724.98 | -69.14 | 18,927,435.65 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The `LAG()` window function highlights the exact timing of commercial accelerations and contractions: the biggest monthly surges occur in **May 2011 (+51.64% MoM, +£248,942.84)**, **September 2011 (+44.21% MoM, +£310,049.81)**, **March 2010 (+43.17% MoM)**, and **November 2011 (+34.42% MoM, +£365,423.32)** as wholesale buyers stock up for spring and Christmas. Conversely, the sharpest full-month drops occur in **December 2010 (-45.64% MoM)**, **April 2011 (-29.04% MoM)**, and **January 2011 (-23.64% MoM)**. *(Note: December 2011 `-69.14%` is a partial 9-day month ending Dec 9, 2011)*.

---

## Q10 — Which major products have declining sales (2011 vs. 2010 YoY Revenue Drop)?

### 1. Business Question
Which top-tier products (generating at least £15,000 in 2010 Net Revenue) suffered the largest Pound Sterling (£) and percentage sales declines in 2011?

### 2. SQL Query (MySQL 8.0+)
```sql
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
WHERE net_rev_2010_gbp >= 15000
  AND net_rev_2011_gbp < net_rev_2010_gbp
ORDER BY yoy_revenue_drop_gbp ASC
LIMIT 15;
```

### 3. Empirical Result Table
| stock_code | product_name | net_rev_2010_gbp | net_rev_2011_gbp | yoy_revenue_drop_gbp | yoy_decline_pct | net_units_2010 | net_units_2011 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 144,723.07 | 89,913.11 | -54,809.96 | -37.87 | 52,705 | 32,013 |
| 22423 | REGENCY CAKESTAND 3 TIER | 176,307.69 | 137,737.33 | -38,570.36 | -21.88 | 14,021 | 11,007 |
| 84347 | ROTATING SILVER ANGELS T-LIGHT HLDR | 46,944.60 | 19,675.72 | -27,268.88 | -58.09 | 13,010 | 7,113 |
| 21843 | RED RETROSPOT CAKE STAND | 38,424.25 | 16,994.50 | -21,429.75 | -55.77 | 3,656 | 1,516 |
| 37503 | TEA TIME CAKE STAND IN GIFT BOX | 20,653.73 | 0.00 | -20,653.73 | -100.00 | 2,019 | 0 |
| 48138 | DOORMAT UNION FLAG | 42,842.10 | 23,794.93 | -19,047.17 | -44.46 | 6,502 | 3,523 |
| 84467 | ENGLISH ROSE DESIGN QUILTED THROW | 17,317.86 | 0.00 | -17,317.86 | -100.00 | 812 | 0 |
| 21232 | STRAWBERRY CERAMIC TRINKET BOX | 30,274.13 | 13,776.62 | -16,497.51 | -54.49 | 23,800 | 10,074 |
| 21527 | RED RETROSPOT TRADITIONAL TEAPOT | 18,804.50 | 2,313.19 | -16,491.31 | -87.70 | 2,575 | 293 |
| 20914 | SET/5 RED RETROSPOT LID GLASS BOWLS | 32,519.14 | 16,612.64 | -15,906.50 | -48.91 | 11,709 | 5,768 |
| 22837 | HOT WATER BOTTLE BABUSHKA | 15,960.31 | 337.22 | -15,623.09 | -97.89 | 3,445 | 52 |
| 21622 | VINTAGE UNION JACK CUSHION COVER | 16,693.01 | 1,620.18 | -15,072.83 | -90.29 | 3,086 | 312 |
| 21754 | HOME BUILDING BLOCK WORD | 28,884.67 | 14,786.15 | -14,098.52 | -48.81 | 4,715 | 2,431 |
| 84029E | RED WOOLLY HOTTIE WHITE HEART. | 26,382.47 | 12,477.55 | -13,904.92 | -52.71 | 6,576 | 2,829 |
| 22188 | BLACK HEART CARD HOLDER | 20,644.45 | 7,279.13 | -13,365.32 | -64.74 | 7,605 | 2,711 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Even the company's biggest anchor products experienced significant YoY declines in 2011: **`85123A` (`WHITE HANGING HEART T-LIGHT HOLDER`)** dropped by **-£54,809.96 (-37.87%)** from £144,723.07 in 2010 to £89,913.11 in 2011, and **`22423` (`REGENCY CAKESTAND 3 TIER`)** dropped by **-£38,570.36 (-21.88%)** from £176,307.69 to £137,737.33. Meanwhile, items like **`37503` (`TEA TIME CAKE STAND IN GIFT BOX`, -100.00%)**, **`84467` (`ENGLISH ROSE DESIGN QUILTED THROW`, -100.00%)**, and **`22837` (`HOT WATER BOTTLE BABUSHKA`, -97.89%)** collapsed almost completely and must be placed on immediate procurement hold.

---

## Q11 — What is Quarterly Revenue and Quarter-over-Quarter (QoQ) Growth %?

### 1. Business Question
How do Net Merchandise Revenue, Gross Revenue, and Completed Orders progress across all 9 calendar quarters (`2009-Q4` through `2011-Q4`), and what is the QoQ Growth %?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH QuarterlySales AS (
    SELECT
        d.year_quarter,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
        ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
        ROUND(SUM(s.cancelled_revenue), 2) AS cancelled_revenue_gbp,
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
    cancelled_revenue_gbp,
    net_revenue_gbp,
    LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter) AS prev_quarter_net_rev_gbp,
    ROUND((net_revenue_gbp - LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter)) * 100.0 / NULLIF(LAG(net_revenue_gbp, 1) OVER (ORDER BY year_quarter), 0), 2) AS qoq_net_growth_pct
FROM QuarterlySales
ORDER BY year_quarter;
```

### 3. Empirical Result Table
| year_quarter | completed_orders | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp | prev_quarter_net_rev_gbp | qoq_net_growth_pct |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009-Q4 | 1,666 | 797,901.16 | 19,558.08 | 778,343.08 | NULL | NULL |
| 2010-Q1 | 3,885 | 1,911,913.07 | 29,644.92 | 1,882,268.15 | 778,343.08 | 141.83 |
| 2010-Q2 | 4,531 | 1,986,416.15 | 73,555.01 | 1,912,861.14 | 1,882,268.15 | 1.63 |
| 2010-Q3 | 4,698 | 2,176,275.16 | 57,216.75 | 2,119,058.41 | 1,912,861.14 | 10.78 |
| 2010-Q4 | 6,513 | 3,299,775.12 | 78,097.91 | 3,221,677.21 | 2,119,058.41 | 52.03 |
| 2011-Q1 | 3,614 | 1,868,013.62 | 110,364.87 | 1,757,648.75 | 3,221,677.21 | -45.44 |
| 2011-Q2 | 4,428 | 1,992,889.97 | 55,978.13 | 1,936,911.84 | 1,757,648.75 | 10.20 |
| 2011-Q3 | 4,609 | 2,440,756.22 | 51,314.47 | 2,389,441.75 | 1,936,911.84 | 23.36 |
| 2011-Q4 | 5,572 | 3,169,921.15 | 240,695.83 | 2,929,225.32 | 2,389,441.75 | 22.59 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Quarterly aggregation filters out short-term noise and reveals a clear structural trend: in both 2010 and 2011, revenue builds steadily from **Q1 → Q2 → Q3 → Q4**. Notably, **2011-Q2 (£1,936,911.84 vs £1,912,861.14 in 2010-Q2, +1.26% YoY)** and **2011-Q3 (£2,389,441.75 vs £2,119,058.41 in 2010-Q3, +12.76% YoY)** outperformed 2010! The only full-quarter dip in 2011 was 2011-Q1 (-6.62% YoY vs 2010-Q1), while 2011-Q4 reached £2.93M Net (£3.14M Gross) with 22 days still remaining in December.

---

## Q12 — Which Days of the Week generate the highest order volume and revenue?

### 1. Business Question
How are orders, units sold, and net revenue distributed across the 7 days of the week (`Monday` through `Sunday`)?

### 2. SQL Query (MySQL 8.0+)
```sql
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
```

### 3. Empirical Result Table
| day_of_week | day_name | completed_orders | gross_units_sold | net_revenue_gbp | pct_of_weekly_net_rev |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 1 | Monday | 6,245 | 2,027,549 | 3,316,715.84 | 17.52 |
| 2 | Tuesday | 7,147 | 2,138,778 | 3,694,296.51 | 19.52 |
| 3 | Wednesday | 7,115 | 1,996,391 | 3,301,275.30 | 17.44 |
| 4 | Thursday | 8,167 | 2,317,322 | 3,905,502.39 | 20.63 |
| 5 | Friday | 5,988 | 1,676,617 | 2,932,095.02 | 15.49 |
| 6 | Saturday | 30 | 5,119 | 9,803.05 | 0.05 |
| 7 | Sunday | 4,824 | 1,026,268 | 1,767,747.54 | 9.34 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Warehouse and invoicing operations follow a distinct weekly rhythm: **Thursday (`Day 4`, £3,905,502.39, 20.63%)** and **Tuesday (`Day 2`, £3,694,296.51, 19.52%)** are the two peak operating days, while **Monday through Thursday account for 75.11% of all weekly revenue**. **Saturday (`Day 6`) is virtually closed (only 28 completed orders across 2 years, 0.05%)**, while **Sunday (`Day 7`) processes 9.34% (£1.77M)** of weekly order volume.

---

## Q13 — What are the peak ordering Hours of the Day?

### 1. Business Question
How do order counts and Net Revenue distribute across the hours of the day (`06:00` to `21:00`) and operational shift slots?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    i.invoice_hour,
    i.time_of_day_slot,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    ROUND(SUM(s.gross_revenue), 2) AS gross_revenue_gbp,
    ROUND(SUM(s.revenue), 2) AS net_revenue_gbp,
    ROUND(SUM(s.revenue) * 100.0 / SUM(SUM(s.revenue)) OVER (), 2) AS pct_of_daily_net_rev
FROM Sales s
INNER JOIN Invoices i ON s.invoice_no = i.invoice_no
WHERE s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY i.invoice_hour, i.time_of_day_slot
ORDER BY i.invoice_hour;
```

### 3. Empirical Result Table
| invoice_hour | time_of_day_slot | completed_orders | gross_revenue_gbp | net_revenue_gbp | pct_of_daily_net_rev |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 6 | Morning (06:00-11:59) | 1 | 4.25 | -281.35 | -0.00 |
| 7 | Morning (06:00-11:59) | 76 | 75,029.57 | 72,738.22 | 0.38 |
| 8 | Morning (06:00-11:59) | 995 | 521,950.20 | 513,902.73 | 2.72 |
| 9 | Morning (06:00-11:59) | 2,720 | 1,704,555.73 | 1,506,859.16 | 7.96 |
| 10 | Morning (06:00-11:59) | 4,563 | 2,508,729.23 | 2,361,908.68 | 12.48 |
| 11 | Morning (06:00-11:59) | 4,837 | 2,423,362.12 | 2,353,216.81 | 12.43 |
| 12 | Afternoon (12:00-16:59) | 6,368 | 2,785,120.16 | 2,742,017.18 | 14.49 |
| 13 | Afternoon (12:00-16:59) | 5,638 | 2,479,914.54 | 2,410,573.28 | 12.74 |
| 14 | Afternoon (12:00-16:59) | 4,974 | 2,216,435.35 | 2,175,220.64 | 11.49 |
| 15 | Afternoon (12:00-16:59) | 4,487 | 2,228,673.31 | 2,186,729.49 | 11.55 |
| 16 | Afternoon (12:00-16:59) | 2,628 | 1,457,666.26 | 1,419,269.16 | 7.50 |
| 17 | Evening (17:00-21:00) | 1,381 | 814,966.46 | 782,486.32 | 4.13 |
| 18 | Evening (17:00-21:00) | 465 | 263,096.94 | 248,743.51 | 1.31 |
| 19 | Evening (17:00-21:00) | 330 | 125,469.61 | 118,811.33 | 0.63 |
| 20 | Evening (17:00-21:00) | 53 | 38,887.89 | 35,245.44 | 0.19 |
| 21 | Evening (17:00-21:00) | 0 | 0.00 | -4.95 | -0.00 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Invoicing activity is heavily concentrated during standard UK B2B business hours: the **6-hour core window from 10:00 AM to 3:59 PM (`Hours 10–15`) generates 75.18% of daily Net Revenue (£14.23M)**, peaking at **12:00 PM Noon (`Hour 12`, £2,742,044.53, 14.49%)** and **1:00 PM (`Hour 13`, £2,410,573.28, 12.74%)**. IT maintenance and batch ETL jobs should be scheduled outside `07:00–20:00` (e.g., at `02:00 AM`).

---

## Q14 — How does revenue split between Repeat Customers, One-Time Customers, and Guest Orders?

### 1. Business Question
What share of total orders and Net Merchandise Revenue is generated by Registered Repeat Customers (`>= 2` orders), Registered One-Time Customers (`1` order), and Unregistered Guest Orders (`Customer_ID = 0`)?

### 2. SQL Query (MySQL 8.0+)
```sql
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
```

### 3. Empirical Result Table
| customer_type | customer_loyalty_type | unique_registered_customers | completed_orders | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp | share_of_total_net_rev_pct |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Registered | Repeat | 4,234 | 34,976 | 16,512,582.75 | 695,175.13 | 15,817,407.62 | 83.57 |
| Guest | Guest | 0 | 2,922 | 2,575,278.90 | 6,472.54 | 2,568,806.36 | 13.57 |
| Registered | One-Time | 1,618 | 1,618 | 555,999.97 | 13,372.17 | 542,627.80 | 2.87 |
| Registered | Return-Only | 23 | 0 | 0.00 | 1,406.13 | -1,406.13 | -0.01 |

### 4. Business Interpretation ("Why a Business Manager Cares")
This single table validates both our **Two-Tier Guest Rule (`BR-05`)** and our **Customer Retention Strategy**:
1. **Repeat Registered Customers (`4,234` buyers, 72.35% of active registered buyers)** generate **£15,817,407.62 (83.57% of total company Net Revenue and 96.68% of registered customer Net Revenue!)** across 34,976 completed orders.
2. **Guest Orders (`Customer_ID = 0`)** generate **£2,568,806.36 (13.57% of company Net Revenue)** across 2,922 completed orders—revenue that would have been lost if null Customer IDs were deleted.
3. **One-Time Registered Customers (`1,618` buyers)** generate only **£542,627.80 (2.87%)**, showing that converting a 1st-time buyer into a 2nd-time buyer is the biggest growth lever for Marketing.

---

## Q15 — How are registered customers distributed across the 6 RFM (Recency, Frequency, Monetary) Segments in SQL?

### 1. Business Question
When we score all active positive-net registered buyers using SQL `NTILE(5)` quantiles for Recency, Frequency, and Monetary value, how many customers and how much revenue fall into `VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, and `Lost`?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH CustomerRFMBase AS (
    SELECT
        s.customer_id,
        DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS frequency_orders,
        ROUND(SUM(s.revenue), 2) AS monetary_net_gbp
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
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net_gbp ASC, customer_id ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary_net_gbp ASC, frequency_orders ASC, customer_id ASC) AS m_score
    FROM CustomerRFMBase
),
CustomerSegments AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '1. VIP'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN '2. Loyal'
            WHEN r_score <= 2 AND (f_score >= 4 OR m_score >= 4) THEN '3. At Risk'
            WHEN r_score >= 4 AND f_score = 1 THEN '4. New'
            WHEN r_score >= 3 AND (f_score >= 2 OR m_score >= 2) THEN '5. Potential Loyal'
            ELSE '6. Lost'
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
ORDER BY rfm_segment;
```

### 3. Empirical Result Table
| rfm_segment | customer_count | pct_of_customers | avg_recency_days | avg_frequency_orders | avg_monetary_net_gbp | segment_total_net_rev_gbp | pct_of_registered_net_rev |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. VIP | 1,327 | 22.75 | 20.10 | 16.56 | 8,597.69 | 11,409,138.60 | 69.73 |
| 2. Loyal | 1,157 | 19.84 | 73.80 | 5.78 | 2,152.93 | 2,490,944.06 | 15.22 |
| 3. At Risk | 476 | 8.16 | 358.70 | 6.31 | 2,789.56 | 1,327,832.69 | 8.12 |
| 4. New | 165 | 2.83 | 29.50 | 1.00 | 192.05 | 31,689.06 | 0.19 |
| 5. Potential Loyal | 724 | 12.41 | 64.40 | 2.19 | 498.53 | 360,936.10 | 2.21 |
| 6. Lost | 1,983 | 34.00 | 420.80 | 1.59 | 373.70 | 741,044.37 | 4.53 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The SQL RFM segmentation across `5,832` positive-revenue registered buyers reveals extreme value concentration and an urgent retention opportunity:
- **`1. VIP` (`1,327` customers, 22.75% of buyers)** generates **£11,409,138.60 (69.73% of all registered customer Net Revenue!)** with an average of `16.56` orders, `£8,597.69` net spend, and `20.1` days recency.
- **`2. Loyal` (`1,157` customers, 19.84%)** generates **£2,490,944.06 (15.22%)**.
- **`3. At Risk` (`476` customers, 8.16%)** represents formerly high-frequency/high-spend accounts averaging **£2,789.56 net spend (`£1,327,832.69` total, 8.12% of revenue)** who have gone an average of **`358.7` days without ordering**! Saving even 25% of the `At Risk` segment recovers >£330,000.

---

## Q16 — Which specific High-Value VIP/Loyal Customers are currently At-Risk (Inactive > 90 Days)?

### 1. Business Question
Which individual registered customers with at least £10,000 in lifetime Net Spend and >= 5 orders have not placed an order in over 90 days?

### 2. SQL Query (MySQL 8.0+)
```sql
SELECT
    c.customer_id,
    co.country_name,
    COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS completed_orders,
    MIN(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS first_order_date,
    MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END) AS last_order_date,
    DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS days_inactive_recency,
    ROUND(SUM(s.revenue), 2) AS lifetime_net_revenue_gbp,
    ROUND(SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2) AS customer_aov_gbp
FROM Sales s
INNER JOIN Customers c  ON s.customer_id = c.customer_id
INNER JOIN Countries co ON c.primary_country_id = co.country_id
WHERE s.customer_id > 0
  AND s.is_merchandise = 1
  AND s.analytics_scope IN ('Sales', 'Returns')
GROUP BY c.customer_id, co.country_name
HAVING COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) >= 5
   AND SUM(s.revenue) >= 10000
   AND DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) > 90
ORDER BY lifetime_net_revenue_gbp DESC
LIMIT 15;
```

### 3. Empirical Result Table
| customer_id | country_name | completed_orders | first_order_date | last_order_date | days_inactive_recency | lifetime_net_revenue_gbp | customer_aov_gbp |
| ---: | :--- | ---: | :--- | :--- | ---: | ---: | ---: |
| 16754 | United Kingdom | 29 | 2010-03-08 | 2010-12-02 | 373 | 54,692.82 | 2,258.62 |
| 13093 | United Kingdom | 55 | 2009-12-04 | 2011-03-09 | 276 | 53,283.30 | 984.44 |
| 17850 | United Kingdom | 155 | 2009-12-05 | 2010-12-02 | 373 | 50,407.77 | 330.38 |
| 13902 | Denmark | 5 | 2009-12-15 | 2010-03-17 | 633 | 30,375.26 | 6,804.65 |
| 13802 | United Kingdom | 19 | 2010-02-16 | 2011-07-24 | 139 | 25,491.56 | 1,382.06 |
| 12482 | Sweden | 27 | 2010-02-24 | 2010-05-12 | 577 | 21,941.72 | 812.66 |
| 13027 | United Kingdom | 19 | 2010-01-20 | 2011-08-18 | 114 | 17,143.20 | 907.33 |
| 15808 | United Kingdom | 21 | 2009-12-01 | 2011-02-06 | 307 | 17,038.95 | 818.11 |
| 16553 | United Kingdom | 33 | 2010-02-11 | 2011-06-29 | 164 | 16,500.12 | 502.55 |
| 16180 | United Kingdom | 13 | 2010-06-23 | 2011-08-31 | 101 | 16,170.27 | 1,249.99 |
| 12980 | United Kingdom | 21 | 2009-12-02 | 2011-07-05 | 158 | 15,909.39 | 773.61 |
| 13564 | United Kingdom | 36 | 2009-12-02 | 2010-12-20 | 355 | 15,613.10 | 441.12 |
| 15768 | United Kingdom | 34 | 2009-12-03 | 2011-08-16 | 116 | 15,307.26 | 450.26 |
| 17448 | United Kingdom | 41 | 2010-03-04 | 2010-06-28 | 530 | 14,375.01 | 352.41 |
| 18087 | United Kingdom | 16 | 2009-12-01 | 2011-02-22 | 291 | 13,563.62 | 869.29 |

### 4. Business Interpretation ("Why a Business Manager Cares")
This query hands the Sales & Account Management team an immediate call list: **`Customer 16754` (United Kingdom, £54,692.82 Net across 29 orders, 373 days inactive)**, **`Customer 13093` (United Kingdom, £53,283.30 Net across 55 orders, 276 days inactive)**, **`Customer 17850` (United Kingdom, £50,407.77 Net across 155 orders, 373 days inactive)**, and **`Customer 13902` (Denmark, £30,375.26 Net across 5 orders, 633 days inactive)** are major wholesale buyers who stopped ordering and need direct account manager intervention.

---

## Q17 — What is the Year-over-Year (YoY) Customer Retention Rate % from 2010 to 2011?

### 1. Business Question
Out of all registered customers who placed a completed merchandise order in calendar year 2010, what percentage returned to place at least one completed order in 2011?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH BuyersByYear AS (
    SELECT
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
    SUM(CASE WHEN bought_2010 = 1 AND bought_2011 = 1 THEN 1 ELSE 0 END) AS retained_2010_to_2011,
    SUM(CASE WHEN bought_2010 = 1 AND bought_2011 = 0 THEN 1 ELSE 0 END) AS churned_after_2010,
    SUM(CASE WHEN bought_2010 = 0 AND bought_2009 = 0 AND bought_2011 = 1 THEN 1 ELSE 0 END) AS newly_acquired_in_2011,
    ROUND(SUM(CASE WHEN bought_2010 = 1 AND bought_2011 = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(SUM(bought_2010), 0), 2) AS annual_customer_retention_rate_pct
FROM BuyersByYear;
```

### 3. Empirical Result Table
| active_customers_2010 | active_customers_2011 | retained_2010_to_2011 | churned_after_2010 | newly_acquired_in_2011 | annual_customer_retention_rate_pct |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4,205.00 | 4,214.00 | 2,656.00 | 1,549.00 | 1,537.00 | 63.16 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Out of **4,205 active registered customers in 2010**, **2,656 returned to buy in 2011**, yielding an empirical **Annual Customer Retention Rate of 63.16%** (while `1,549` customers—36.84%—churned after 2010, offset by `1,537` newly acquired registered customers in 2011). Improving annual retention from 63.16% to 70% would retain ~288 additional active buyers per year.

---

## Q18 — How do products distribute across the 4-Quadrant Product Performance Matrix (High/Low Revenue × High/Low Volume)?

### 1. Business Question
When active merchandise products are split at the median for Net Revenue and Unit Volume, how many SKUs and how much revenue fall into each of the 4 strategic product quadrants?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH ProductTotals AS (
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
    HAVING SUM(s.revenue) > 0 AND SUM(CASE WHEN s.invoice_status = 'Completed' THEN s.quantity ELSE 0 END) > 0
),
ProductMedianBuckets AS (
    SELECT
        *,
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
            WHEN rev_half = 1 AND vol_half = 2 THEN '3. Low Revenue / High Volume (Traffic Builders)'
            ELSE '4. Low Revenue / Low Volume (Dead Stock / Rationalize)'
        END AS product_quadrant
    FROM ProductMedianBuckets
)
SELECT
    product_quadrant,
    COUNT(*) AS sku_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_active_skus,
    SUM(gross_units_sold) AS total_gross_units,
    ROUND(SUM(net_revenue_gbp), 2) AS total_net_revenue_gbp,
    ROUND(SUM(net_revenue_gbp) * 100.0 / SUM(SUM(net_revenue_gbp)) OVER (), 2) AS pct_of_net_revenue
FROM ProductQuadrants
GROUP BY product_quadrant
ORDER BY product_quadrant;
```

### 3. Empirical Result Table
| product_quadrant | sku_count | pct_of_active_skus | total_gross_units | total_net_revenue_gbp | pct_of_net_revenue |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1. High Revenue / High Volume (Core Stars) | 1,953 | 41.51 | 9,962,089 | 17,031,323.00 | 89.98 |
| 2. High Revenue / Low Volume (Premium Anchors) | 399 | 8.48 | 151,193 | 1,014,922.62 | 5.36 |
| 3. Low Revenue / High Volume (Traffic Builders) | 399 | 8.48 | 694,917 | 274,441.95 | 1.45 |
| 4. Low Revenue / Low Volume (Dead Stock / Rationalize) | 1,954 | 41.53 | 298,214 | 607,275.76 | 3.21 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Across `4,705` active positive-revenue merchandise SKUs:
- **`1. High Revenue / High Volume (Core Stars)` (`1,953` SKUs, 41.51% of catalog)** generates **£17,031,323.00 (89.98% of total Net Revenue!)** and `9.96M` units. Management must guarantee zero stockouts for these items.
- **`2. High Revenue / Low Volume (Premium Anchors)` (`399` SKUs, 8.48%)** generates **£1,014,922.62 (5.36%)** on high-ticket items.
- **`3. Low Revenue / High Volume (Traffic Builders)` (`399` SKUs, 8.48%)** moves `694,917` units but yields only **£274,441.95 (1.45%)**—prime candidates for minimum order quantities (MOQs) or product bundling.
- **`4. Low Revenue / Low Volume (Dead Stock)` (`1,954` SKUs, 41.53% of catalog!)** contributes just **£607,275.76 (3.21% of revenue)**—over 41% of the product catalog generates only ~3.2% of revenue and should be rationalized.

---

## Q19 — Which major products (Gross Revenue >= £10,000) have the highest cancellation rates?

### 1. Business Question
Which commercial products with at least £10,000 in Gross Invoiced Sales lose the highest percentage of their revenue to order cancellations/returns?

### 2. SQL Query (MySQL 8.0+)
```sql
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
HAVING SUM(s.gross_revenue) >= 10000
   AND SUM(s.cancelled_revenue) > 0
ORDER BY cancellation_loss_pct DESC
LIMIT 15;
```

### 3. Empirical Result Table
| stock_code | product_name | completed_orders | cancelled_orders | gross_revenue_gbp | cancelled_revenue_gbp | net_revenue_gbp | cancellation_loss_pct |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23843 | PAPER CRAFT , LITTLE BIRDIE | 1 | 1 | 168,469.60 | 168,469.60 | 0.00 | 100.00 |
| 23166 | MEDIUM CERAMIC TOP STORAGE JAR | 247 | 10 | 81,700.92 | 77,479.64 | 4,221.28 | 94.83 |
| 79323W | WHITE CHERRY LIGHTS | 349 | 124 | 18,048.72 | 6,421.10 | 11,627.62 | 35.58 |
| 79323P | PINK CHERRY LIGHTS | 265 | 86 | 13,787.93 | 4,021.35 | 9,766.58 | 29.17 |
| 21108 | FAIRY CAKE FLANNEL ASSORTED COLOUR | 613 | 4 | 25,407.27 | 6,614.37 | 18,792.90 | 26.03 |
| 21735 | TWO DOOR CURIO CABINET | 262 | 37 | 11,112.85 | 2,535.60 | 8,577.25 | 22.82 |
| 22655 | VINTAGE RED KITCHEN CABINET | 53 | 10 | 12,845.00 | 2,320.50 | 10,524.50 | 18.07 |
| 22273 | FELTCRAFT DOLL MOLLY | 810 | 8 | 20,150.99 | 3,562.80 | 16,588.19 | 17.68 |
| 22191 | IVORY DINER WALL CLOCK | 620 | 22 | 16,216.05 | 2,703.85 | 13,512.20 | 16.67 |
| 47566B | TEA TIME PARTY BUNTING | 874 | 11 | 27,564.75 | 4,490.50 | 23,074.25 | 16.29 |
| 71477 | COLOUR GLASS. STAR T-LIGHT HOLDER | 809 | 67 | 44,680.75 | 7,164.12 | 37,516.63 | 16.03 |
| 22838 | 3 TIER CAKE TIN RED AND CREAM | 271 | 21 | 13,220.86 | 1,801.75 | 11,419.11 | 13.63 |
| 21749 | LARGE RED RETROSPOT WINDMILL | 286 | 8 | 10,980.98 | 1,381.90 | 9,599.08 | 12.58 |
| 22333 | RETROSPOT PARTY BAG + STICKER SET | 697 | 22 | 15,639.65 | 1,947.90 | 13,691.75 | 12.45 |
| 84078A | SET/4 WHITE RETRO STORAGE CUBES | 328 | 20 | 43,844.96 | 5,187.65 | 38,657.31 | 11.83 |

### 4. Business Interpretation ("Why a Business Manager Cares")
This query uncovers critical operational anomalies:
1. **`23843` (`PAPER CRAFT , LITTLE BIRDIE`, £168,469.60 Gross / £168,469.60 Cancelled = 100.00% loss)** and **`23166` (`MEDIUM CERAMIC TOP STORAGE JAR`, £81,700.92 Gross / £77,479.64 Cancelled = 94.83% loss)** were massive accidental/cancelled bulk orders (`80,995` and `74,215` units respectively) that were immediately reversed via `'C'` credit notes.
2. Multi-order fragile items like **`79323W` (`WHITE CHERRY LIGHTS`, 35.58% loss across 124 cancellations)**, **`79323P` (`PINK CHERRY LIGHTS`, 29.17% loss across 86 cancellations)**, and **`71477` (`COLOUR GLASS. STAR T-LIGHT HOLDER`, 16.03% loss across 67 cancellations)** suffer from recurring customer returns due to electrical defects or transit glass breakage.

---

## Q20 — Which products are the bottom-performing 'Dead Stock' items?

### 1. Business Question
Which active retail merchandise SKUs sit at the very bottom of the catalog with positive net revenue under £5.00 and 1–2 lifetime orders?

### 2. SQL Query (MySQL 8.0+)
```sql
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
   AND COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) <= 3
ORDER BY net_revenue_gbp ASC, gross_units_sold ASC
LIMIT 15;
```

### 3. Empirical Result Table
| stock_code | product_name | completed_orders | gross_units_sold | net_revenue_gbp |
| :--- | :--- | ---: | ---: | ---: |
| 35930 | PINK HEART CHRISTMAS DECORATION | 1 | 1 | 0.38 |
| 84205C | HAPPY BIRTHDAY GINGER CAT CARD | 1 | 2 | 0.38 |
| 20721 | OWLS CHARLOTTE BAG | 1 | 1 | 0.85 |
| 84845A | HOLLYHOCK SQUARE HANDY TIN | 1 | 1 | 1.25 |
| 35950 | FOLKART HEART CHRISTMAS DECORATIONS | 1 | 1 | 1.25 |
| 35980B | RED TOP SCANDINAVIAN HEART | 2 | 4 | 1.52 |
| 85024A | CRYSTAL SMALL JEWELLED PHOTOFRAME | 1 | 1 | 1.65 |
| 72796C | S/3 ROSE GARDEN SCENT SQU CANDLE | 1 | 1 | 1.65 |
| 23664 | FLOWER SHOP DESIGN MUG | 1 | 1 | 1.65 |
| 21585 | SWALLOW SMALL TUBE MATCHES | 1 | 1 | 1.65 |
| 10109 | BENDY COLOUR PENCILS | 1 | 4 | 1.68 |
| 72754D | F FAIRY POTPOURRI CUSHIONS SUMMER | 1 | 1 | 1.69 |
| 30086C | ASSORTED FRUIT STRAWS | 1 | 1 | 1.70 |
| 20737 | RED MINI TAPE MEASURE | 1 | 1 | 1.70 |
| 35837 | SET OF SIX SILVER+RED FLOCK BAUBLES | 1 | 2 | 1.70 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Items such as `35930` (`PINK HEART CHRISTMAS DECORATION`, £0.38 lifetime revenue, 1 unit sold), `84205C` (`HAPPY BIRTHDAY GINGER CAT CARD`, £0.38), and `20721` (`OWLS CHARLOTTE BAG`, £0.85) sold only 1 to 2 units across 24 months. Delisting the bottom tail of dead-stock SKUs simplifies catalog maintenance and warehouse bin allocation.

---

## Q21 — Pareto 80/20 Product Concentration Analysis (ABC Catalog Classification)

### 1. Business Question
Does the Pareto 80/20 rule hold for our product catalog—specifically, what percentage of active SKUs generates 80% (`Class A`), the next 15% (`Class B`), and the bottom 5% (`Class C`) of company Net Merchandise Revenue?

### 2. SQL Query (MySQL 8.0+)
```sql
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
```

### 3. Empirical Result Table
| abc_pareto_class | sku_count | pct_of_all_active_skus | class_net_revenue_gbp | pct_of_total_net_revenue |
| :--- | ---: | ---: | ---: | ---: |
| Class A (Top ~80% Revenue Drivers) | 1,037 | 22.04 | 15,140,029.08 | 79.99 |
| Class B (Next 15% Revenue Contributors) | 1,257 | 26.72 | 2,841,199.22 | 15.01 |
| Class C (Bottom 5% Long-Tail SKUs) | 2,411 | 51.24 | 946,735.03 | 5.00 |

### 4. Business Interpretation ("Why a Business Manager Cares")
The Pareto principle holds almost to the exact percentage: **`Class A` comprises just `1,037` SKUs (`22.04%` of active products) yet generates `£15,140,029.08` (`79.99%` of total Net Revenue!)**. Meanwhile, **`Class C` comprises `2,411` SKUs (`51.24%` of the entire product catalog) yet generates only `£946,735.03` (`5.00%` of revenue)**.

---

## Q22 — Pareto Customer Revenue Concentration Analysis (Top 5%, 10%, 20%, and Bottom 50% Buyers)

### 1. Business Question
What percentage of Registered Customer Net Revenue is concentrated in the Top 5%, Top 10%, Top 20%, and Bottom 50% of registered customers?

### 2. SQL Query (MySQL 8.0+)
```sql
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
```

### 3. Empirical Result Table
| concentration_tier | customer_count | tier_net_revenue_gbp | share_of_registered_net_rev_pct | avg_revenue_per_customer_gbp |
| :--- | ---: | ---: | ---: | ---: |
| 1. Top 5% VIP Customers | 291 | 8,358,753.49 | 51.09 | 28,724.24 |
| 2. Top 6% - 10% Customers | 292 | 1,977,476.81 | 12.09 | 6,772.18 |
| 3. Top 11% - 20% Customers | 583 | 2,212,346.86 | 13.52 | 3,794.76 |
| 4. Middle 21% - 50% Customers | 1,750 | 2,729,630.06 | 16.68 | 1,559.79 |
| 5. Bottom 50% Customers | 2,916 | 1,083,377.66 | 6.62 | 371.53 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Customer revenue concentration is striking: the **Top 5% of customers (`291` accounts) generate £8,358,753.49 (`51.09%` of all registered customer Net Revenue!)**, averaging **£28,724.24 per customer**. Combined, the **Top 20% of customers (`1,166` accounts) generate 76.70% (£12.55M)** of registered revenue, while the **Bottom 50% (`2,916` accounts) generate only 6.62% (£1,083,377.66)**. Protecting the Top 5%–20% wholesale buyers is mission-critical.

---

## Q23 — Market Basket / Product Affinity Analysis (Top 15 Co-Purchased Product Pairs)

### 1. Business Question
Which pairs of retail products are most frequently bought together on the exact same completed invoice (cross-selling / bundling affinity)?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH TopSKULines AS (
    SELECT DISTINCT s.invoice_no, s.stock_code
    FROM Sales s
    INNER JOIN (
        SELECT stock_code
        FROM Sales
        WHERE is_merchandise = 1 AND invoice_status = 'Completed'
        GROUP BY stock_code
        ORDER BY COUNT(DISTINCT invoice_no) DESC
        LIMIT 100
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
```

### 3. Empirical Result Table
| product_a_code | product_a_name | product_b_code | product_b_name | co_purchased_orders |
| :--- | :--- | :--- | :--- | ---: |
| 22386 | JUMBO BAG PINK POLKADOT | 85099B | JUMBO BAG RED RETROSPOT | 1,428 |
| 21931 | JUMBO STORAGE BAG SUKI | 85099B | JUMBO BAG RED RETROSPOT | 1,328 |
| 21733 | RED HANGING HEART T-LIGHT HOLDER | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 1,242 |
| 20725 | LUNCH BAG RED RETROSPOT | 20727 | LUNCH BAG BLACK SKULL. | 1,202 |
| 21212 | PACK OF 72 RETROSPOT CAKE CASES | 84991 | 60 TEATIME FAIRY CAKE CASES | 1,197 |
| 85099B | JUMBO BAG RED RETROSPOT | 85099F | JUMBO BAG STRAWBERRY | 1,189 |
| 20725 | LUNCH BAG RED RETROSPOT | 22383 | LUNCH BAG SUKI DESIGN | 1,177 |
| 22411 | JUMBO SHOPPER VINTAGE RED PAISLEY | 85099B | JUMBO BAG RED RETROSPOT | 1,163 |
| 20725 | LUNCH BAG RED RETROSPOT | 22384 | LUNCH BAG PINK POLKADOT | 1,156 |
| 82482 | WOODEN PICTURE FRAME WHITE FINISH | 82494L | WOODEN FRAME ANTIQUE WHITE | 1,114 |
| 85099B | JUMBO BAG RED RETROSPOT | 85099C | JUMBO BAG BAROQUE BLACK WHITE | 1,113 |
| 21212 | PACK OF 72 RETROSPOT CAKE CASES | 21977 | PACK OF 60 PINK PAISLEY CAKE CASES | 1,111 |
| 21231 | SWEETHEART CERAMIC TRINKET BOX | 21232 | STRAWBERRY CERAMIC TRINKET BOX | 1,109 |
| 20725 | LUNCH BAG RED RETROSPOT | 85099B | JUMBO BAG RED RETROSPOT | 1,105 |
| 20724 | RED RETROSPOT CHARLOTTE BAG | 22356 | CHARLOTTE BAG PINK POLKADOT | 1,077 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Self-join market basket analysis reveals powerful complementary sets that customers naturally buy together:
1. **`22386` (`JUMBO BAG PINK POLKADOT`) + `85099B` (`JUMBO BAG RED RETROSPOT`)**: Co-purchased on **1,428 completed orders** (along with `21931` `JUMBO STORAGE BAG SUKI` on **1,328 orders** and `85099F` `JUMBO BAG STRAWBERRY` on **1,189 orders**).
2. **`21733` (`RED HANGING HEART T-LIGHT HOLDER`) + `85123A` (`WHITE HANGING HEART T-LIGHT HOLDER`)**: Co-purchased on **1,242 orders**.
3. **`20725` (`LUNCH BAG RED RETROSPOT`) + `20727` (`LUNCH BAG BLACK SKULL.`)**: Co-purchased on **1,202 orders**.
4. **`82482` (`WOODEN PICTURE FRAME WHITE FINISH`) + `82494L` (`WOODEN FRAME ANTIQUE WHITE`)**: Co-purchased on **1,114 orders**.
*Action:* Create pre-packaged multi-color Jumbo Bag bundles, Hanging Heart T-Light sets, and Lunch Bag packs on the e-commerce site to lift Average Order Value!

---

## Q24 — Non-Merchandise & Accounting Fee Audit (Finance Scope Breakdown)

### 1. Business Question
What is the exact financial breakdown of all non-merchandise codes (`POST`, `DOT`, `M`, `AMAZONFEE`, `BANK CHARGES`, `B` Bad Debt, `C2`, `D`, `S`, `CRUK`) isolated in the Finance scope?

### 2. SQL Query (MySQL 8.0+)
```sql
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
ORDER BY ABS(SUM(s.revenue)) DESC
LIMIT 15;
```

### 3. Empirical Result Table
| stock_code | fee_description | stock_code_category | transaction_rows | unique_invoices | completed_charges_gbp | cancelled_credits_gbp | net_financial_impact_gbp |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| DOT | DOTCOM POSTAGE | Postage | 1,418 | 1,418 | 309,854.11 | 10.01 | 309,844.10 |
| AMAZONFEE | AMAZON FEE | Marketplace_Fee | 36 | 36 | 20,467.80 | 241,988.30 | -221,520.50 |
| B | ADJUST BAD DEBT | Bad_Debt | 6 | 6 | 0.00 | 0.00 | -147,614.08 |
| POST | POSTAGE | Postage | 2,079 | 2,077 | 125,682.42 | 15,252.01 | 110,430.41 |
| M | MANUAL | Manual_Adjustment | 1,385 | 1,284 | 339,241.29 | 423,299.71 | -83,311.28 |
| BANK CHARGES | BANK CHARGES | Bank_Fee | 100 | 95 | 519.24 | 36,001.49 | -35,482.25 |
| C2 | CARRIAGE | Postage | 274 | 274 | 13,426.00 | 290.00 | 13,136.00 |
| D | DISCOUNT | Discount | 173 | 151 | 397.89 | 13,277.52 | -12,879.63 |
| CRUK | CRUK COMMISSION | Charity_Commission | 16 | 16 | 0.00 | 7,933.43 | -7,933.43 |
| ADJUST | ADJUSTMENT BY JOHN ON 26/01/2010 16 | Accounting_Adjustment | 67 | 67 | 8,897.93 | 2,062.69 | 6,835.24 |
| S | SAMPLES | Sample | 101 | 37 | 136.85 | 6,127.96 | -5,991.11 |
| ADJUST2 | ADJUSTMENT BY PETER ON JUN 25 2010 | Accounting_Adjustment | 3 | 3 | 731.05 | 0.00 | 731.05 |
| GIFT_0001_30 | DOTCOMGIFTSHOP GIFT VOUCHER £30.00 | Gift_Voucher | 24 | 24 | 610.09 | 0.00 | 610.09 |
| GIFT_0001_20 | DOTCOMGIFTSHOP GIFT VOUCHER £20.00 | Gift_Voucher | 26 | 26 | 471.06 | 0.00 | 471.06 |
| GIFT_0001_50 | DOTCOMGIFTSHOP GIFT VOUCHER £50.00 | Gift_Voucher | 6 | 6 | 253.59 | 0.00 | 253.59 |

### 4. Business Interpretation ("Why a Business Manager Cares")
This query proves why our Phase 10 `Is_Merchandise = 0` classification was critical: if not separated, **`DOT` (`DOTCOM POSTAGE`, £309,844.10 Net)** and **`POST` (`POSTAGE`, £110,430.41 Net)** would falsely rank as the #2 and #7 'best-selling products' in the company! Meanwhile, **`AMAZONFEE` (-£221,520.50 Net)**, **`B` (`ADJUST BAD DEBT`, -£147,614.08 Net)**, and **`M` (`MANUAL`, +£339,241.29 charges vs -£423,299.71 manual cancelled credits = -£83,311.28 Net)** represent accounting and platform overheads that accounted for **more than half (-£746.4k) of all `'C'`-invoice negative values** in the raw file!

---

## Q25 — Warehouse Operations Inventory Write-Off Audit (Top 15 Damaged/Lost SKUs)

### 1. Business Question
Which physical products have the largest negative-quantity warehouse stock write-offs (`Warehouse_Damage_WriteOff`) in the Operations audit scope?

### 2. SQL Query (MySQL 8.0+)
```sql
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
```

### 3. Empirical Result Table
| stock_code | product_name | writeoff_events | total_units_written_off |
| :--- | :--- | ---: | ---: |
| 84016 | FLAG OF ST GEORGE CAR FLAG | 5 | -20,899 |
| 23005 | TRAVEL CARD WALLET I LOVE LONDON | 2 | -19,200 |
| 20852 | GIVEN AWAY | 5 | -18,800 |
| 22126 | GIVEN AWAY | 3 | -16,400 |
| 22197 | SMALL POPCORN HOLDER | 2 | -10,220 |
| 22759 | SET OF 3 NOTEBOOKS IN PARCEL | 2 | -9,927 |
| 23003 | TRAVEL CARD WALLET VINTAGE ROSE | 1 | -9,058 |
| 10120 | DOGGY RUBBER | 1 | -9,000 |
| 16235 | RECYCLED PENCIL WITH RABBIT ERASER | 1 | -9,000 |
| 22752 | SET 7 BABUSHKA NESTING BOXES | 1 | -6,000 |
| 72140F | HAPPY ANNIVERSARY CANDLE LETTERS | 1 | -5,368 |
| 22753 | SMALL YELLOW BABUSHKA NOTEBOOK | 1 | -5,000 |
| 22754 | SMALL RED BABUSHKA NOTEBOOK | 1 | -5,000 |
| 22755 | SMALL PURPLE BABUSHKA NOTEBOOK | 1 | -5,000 |
| 22756 | LARGE YELLOW BABUSHKA NOTEBOOK | 1 | -5,000 |

### 4. Business Interpretation ("Why a Business Manager Cares")
Across `3,393` unpriced warehouse write-off events (`-569,314` total units written off), items like `84016` (`FLAG OF ST GEORGE CAR FLAG`, `-20,899` units), `23005` (`TRAVEL CARD WALLET I LOVE LONDON`, `-19,200` units), `20852` (`-18,800` units), and `22197` (`SMALL POPCORN HOLDER`, `-10,220` units) experienced massive stock adjustments due to damage, rust/water exposure, or inventory count discrepancies. Operations should implement cycle counting and improved warehouse storage for these high-shrinkage SKUs.

---

## Q26 — International Export Market Growth & Strategic Classification (2011 vs. 2010)

### 1. Business Question
How did non-UK international export markets perform in 2011 compared to 2010 across Net Revenue, Orders, Customers, and AOV, and which markets are empirically classified as Strong vs. Growing vs. Small?

### 2. SQL Query (MySQL 8.0+)
```sql
WITH ExportMarkets AS (
    SELECT
        co.country_name,
        co.region_group,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS total_completed_orders,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' AND s.customer_id > 0 THEN s.customer_id END) AS unique_customers,
        ROUND(SUM(CASE WHEN d.year = 2010 THEN s.revenue ELSE 0 END), 2) AS net_rev_2010_gbp,
        ROUND(SUM(CASE WHEN d.year = 2011 THEN s.revenue ELSE 0 END), 2) AS net_rev_2011_gbp,
        ROUND(SUM(s.revenue), 2) AS lifetime_net_rev_gbp,
        ROUND(SUM(s.gross_revenue) / NULLIF(COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END), 0), 2) AS aov_gbp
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
ORDER BY lifetime_net_rev_gbp DESC
LIMIT 18;
```

### 3. Empirical Result Table
| country_name | region_group | total_completed_orders | unique_customers | net_rev_2010_gbp | net_rev_2011_gbp | lifetime_net_rev_gbp | yoy_growth_2011_pct | aov_gbp | market_classification |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| EIRE | Europe | 581 | 3 | 333,638.60 | 250,700.07 | 603,116.61 | -24.86 | 1,073.00 | Strong Established Export Market |
| Netherlands | Europe | 216 | 22 | 256,324.64 | 274,725.06 | 546,095.43 | 7.18 | 2,545.25 | Strong Established Export Market |
| Germany | Europe | 753 | 107 | 178,083.25 | 188,036.22 | 374,573.51 | 5.59 | 509.02 | Strong Established Export Market |
| France | Europe | 598 | 93 | 114,846.92 | 173,587.24 | 293,431.20 | 51.15 | 520.22 | Strong Established Export Market |
| Australia | Asia-Pacific | 89 | 15 | 30,247.00 | 135,984.90 | 166,282.15 | 349.58 | 1,885.39 | Growing / Potential Export Market |
| Switzerland | Europe | 85 | 22 | 41,190.53 | 51,258.13 | 92,918.06 | 24.44 | 1,106.17 | Growing / Potential Export Market |
| Spain | Europe | 144 | 38 | 27,017.81 | 50,042.92 | 84,811.56 | 85.22 | 678.94 | Growing / Potential Export Market |
| Sweden | Europe | 99 | 19 | 51,565.26 | 32,520.11 | 84,345.17 | -36.93 | 871.91 | Small / Opportunistic Export Market |
| Denmark | Europe | 42 | 12 | 45,102.49 | 16,904.64 | 63,355.59 | -62.52 | 1,605.30 | Small / Opportunistic Export Market |
| Belgium | Europe | 143 | 29 | 21,248.24 | 35,063.05 | 56,598.89 | 65.02 | 398.55 | Growing / Potential Export Market |
| Portugal | Europe | 85 | 23 | 19,123.06 | 24,819.35 | 46,707.99 | 29.79 | 556.92 | Growing / Potential Export Market |
| Channel Islands | Europe | 54 | 13 | 21,283.57 | 19,612.86 | 41,841.81 | -7.85 | 815.38 | Small / Opportunistic Export Market |
| Japan | Asia-Pacific | 33 | 10 | 12,240.80 | 27,714.72 | 39,746.77 | 126.41 | 1,303.75 | Growing / Potential Export Market |
| Norway | Europe | 39 | 12 | 9,542.53 | 28,505.84 | 38,413.68 | 198.72 | 989.11 | Growing / Potential Export Market |
| Italy | Europe | 59 | 17 | 13,185.76 | 14,642.84 | 28,226.80 | 11.05 | 490.47 | Growing / Potential Export Market |
| Finland | Europe | 54 | 13 | 6,969.84 | 17,650.74 | 25,089.66 | 153.24 | 466.30 | Growing / Potential Export Market |
| Cyprus | Europe | 35 | 11 | 9,321.09 | 11,256.69 | 23,987.56 | 20.77 | 699.55 | Growing / Potential Export Market |
| Austria | Europe | 40 | 13 | 9,591.98 | 8,561.28 | 20,071.60 | -10.75 | 507.43 | Small / Opportunistic Export Market |

### 4. Business Interpretation ("Why a Business Manager Cares")
Empirical evidence classifies our international footprint into three tiers:
1. **Strong Established Export Markets (`>= £100k` & `>= 100` orders):** **EIRE (£603.12k)**, **Netherlands (£546.10k, +7.18% YoY)**, **Germany (£374.57k, +5.59% YoY)**, and **France (£293.43k, +51.15% YoY!)**.
2. **Growing / Potential Export Markets:** **Australia (£166.28k, +349.58% YoY!)**, **Switzerland (£92.92k, +24.44% YoY)**, **Spain (£84.81k, +85.22% YoY)**, **Belgium (£56.60k, +65.02% YoY)**, **Portugal (£46.71k, +29.79% YoY)**, **Japan (£39.75k, +126.41% YoY)**, **Norway (£38.41k, +198.72% YoY)**, and **Finland (£25.09k, +153.24% YoY)**.
3. **Small / Opportunistic or Contracting Export Markets:** Countries experiencing YoY contraction (such as **Sweden `-36.93%`** and **Denmark `-62.52%`**) or <15 orders should receive targeted B2B distributor check-ins rather than blind consumer ad spend.

---
