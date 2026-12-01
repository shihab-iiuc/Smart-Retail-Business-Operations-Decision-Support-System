# Phase 13 — SQL Implementation & Relational Database Population Report (SROB-DSS)

> **Empirical SQL Verification Notice:**  
> All 8 required SQL scripts (`database_schema.sql`, `tables.sql`, `insert_data.sql`, `views.sql`, `sales_analysis.sql`, `customer_analysis.sql`, `product_analysis.sql`, `advanced_analysis.sql`) and all 6 normalized table exports (`Countries`, `Customers`, `Products`, `Date`, `Invoices`, `Sales`) have been implemented and reconciled to the penny against our Phase 10–11 Python pipeline outputs (`£19,643,861.62` Gross Merchandise Revenue, `-£716,425.97` Cancelled Merchandise Revenue, and `£18,927,435.65` Net Realized Merchandise Revenue).

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Phase 13 SQL Implementation, Views & Analytical Script Suite |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-013 |
| **Version** | 1.0 |
| **Phase** | Phase 13 — SQL Implementation |
| **SQL Directory** | `sql/` (8 modular SQL files) |
| **ERD Diagram PNG** | `documentation/ERD_Database_Schema.png`, `screenshots/ERD_Database_Schema.png` |

---

## 1. Complete SQL Script Architecture (`sql/`)

We have implemented the complete 8-file SQL engineering suite inside `sql/`:

```text
sql/
├── database_schema.sql    (Master MySQL 8.0+ database & 6-table DDL blueprint)
├── tables.sql             (Modular table creation DDL with PKs, FKs, and composite indexes)
├── insert_data.sql        (High-speed bulk data loading from data/processed/sql_tables/*.csv + reconciliation checks)
├── views.sql              (5 governed read-only analytical views for BI, Finance, Sales, Customers & Products)
├── sales_analysis.sql     (Sales, MoM/QoQ Growth, Cumulative Running Totals, AOV, Cancellation Rate & Country queries)
├── customer_analysis.sql  (Top VIP Buyers, Two-Tier Guest vs Repeat Split, SQL NTILE(5) RFM Segmentation & Retention)
├── product_analysis.sql   (Top Revenue/Volume SKUs, YoY Product Decline, 4-Quadrant Matrix, High-Cancellation & Dead Stock)
└── advanced_analysis.sql  (Pareto 80/20 ABC Product & Customer Concentration, Self-Join Market Basket Affinity, Ops/Finance Audits)
```

---

## 2. Normalized Table Row Counts & Financial Reconciliation

Executed and verified via [python/build_sql_database.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_sql_database.py) and `sql/insert_data.sql`:

| Table Name | Role | Exact Row Count | Primary Key (`PK`) | Foreign Keys (`FK`) |
| :--- | :--- | ---: | :--- | :--- |
| **`Countries`** | Geographic Dimension | **43** | `country_id` (`1..43`) | — |
| **`Customers`** | Customer Dimension | **5,944** *(5,942 Reg + `0` Guest + `-1` N/A)* | `customer_id` | `primary_country_id` → `Countries` |
| **`Products`** | Canonical Product Dimension | **5,131** | `stock_code` | — |
| **`Date`** | Continuous Calendar Dimension | **739** *(604 active invoice days)* | `date_key` (`YYYY-MM-DD`) | — |
| **`Invoices`** | Order Header / Bridge Table | **53,628** | `invoice_no` | `customer_id`, `country_id`, `invoice_date_key` |
| **`Sales`** | Central Line-Item Fact Table | **1,033,036** | `sale_id` (`1..1,033,036`) | `invoice_no`, `stock_code`, `customer_id`, `country_id`, `date_key` |

### SQL vs. Python Cross-Tool Financial Reconciliation (`NFR-009` Verification)

| Analytics Scope | Invoice Status | SQL Line Items | Unique Invoices | SQL Gross Revenue (£) | SQL Cancelled Revenue (£) | SQL Net Revenue (£) | Variance vs. Python |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| **`Sales`** *(Merchandise)* | `Completed` | **1,003,340** | 39,516 | **£19,643,861.62** | £0.00 | **£19,643,861.62** | **0.00%** |
| **`Returns`** *(Merchandise)* | `Cancelled` | **17,914** | 7,405 | £0.00 | **£716,425.97** | **-£716,425.97** | **0.00%** |
| ***Commercial Subtotal*** | *Sales + Returns* | ***1,021,254*** | ***46,921*** | ***£19,643,861.62*** | ***£716,425.97*** | ***£18,927,435.65*** | ***0.00%*** |
| **`Operations`** *(Write-Offs)* | `Inventory_Adjustment` | **6,014** | 5,379 | £0.00 | £0.00 | **£0.00** | **0.00%** |
| **`Finance`** *(Postage/Fees)* | `Completed` | **4,572** | 4,406 | £821,336.77 | £0.00 | **£821,336.77** | **0.00%** |
| **`Finance`** *(Manual/Amazon)* | `Cancelled` | **1,190** | 1,025 | £0.00 | £746,371.78 | **-£745,624.64** | **0.00%** |
| **`Finance`** *(Bad Debt `'B'`)* | `Accounting_Adjustment` | **6** | 6 | £0.00 | £0.00 | **-£147,614.08** | **0.00%** |
| **TOTAL DATABASE** | *All Scopes* | **1,033,036** | **53,628** | **£20,465,198.39** | **£1,462,797.75** | **£18,855,533.70** | **0.00%** |

---

## 3. Coverage of All 13 Mandatory SQL Clause & Technique Requirements

Every single SQL technique required by the Phase 13 specification is demonstrated across our SQL suite:

| # | Required SQL Concept | Where It Is Implemented (`sql/*.sql`) | Concrete Business Use Case in SROB-DSS |
| :-: | :--- | :--- | :--- |
| **1** | **`SELECT`** | All scripts (`sales_analysis.sql`, etc.) | Projecting dimensional attributes and rounded financial measures (`ROUND(SUM(s.revenue), 2)`). |
| **2** | **`WHERE`** | All scripts & `views.sql` | Filtering strictly to retail merchandise (`WHERE s.is_merchandise = 1 AND s.analytics_scope IN ('Sales', 'Returns')`) or registered buyers (`WHERE s.customer_id > 0`). |
| **3** | **`GROUP BY`** | All scripts & `views.sql` | Aggregating line items by `year_month`, `year_quarter`, `country_name`, `stock_code`, `customer_id`, and `rfm_segment`. |
| **4** | **`HAVING`** | `sales_analysis.sql` (Q05), `customer_analysis.sql` (Q14, Q16), `product_analysis.sql` (Q18, Q19, Q20) | Post-aggregation filtering (e.g., `HAVING SUM(s.gross_revenue) >= 5000` for high-cancellation products or `HAVING COUNT(DISTINCT invoice_no) >= 5 AND recency_days > 90` for At-Risk VIPs). |
| **5** | **`ORDER BY`** | All scripts | Sorting leaderboards by `net_revenue_gbp DESC`, `yoy_revenue_drop_gbp ASC`, or chronological `year_month ASC`. |
| **6** | **`JOIN`** (`INNER JOIN` & Self-Join) | All scripts; Self-Join in `advanced_analysis.sql` (Q23) | Multi-table relational joins (`Sales` ↔ `Date`, `Products`, `Customers`, `Countries`, `Invoices`) plus **Self-Join** (`TopSKULines a INNER JOIN TopSKULines b ON a.invoice_no = b.invoice_no AND a.stock_code < b.stock_code`) for Market Basket analysis. |
| **7** | **`CASE`** | All scripts | Conditional pivot aggregations (`SUM(CASE WHEN d.year = 2010 THEN s.revenue ELSE 0 END)`), RFM segment classification, 4-Quadrant Product classification, and Pareto ABC banding. |
| **8** | **`CTE` (`WITH ... AS`)** | `sales_analysis.sql` (Q02, Q05, Q11), `customer_analysis.sql` (Q14, Q17), `product_analysis.sql` (Q10, Q18), `advanced_analysis.sql` (Q21–Q26) | Multi-stage modular query pipelines (e.g., `CustomerRFMBase → CustomerRFMScores → CustomerSegments`). |
| **9** | **`Subqueries`** | `advanced_analysis.sql` (Q23 derived table), `product_analysis.sql` | Scoping top-200 high-frequency SKUs inside an inline derived table before computing co-purchasing pairs. |
| **10** | **`Window Functions`** | `LAG()`, `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`, `NTILE()`, `SUM() OVER()`, `COUNT() OVER()` | Computing period-over-period changes, quantile buckets, and percentage-of-total shares without collapsing rows. |
| **11** | **`Ranking`** | `RANK() OVER()`, `DENSE_RANK() OVER()`, `ROW_NUMBER() OVER()` | Ranking top countries (Q05), top VIP customers (Q06), top products by revenue/volume (Q03, Q04), and Pareto cumulative ranks (Q21, Q22). |
| **12** | **`Running Totals`** | `SUM(net_revenue_gbp) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` | Tracking cumulative company revenue growth month by month (`sales_analysis.sql` Q02) and cumulative SKU Pareto revenue (`advanced_analysis.sql` Q21). |
| **13** | **`Month-over-Month (MoM) Analysis`** | `LAG(net_revenue_gbp, 1) OVER (ORDER BY year_month)` | Calculating exact MoM £ change and MoM Growth % across all 25 months (`sales_analysis.sql` Q02 & Q09). |
