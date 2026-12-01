# Agile User Stories & Acceptance Criteria: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> All User Stories and Acceptance Criteria in this document represent **Proposed / Assumed Business Requirements** created for an Agile Business Analyst portfolio simulation using the **UCI Online Retail II** dataset. They do not represent internal product backlog items from iBOS Limited or any third party.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Agile Product Backlog — User Stories & Acceptance Criteria |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-006 |
| **Version** | 1.0 |
| **Phase** | Phase 6 — User Stories |
| **Author** | Trainee Business Analyst Candidate (`STK-06`) |
| **Target Audience** | Product Owner / Business Stakeholders (`STK-01`..`STK-05`), Data Analyst (`STK-07`), BI Developer (`STK-08`), QA/UAT Testers |

---

## 1. Agile User Story Framework & Methodology

In modern software companies like **iBOS Limited**, traditional Business Requirements Documents (BRDs) are translated into **Agile User Stories** for sprint planning and development execution.

### 1.1 Standard User Story Template (Connextra Format)
Every user story follows the structured 3-part format:
```text
As a [specific stakeholder / user role],
I want [specific system capability or function],
so that [clear, measurable business benefit / decision enabled].
```

### 1.2 INVEST Quality Standard
All 15 user stories in this backlog adhere to the **INVEST** criteria:
- **I — Independent:** Can be developed and tested as a distinct unit of value.
- **N — Negotiable:** Focuses on business intent while leaving UI/code fine-tuning flexible.
- **V — Valuable:** Directly solves one or more Phase 2 Business Problems (`BP-*`).
- **E — Estimable:** Scoped clearly enough for Data/BI engineers to estimate effort.
- **S — Small:** Modularized into specific ETL, SQL, Excel, Power BI, or Alert capabilities.
- **T — Testable:** Accompanied by numbered **Acceptance Criteria** that feed directly into Phase 27 UAT test cases.

---

## 2. Detailed User Stories (US-001 to US-015)

### US-001 — Monthly Revenue Trends & Period Growth Analysis
* **Requirement ID:** `FR-005`, `FR-004`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Sales & Executive BI Reporting

```text
As a Sales Manager,
I want to see monthly revenue trends,
so that I can identify periods of declining sales.
```

**Acceptance Criteria:**
1. Monthly revenue (Net Revenue and Gross Revenue in GBP £) must be displayed across the full 24-month operating timeline (Dec 2009 – Dec 2011).
2. User must be able to select and filter by a specific `Year` (2009, 2010, 2011) and `Month`.
3. User must be able to compare consecutive periods (Current Month vs. Previous Month) and Quarterly totals.
4. Dashboard and reports must automatically calculate and display Month-over-Month (MoM) growth percentage (`Revenue Growth %`) with visual indicators for positive growth versus contraction.

---

### US-002 — Multi-Period Raw Transaction Ingestion & Audit Logging
* **Requirement ID:** `FR-001`, `FR-002`, `FR-008`
* **Priority:** High (Must Have)
* **Epic:** Data Engineering & Quality Governance

```text
As a Data Analyst,
I want to automatically import and validate both yearly sheets of the retail transaction dataset in one pipeline step,
so that I can eliminate manual file merging and account for 100% of raw transaction records without silent data loss.
```

**Acceptance Criteria:**
1. The system must automatically load both `Year 2009-2010` and `Year 2010-2011` datasets from `data/raw/`.
2. The pipeline must validate that all 8 mandatory columns (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, `Country`) exist and conform to expected data types.
3. The system must generate an automated Data Quality Report documenting total raw rows, missing values per column, duplicate rows, negative quantities, and zero/negative prices.
4. Total raw rows must equal the exact sum of cleaned valid records plus logged excluded/adjustment records ($100\%$ audit accounting per `NFR-008`).

---

### US-003 — Cancelled Invoice Isolation & Net Revenue Reconciliation
* **Requirement ID:** `FR-003`, `FR-004`, `FR-007`
* **Priority:** High (Must Have)
* **Epic:** Financial Accuracy & Data Cleaning

```text
As a Finance Manager,
I want cancelled invoices, duplicate rows, and non-merchandise accounting fees to be separated from completed merchandise sales,
so that financial reports reflect true Net Realized Revenue and reconcile across all tools.
```

**Acceptance Criteria:**
1. Any transaction with an `Invoice` number starting with `'C'` (or `'c'`) must be flagged as `InvoiceStatus = 'Cancelled'`.
2. Non-`C` records with `Quantity <= 0` or `UnitPrice <= 0` must be isolated as `InvoiceStatus = 'Inventory_Adjustment'` and excluded from commercial sales totals.
3. Exact duplicate rows must be removed prior to revenue aggregation (`BR-01`).
4. Non-merchandise stock codes (`POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE`, `B`, `D`, `S`, `CRUK`, `TEST*`) must be flagged (`Is_Merchandise = 0`) so they can be audited separately from physical product sales (`BR-06`).
5. Gross Revenue, Cancelled Revenue, and Net Revenue must reconcile within $< 0.01\%$ across Python, MySQL, Excel, and Power BI (`NFR-009`).

---

### US-004 — Two-Tier Guest vs. Registered Customer Revenue Handling
* **Requirement ID:** `FR-006`, `FR-009`
* **Priority:** High (Must Have)
* **Epic:** Data Cleaning & Customer Governance

```text
As a Finance Manager,
I want valid sales transactions with a missing Customer ID to be retained as Guest orders in company revenue totals but excluded from individual customer segmentation,
so that total company revenue is not under-reported by ~22% while customer loyalty metrics remain accurate.
```

**Acceptance Criteria:**
1. Valid sales rows with missing (`NULL`) `Customer ID` must be assigned a surrogate guest marker (`Customer_ID = 0`, `CustomerType = 'Guest'`) instead of being deleted.
2. Company-wide Sales, Product, and Country revenue totals must include both `Registered` (`Repeat` and `One-Time`) and `Guest` transactions.
3. Customer-level KPIs (`Total Registered Customers`, `Repeat Customer %`, `Average Revenue per Registered Customer`, and `RFM Segments`) must automatically filter out `Customer_ID = 0` (`Guest`).

---

### US-005 — Time & Operational Feature Engineering for Seasonality Analysis
* **Requirement ID:** `FR-009`, `FR-005`
* **Priority:** High (Must Have)
* **Epic:** Feature Engineering & Operational Analytics

```text
As an Operations Manager,
I want every transaction enriched with calendar and time-of-day attributes (Year, Quarter, Month, Week, DayOfWeek, and Hour),
so that I can identify peak ordering periods and schedule warehouse staffing efficiently.
```

**Acceptance Criteria:**
1. The feature engineering module (`python/feature_engineering.py`) must generate `Revenue`, `Year`, `Month`, `Quarter`, `Week`, `Day`, `DayOfWeek`, `Hour`, `InvoiceStatus`, and `CustomerType` for every cleaned transaction.
2. Users must be able to view best and worst performing months, days of the week, and peak ordering hours in SQL, Excel, and Power BI.
3. All derived date/time fields must map cleanly to the `Date` dimension table (`DimDate`).

---

### US-006 — Normalized Relational SQL Database & 25+ Business Queries
* **Requirement ID:** `FR-010`, `FR-011`
* **Priority:** High (Must Have)
* **Epic:** Relational Database & SQL Analytics

```text
As a Data Analyst,
I want cleaned retail data stored in a normalized MySQL relational database with pre-built analytical views and query scripts,
so that I can answer 25+ complex management questions quickly with enforced data integrity.
```

**Acceptance Criteria:**
1. Database schema (`sql/database_schema.sql` & `sql/tables.sql`) must create normalized tables for `Customers`, `Products`, `Countries`, `Date`, `Invoices`, and `Sales` with enforced Primary Keys and Foreign Keys.
2. The `Products` table must store exactly one canonical `Description` per unique `StockCode` (`BR-07`).
3. Reusable analytical SQL views (`sql/views.sql`) must be created for sales, customer, and product summaries.
4. SQL scripts (`sales_analysis.sql`, `customer_analysis.sql`, `product_analysis.sql`, `advanced_analysis.sql`) must answer at least 25 business questions using joins, aggregations, CTEs, subqueries, and window functions (`LAG`, `RANK`, running totals).

---

### US-007 — Executive One-Page Company Health Overview
* **Requirement ID:** `FR-012`, `FR-017`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Power BI Executive Decision Support

```text
As a Business Owner,
I want an interactive Executive Dashboard displaying headline company KPIs, revenue trends, top products, and top markets on a single screen,
so that I can assess overall business health and strategic risks in under 60 seconds.
```

**Acceptance Criteria:**
1. **Page 1 (Executive Dashboard)** in Power BI must display KPI cards for `Total Revenue`, `Total Orders`, `Customers`, `Average Order Value (AOV)`, `Revenue Growth %`, and `Cancellation Rate`.
2. The page must include visuals for `Revenue Trend` over time, `Top Products` by net revenue, `Top Countries` by net revenue, and a `Key Business Insights` summary panel.
3. All KPI cards must be powered by verified DAX measures over the Star Schema (`FactSales`, `DimCustomer`, `DimProduct`, `DimDate`, `DimCountry`).
4. Clicking any year or visual element must dynamically cross-filter the executive view within $\le 2$ seconds (`NFR-002`).

---

### US-008 — RFM Customer Segmentation & VIP / At-Risk Identification
* **Requirement ID:** `FR-013`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Customer Analytics & Retention

```text
As a Marketing Manager,
I want customers automatically segmented using RFM (Recency, Frequency, Monetary) analysis into clear loyalty tiers,
so that I can launch targeted retention campaigns for VIP buyers and re-engagement campaigns for At-Risk customers before they churn.
```

**Acceptance Criteria:**
1. Recency (`R`), Frequency (`F`), and Monetary (`M`) metrics must be computed for every registered customer relative to the deterministic reference snapshot date ($\max(\text{InvoiceDate}) + 1\text{ day}$).
2. Customers must be scored on a 1–5 quantile scale for R, F, and M, with transparent methodology documented (no arbitrary unexplained thresholds).
3. Every registered customer must be assigned to an actionable segment (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`) paired with a recommended marketing action.
4. **Power BI Page 3 (Customer Dashboard)** and Excel (`Customer_Analysis`) must display customer counts, Repeat Customer %, RFM segment distribution, VIP customer leaderboard, and At-Risk customer watchlist.

---

### US-009 — 4-Quadrant Product Performance Matrix & Dead-Stock Identification
* **Requirement ID:** `FR-014`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Merchandising & Product Portfolio Optimization

```text
As an Operations Manager,
I want products categorized into a 4-quadrant Revenue vs. Volume matrix alongside product growth and cancellation metrics,
so that I can protect stock levels for best-sellers, optimize fulfillment for high-volume items, and clear out low-performing dead stock.
```

**Acceptance Criteria:**
1. The system must calculate Net Revenue, Units Sold, Total Orders, Unique Customers, Period Growth %, Cancellation Rate %, and Average Selling Price (ASP) for every active merchandise SKU (`Is_Merchandise = 1`).
2. Products must be classified into four strategic categories:
   - `High Revenue / High Volume` (Core Stars)
   - `High Revenue / Low Volume` (Premium / Specialty Anchors)
   - `Low Revenue / High Volume` (Traffic / Basket Builders)
   - `Low Revenue / Low Volume` (Long-Tail / Rationalization Candidates)
3. Each product category must map to a documented management action (inventory protection, bundling/MOQ enforcement, or clearance/delisting).
4. **Power BI Page 4 (Product & Operations Dashboard)** must display Best vs. Worst products, High-Volume vs. Low-Volume products, product growth, cancellation rates, and an **Action-Required Table**.

---

### US-010 — Geographic & Export Market Performance Evaluation
* **Requirement ID:** `FR-015`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Geographic & Market Expansion Analysis

```text
As a Sales Manager,
I want to compare revenue, order count, customer count, Average Order Value (AOV), and growth across all countries,
so that I can distinguish strong established markets and high-AOV wholesale export markets from weak markets based on empirical evidence.
```

**Acceptance Criteria:**
1. The system must aggregate Net Revenue, Revenue Share %, Total Orders, Active Customers, AOV, Cancellation Rate, and YoY/Period Growth % for every country in the dataset.
2. Analysis must allow both **UK vs. International** comparison and **Non-UK Export Market Ranking** (so the UK's domestic volume does not obscure high-performing European/international wholesale markets).
3. Countries must be classified into `Strong Markets`, `Potential Growth Markets`, and `Weak / Low-Volume Markets` using explicit data criteria (without making unsupported expansion claims).
4. Country performance must be accessible in SQL (`sales_analysis.sql`), Excel (`Country_Analysis`), and Power BI (`Executive` and `Sales` Dashboards with a `Country` slicer).

---

### US-011 — Multi-Sheet Excel Operational & Financial Analysis Workbook
* **Requirement ID:** `FR-016`, `FR-012`
* **Priority:** High (Must Have)
* **Epic:** Spreadsheet BI & Financial Auditing

```text
As a Finance Manager,
I want a structured 9-sheet Excel workbook containing dynamic lookup/aggregation formulas, Pivot Tables, and a Management Report tab,
so that I can audit KPI calculations and perform spreadsheet drill-downs without touching Python or SQL code.
```

**Acceptance Criteria:**
1. The workbook (`excel/Business_Analysis.xlsx`) must contain all 9 required sheets: `Raw_Data`, `Clean_Data`, `KPI`, `Sales_Analysis`, `Product_Analysis`, `Customer_Analysis`, `Country_Analysis`, `Pivot_Analysis`, and `Management_Report`.
2. The workbook must actively use Excel analytical functions (`SUMIFS`, `COUNTIFS`, `IF`/`IFS`, `XLOOKUP` or compatible dynamic lookups), Conditional Formatting, Data Validation, and Pivot Tables/Charts.
3. All headline KPIs on the `KPI` and `Management_Report` sheets must reconcile with the SQL database and Power BI dashboard outputs.

---

### US-012 — Interactive Multi-Dimensional Sales Slicing & Drill-Down
* **Requirement ID:** `FR-017`, `FR-018`
* **Priority:** High (Must Have)
* **Epic:** Power BI Commercial Self-Service

```text
As a Sales Manager,
I want to filter the Sales Dashboard interactively by Year, Month, Country, and Product,
so that I can investigate specific regional or seasonal performance questions during live management meetings.
```

**Acceptance Criteria:**
1. **Power BI Page 2 (Sales Dashboard)** must include interactive slicers for `Year`, `Month`, `Country`, and `Product`.
2. Selecting any combination of filters must dynamically update Monthly Revenue, Quarterly Revenue, Sales Growth %, Orders, Average Order Value, Product Performance, and Country Performance visuals.
3. Filter relationships in the Power BI Star Schema must propagate cleanly from `DimDate`, `DimCountry`, and `DimProduct` to `FactSales` without bidirectional filter ambiguity.

---

### US-013 — Automated Business Exception Alert System
* **Requirement ID:** `FR-019`
* **Priority:** Medium–High (Should Have — Core Deliverable)
* **Epic:** Automated Monitoring & Proactive Alerts

```text
As a Business Owner,
I want the system to automatically scan updated data and generate severity-ranked alerts for revenue drops, product declines, VIP customer inactivity, and cancellation spikes,
so that management is immediately warned of critical operational threats without manually inspecting every chart.
```

**Acceptance Criteria:**
1. Running `python/business_alerts.py` must evaluate thresholds across four alert domains: **Sales Alert**, **Product Alert**, **Customer Alert**, and **Cancellation Alert**.
2. The module must output `data/processed/business_alerts.csv` containing exact columns: `Alert_ID`, `Alert_Type`, `Date`, `Entity`, `Metric`, `Current_Value`, `Previous_Value`, `Change_Percentage`, `Severity`, and `Recommended_Action`.
3. Every alert must be assigned a valid severity level (`Low`, `Medium`, `High`, or `Critical`) based on transparent quantitative rules.

---

### US-014 — Rule-Based Business Recommendation Engine
* **Requirement ID:** `FR-020`, `FR-013`, `FR-014`
* **Priority:** Medium–High (Should Have — Core Deliverable)
* **Epic:** Decision Support & Prescription

```text
As a Business Owner,
I want every detected performance issue or customer/product segment mapped to a concrete, rule-based business recommendation,
so that department heads know what specific corrective action to take next.
```

**Acceptance Criteria:**
1. The system must apply deterministic `IF [Metric Condition] AND [Context/Driver] THEN [Recommended Business Action]` rules without black-box ML complexity.
2. Rules must cover at minimum:
   - Sales decline + order/AOV drop → targeted commercial & market investigation.
   - `VIP` / `Loyal` customer + high Recency (`At Risk`) → priority retention outreach.
   - Product in `Low Revenue / Low Volume` or steep decline → catalog review, clearance, or procurement hold.
   - High SKU cancellation rate → warehouse quality/packaging inspection & stock accuracy audit.
3. Recommendations must be exported into structured summary reports and incorporated into the **Final Business Report**.

---

### US-015 — Single-Command Automated End-to-End Pipeline Execution
* **Requirement ID:** `FR-020`, `NFR-001`, `NFR-003`, `NFR-005`
* **Priority:** High (Must Have)
* **Epic:** Workflow Automation & Reproducibility

```text
As an IT / Software Engineer,
I want the entire data workflow—from raw ingestion and cleaning to KPI calculation, SQL/Excel export, alert generation, and summary reporting—to execute via a single command (`python pipeline.py`),
so that scheduled batch refreshes run reliably and reproducibly with zero manual intervention.
```

**Acceptance Criteria:**
1. Executing `python python/pipeline.py` must sequentially run: Data Load → Validation → Cleaning → Feature Engineering → KPI Calculation → Customer RFM Segmentation → Product/Country Aggregation → Excel/SQL Artifacts → Business Alerts → Summary Report.
2. The pipeline must be modular (`config.py`, `load_data.py`, `data_validation.py`, `data_cleaning.py`, `feature_engineering.py`, `kpi_calculation.py`, `customer_segmentation.py`, `business_alerts.py`, `pipeline.py`).
3. Pipeline execution must be idempotent (`NFR-003`), log clear step-by-step progress to the console/log file, and finish within $\le 120$ seconds (`NFR-001`).

---

## 3. User Story to Functional Requirement Traceability Summary

| User Story ID | User Role | Story Title | Linked Functional Requirements | Priority | Target UAT Module |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **US-001** | Sales Manager | Monthly Revenue Trends & Period Growth | `FR-004`, `FR-005`, `FR-018` | High | Sales KPI & Power BI |
| **US-002** | Data Analyst | Multi-Period Ingestion & 100% Row Audit | `FR-001`, `FR-002`, `FR-008` | High | Python ETL & Data Quality |
| **US-003** | Finance Manager | Cancellation Isolation & Net Revenue Recon | `FR-003`, `FR-004`, `FR-007` | High | Data Cleaning & Finance |
| **US-004** | Finance Manager | Two-Tier Guest vs. Registered Customer Rule | `FR-006`, `FR-009` | High | Data Cleaning & RFM Scope |
| **US-005** | Operations Manager | Time & Operational Feature Engineering | `FR-009`, `FR-005` | High | Feature Engineering |
| **US-006** | Data Analyst | Normalized MySQL DB & 25+ SQL Queries | `FR-010`, `FR-011` | High | MySQL Database & SQL |
| **US-007** | Business Owner | Executive One-Page Company Health Overview | `FR-012`, `FR-017`, `FR-018` | High | Power BI Page 1 (Exec) |
| **US-008** | Marketing Manager | RFM Customer Segmentation & VIP/At-Risk | `FR-013`, `FR-018` | High | RFM & Power BI Page 3 |
| **US-009** | Operations Manager | 4-Quadrant Product Matrix & Dead-Stock | `FR-014`, `FR-018` | High | Product Matrix & Page 4 |
| **US-010** | Sales Manager | Geographic & Export Market Evaluation | `FR-015`, `FR-018` | High | Country Analysis & Page 2 |
| **US-011** | Finance Manager | 9-Sheet Excel Operational & Financial Workbook | `FR-016`, `FR-012` | High | `Business_Analysis.xlsx` |
| **US-012** | Sales Manager | Interactive Multi-Dimensional Sales Slicing | `FR-017`, `FR-018` | High | Power BI Star Schema/Page 2 |
| **US-013** | Business Owner | Automated Business Exception Alert System | `FR-019` | Medium–High | `business_alerts.py` |
| **US-014** | Business Owner | Rule-Based Business Recommendation Engine | `FR-020`, `FR-013`, `FR-014` | Medium–High | Recommendation Engine |
| **US-015** | IT / Software Team | Single-Command End-to-End Pipeline Automation | `FR-020`, `NFR-001..005` | High | `python/pipeline.py` |
