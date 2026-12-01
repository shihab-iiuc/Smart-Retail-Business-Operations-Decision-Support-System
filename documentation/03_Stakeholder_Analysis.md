# Stakeholder Analysis & Engagement Matrix: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> All stakeholder profiles, organizational roles, and reporting expectations in this document are **Proposed / Assumed Business Requirements & Stakeholder Profiles** designed for a realistic Business Analyst portfolio simulation based on the **UCI Online Retail II** business context. They do not represent internal personnel or confidential organizational structures of iBOS Limited.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Stakeholder Analysis, Power-Interest Grid & RACI Matrix |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-003 |
| **Version** | 1.0 |
| **Phase** | Phase 3 — Stakeholder Analysis |
| **Author** | Trainee Business Analyst Candidate |
| **Target Audience** | Project Sponsor, Business & Technical Stakeholders, Governance Board |

---

## 1. Executive Summary

In any software or Business Intelligence project, building technically working code is only half the battle—the system succeeds only if it delivers the exact decision-support outputs each stakeholder needs to perform their job.

This document identifies and analyzes the **9 core stakeholders** of the **SROB-DSS** project across Executive Leadership, Business Operations, and Technical Delivery teams:
1. **Business Owner** (`STK-01`)
2. **Sales Manager** (`STK-02`)
3. **Operations Manager** (`STK-03`)
4. **Finance Manager** (`STK-04`)
5. **Marketing Manager** (`STK-05`)
6. **Business Analyst** (`STK-06`)
7. **Data Analyst** (`STK-07`)
8. **BI Developer** (`STK-08`)
9. **IT / Software Team** (`STK-09`)

For every stakeholder, we define their **Role**, **Interest**, **Influence**, **Information Needed**, and **Expected Output**, followed by a **Power–Interest Grid** and a **RACI Responsibility Matrix**.

---

## 2. Master Stakeholder Matrix

| ID | Stakeholder | Category | Role Summary | Interest Level | Influence Level | Primary Information Needed | Expected Output from SROB-DSS |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **STK-01** | **Business Owner** | Executive / Sponsor | Ultimate decision-maker and project sponsor accountable for company growth, profitability, and strategic direction. | **High** (Directly owns company performance & ROI) | **High** (Final budget, scope & sign-off authority) | Company-wide Net Revenue, YoY/QoQ growth, top market trends, VIP concentration risk, critical business alerts, and strategic action plans. | • Power BI **Page 1: Executive Dashboard**<br>• **Final Business Report** with strategic recommendations<br>• High/Critical **Business Alerts** summary |
| **STK-02** | **Sales Manager** | Commercial / Business | Leads B2B wholesale and B2C retail revenue generation across domestic (UK) and international markets. | **High** (Evaluated on monthly/quarterly sales targets) | **High** (Shapes commercial KPIs & sales targets) | Monthly & quarterly revenue trends, MoM/QoQ growth %, Average Order Value (AOV), country-level sales performance, and declining product/market warnings. | • Power BI **Page 2: Sales Dashboard**<br>• Excel `Sales_Analysis` & `Country_Analysis` sheets<br>• SQL `sales_analysis.sql` reports<br>• Automated **Sales Decline Alerts** |
| **STK-03** | **Operations Manager** | Operations / Fulfillment | Manages order fulfillment, warehouse picking/packing, stock adjustments, and order cancellation mitigation. | **High** (Impacted by cancellations, returns & high-volume SKUs) | **Medium–High** (Controls warehouse & order processing rules) | Cancelled invoice rates (`C` prefix), high-volume vs. low-volume products, peak ordering days/hours, negative quantity write-offs, and product defect trends. | • Power BI **Page 4: Product & Operations Dashboard** (including Action-Required Table)<br>• **Data Quality Report** (cancellations & adjustments)<br>• Automated **Cancellation Spike Alerts** |
| **STK-04** | **Finance Manager** | Finance / Governance | Oversees financial reconciliation, revenue auditing, bad-debt/fee adjustments, and figure accuracy across systems. | **High** (Needs 100% auditable, reconciled numbers) | **High** (Can reject dashboards if numbers don't reconcile) | Gross Revenue vs. Cancelled Revenue vs. Net Realized Revenue, accounting fee separation (`POST`, `M`, `BANK CHARGES`, `B`), and exact cross-tool data reconciliation. | • Excel `Business_Analysis.xlsx` (`KPI` & `Management_Report` sheets)<br>• **Data Quality & Reconciliation Report**<br>• UAT financial sign-off verification |
| **STK-05** | **Marketing Manager** | CRM / Growth | Drives customer acquisition, repeat purchasing, loyalty programs, and win-back campaigns for inactive buyers. | **High** (Relies on customer segmentation for campaigns) | **Medium** (Defines CRM segments & campaign triggers) | Customer RFM scores (Recency, Frequency, Monetary), Repeat Customer %, Retention %, VIP watchlists, At-Risk customer lists, and Lost customer counts. | • Power BI **Page 3: Customer Dashboard**<br>• Python/SQL/Excel **RFM Customer Segmentation** tables<br>• Automated **Customer Inactivity Alerts** & retention action playbooks |
| **STK-06** | **Business Analyst** | Project Delivery / Bridge | Translates business problems into structured requirements, business rules, process maps, UAT test cases, and recommendations. | **High** (Owns end-to-end functional alignment & quality) | **Medium–High** (Shapes scope, BRD rules, KPI formulas & UAT pass/fail) | Stakeholder pain points, dataset anomalies, business rules for edge cases (null customers, cancellations), KPI definitions, and cross-tool validation results. | • **BRD**, **User Stories**, **AS-IS / TO-BE Process Maps**<br>• **KPI Framework**, **RTM**, **Risk Register**, **UAT Document**<br>• **Business Recommendation Engine** rules |
| **STK-07** | **Data Analyst** | Technical / Analytics | Profiles raw data, implements Python cleaning/ETL, writes analytical SQL queries, and builds Excel analytical models. | **High** (Directly builds data pipeline & analytical tables) | **Medium** (Recommends data treatment & statistical thresholds) | Raw data schema, data quality exceptions, BRD cleaning rules, KPI mathematical formulas, RFM scoring logic, and SQL business questions. | • Modular **Python ETL Pipeline** (`python/*.py`)<br>• **Cleaned CSVs** & **Data Quality Report**<br>• **SQL Analytical Scripts** (25+ business questions)<br>• **Excel Analytical Workbook** |
| **STK-08** | **BI Developer** | Technical / Visualization | Designs the Power BI Star Schema data model, authors DAX measures, and builds interactive visual dashboards. | **High** (Responsible for dashboard usability & accuracy) | **Medium** (Determines data model architecture & visual UX) | Approved Star Schema (`FactSales`, `DimCustomer`, `DimProduct`, `DimDate`, `DimCountry`), DAX KPI formulas, wireframe layout requirements, and filter slicing rules. | • **Power BI Star Schema Data Model**<br>• **DAX Measure Library**<br>• 4-Page **Power BI Dashboard** (`Retail_Business_Dashboard.pbix`) |
| **STK-09** | **IT / Software Team** | Technical / Infrastructure | Provisions database environment (MySQL), manages data access/security, and supports automated script scheduling. | **Medium** (Focused on stability, performance & maintainability) | **Medium** (Enforces database standards, security & environment limits) | Database schema DDL (`database_schema.sql`), table constraints, indexing requirements, Python package dependencies (`requirements.txt`), and batch run schedule. | • Normalized **MySQL Relational Database**<br>• Reproducible `requirements.txt` & automated `pipeline.py` execution workflow<br>• Non-Functional Requirement (NFR) compliance |

---

## 3. Detailed Stakeholder Profiles

Below is the comprehensive breakdown for each of the 9 stakeholders, detailing their **Role**, **Interest**, **Influence**, **Information Needed**, and **Expected Output**, traced directly to our Phase 2 Business Problems (`BP-*`).

---

### 3.1 Business Owner (`STK-01`)
* **Role:**  
  Chief executive and project sponsor of the retail business. Responsible for overall corporate strategy, capital allocation, revenue growth, and organizational efficiency.
* **Interest:** **High**  
  Wants a single, trustworthy view of company health without waiting days for manually compiled spreadsheets that contradict each other.
* **Influence:** **High**  
  Holds final authority to approve the BRD, authorize project scope, and direct department heads to act on the system's recommendations.
* **Information Needed:**  
  - Total Net Revenue, Total Orders, Active Customers, Average Order Value (AOV), Overall Revenue Growth %, and Cancellation Rate % (`BP-SAL-01`, `BP-SAL-03`).
  - Top revenue-generating products and core international markets (`BP-PRD-01`).
  - High-level customer health (concentration of revenue among VIP buyers and risk of VIP churn) (`BP-CUS-01`, `BP-CUS-04`).
  - Actionable, non-technical business recommendations when metrics drop.
* **Expected Output:**  
  1. **Power BI Page 1 — Executive Dashboard** (10-second executive health check).
  2. **Executive Final Business Report** (`Final_Business_Report.pdf`) answering *What happened? Why? Where is the problem? What should management do? What should be monitored?*
  3. **Automated Business Alerts & Rule-Based Recommendations** (`business_alerts.csv`).

---

### 3.2 Sales Manager (`STK-02`)
* **Role:**  
  Head of Commercial Sales, responsible for achieving monthly and quarterly revenue targets across UK domestic buyers and 40+ international export countries.
* **Interest:** **High**  
  Directly relies on accurate sales trend analysis to spot slowing momentum, evaluate seasonal peaks, and prioritize high-potential countries and products.
* **Influence:** **High**  
  Key sign-off authority for Sales KPIs, time-period comparison rules (MoM, QoQ), and geographic performance definitions.
* **Information Needed:**  
  - Monthly and quarterly net revenue trends and growth percentages (`BP-SAL-01`, `BP-SAL-02`, `BP-SAL-03`).
  - Root drivers of sales declines (is a drop caused by fewer orders, smaller AOV, or fewer active customers?) (`BP-SAL-04`).
  - Best and worst performing months, weeks, and days (`BP-SAL-05`).
  - Country-level revenue, order frequency, and AOV comparisons to identify strong vs. weak markets.
* **Expected Output:**  
  1. **Power BI Page 2 — Sales Dashboard** with interactive filters for `Year`, `Month`, `Country`, and `Product`.
  2. **SQL Sales & Geographic Analysis** (`sql/sales_analysis.sql`).
  3. **Excel Sales & Country Analysis Sheets** (`Sales_Analysis`, `Country_Analysis` in `Business_Analysis.xlsx`).
  4. **Automated Sales Decline Alerts** (`Alert_Type = Sales Alert`).

---

### 3.3 Operations Manager (`STK-03`)
* **Role:**  
  Head of Order Fulfillment, Inventory Handling, and Warehouse Operations. Ensures customer orders are picked, packed, and invoiced accurately with minimal returns or cancellations.
* **Interest:** **High**  
  Suffers directly when high-volume, low-revenue items overwhelm packing lines or when order cancellations (`C` invoices) and damaged-stock adjustments spike.
* **Influence:** **Medium–High**  
  Defines operational rules for distinguishing customer cancellations from internal warehouse adjustments and sets thresholds for operational alerts.
* **Information Needed:**  
  - Order cancellation rate (% of invoices and % of gross revenue lost to `'C'` invoices) (`BP-OPS-01`).
  - High-volume vs. low-volume SKU velocity (`BP-PRD-05`) and declining products that risk overstocking (`BP-PRD-06`).
  - Peak ordering days of the week and hours of the day (`DayOfWeek`, `Hour`) for warehouse shift planning (`BP-SAL-05`).
  - Audit logs of non-`C` negative quantities (damaged/lost inventory write-offs) and invalid unit prices (`BP-OPS-02`, `BP-OPS-03`).
* **Expected Output:**  
  1. **Power BI Page 4 — Product & Operations Dashboard**, featuring the **Action-Required Product Table** and **Cancellation Rate Tracker**.
  2. **4-Quadrant Product Performance Matrix** (`High/Low Revenue` × `High/Low Volume`).
  3. **Data Quality Report** detailing cancelled orders and negative inventory adjustments.
  4. **Automated Cancellation & Product Decline Alerts** (`business_alerts.csv`).

---

### 3.4 Finance Manager (`STK-04`)
* **Role:**  
  Head of Finance and Accounting. Responsible for revenue recognition, financial audits, bad-debt tracking, and ensuring reported BI numbers reconcile 100% with raw accounting records.
* **Interest:** **High**  
  Cannot allow unverified or inflated numbers in management meetings; demands transparency on every single row excluded or transformed during data cleaning.
* **Influence:** **High**  
  Holds veto power during User Acceptance Testing (UAT) if total revenue in Power BI, SQL, Excel, and Python deviates by even a fraction of a percent.
* **Information Needed:**  
  - Exact reconciliation between Gross Invoiced Revenue, Cancelled Invoice Value, Accounting/Postage Adjustments (`POST`, `M`, `BANK CHARGES`, `B`), Duplicate Removals, and Net Realized Merchandise Revenue (`BP-SAL-01`, `BP-OPS-01`..`06`).
  - Revenue contribution of guest/unregistered orders (missing `Customer ID`) versus registered customer accounts (`BP-OPS-04`).
  - Standardized mathematical formulas for every financial KPI.
* **Expected Output:**  
  1. **Complete Data Quality & Reconciliation Audit Report** accounting for 100% of raw rows.
  2. **Excel Workbook (`Business_Analysis.xlsx`)** with transparent formula-driven `KPI`, `Pivot_Analysis`, and `Management_Report` tabs.
  3. **Reconciled SQL Views (`sql/views.sql`)** and verified **UAT Financial Reconciliation Test Cases**.

---

### 3.5 Marketing Manager (`STK-05`)
* **Role:**  
  Head of Customer Relationship Management (CRM), Retention, and Promotional Campaigns. Responsible for increasing repeat purchase rates and reducing customer churn.
* **Interest:** **High**  
  Currently has no visibility into which customers are loyal VIPs, which new buyers have high potential, and which formerly regular buyers are quietly slipping away.
* **Influence:** **Medium**  
  Shapes customer segmentation definitions (RFM tiers) and specifies what customer lists and retention triggers are needed for marketing action.
* **Information Needed:**  
  - Customer distribution across **RFM (Recency, Frequency, Monetary)** segments: `VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, and `Lost` (`BP-CUS-01`..`05`).
  - **Repeat Customer %** (customers with >1 order) vs. **One-Time Customer %** (`BP-CUS-02`).
  - **Customer Retention %** and **Average Revenue per Customer**.
  - Prioritized watchlist of high-value **`At Risk`** customers requiring immediate re-engagement (`BP-CUS-04`).
* **Expected Output:**  
  1. **Power BI Page 3 — Customer Dashboard** (RFM segment breakdown, VIP leaderboard, Repeat Customer metrics).
  2. **RFM Customer Segmentation Output** (`customer_segmentation.py`, SQL customer queries, and Excel `Customer_Analysis` sheet).
  3. **Automated Customer Inactivity Alerts** paired with segment-specific **Marketing Action Playbooks** (Retention, Re-engagement, Win-back campaigns).

---

### 3.6 Business Analyst (`STK-06`)
* **Role:**  
  The central bridge between business leadership (`STK-01` to `STK-05`) and technical builders (`STK-07` to `STK-09`). Owns problem analysis, requirement gathering, process redesign, KPI standardization, UAT verification, and business recommendations.
* **Interest:** **High**  
  Accountable for ensuring the delivered system solves the actual business problems identified in Phase 2 with zero ambiguity or scope creep.
* **Influence:** **Medium–High**  
  Authors the governing specifications (BRD, User Stories, RTM, UAT) that dictate how the system is built and tested.
* **Information Needed:**  
  - Complete stakeholder requirements, business pain points, and approval sign-offs.
  - Empirical data profiling facts from the UCI Online Retail II dataset to define realistic business rules for edge cases (`C` invoices, missing Customer IDs, duplicates, non-SKU codes).
  - Test execution results across Python, SQL, Excel, and Power BI to validate requirement traceability.
* **Expected Output:**  
  1. **Business Requirements Document (`BRD`)** & **Functional / Non-Functional Requirements**.
  2. **User Stories with Acceptance Criteria** (`User_Stories`).
  3. **AS-IS and TO-BE Process Maps**.
  4. **KPI Framework**, **Requirement Traceability Matrix (`RTM`)**, **Risk Register**, **UAT Test Plan**, and **Rule-Based Business Recommendation Engine**.

---

### 3.7 Data Analyst (`STK-07`)
* **Role:**  
  Data engineering and quantitative analytics specialist responsible for inspecting raw files, writing the Python ETL and cleaning pipeline, authoring complex SQL queries, and constructing the Excel analytical workbook.
* **Interest:** **High**  
  Needs unambiguous business rules from the Business Analyst so data cleaning and KPI scripts don't require constant rework.
* **Influence:** **Medium**  
  Advises on data distribution properties (such as using quantiles/percentiles for RFM thresholds rather than arbitrary numbers) and query optimization.
* **Information Needed:**  
  - Exact data validation and treatment rules for nulls, duplicates, negative quantities, zero prices, and special stock codes (`BP-OPS-01`..`06`).
  - Feature engineering specifications (`Revenue`, `Year`, `Month`, `Quarter`, `Week`, `Day`, `DayOfWeek`, `Hour`, `InvoiceStatus`, `CustomerType`).
  - The 25+ business questions required from the SQL database and the 9-sheet specification for `Business_Analysis.xlsx`.
* **Expected Output:**  
  1. **Data Quality Report** (Phase 9) & **Modular Python ETL Pipeline** (`python/config.py` through `python/pipeline.py`).
  2. **SQL Analytical Query Suite** (`sales_analysis.sql`, `customer_analysis.sql`, `product_analysis.sql`, `advanced_analysis.sql`).
  3. **9-Sheet Excel Analytical Workbook** (`excel/Business_Analysis.xlsx`).

---

### 3.8 BI Developer (`STK-08`)
* **Role:**  
  Business Intelligence architect responsible for designing the Power BI data model (Star Schema), writing DAX measures, and building the 4-page interactive dashboard suite.
* **Interest:** **High**  
  Wants clean, conformed dimension and fact tables from the Python/SQL layer and clear KPI formulas so dashboard visuals render quickly and accurately.
* **Influence:** **Medium**  
  Governs Star Schema design (`FactSales` connected to `DimCustomer`, `DimProduct`, `DimDate`, `DimCountry`), filter propagation rules, and visual hierarchy.
* **Information Needed:**  
  - Cleaned fact and dimension tables with verified primary/foreign keys (no orphan keys or duplicate dimension IDs).
  - Exact DAX measure specifications (`Total Revenue`, `Total Orders`, `AOV`, `Revenue Growth %`, `Previous Month Revenue`, `Repeat Customer %`, `Cancellation Rate`).
  - Page-by-page dashboard layout and slicer requirements from the BRD and User Stories.
* **Expected Output:**  
  1. **Power BI Star Schema Data Model** with verified 1-to-Many single-direction relationships.
  2. **Documented DAX Measure Library** (Phase 22).
  3. **4-Page Interactive Power BI Dashboard** (`powerbi/Retail_Business_Dashboard.pbix`).

---

### 3.9 IT / Software Team (`STK-09`)
* **Role:**  
  Database administrators and software infrastructure engineers responsible for hosting the MySQL database, maintaining Python runtime environments, enforcing security/access controls, and scheduling automated batch jobs.
* **Interest:** **Medium**  
  Cares primarily that the code is modular, well-documented, free of hardcoded machine breaks, compliant with database normalization, and performant.
* **Influence:** **Medium**  
  Sets technical standards for database schema design, indexing, error logging, and deployment readiness.
* **Information Needed:**  
  - Relational database schema, primary/foreign key constraints, and data volume estimates (~1.06M raw rows).
  - Python dependency list (`requirements.txt`), folder architecture, and execution entry point (`python pipeline.py`).
  - Non-Functional Requirements (NFRs) covering performance, reliability, maintainability, and data security.
* **Expected Output:**  
  1. **Normalized MySQL Database Schema & Tables** (`sql/database_schema.sql`, `sql/tables.sql`, `sql/views.sql`).
  2. **Automated End-to-End Pipeline Execution** (`python/pipeline.py` & `requirements.txt`).
  3. **Production-Ready GitHub Repository Architecture** (Phase 31 & 32).

---

## 4. Stakeholder Power–Interest Grid (Mendelow's Matrix)

As a Business Analyst, categorizing stakeholders on a **Power (Influence) vs. Interest Grid** determines how closely we engage each person during requirement gathering, reviews, and UAT:

```text
   HIGH   │  KEEP SATISFIED                        │  MANAGE CLOSELY (Key Players)
          │  • (External Regulators /              │  • STK-01: Business Owner (Sponsor)
          │     Senior IT Governance if applicable)│  • STK-02: Sales Manager
          │                                        │  • STK-04: Finance Manager
INFLUENCE │                                        │  • STK-03: Operations Manager
 (POWER)  │                                        │  • STK-06: Business Analyst
          ├────────────────────────────────────────┼────────────────────────────────────────
   MEDIUM │  MONITOR / KEEP INFORMED               │  KEEP ENGAGED & CONSULTED
   / LOW  │  • STK-09: IT / Software Team          │  • STK-05: Marketing Manager
          │    (Standard infra & DB governance)    │  • STK-07: Data Analyst
          │                                        │  • STK-08: BI Developer
          └────────────────────────────────────────┴────────────────────────────────────────
                        MEDIUM                                       HIGH
                                         INTEREST
```

### Engagement Strategy by Quadrant:
1. **Manage Closely (High Influence, High Interest):**  
   `Business Owner`, `Sales Manager`, `Finance Manager`, `Operations Manager`, and `Business Analyst`. These stakeholders must review and sign off on the **BRD**, **KPI definitions**, **Cleaning rules**, and **UAT results**.
2. **Keep Engaged & Consulted (Medium Influence, High Interest):**  
   `Marketing Manager`, `Data Analyst`, and `BI Developer`. Actively collaborate with them on **RFM segmentation logic**, **Python/SQL data transformations**, and **Power BI dashboard design**.
3. **Keep Informed / Monitor (Medium Influence, Medium Interest):**  
   `IT / Software Team`. Consult them on **MySQL schema standards**, **Non-Functional Requirements (NFRs)**, and **automation script packaging**.

---

## 5. RACI Matrix Across Project Lifecycle Deliverables

To prevent role confusion during project execution, the **RACI Matrix** defines who is:
- **R = Responsible** (Does the work to create the deliverable)
- **A = Accountable** (Final approver / owns the outcome; only one 'A' per deliverable)
- **C = Consulted** (Provides essential input before the work is finalized)
- **I = Informed** (Kept updated on progress and final output)

| Project Phase & Deliverable | Business Owner (`STK-01`) | Sales Mgr (`STK-02`) | Ops Mgr (`STK-03`) | Finance Mgr (`STK-04`) | Marketing Mgr (`STK-05`) | Business Analyst (`STK-06`) | Data Analyst (`STK-07`) | BI Developer (`STK-08`) | IT Team (`STK-09`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Project Charter & Problem Analysis** | **A** | C | C | C | C | **R** | I | I | I |
| **2. BRD, User Stories & Process Maps** | **A** | C | C | C | C | **R** | C | C | C |
| **3. Data Quality Audit & Cleaning Rules** | I | I | C | **A** | I | **R** | **R** | I | I |
| **4. Python ETL Pipeline & Automation** | I | I | I | I | I | C | **R** | I | **A** |
| **5. MySQL Database Schema & SQL Analysis** | I | C | C | C | C | C | **R** | C | **A** |
| **6. Excel Analytical Workbook** | I | C | C | **A** | C | C | **R** | I | I |
| **7. KPI Framework & RFM Segmentation** | **A** | C | C | C | C | **R** | **R** | C | I |
| **8. Power BI Data Model & 4-Page Dashboard** | **A** | C | C | C | C | C | C | **R** | I |
| **9. Automated Business Alerts & Recommendations** | **A** | C | C | I | C | **R** | **R** | I | I |
| **10. UAT Execution, RTM & Final Report** | **A** | C | C | C | C | **R** | C | C | I |
