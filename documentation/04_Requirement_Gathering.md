# Requirement Gathering & Specification: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> All functional and non-functional requirements in this document are **Proposed / Assumed Business Requirements** formulated for a portfolio simulation based on the real-world **UCI Online Retail II** dataset. They were not provided by iBOS Limited and do not represent confidential internal specifications of any organization.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Functional & Non-Functional Requirements Specification |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-004 |
| **Version** | 1.0 |
| **Phase** | Phase 4 — Requirement Gathering |
| **Author** | Trainee Business Analyst Candidate |
| **Target Audience** | Business Stakeholders (`STK-01`..`STK-05`), Data Analyst (`STK-07`), BI Developer (`STK-08`), IT Team (`STK-09`) |

---

## 1. Requirement Elicitation & Prioritization Methodology

### 1.1 How Requirements Were Gathered (Portfolio Simulation Context)
In a live client engagement at a software company like **iBOS Limited**, a Business Analyst gathers requirements through **Stakeholder Interviews**, **Document Analysis** (inspecting existing Excel sheets and ERP exports), **Process Observation (Gemba walks)**, and **Joint Application Design (JAD) Workshops**.

For **SROB-DSS**, requirements were elicited by combining:
1. **Empirical Document & Data Profiling Analysis:** Inspecting the real structure, anomalies, and business lifecycle of the **UCI Online Retail II** dataset (2009–2011).
2. **Role-Based Stakeholder Needs Analysis:** Mapping the exact decision-support requirements of our 9 stakeholders (`STK-01` to `STK-09`) from Phase 3 against the 22 business problems (`BP-SAL-*`, `BP-PRD-*`, `BP-CUS-*`, `BP-OPS-*`) identified in Phase 2.

### 1.2 MoSCoW Prioritization Framework
Every requirement is prioritized using the industry-standard **MoSCoW** method:
- **Must Have (M):** Critical for core system operation, financial accuracy, and UAT sign-off. Without this, the system fails its primary objective.
- **Should Have (S):** High-value analytical or automation capability that significantly enhances management decision-making.
- **Could Have (C):** Desirable enhancement (such as optional statistical sales forecasting) implemented only after all core requirements are verified.
- **Won't Have (W):** Explicitly out-of-scope items (documented in Phase 1 Section 8, such as live POS transaction capture or COGS/Net Profit calculation).

---

## 2. Functional Requirements (FR-001 to FR-020)

*(All items below are **Proposed / Assumed Business Requirements** written in formal IEEE/BA specification style: "The system shall...")*

### 2.1 Data Ingestion, Validation & Cleaning Requirements

#### FR-001: Multi-Period Retail Transaction Data Import
* **Requirement Statement:**  
  **The system shall import retail transaction data** from the raw UCI Online Retail II source files covering both historical operating periods (`Year 2009-2010` and `Year 2010-2011`) into a unified staging dataset while preserving original row counts for audit logging.
* **Business Rationale ("Why a Manager Cares"):**  
  Eliminates manual copy-pasting between yearly Excel sheets and ensures all 24 months of transaction history are analyzed together without missing records.
* **Traceability:** Problem `BP-SAL-01`, `BP-OPS-05` | Stakeholders: `STK-07` (Data Analyst), `STK-09` (IT Team)
* **Priority:** Must Have | **Target Module:** `python/load_data.py`

---

#### FR-002: Transaction Schema, Data Type & Domain Rule Validation
* **Requirement Statement:**  
  **The system shall validate transaction records** upon ingestion by checking required column presence (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, `Country`), verifying data types, and flagging records with `UnitPrice <= 0`, `Quantity <= 0`, missing descriptions, or unparseable timestamps.
* **Business Rationale ("Why a Manager Cares"):**  
  Prevents corrupted records (such as zero-price inventory notes or negative bad-debt adjustments) from silently polluting financial reports.
* **Traceability:** Problem `BP-OPS-02`, `BP-OPS-03`, `BP-OPS-06` | Stakeholders: `STK-04` (Finance Manager), `STK-07` (Data Analyst)
* **Priority:** Must Have | **Target Module:** `python/data_validation.py`

---

#### FR-003: Cancelled Transaction & Adjustment Identification
* **Requirement Statement:**  
  **The system shall identify cancelled transactions** by detecting invoice numbers prefixed with `'C'` (case-insensitive) and classifying every transaction line into a formal `InvoiceStatus` (`Completed`, `Cancelled`, or `Inventory_Adjustment`).
* **Business Rationale ("Why a Manager Cares"):**  
  Allows Finance and Sales to separate Gross Invoiced Revenue from Cancelled Order Losses, while enabling Operations to track cancellation spikes separately from warehouse damage write-offs.
* **Traceability:** Problem `BP-OPS-01`, `BP-OPS-02`, `BP-SAL-01` | Stakeholders: `STK-03` (Operations Manager), `STK-04` (Finance Manager)
* **Priority:** Must Have | **Target Module:** `python/data_cleaning.py`, `python/feature_engineering.py`

---

#### FR-004: Line-Item & Net Revenue Calculation
* **Requirement Statement:**  
  **The system shall calculate revenue** at the transaction line-item level using the formula $\text{Revenue} = \text{Quantity} \times \text{UnitPrice}$ (in GBP £), and provide distinct aggregations for **Gross Revenue** (valid completed orders), **Cancelled Revenue** (`C`-prefixed orders), and **Net Realized Revenue**.
* **Business Rationale ("Why a Manager Cares"):**  
  Establishes a single, mathematically consistent financial definition of Revenue across Python, MySQL, Excel, and Power BI.
* **Traceability:** Problem `BP-SAL-01`, `BP-OPS-01` | Stakeholders: `STK-01` (Business Owner), `STK-04` (Finance Manager)
* **Priority:** Must Have | **Target Module:** `python/feature_engineering.py`, `python/kpi_calculation.py`

---

#### FR-005: Monthly & Quarterly Sales KPI Generation
* **Requirement Statement:**  
  **The system shall generate monthly sales KPIs** (and quarterly sales KPIs) including Net Revenue, Gross Revenue, Total Orders, Active Customers, Total Units Sold, Average Order Value (AOV), Month-over-Month (MoM) Growth %, and Quarter-over-Quarter (QoQ) Growth %.
* **Business Rationale ("Why a Manager Cares"):**  
  Gives the Sales Manager and Business Owner immediate visibility into whether commercial growth is accelerating or contracting across calendar periods.
* **Traceability:** Problem `BP-SAL-02`, `BP-SAL-03`, `BP-SAL-05` | Stakeholders: `STK-01` (Business Owner), `STK-02` (Sales Manager)
* **Priority:** Must Have | **Target Module:** `python/kpi_calculation.py`, `sql/sales_analysis.sql`, Power BI

---

#### FR-006: Two-Tier Missing Customer ID Treatment (Guest vs. Registered)
* **Requirement Statement:**  
  **The system shall handle missing `Customer ID` records** using a two-tier business rule: valid commercial transactions lacking a `Customer ID` shall be tagged as `Guest / Unregistered` and **retained** in company-wide Sales, Product, and Country revenue calculations, but **excluded** from individual Customer RFM Segmentation and Repeat Customer % metrics.
* **Business Rationale ("Why a Manager Cares"):**  
  Prevents the loss of ~22% of legitimate company revenue (if null rows were dropped) while simultaneously preventing a fake "Unknown Customer" from distorting VIP customer rankings.
* **Traceability:** Problem `BP-OPS-04`, `BP-CUS-01` | Stakeholders: `STK-04` (Finance Manager), `STK-05` (Marketing Manager)
* **Priority:** Must Have | **Target Module:** `python/data_cleaning.py`, `python/customer_segmentation.py`

---

#### FR-007: Duplicate Removal & Non-Merchandise StockCode Classification
* **Requirement Statement:**  
  **The system shall remove exact duplicate transaction rows** across the combined dataset, standardize multiple text descriptions per `StockCode` into a single canonical product name, and classify non-merchandise accounting/postage codes (`POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE`, `B`, `D`, `S`, `CRUK`, `TEST*`) separately from physical retail merchandise.
* **Business Rationale ("Why a Manager Cares"):**  
  Stops double-counting revenue across yearly file exports and prevents "Postage" or "Manual Adjustment" from falsely appearing as top-selling retail giftware products.
* **Traceability:** Problem `BP-OPS-05`, `BP-OPS-06`, `BP-PRD-01` | Stakeholders: `STK-03` (Operations Manager), `STK-04` (Finance Manager)
* **Priority:** Must Have | **Target Module:** `python/data_cleaning.py`

---

#### FR-008: Automated Data Quality & Reconciliation Audit Report
* **Requirement Statement:**  
  **The system shall generate a complete Data Quality Report** documenting initial raw row counts, missing values by column, exact duplicate counts, cancelled invoice counts, non-`C` negative quantity counts, invalid price counts, non-merchandise code counts, and final cleaned row counts, explaining `Problem → Reason → Business Impact → Treatment` for every rule.
* **Business Rationale ("Why a Manager Cares"):**  
  Gives Finance and Auditors 100% transparency into data transformations—proving that zero records were silently deleted without business justification.
* **Traceability:** Problem `BP-OPS-01`..`06` | Stakeholders: `STK-04` (Finance Manager), `STK-06` (Business Analyst)
* **Priority:** Must Have | **Target Module:** `python/data_validation.py`, `documentation/Data_Quality_Report.md`

---

### 2.2 Feature Engineering & Database Requirements

#### FR-009: Automated Time & Business Feature Engineering
* **Requirement Statement:**  
  **The system shall create derived business features** for every cleaned transaction record, including at minimum: `Revenue`, `Year`, `Month`, `Quarter`, `Week`, `Day`, `DayOfWeek`, `Hour`, `InvoiceStatus`, and `CustomerType` (`Repeat`, `One-Time`, or `Guest`).
* **Business Rationale ("Why a Manager Cares"):**  
  Enables multi-dimensional slicing by seasonality (month/quarter), operational staffing windows (day of week/hour of day), order fulfillment status, and buyer loyalty status.
* **Traceability:** Problem `BP-SAL-05`, `BP-CUS-02`, `BP-OPS-01` | Stakeholders: `STK-02` (Sales Manager), `STK-03` (Operations Manager), `STK-07` (Data Analyst)
* **Priority:** Must Have | **Target Module:** `python/feature_engineering.py`

---

#### FR-010: Relational SQL Database Storage (Normalized Schema)
* **Requirement Statement:**  
  **The system shall store cleaned retail data in a relational MySQL database** structured into normalized dimension and fact/transactional tables (`Customers`, `Products`, `Countries`, `Date`, `Invoices`, `Sales`) with enforced Primary Keys, Foreign Keys, indexes, and analytical SQL Views.
* **Business Rationale ("Why a Manager Cares"):**  
  Replaces fragile flat spreadsheets with a centralized, multi-user relational database that enforces referential integrity and supports fast enterprise querying.
* **Traceability:** Problem `BP-OPS-06`, `BP-SAL-01` | Stakeholders: `STK-07` (Data Analyst), `STK-09` (IT / Software Team)
* **Priority:** Must Have | **Target Module:** `sql/database_schema.sql`, `sql/tables.sql`, `sql/views.sql`

---

#### FR-011: Comprehensive SQL Business Analysis Query Suite
* **Requirement Statement:**  
  **The system shall answer at least 25 core business questions using SQL** (utilizing `JOIN`, `GROUP BY`, `HAVING`, `CASE`, CTEs, Subqueries, and Window Functions like `LAG()`, `RANK()`, `DENSE_RANK()`, and running totals) across Sales, Customer, Product, and Operational domains.
* **Business Rationale ("Why a Manager Cares"):**  
  Provides repeatable, auditable database answers to management's most pressing commercial questions without manual spreadsheet manipulation.
* **Traceability:** Problem `BP-SAL-01`..`05`, `BP-PRD-01`..`06`, `BP-CUS-01`..`05` | Stakeholders: `STK-02`..`STK-07`
* **Priority:** Must Have | **Target Module:** `sql/sales_analysis.sql`, `sql/customer_analysis.sql`, `sql/product_analysis.sql`, `sql/advanced_analysis.sql`

---

### 2.3 Core Business Analytics, Segmentation & KPI Requirements

#### FR-012: Standardized Enterprise KPI Calculation Engine
* **Requirement Statement:**  
  **The system shall calculate and reconcile at least 11 core business KPIs**: `Total Revenue` (Net & Gross), `Total Orders`, `Total Customers`, `Total Products`, `Total Units Sold`, `Average Order Value (AOV)`, `Revenue Growth %`, `Customer Retention %`, `Repeat Customer %`, `Cancellation Rate`, and `Average Revenue per Customer`.
* **Business Rationale ("Why a Manager Cares"):**  
  Guarantees that when the CEO, Sales Manager, Finance Manager, and Marketing Manager look at a KPI, it is calculated using the exact same formula across all tools.
* **Traceability:** Problem `BP-SAL-01`..`03`, `BP-CUS-02`, `BP-OPS-01` | Stakeholders: `STK-01`..`STK-06`
* **Priority:** Must Have | **Target Module:** `python/kpi_calculation.py`, SQL, Excel, Power BI DAX

---

#### FR-013: Customer RFM Analysis & Actionable Segmentation
* **Requirement Statement:**  
  **The system shall perform RFM (Recency, Frequency, Monetary) analysis** on all registered customers (`Customer ID` present) relative to a deterministic snapshot reference date ($\max(\text{InvoiceDate}) + 1\text{ day}$), assign quantile-based R, F, and M scores (1–5), classify customers into actionable segments (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`), and map each segment to a specific marketing/retention action.
* **Business Rationale ("Why a Manager Cares"):**  
  Enables Marketing and Account Managers to protect high-spending `VIP` accounts and run targeted re-engagement campaigns for `At Risk` buyers before they churn permanently.
* **Traceability:** Problem `BP-CUS-01`, `BP-CUS-03`, `BP-CUS-04`, `BP-CUS-05` | Stakeholders: `STK-05` (Marketing Manager), `STK-02` (Sales Manager)
* **Priority:** Must Have | **Target Module:** `python/customer_segmentation.py`, `sql/customer_analysis.sql`, Excel, Power BI

---

#### FR-014: Product Performance 4-Quadrant Matrix & Velocity Analysis
* **Requirement Statement:**  
  **The system shall evaluate product performance** across Net Revenue, Units Sold, Order Count, Unique Customers, Period-over-Period Growth %, Cancellation Rate, and Average Selling Price (ASP), classifying active products into four strategic quadrants (`High Revenue / High Volume`, `High Revenue / Low Volume`, `Low Revenue / High Volume`, `Low Revenue / Low Volume`) with explicit management actions for each category.
* **Business Rationale ("Why a Manager Cares"):**  
  Helps Merchandising and Operations protect stock availability for hero products, bundle high-volume traffic builders, and rationalize dead stock.
* **Traceability:** Problem `BP-PRD-01`..`06` | Stakeholders: `STK-03` (Operations Manager), `STK-02` (Sales Manager)
* **Priority:** Must Have | **Target Module:** `python/kpi_calculation.py`, `sql/product_analysis.sql`, Excel, Power BI

---

#### FR-015: Geographic & Country Market Performance Analysis
* **Requirement Statement:**  
  **The system shall analyze geographic performance by country**, calculating Country Net Revenue, Share of Total Revenue %, Total Orders, Unique Customers, Average Order Value (AOV), Cancellation Rate, and YoY/Period Growth % to classify countries into `Strong Markets`, `Potential Growth Markets`, and `Weak / Low-Volume Markets` based purely on empirical thresholds.
* **Business Rationale ("Why a Manager Cares"):**  
  Prevents speculative international expansion by showing leadership which export countries actually generate high AOV and repeat wholesale demand versus one-off orders.
* **Traceability:** Problem `BP-SAL-01`, `BP-SAL-04` | Stakeholders: `STK-01` (Business Owner), `STK-02` (Sales Manager)
* **Priority:** Must Have | **Target Module:** `sql/sales_analysis.sql`, Excel `Country_Analysis`, Power BI

---

### 2.4 BI Reporting, Alerting & Decision Support Requirements

#### FR-016: Multi-Sheet Excel Business Analysis Workbook
* **Requirement Statement:**  
  **The system shall generate a structured 9-sheet Excel analytical workbook (`excel/Business_Analysis.xlsx`)** containing `Raw_Data` (scoped sample/summary link), `Clean_Data`, `KPI`, `Sales_Analysis`, `Product_Analysis`, `Customer_Analysis`, `Country_Analysis`, `Pivot_Analysis`, and `Management_Report`, incorporating dynamic Excel formulas (`SUMIFS`, `COUNTIFS`, `IF`/`IFS`, `XLOOKUP`), Pivot Tables/Charts, Data Validation, and Conditional Formatting.
* **Business Rationale ("Why a Manager Cares"):**  
  Delivers an auditable, spreadsheet-native decision tool for Finance and Operations managers who prefer tabular models and ad-hoc formula inspection.
* **Traceability:** Problem `BP-SAL-01`..`05`, `BP-OPS-04` | Stakeholders: `STK-04` (Finance Manager), `STK-03` (Operations Manager)
* **Priority:** Must Have | **Target Module:** `excel/Business_Analysis.xlsx`

---

#### FR-017: Power BI Star Schema Data Model & DAX Measure Library
* **Requirement Statement:**  
  **The system shall implement a Power BI Star Schema data model** connecting `FactSales` to `DimCustomer`, `DimProduct`, `DimDate`, and `DimCountry` via verified 1-to-Many relationships, accompanied by a documented library of DAX measures (`Total Revenue`, `Total Orders`, `Total Customers`, `Average Order Value`, `Previous Month Revenue`, `Revenue Growth %`, `Customer Count`, `Repeat Customer %`, `Cancellation Rate`).
* **Business Rationale ("Why a Manager Cares"):**  
  Ensures fast, bug-free cross-filtering across years, months, countries, and products without the ambiguous join errors common in flat-table dashboards.
* **Traceability:** Problem `BP-SAL-01`..`03`, `BP-CUS-02`, `BP-OPS-01` | Stakeholders: `STK-08` (BI Developer)
* **Priority:** Must Have | **Target Module:** `powerbi/Retail_Business_Dashboard.pbix`

---

#### FR-018: Four-Page Interactive Power BI Executive & Operational Dashboard Suite
* **Requirement Statement:**  
  **The system shall provide a 4-page interactive Power BI dashboard** tailored to specific stakeholder roles:
  1. **Page 1 — Executive Dashboard** (Headline KPIs, Revenue Trend, Top Products, Top Countries, Key Business Insights)
  2. **Page 2 — Sales Dashboard** (Monthly/Quarterly Revenue, Growth %, Orders, AOV, Product & Country performance, sliced by `Year`, `Month`, `Country`, `Product`)
  3. **Page 3 — Customer Dashboard** (Customer Count, Repeat Customers, RFM Segments, VIP & At-Risk Watchlists, Revenue & Frequency distribution)
  4. **Page 4 — Product & Operations Dashboard** (Best/Worst Products, High/Low Volume Products, Cancellation Rate, Product Growth, Action-Required Table)
* **Business Rationale ("Why a Manager Cares"):**  
  Empowers executives and department heads with self-service visual analytics so they can move from a high-level trend to an actionable SKU or customer list in seconds.
* **Traceability:** All `BP-SAL`, `BP-PRD`, `BP-CUS`, `BP-OPS` problems | Stakeholders: `STK-01`..`STK-05`, `STK-08`
* **Priority:** Must Have | **Target Module:** `powerbi/Retail_Business_Dashboard.pbix`

---

#### FR-019: Automated Business Alert System
* **Requirement Statement:**  
  **The system shall automatically detect business anomalies and generate a structured alert report (`business_alerts.csv`)** covering **Sales Alerts** (significant MoM revenue drop), **Product Alerts** (steep decline in top-product sales), **Customer Alerts** (high-value VIP/Loyal customers becoming inactive/At-Risk), and **Cancellation Alerts** (abnormal cancellation rate spikes), recording `Alert_ID`, `Alert_Type`, `Date`, `Entity`, `Metric`, `Current_Value`, `Previous_Value`, `Change_Percentage`, `Severity` (`Low`, `Medium`, `High`, `Critical`), and `Recommended_Action`.
* **Business Rationale ("Why a Manager Cares"):**  
  Transforms management from passive report-readers into proactive decision-makers by automatically flagging threats that require immediate intervention.
* **Traceability:** Problem `BP-SAL-04`, `BP-PRD-06`, `BP-CUS-04`, `BP-OPS-01` | Stakeholders: `STK-01`, `STK-02`, `STK-03`, `STK-05`
* **Priority:** Should Have (Core Deliverable) | **Target Module:** `python/business_alerts.py`

---

#### FR-020: Rule-Based Business Recommendation Engine & One-Command Pipeline Automation
* **Requirement Statement:**  
  **The system shall execute a rule-based business recommendation engine** (`IF condition AND driver THEN concrete business action`) and orchestrate the entire workflow—Data Loading, Validation, Cleaning, Feature Engineering, KPI Calculation, RFM Segmentation, SQL/Excel Export, Alert Generation, and Summary Reporting—via a single automated entry point (`python pipeline.py`).
* **Business Rationale ("Why a Manager Cares"):**  
  Eliminates manual multi-step analyst effort and translates raw metrics directly into plain-English management recommendations.
* **Traceability:** Problem `BP-SAL-04`, `BP-PRD-02`..`06`, `BP-CUS-04`..`05` | Stakeholders: `STK-01` (Business Owner), `STK-06` (Business Analyst), `STK-09` (IT Team)
* **Priority:** Should Have (Core Deliverable) | **Target Module:** `python/pipeline.py`, `python/business_alerts.py`

---

## 3. Non-Functional Requirements (NFR-001 to NFR-010)

While **Functional Requirements** define *what* the system does, **Non-Functional Requirements (NFRs)** define *how well* the system performs its functions (quality attributes). Below are the 10 NFRs covering all 7 required quality dimensions:

| NFR ID | Category | Requirement Title | Formal Specification ("The system shall...") | Target Metric / Verification Method |
| :--- | :--- | :--- | :--- | :--- |
| **NFR-001** | **Performance** | Python ETL Batch Processing Speed | The Python ETL pipeline (`python pipeline.py`) shall ingest, validate, clean, engineer features, compute RFM segments, and generate alerts for the full 1.06M+ row dataset within an acceptable batch execution window on a standard workstation. | Complete end-to-end execution in **$\le 120$ seconds** once raw data is cached locally in `data/raw/`. |
| **NFR-002** | **Performance** | SQL Query & Power BI Visual Responsiveness | Analytical SQL queries and Power BI dashboard slicer interactions (`Year`, `Month`, `Country`, `Product`) shall execute with minimal latency through proper database indexing and Star Schema modeling. | SQL queries return in **$\le 5$ seconds**; Power BI visuals refresh in **$\le 2$ seconds** per filter click. |
| **NFR-003** | **Reliability** | Pipeline Fault Tolerance & Idempotency | The automated data pipeline shall be **idempotent** (running `python pipeline.py` multiple times produces the exact same output without duplicating database records or crashing) and shall log descriptive error messages if source files are missing or corrupted. | Verified by running `pipeline.py` twice consecutively and confirming identical row counts and KPI outputs. |
| **NFR-004** | **Usability** | Executive & Managerial Ease of Use | Power BI dashboards and the Excel workbook shall follow clear visual hierarchy, consistent currency/percentage formatting (£ GBP, 1–2 decimal places), intuitive slicer placement, and plain-English labels so non-technical managers can find any KPI within **3 clicks**. | Verified during Phase 27 UAT usability tests across all 4 dashboard pages and 9 Excel sheets. |
| **NFR-005** | **Maintainability** | Modular Codebase & Configuration Centralization | All Python code shall be separated into single-responsibility modules (`config.py`, `load_data.py`, `data_validation.py`, `data_cleaning.py`, `feature_engineering.py`, `kpi_calculation.py`, `customer_segmentation.py`, `business_alerts.py`, `pipeline.py`) with docstrings, inline comments, and zero hardcoded file paths outside `config.py`. | Code inspection verifying modular structure and clean PEP-8 readability. |
| **NFR-006** | **Scalability** | Data Volume & Multi-Year Extensibility | The relational database schema (`MySQL`), Python ETL pipeline, and Power BI Star Schema shall scale seamlessly to accommodate additional years of transaction data (e.g., 5M+ rows), new export countries, and new product SKUs without requiring schema redesign. | Verified by normalized table design (`DimDate`, `DimCountry`, `DimProduct`, `DimCustomer`) and vectorized Pandas/NumPy operations. |
| **NFR-007** | **Security** | Credential Isolation & Data Privacy | Database credentials (host, user, password) shall be configurable via environment variables or central config without exposing sensitive production secrets, and customer data shall remain strictly anonymized by `Customer ID` with read-only SQL views (`views.sql`) provided for BI consumption. | Inspection of `config.py`, `.gitignore`, and SQL view definitions. |
| **NFR-008** | **Data Accuracy** | 100% Raw Record Audit Accounting | The data validation and cleaning process shall account for **100% of raw input rows** ($N_{\text{raw}} = N_{\text{valid\_sales}} + N_{\text{cancelled}} + N_{\text{duplicates}} + N_{\text{invalid\_adjustments}}$) with zero silent or unexplained row drops. | Verified against the automated Data Quality Report in UAT. |
| **NFR-009** | **Data Accuracy** | Cross-Platform KPI Reconciliation | Headline financial and operational KPIs (`Total Net Revenue`, `Total Orders`, `Total Customers`, `Average Order Value`, `Cancellation Rate`) shall match with **$< 0.01\%$ variance** across Python outputs, MySQL queries, Excel KPI sheets, and Power BI DAX measures. | Verified by cross-tool reconciliation test cases in Phase 27 UAT. |
| **NFR-010** | **Data Accuracy** | Deterministic & Reproducible Calculations | All time-relative metrics (such as RFM Recency) and quantile thresholds shall use a deterministic reference anchor ($\max(\text{InvoiceDate}) + 1\text{ day}$) rather than the system's live wall-clock `TODAY()`, ensuring 100% reproducibility regardless of when a reviewer runs the code. | Verified by re-running RFM segmentation on different calendar days and confirming identical customer segment counts. |

---

## 4. Requirement Summary Matrix

| Req ID | Type | Title | Priority | Primary Stakeholder | Target Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FR-001** | Functional | Multi-Period Retail Transaction Data Import | Must Have | Data Analyst (`STK-07`) | Phase 9 & 10 |
| **FR-002** | Functional | Transaction Schema, Data Type & Domain Rule Validation | Must Have | Finance Mgr (`STK-04`) | Phase 9 & 10 |
| **FR-003** | Functional | Cancelled Transaction & Adjustment Identification | Must Have | Ops Mgr (`STK-03`) | Phase 10 & 11 |
| **FR-004** | Functional | Line-Item & Net Revenue Calculation | Must Have | Finance Mgr (`STK-04`) | Phase 10 & 11 |
| **FR-005** | Functional | Monthly & Quarterly Sales KPI Generation | Must Have | Sales Mgr (`STK-02`) | Phase 10 & 16 |
| **FR-006** | Functional | Two-Tier Missing Customer ID Treatment (Guest vs. Registered) | Must Have | Finance & Mktg (`STK-04/05`) | Phase 10 & 17 |
| **FR-007** | Functional | Duplicate Removal & Non-Merchandise Code Classification | Must Have | Finance Mgr (`STK-04`) | Phase 9 & 10 |
| **FR-008** | Functional | Automated Data Quality & Reconciliation Audit Report | Must Have | Business Analyst (`STK-06`) | Phase 9 & 10 |
| **FR-009** | Functional | Automated Time & Business Feature Engineering | Must Have | Data Analyst (`STK-07`) | Phase 11 |
| **FR-010** | Functional | Relational SQL Database Storage (Normalized Schema) | Must Have | IT Team (`STK-09`) | Phase 12 & 13 |
| **FR-011** | Functional | Comprehensive SQL Business Analysis Query Suite (25+ Qs) | Must Have | All Business Mgrs | Phase 13 & 14 |
| **FR-012** | Functional | Standardized Enterprise KPI Calculation Engine | Must Have | Business Owner (`STK-01`) | Phase 16 |
| **FR-013** | Functional | Customer RFM Analysis & Actionable Segmentation | Must Have | Marketing Mgr (`STK-05`) | Phase 17 |
| **FR-014** | Functional | Product Performance 4-Quadrant Matrix & Velocity Analysis | Must Have | Ops & Sales (`STK-03/02`) | Phase 18 |
| **FR-015** | Functional | Geographic & Country Market Performance Analysis | Must Have | Sales Mgr (`STK-02`) | Phase 19 |
| **FR-016** | Functional | Multi-Sheet Excel Business Analysis Workbook (9 Sheets) | Must Have | Finance Mgr (`STK-04`) | Phase 15 |
| **FR-017** | Functional | Power BI Star Schema Data Model & DAX Measure Library | Must Have | BI Developer (`STK-08`) | Phase 20 & 22 |
| **FR-018** | Functional | Four-Page Interactive Power BI Dashboard Suite | Must Have | Business Owner (`STK-01`) | Phase 21 |
| **FR-019** | Functional | Automated Business Alert System (`business_alerts.csv`) | Should Have | All Business Mgrs | Phase 23 |
| **FR-020** | Functional | Rule-Based Recommendation Engine & Pipeline Automation | Should Have | Business Owner (`STK-01`) | Phase 24 & 25 |
| **NFR-001..002** | Non-Functional | Performance (ETL Batch Speed & Query/Dashboard Latency) | Must Have | IT & BI (`STK-08/09`) | Phase 10, 13, 21 |
| **NFR-003** | Non-Functional | Reliability (Fault Tolerance & Idempotency) | Must Have | IT Team (`STK-09`) | Phase 10 & 24 |
| **NFR-004** | Non-Functional | Usability (3-Click Executive Navigation & Clear Formatting) | Must Have | Business Owner (`STK-01`) | Phase 15 & 21 |
| **NFR-005** | Non-Functional | Maintainability (Modular Python Architecture & `config.py`) | Must Have | Data Analyst (`STK-07`) | Phase 10 |
| **NFR-006** | Non-Functional | Scalability (Multi-Year Million-Row Extensibility) | Should Have | IT Team (`STK-09`) | Phase 10 & 12 |
| **NFR-007** | Non-Functional | Security (Credential Isolation, Anonymization & Read Views) | Must Have | IT Team (`STK-09`) | Phase 10 & 13 |
| **NFR-008..010** | Non-Functional | Data Accuracy (100% Row Accounting, Reconciliation, Determinism) | Must Have | Finance Mgr (`STK-04`) | Phase 9–27 |
