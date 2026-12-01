# Business Requirements Document (BRD): Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> This Business Requirements Document (BRD) contains **Proposed / Assumed Business Requirements** created for a portfolio simulation using the real-world **UCI Online Retail II** dataset (2009–2011). It is an educational and portfolio demonstration artifact and does not represent confidential or proprietary requirements from iBOS Limited or any external client.

---

## 1. Document Control

| Attribute | Details |
| :--- | :--- |
| **Document Title** | Business Requirements Document (BRD) — SROB-DSS |
| **Project Title** | Smart Retail Business Operations & Decision Support System |
| **Project Code** | SROB-DSS |
| **Document ID** | DOC-SROB-005 (Master BRD) |
| **Current Version** | 1.0 (Baseline Approved for Implementation) |
| **Prepared By** | Trainee Business Analyst Candidate (`STK-06`) |
| **Project Sponsor** | Business Owner / Managing Director (`STK-01`) |
| **Reviewers & Approvers** | Sales Manager (`STK-02`), Operations Manager (`STK-03`), Finance Manager (`STK-04`), Marketing Manager (`STK-05`), Lead Data Analyst (`STK-07`), Lead BI Developer (`STK-08`), IT Lead (`STK-09`) |
| **Dataset Reference** | UCI Machine Learning Repository — Online Retail II (UK Non-Store Online Retail, Dec 2009 – Dec 2011) |

---

## 2. Version History

| Version | Date | Author | Summary of Changes | Status |
| :---: | :---: | :--- | :--- | :---: |
| **0.1** | Phase 1 | Trainee BA (`STK-06`) | Initial Project Definition & Business Charter draft (`DOC-SROB-001`). | Draft |
| **0.2** | Phase 2 | Trainee BA (`STK-06`) | Integrated 22 Business Problems across Sales, Product, Customer & Ops (`DOC-SROB-002`). | Reviewed |
| **0.3** | Phase 3–4 | Trainee BA (`STK-06`) | Incorporated 9-Stakeholder Matrix, 20 FRs, and 10 NFRs (`DOC-SROB-003/004`). | Reviewed |
| **1.0** | Phase 5 | Trainee BA (`STK-06`) | Consolidated Master BRD including Business Rules, Data, Reporting, Dashboard, Dependencies & Acceptance Criteria. | **Baseline Approved** |

---

## 3. Project Overview

The **Smart Retail Business Operations & Decision Support System (SROB-DSS)** is an integrated data engineering, relational database, spreadsheet analytics, business intelligence, and automated alerting solution designed for a UK-based online retail and wholesale giftware enterprise.

Over a 24-month operating window (December 2009 – December 2011), the company recorded over 1.06 million invoice line-item transactions across 40+ countries. While transaction capture is rich, the business currently relies on manual, error-prone Excel spreadsheet handling. **SROB-DSS** replaces ad-hoc manual reporting with a governed, automated pipeline (`Raw Data → Python ETL & Validation → MySQL Database → SQL & Excel Analytics → RFM & Product Matrices → Power BI Dashboards → Automated Business Alerts & Recommendations`) to provide leadership with an auditable single source of truth.

---

## 4. Business Problem

*(Synthesized from Phase 2 Problem Analysis `DOC-SROB-002` — **Proposed / Assumed Business Problem Scenario**)*

Management faces four core operational and commercial challenges that directly erode revenue visibility, customer retention, inventory efficiency, and financial auditability:

1. **Sales & Revenue Distortion (`BP-SAL-01` to `BP-SAL-05`):**  
   Raw transaction exports mix completed orders with cancelled invoices (`C` prefix) and accounting fee codes (`POST`, `M`, `BANK CHARGES`). Leadership lacks automated visibility into true Net Revenue trends, Month-over-Month (MoM) growth, Quarter-over-Quarter (QoQ) pacing, seasonal peaks/troughs, and the underlying drivers of periodic sales declines.
2. **Product Portfolio Blind Spots (`BP-PRD-01` to `BP-PRD-06`):**  
   Across thousands of active SKUs (`StockCode`), management cannot systematically separate high-revenue/high-volume hero products from low-revenue/high-volume traffic builders or low-revenue/low-volume dead stock, nor can they detect products experiencing sustained sales declines before over-ordering inventory.
3. **Customer Churn & Unsegmented Buyer Base (`BP-CUS-01` to `BP-CUS-05`):**  
   Despite high revenue concentration among repeat wholesale buyers, the company has no automated RFM (Recency, Frequency, Monetary) framework to identify `VIP` buyers, measure `Repeat Customer %`, or intervene when high-value accounts become `At Risk` or `Lost`.
4. **Operational & Data Quality Leaks (`BP-OPS-01` to `BP-OPS-06`):**  
   Raw transaction logs contain ~22–25% missing `Customer ID` rows, thousands of exact duplicate rows across yearly file exports, negative quantities from internal warehouse damage write-offs, zero/negative unit prices, and inconsistent text descriptions per `StockCode`. Lack of formal data cleaning rules leads to contradictory financial reports.

---

## 5. Business Objectives

*(**Proposed / Assumed Business Objectives**)*

| Objective ID | Business Objective | Target Outcome |
| :--- | :--- | :--- |
| **BO-01** | **Establish Financial & Operational Single Source of Truth** | Achieve $< 0.01\%$ variance in core KPIs (`Total Net Revenue`, `Total Orders`, `Active Customers`, `Cancellation Rate`) across Python, MySQL, Excel, and Power BI. |
| **BO-02** | **Ensure 100% Data Auditability** | Account for 100% of raw input rows in an automated Data Quality Report, cleanly isolating valid sales, cancelled invoices, guest orders, duplicates, and adjustments. |
| **BO-03** | **Automate End-to-End Reporting Workflow** | Replace hours of manual spreadsheet preparation with a single idempotent command (`python pipeline.py`) completing batch processing in $\le 120$ seconds. |
| **BO-04** | **Protect Customer Lifetime Value via RFM Segmentation** | Score 100% of identifiable customers using deterministic RFM quantiles (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`) and map each tier to a retention action. |
| **BO-05** | **Optimize Product & Geographic Decisions** | Categorize all active merchandise SKUs into a 4-quadrant Revenue/Volume Matrix and classify international markets by empirical revenue, AOV, and order frequency. |
| **BO-06** | **Enable Proactive Exception Management** | Automatically generate severity-ranked Business Alerts (`business_alerts.csv`) and rule-based recommendations for revenue drops, product declines, VIP inactivity, and cancellation spikes. |

---

## 6. Scope

### 6.1 In-Scope
1. **Business Analysis & Governance Artifacts:** Project Charter, Problem Analysis, Stakeholder Matrix, BRD, User Stories, AS-IS & TO-BE Process Maps, KPI Framework, Risk Register, RTM, 20+ UAT Test Cases, and Final Executive Business Report.
2. **Automated Python ETL & Analytics Pipeline:** Ingestion of UCI Online Retail II (`Year 2009-2010` and `Year 2010-2011`), data validation, cleaning, feature engineering, KPI calculation, RFM segmentation, alert generation, and recommendation rules.
3. **Normalized MySQL Relational Database:** ERD design, DDL/DML creation (`Customers`, `Products`, `Countries`, `Date`, `Invoices`, `Sales`), analytical views, and 25+ business analysis queries.
4. **9-Sheet Excel Analytical Workbook (`Business_Analysis.xlsx`):** Formula-driven operational analysis (`XLOOKUP`, `SUMIFS`, `COUNTIFS`, `IF`/`IFS`), Pivot Tables/Charts, Conditional Formatting, and Management Report.
5. **Power BI Decision Support Suite (`Retail_Business_Dashboard.pbix`):** Star Schema data model, DAX measure library, and 4 interactive pages (Executive, Sales, Customer, Product & Operations).
6. **Optional Post-Core Module:** Lightweight statistical sales forecasting (Moving Average / Exponential Smoothing) strictly separated from core historical BI reporting.

### 6.2 Out-of-Scope
1. Live transactional POS / e-Commerce checkout application development.
2. Sub-second real-time streaming pipelines (daily/weekly batch execution satisfies operational cadence).
3. Black-box deep learning or complex machine learning pipelines.
4. Cost of Goods Sold (COGS), Net Profit, and Warehouse Stock-on-Hand calculations (excluded due to absence of unit cost and inventory balance columns in the UCI dataset).
5. External PII enrichment of anonymized `Customer ID` records.

---

## 7. Stakeholders

*(Summary of Phase 3 Stakeholder Matrix `DOC-SROB-003`)*

| ID | Stakeholder Role | Primary Responsibility & Decision Focus | Primary Deliverable Consumed |
| :--- | :--- | :--- | :--- |
| **STK-01** | **Business Owner** | Project Sponsor; strategic KPI review & capital decisions | Power BI Page 1 (Executive), Final Business Report, Critical Alerts |
| **STK-02** | **Sales Manager** | Monthly/quarterly revenue targets, MoM/QoQ growth & export markets | Power BI Page 2 (Sales), SQL Sales Queries, Excel `Sales_Analysis` |
| **STK-03** | **Operations Manager** | Order fulfillment velocity, SKU volume & cancellation mitigation | Power BI Page 4 (Product & Ops), Data Quality Report, Cancellation Alerts |
| **STK-04** | **Finance Manager** | Gross vs. Net revenue reconciliation, fee audit & UAT sign-off | Excel `Business_Analysis.xlsx`, Data Quality Audit, UAT Reconciliation |
| **STK-05** | **Marketing Manager** | Customer retention, VIP protection & At-Risk/Lost win-back campaigns | Power BI Page 3 (Customer), RFM Segmentation Tables, Customer Alerts |
| **STK-06** | **Business Analyst** | Requirements governance, business rules, process design, RTM & UAT | BRD, User Stories, AS-IS/TO-BE Maps, KPI Framework, RTM, UAT |
| **STK-07** | **Data Analyst** | Python ETL development, data cleaning, SQL queries & Excel modeling | `python/*.py`, `sql/*.sql`, `excel/Business_Analysis.xlsx` |
| **STK-08** | **BI Developer** | Power BI Star Schema architecture, DAX measures & dashboard UX | Power BI Data Model, DAX Library, `Retail_Business_Dashboard.pbix` |
| **STK-09** | **IT / Software Team** | MySQL database hosting, pipeline automation & NFR compliance | `sql/database_schema.sql`, `requirements.txt`, `python/pipeline.py` |

---

## 8. Current Process (AS-IS Process Summary)

*(Detailed diagram and bottleneck analysis to be expanded in Phase 7 — AS-IS Process)*

```text
[Raw Excel Files: 2009-2010 & 2010-2011]
                 │
                 ▼
  [Manual Excel File Opening & Merging]  ──►  (Bottleneck: >1M rows hits Excel limit; slow/crashes)
                 │
                 ▼
  [Ad-Hoc Manual Filtering by Analyst]   ──►  (Risk: Inconsistent removal of 'C' invoices & Null Customer IDs)
                 │
                 ▼
  [Manual Formula Dragging & Pivot Prep] ──►  (Error Risk: Duplicate rows & non-SKU postage codes left in)
                 │
                 ▼
  [Static Email/Spreadsheet Distribution]──►  (Latency: Days of delay; zero automated alerts; conflicting numbers)
```

---

## 9. Proposed Process (TO-BE Process Summary)

*(Detailed architecture and efficiency comparison to be expanded in Phase 8 — TO-BE Process)*

```text
[Raw UCI Online Retail II Data (data/raw/)]
                 │
                 ▼
[Automated Python ETL & Validation (python/pipeline.py)]
  • Schema check, deduplication, canonical SKU names
  • Two-tier Guest vs. Registered Customer ID rule
  • InvoiceStatus ('Completed', 'Cancelled', 'Adjustment') & Non-SKU flags
  • Data Quality Audit Report + Feature Engineering + RFM + Business Alerts
                 │
     ┌───────────┴───────────┬────────────────────────┐
     ▼                       ▼                        ▼
[MySQL Database]     [Excel Workbook]         [Power BI Star Schema]
 • 6 Normalized       • 9 Analytical Tabs      • FactSales + 4 Dimensions
   Tables & Views     • XLOOKUP/SUMIFS/Pivots  • 4 Interactive Dashboard Pages
     │                       │                        │
     └───────────┬───────────┴────────────────────────┘
                 ▼
[Proactive Management Decision Support (KPIs + Alerts + Rule-Based Recommendations)]
```

---

## 10. Functional Requirements

*(Complete specification detailed in Phase 4 `DOC-SROB-004` — **Proposed / Assumed Business Requirements**)*

| Req ID | Requirement Statement ("The system shall...") | Priority |
| :--- | :--- | :---: |
| **FR-001** | **The system shall import retail transaction data** from both raw UCI Online Retail II periods (`2009-2010` and `2010-2011`) while logging initial row counts. | Must Have |
| **FR-002** | **The system shall validate transaction records** for schema completeness, data types, positive quantities, positive unit prices, and valid timestamps. | Must Have |
| **FR-003** | **The system shall identify cancelled transactions** by detecting `'C'`-prefixed invoice numbers and assigning an `InvoiceStatus` (`Completed`, `Cancelled`, `Inventory_Adjustment`). | Must Have |
| **FR-004** | **The system shall calculate revenue** at line-item level ($\text{Quantity} \times \text{UnitPrice}$) and distinguish **Gross Revenue**, **Cancelled Revenue**, and **Net Realized Revenue**. | Must Have |
| **FR-005** | **The system shall generate monthly sales KPIs** (and quarterly sales KPIs) including Net Revenue, Orders, Active Customers, Units Sold, AOV, MoM Growth %, and QoQ Growth %. | Must Have |
| **FR-006** | **The system shall handle missing `Customer ID` records** via a two-tier rule: include valid guest transactions (`Guest / Unregistered`) in Company/Product/Country sales KPIs, but exclude them from Customer RFM & Repeat Customer % analytics. | Must Have |
| **FR-007** | **The system shall remove exact duplicate transaction rows**, assign one canonical description per `StockCode`, and flag non-merchandise codes (`POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE`, `B`, `D`, `S`, `CRUK`, `TEST*`). | Must Have |
| **FR-008** | **The system shall generate a complete Data Quality Report** accounting for 100% of raw rows and documenting `Problem → Reason → Business Impact → Treatment` for every rule. | Must Have |
| **FR-009** | **The system shall engineer business features** including `Revenue`, `Year`, `Month`, `Quarter`, `Week`, `Day`, `DayOfWeek`, `Hour`, `InvoiceStatus`, and `CustomerType`. | Must Have |
| **FR-010** | **The system shall load cleaned data into a normalized MySQL relational database** (`Customers`, `Products`, `Countries`, `Date`, `Invoices`, `Sales`) with PK/FK constraints and analytical views. | Must Have |
| **FR-011** | **The system shall answer at least 25 business questions via SQL** using joins, aggregations, CTEs, subqueries, and window functions (`LAG`, `RANK`, running totals). | Must Have |
| **FR-012** | **The system shall calculate and reconcile 11+ core KPIs** across Python, SQL, Excel, and Power BI (`Total Revenue`, `Total Orders`, `Total Customers`, `Total Products`, `Total Units Sold`, `AOV`, `Revenue Growth %`, `Customer Retention %`, `Repeat Customer %`, `Cancellation Rate`, `Avg Revenue per Customer`). | Must Have |
| **FR-013** | **The system shall perform deterministic RFM customer segmentation** (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`) and prescribe segment-specific business actions. | Must Have |
| **FR-014** | **The system shall classify products into a 4-Quadrant Performance Matrix** (`High/Low Revenue` × `High/Low Volume`) and track product growth and cancellation rates. | Must Have |
| **FR-015** | **The system shall analyze country-level market performance** (Revenue, Orders, Customers, AOV, Growth %) to categorize strong, potential, and weak markets empirically. | Must Have |
| **FR-016** | **The system shall generate a 9-sheet Excel workbook (`Business_Analysis.xlsx`)** utilizing `XLOOKUP`, `SUMIFS`, `COUNTIFS`, `IF`/`IFS`, Pivot Tables/Charts, and Conditional Formatting. | Must Have |
| **FR-017** | **The system shall implement a Power BI Star Schema data model** (`FactSales` + 4 Dimension tables) and a documented DAX measure library. | Must Have |
| **FR-018** | **The system shall deliver a 4-page Power BI Dashboard** (Page 1: Executive, Page 2: Sales, Page 3: Customer, Page 4: Product & Operations). | Must Have |
| **FR-019** | **The system shall generate automated business alerts (`business_alerts.csv`)** across Sales, Product, Customer, and Cancellation categories with severity ratings (`Low`, `Medium`, `High`, `Critical`). | Should Have |
| **FR-020** | **The system shall provide a rule-based Business Recommendation Engine** and execute the end-to-end workflow via a single command (`python pipeline.py`). | Should Have |

---

## 11. Non-Functional Requirements

*(Summary of Phase 4 NFRs `DOC-SROB-004`)*

1. **Performance (`NFR-001`, `NFR-002`):** Full Python ETL execution on 1.06M+ local rows in $\le 120$ seconds; SQL query execution in $\le 5$ seconds; Power BI slicer filtering in $\le 2$ seconds.
2. **Reliability (`NFR-003`):** Pipeline runs must be **idempotent** (re-running `python pipeline.py` does not duplicate data or alter KPI results) and include structured exception handling.
3. **Usability (`NFR-004`):** Standardized GBP (£) and percentage formatting across all tools; any executive KPI accessible within $\le 3$ clicks.
4. **Maintainability (`NFR-005`):** Modular 9-file Python architecture under `python/` with all paths and thresholds centralized in `python/config.py`.
5. **Scalability (`NFR-006`):** Normalized database schema and vectorized Pandas transformations capable of scaling to multi-year 5M+ row expansions.
6. **Security (`NFR-007`):** Environment-isolated DB credentials, preserved customer anonymization (`Customer ID`), and read-only SQL views for BI access.
7. **Data Accuracy (`NFR-008`, `NFR-009`, `NFR-010`):** 100% raw row audit accounting, $< 0.01\%$ cross-platform KPI variance, and deterministic time anchoring ($\max(\text{InvoiceDate}) + 1\text{ day}$).

---

## 12. Business Rules

In Business Analysis, **Business Rules (`BR-*`)** define the exact domain logic, mathematical conventions, and classification rules that all technical modules (Python, SQL, Excel, Power BI) must obey without exception:

| Rule ID | Rule Name | Formal Business Rule Definition |
| :--- | :--- | :--- |
| **BR-01** | **Duplicate Transaction Rule** | Exact duplicate rows across the combined dataset (matching `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, and `Country`) shall be deduplicated (keeping the first occurrence) before any financial aggregation. |
| **BR-02** | **Cancelled Invoice Identification Rule** | Any record whose `Invoice` identifier starts with `'C'` or `'c'` is classified as `InvoiceStatus = 'Cancelled'`. These records represent customer order cancellations/returns and carry negative quantities. |
| **BR-03** | **Valid Completed Sale Rule** | A transaction is classified as a valid `Completed` commercial sale only if: `Invoice` does NOT start with `'C'`, `Quantity > 0`, `UnitPrice > 0`, and `StockCode` is a valid retail merchandise code (or explicitly tracked in total commercial scope per `BR-06`). |
| **BR-04** | **Internal Inventory Adjustment Rule** | Records where `Invoice` does NOT start with `'C'` AND (`Quantity <= 0` OR `UnitPrice <= 0`) represent internal warehouse stock write-offs (e.g., damaged/lost inventory notes), promotional zero-price issues, or bad-debt entries (`StockCode = 'B'`). They shall be classified as `InvoiceStatus = 'Inventory_Adjustment'` and excluded from customer sales and cancellation KPIs. |
| **BR-05** | **Two-Tier Missing Customer ID Rule** | Valid transactions with a missing (`NULL`) `Customer ID` shall be assigned surrogate identifier `Customer_ID = 0` (`CustomerType = 'Guest'`). They **MUST be included** in Company Sales, Product, and Country revenue totals, and **MUST be excluded** from Customer RFM Segmentation, Customer Count, and Repeat Customer % calculations. |
| **BR-06** | **Non-Merchandise StockCode Rule** | Non-product operational and accounting stock codes (`POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE`, `B`, `D`, `S`, `CRUK`, `PADS`, `TEST001`, `TEST002`, `ADJUST`, `ADJUST2`) shall be flagged with `Is_Merchandise = 0`. Core Product Performance leaderboards and 4-Quadrant SKU Matrices shall filter strictly to `Is_Merchandise = 1` so service fees do not masquerade as physical giftware products. |
| **BR-07** | **Canonical Product Description Rule** | Where a single `StockCode` appears with multiple text variations of `Description` in raw logs, the system shall standardize `Description` (uppercase, stripped whitespace) and assign the most frequent non-null valid description as the canonical name in the `Products` dimension table. |
| **BR-08** | **Gross vs. Net Revenue Rule** | • **Line Revenue:** $\text{Revenue} = \text{Quantity} \times \text{UnitPrice}$<br>• **Gross Revenue:** Sum of `Revenue` for valid `Completed` transactions ($\text{Quantity} > 0, \text{UnitPrice} > 0$).<br>• **Cancelled Revenue (Loss):** Absolute sum of `Revenue` for `Cancelled` (`'C'`-prefixed) transactions.<br>• **Net Revenue:** $\text{Gross Revenue} - \text{Cancelled Revenue}$ (equivalently, algebraic sum of `Completed` + `Cancelled` valid transaction revenues). *Both Gross and Net Revenue shall be explicitly reported and reconciled.* |
| **BR-09** | **Customer Loyalty Classification Rule** | Among registered customers (`Customer ID` present and $> 0$):<br>• `Repeat Customer`: Distinct completed order (`Invoice`) count $\ge 2$.<br>• `One-Time Customer`: Distinct completed order (`Invoice`) count $= 1$. |
| **BR-10** | **Deterministic RFM Reference Date Rule** | Because the dataset ends in December 2011, RFM **Recency (days since last completed purchase)** shall be computed relative to the fixed snapshot date: $\text{Reference Date} = \max(\text{InvoiceDate}) + 1\text{ day}$. |

---

## 13. Data Requirements

### 13.1 Source Dataset Specification
- **Dataset Name:** UCI Online Retail II
- **Source URL:** `https://archive.ics.uci.edu/dataset/502/online+retail+ii`
- **File Format:** Multi-sheet Excel file (`online_retail_II.xlsx`) containing two sheets:
  - Sheet 1: `Year 2009-2010` (~525,461 rows)
  - Sheet 2: `Year 2010-2011` (~541,910 rows)
  - Combined Raw Volume: **1,067,371 rows** across **8 attributes**.

### 13.2 Source Data Dictionary

| Column Name | Raw Data Type | Nullable in Raw? | Business Description | Target Cleaned Format |
| :--- | :--- | :---: | :--- | :--- |
| `Invoice` | String / Object | No | 6-digit invoice number uniquely assigned to each transaction batch. Prefix `'C'` indicates a cancellation. | `VARCHAR(20)` (Trimmed string) |
| `StockCode` | String / Object | No | 5-digit (or alphanumeric) product/item code uniquely assigned to each distinct product or fee. | `VARCHAR(30)` (Uppercase string) |
| `Description` | String / Object | Yes | Product (item) name. May contain nulls or warehouse notes on adjustment rows. | `VARCHAR(255)` (Canonical cleaned string) |
| `Quantity` | Integer (`int64`) | No | Quantities of each product (item) per transaction line. Negative for cancellations/adjustments. | `INT` |
| `InvoiceDate` | Datetime | No | Invoice date and timestamp when each transaction was generated (`YYYY-MM-DD HH:MM:SS`). | `DATETIME` |
| `UnitPrice` (`Price`) | Float (`float64`) | No | Unit price of the product per unit in **Pound Sterling (£ / GBP)**. | `DECIMAL(12, 4)` |
| `Customer ID` | Float / String | **Yes (~22.7%)** | 5-digit nominal number uniquely assigned to each registered customer. | `INT` (`0` for Guest/Unregistered) |
| `Country` | String / Object | No | Name of the country where each customer resides. | `VARCHAR(100)` (Standardized country name) |

### 13.3 Target Derived & Engineered Data Fields
Per `FR-009`, the cleaned dataset shall append:
`Revenue`, `Year`, `Month`, `MonthName`, `YearMonth`, `Quarter`, `Week`, `Day`, `DayOfWeek`, `DayName`, `Hour`, `InvoiceStatus`, `Is_Merchandise`, and `CustomerType`.

---

## 14. Reporting Requirements

To satisfy our diverse stakeholder groups, **SROB-DSS** must produce five distinct categories of structured reports:

1. **Automated Data Quality & Reconciliation Report (`documentation/Data_Quality_Report.md` & CSV summary):**  
   Generated automatically during ETL (`Phase 9 & 10`), detailing row counts, missing values, duplicates, cancellations, invalid quantities/prices, and exact revenue reconciliation.
2. **SQL Business Analysis Output Suite (`sql/*.sql` & exported query results):**  
   Answers to **25+ core business questions** (`Phase 14`) covering revenue totals, monthly/quarterly trends, top products, declining SKUs, country rankings, VIP customers, AOV, and cancellation rates.
3. **9-Sheet Excel Operational & Management Workbook (`excel/Business_Analysis.xlsx`):**  
   Containing `Raw_Data`, `Clean_Data`, `KPI`, `Sales_Analysis`, `Product_Analysis`, `Customer_Analysis`, `Country_Analysis`, `Pivot_Analysis`, and `Management_Report` (`Phase 15`).
4. **Automated Business Alert & Recommendation Logs (`data/processed/business_alerts.csv` & `business_recommendations.csv`):**  
   Machine-readable and human-readable exception logs flagging critical revenue, product, customer, and cancellation anomalies (`Phase 23–25`).
5. **Final Executive Business Report (`documentation/Final_Business_Report.md` / `.pdf`):**  
   Non-technical narrative report for the Business Owner answering *What happened? Why did it happen? Where is the problem? What should management do? What should be monitored?* (`Phase 30`).

---

## 15. Dashboard Requirements

The interactive **Power BI Decision Support Suite (`powerbi/Retail_Business_Dashboard.pbix`)** shall be built on a **Star Schema Data Model** (`FactSales` connected to `DimCustomer`, `DimProduct`, `DimDate`, `DimCountry`) and contain **4 dedicated pages**:

| Page # | Dashboard Page Title | Target Audience | Mandatory Visuals, KPIs & Interactive Filters |
| :---: | :--- | :--- | :--- |
| **Page 1** | **Executive Dashboard** | Business Owner (`STK-01`), Department Heads | • **KPI Cards:** Total Revenue, Total Orders, Customers, Average Order Value, Growth %, Cancellation Rate<br>• **Visuals:** Monthly Revenue Trend line chart, Top Products bar chart, Top Countries visual, Key Business Insights summary box |
| **Page 2** | **Sales Dashboard** | Sales Manager (`STK-02`), Finance Manager (`STK-04`) | • **Visuals:** Monthly Revenue, Quarterly Revenue, Sales Growth %, Orders trend, AOV trend, Product Performance table, Country Performance breakdown<br>• **Mandatory Slicers/Filters:** `Year`, `Month`, `Country`, `Product` |
| **Page 3** | **Customer Dashboard** | Marketing Manager (`STK-05`), Sales Manager (`STK-02`) | • **KPI Cards:** Customer Count, Repeat Customers / Repeat Customer %, Average Revenue per Customer<br>• **Visuals:** RFM Segments distribution chart, VIP Customers leaderboard table, At-Risk Customers watchlist table, Customer Revenue vs. Frequency scatter/matrix |
| **Page 4** | **Product & Operations Dashboard** | Operations Manager (`STK-03`), Merchandising Team | • **Visuals:** Best Products vs. Worst Products rankings, High-Volume vs. Low-Volume products, Cancellation Rate by SKU/Month, Product Revenue & Growth matrix, **Action-Required Table** (flagging declining & high-cancellation SKUs) |

---

## 16. Risks

*(Summary of key project risks; full Risk Register with Probability, Impact, Risk Level, Mitigation, Owner, and Status will be delivered in Phase 29)*

1. **RSK-01 (Data Deletion Distortion):** Dropping missing `Customer ID` rows would erase ~22% of company revenue. *Mitigation:* Enforce Two-Tier Rule (`BR-05`).
2. **RSK-02 (Non-Product Fee Pollution):** Leaving postage (`POST`), manual adjustments (`M`), or bad debt (`B`) in product rankings corrupts merchandising insights. *Mitigation:* Enforce Non-Merchandise Flag (`BR-06`).
3. **RSK-03 (Cross-Platform KPI Drift):** Different filtering logic between SQL, Excel, Python, and Power BI causing conflicting numbers. *Mitigation:* Centralize clean processed exports from Python ETL and verify $< 0.01\%$ variance in UAT (`NFR-009`).
4. **RSK-04 (Spreadsheet Row Limit Failure):** Loading 1,067,371 raw rows into a single Excel sheet exceeds/strains Excel's 1,048,576 row ceiling. *Mitigation:* Process full 1.06M rows in Python & MySQL, and structure `Business_Analysis.xlsx` with aggregated analytical tables, Power Query/Data Model links, and representative audit samples.
5. **RSK-05 (Static Date Recency Drift):** Using wall-clock `TODAY()` on 2009–2011 data makes every customer look 15 years inactive. *Mitigation:* Enforce deterministic reference date $\max(\text{InvoiceDate}) + 1\text{ day}$ (`BR-10`).

---

## 17. Assumptions

*(All assumptions are labeled as **Proposed / Assumed Business & Technical Assumptions**)*

1. The UCI Online Retail II dataset (`Year 2009-2010` and `Year 2010-2011`) represents the complete transactional record of the business for the analysis period.
2. All monetary amounts (`UnitPrice` and `Revenue`) are in **GBP (£)**.
3. Invoice numbers starting with `'C'` represent confirmed customer order cancellations or credit notes.
4. Transactions without a `Customer ID` that have positive quantity and positive price are genuine commercial guest/unregistered sales.
5. In the absence of product cost (COGS) data, product performance and customer value are evaluated on **Gross/Net Revenue** and **Unit Volume** rather than net profit margin.

---

## 18. Dependencies

| Dependency ID | Dependency Type | Description | Required Before Phase |
| :--- | :--- | :--- | :--- |
| **DEP-01** | **Data Dependency** | Availability of the raw UCI Online Retail II dataset (`online_retail_II.xlsx` or equivalent CSV sheets) in `data/raw/`. | Phase 9 (Data Understanding) |
| **DEP-02** | **Software Environment** | Python 3.9+ environment with `pandas`, `numpy`, `openpyxl`, `sqlalchemy`, and `mysql-connector-python` / `pymysql` installed. | Phase 9 & 10 (Python ETL) |
| **DEP-03** | **Database Engine** | Local or accessible MySQL Server instance (or compatible SQL execution engine) to host the relational schema and run the 25+ analytical queries. | Phase 12 & 13 (SQL Implementation) |
| **DEP-04** | **BI & Office Suite** | Microsoft Excel (for `Business_Analysis.xlsx` inspection) and Microsoft Power BI Desktop (for `Retail_Business_Dashboard.pbix`). | Phase 15 & Phase 20–22 |
| **DEP-05** | **Governance Approval** | Baseline sign-off on Business Rules (`BR-01` to `BR-10`) and KPI definitions prior to ETL coding and SQL schema population. | Phase 10 (Python Data Cleaning) |

---

## 19. Acceptance Criteria (Project Sign-Off Gate)

The **SROB-DSS** system shall pass formal User Acceptance Testing (UAT) and gain final stakeholder sign-off only when all of the following **Acceptance Criteria (`AC-BRD-*`)** are verified:

- **AC-BRD-01 (Complete Data Auditability):** The automated Data Quality Report accounts for 100% of the raw rows across both yearly sheets with zero unexplained record losses (`FR-001`, `FR-002`, `FR-008`, `NFR-008`).
- **AC-BRD-02 (Business Rule Compliance):** Every cleaned dataset, SQL view, Excel sheet, and Power BI visual accurately implements `BR-01` through `BR-10` (deduplication, `'C'` cancellation isolation, two-tier guest customer rule, non-merchandise flag, and canonical SKU descriptions).
- **AC-BRD-03 (Cross-Platform KPI Reconciliation):** Core KPIs (`Total Net Revenue`, `Gross Revenue`, `Cancelled Revenue`, `Total Orders`, `Active Registered Customers`, `AOV`, `Repeat Customer %`, `Cancellation Rate`) match within $< 0.01\%$ across Python, MySQL, Excel, and Power BI (`FR-012`, `NFR-009`).
- **AC-BRD-04 (Database & SQL Completeness):** The MySQL schema (`Customers`, `Products`, `Countries`, `Date`, `Invoices`, `Sales`) loads cleanly with enforced primary/foreign keys, and all 25+ SQL business queries execute and return accurate business interpretations (`FR-010`, `FR-011`).
- **AC-BRD-05 (Excel & Power BI Deliverable Completeness):** `Business_Analysis.xlsx` contains all 9 required analytical sheets with live formulas/pivots (`FR-016`), and Power BI contains the Star Schema, DAX measure library, and all 4 required dashboard pages (`FR-017`, `FR-018`).
- **AC-BRD-06 (Automation, Alerts & Traceability):** Running `python pipeline.py` executes the full pipeline idempotently (`NFR-003`), generates `business_alerts.csv` and rule-based recommendations (`FR-019`, `FR-020`), and passes all 20+ UAT test cases mapped in the Requirement Traceability Matrix (RTM).
