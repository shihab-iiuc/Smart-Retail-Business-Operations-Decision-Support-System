# TO-BE Business Process Design & Gap Analysis: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> This TO-BE Process Design represents a **Proposed / Assumed Target Business Process & System Architecture** created for a Business Analyst portfolio simulation using the **UCI Online Retail II** dataset. It does not represent proprietary internal workflows of iBOS Limited.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Future State (TO-BE) Automated Process Design & AS-IS vs. TO-BE Gap Analysis |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-008 |
| **Version** | 1.0 |
| **Phase** | Phase 8 — TO-BE Process |
| **Author** | Trainee Business Analyst Candidate (`STK-06`) |
| **Target Audience** | Business Stakeholders (`STK-01`..`STK-05`), Data/BI/IT Engineering Teams (`STK-07`..`STK-09`) |

---

## 1. Executive Summary of the TO-BE Process

In **Phase 7 (AS-IS Process)**, we exposed how manual spreadsheet collection, ad-hoc AutoFiltering, and departmental data silos break down when confronted with **1,067,371 raw transaction rows** containing duplicates, cancelled `'C'` invoices, ~22.7% missing `Customer ID` rows, and non-merchandise fee codes (`POST`, `M`, `BANK CHARGES`, `B`).

In **Phase 8 (TO-BE Process)**, we re-engineer the workflow into an **automated, auditable, end-to-end Decision Support Pipeline**. By replacing manual spreadsheet manipulation with a single automated command (`python pipeline.py`) that validates, cleans, models, and loads data into a **MySQL Relational Database**, a **9-Sheet Excel Analytical Workbook**, a **4-Page Power BI Star Schema Dashboard**, and an **Automated Business Alert & Recommendation Engine**, **SROB-DSS** eliminates manual data wrangling and shifts leadership from reactive guesswork to proactive management.

---

## 2. TO-BE Automated Process Diagrams

### 2.1 High-Level TO-BE Automated Process Flow

```text
┌────────────────────────────────────┐
│           1. Raw Data              │  (UCI Online Retail II: '2009-2010' & '2010-2011' sheets; 1.06M+ rows)
└─────────────────┬──────────────────┘
                  │
                  ▼
┌────────────────────────────────────┐
│          2. Python ETL             │  (Automated ingestion & staging via python/load_data.py & pipeline.py)
└─────────────────┬──────────────────┘
                  │
                  ▼
┌────────────────────────────────────┐
│          3. Validation             │  (100% row audit, deduplication, 'C' cancellation flag, two-tier Guest
└─────────────────┬──────────────────┘   Customer ID rule, non-SKU fee isolation & Data Quality Report)
                  │
                  ▼
┌────────────────────────────────────┐
│         4. SQL Database            │  (Normalized MySQL Schema: Customers, Products, Countries, Date,
└─────────────────┬──────────────────┘   Invoices, Sales + Analytical Views & 25+ SQL Business Queries)
                  │
                  ▼
┌────────────────────────────────────┐
│   5. Automated KPI Calculation     │  (Unified KPIs, Quantile RFM Customer Segmentation, 4-Quadrant
└─────────────────┬──────────────────┘   Product Matrix, Country Analysis & 9-Sheet Excel Workbook)
                  │
                  ▼
┌────────────────────────────────────┐
│           6. Power BI              │  (Star Schema Data Model + DAX Library + 4 Interactive Pages:
└─────────────────┬──────────────────┘   Executive, Sales, Customer, and Product & Operations)
                  │
                  ▼
┌────────────────────────────────────┐
│        7. Business Alerts          │  (Automated detection of Revenue Drops, Product Declines, VIP Customer
└─────────────────┬──────────────────┘   Inactivity & Cancellation Spikes -> business_alerts.csv + Rules)
                  │
                  ▼
┌────────────────────────────────────┐
│      8. Management Decision        │  (Fast, aligned, evidence-based decisions by Business Owner, Sales,
└────────────────────────────────────┘   Finance, Operations & Marketing Managers)
```

---

### 2.2 Detailed Cross-Functional TO-BE Swimlane Architecture

```text
========================================================================================================
SYSTEM / ACTOR LANE   |  TO-BE AUTOMATED DECISION SUPPORT WORKFLOW (SROB-DSS)
========================================================================================================
                      |
1. RAW DATA SOURCE    |  [UCI Online Retail II Raw Files (data/raw/)]
                      |   (Sheet 1: Year 2009-2010 | Sheet 2: Year 2010-2011 | 1,067,371 total rows)
----------------------+-----------------------------------------│---------------------------------------
                      |                                         ▼
2. PYTHON ETL &       |  [load_data.py] ──► [data_validation.py] ──► [data_cleaning.py]
   VALIDATION LAYER   |   • Auto-merge       • Schema & type check    • Deduplicate (BR-01)
   (python/pipeline.py|   • Row count log    • 100% row audit report  • Flag 'C' Cancelled (BR-02..04)
    Idempotent Run)   |                      • Log anomalies          • Guest Customer_ID=0 (BR-05)
                      |                                               • Non-Merchandise Flag (BR-06..07)
                      |                                                        │
                      |                                                        ▼
                      |  [kpi_calculation.py & customer_segmentation.py] ◄── [feature_engineering.py]
                      |   • 11+ Standardized KPIs (Gross/Net Rev, AOV, etc.)  • Revenue, Year, Quarter,
                      |   • Deterministic RFM (VIP, Loyal, At Risk, Lost)       Month, Week, DayOfWeek,
                      |   • 4-Quadrant Product Matrix & Country Metrics         Hour, CustomerType
----------------------+-----------------┬───────────────────────┬──────────────┴────────────────────────
                      |                 │                       │
                      |                 ▼                       ▼
3. DATA STORAGE &     |  [MySQL Relational Database]    [9-Sheet Excel Workbook]
   ANALYTICAL LAYER   |   • 6 Normalized Tables (PK/FK)  (Business_Analysis.xlsx)
   (SQL & Excel)      |   • Analytical SQL Views         • XLOOKUP, SUMIFS, COUNTIFS, IFS
                      |   • 25+ Business SQL Queries     • Pivot Tables & Management Report
----------------------+-----------------┬───────────────────────┴──────────────┬────────────────────────
                      |                 │                                      │
                      |                 ▼                                      ▼
4. BI & PROACTIVE     |  [Power BI Star Schema & 4 Dashboards]  [business_alerts.py & Recommendations]
   ALERTING LAYER     |   • FactSales + 4 Dimensions + DAX       • Sales, Product, Customer &
                      |   • P1: Executive | P2: Sales              Cancellation Alerts (Severity Tiers)
                      |   • P3: Customer  | P4: Product & Ops    • IF/THEN Business Action Rules
----------------------+-----------------┬──────────────────────────────────────┬────────────────────────
                      |                 └───────────────────┬──────────────────┘
                      |                                     ▼
5. BUSINESS LEADERS   |  [Single Source of Truth Review & Proactive Execution]
   (STK-01..STK-05)   |   • Finance & Sales numbers match 100% (<0.01% variance)
                      |   • Marketing triggers VIP/At-Risk retention campaigns immediately
                      |   • Operations investigates high-cancellation SKUs & rationalizes dead stock
========================================================================================================
```

---

## 3. Step-by-Step TO-BE Process Walkthrough

| Stage | TO-BE Process Step | Automated Component / File | What Happens Automatically | Business Rules Enforced |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Raw Data** | `data/raw/` | Raw multi-period transaction logs (`Year 2009-2010` and `Year 2010-2011`) are placed in the immutable `data/raw/` directory. Raw files are never manually edited or overwritten. | Source preservation (`FR-001`, `NFR-008`) |
| **2** | **Python ETL** | `python/load_data.py` & `python/pipeline.py` | Python reads both historical sheets into memory, standardizes column headers, and combines all **1,067,371 rows** without hitting Excel's 1,048,576 single-sheet limit. | Automated multi-sheet ingestion (`FR-001`, `NFR-001`) |
| **3** | **Validation & Cleaning** | `python/data_validation.py` & `python/data_cleaning.py` | 1. Logs exact counts of nulls, duplicates, negative quantities, zero/negative prices, and special stock codes into the **Data Quality Report**.<br>2. Removes exact duplicates.<br>3. Classifies rows into `Completed`, `Cancelled` (`C` prefix), or `Inventory_Adjustment`.<br>4. Retains valid null-customer rows as `Guest` (`Customer_ID = 0`) for company sales while flagging them out of RFM.<br>5. Standardizes canonical product descriptions and flags non-merchandise codes (`POST`, `M`, `BANK CHARGES`, `B`). | `BR-01` through `BR-07` (`FR-002`, `FR-003`, `FR-006`, `FR-007`, `FR-008`) |
| **4** | **SQL Database** | `sql/database_schema.sql`, `tables.sql`, `views.sql` | Cleaned master entities and transactions are structured into a normalized MySQL relational database (`Customers`, `Products`, `Countries`, `Date`, `Invoices`, `Sales`) with enforced Primary/Foreign Keys and indexed analytical views powering 25+ SQL queries. | Relational integrity & canonical SKU master (`FR-010`, `FR-011`, `BR-07`) |
| **5** | **Automated KPI Calculation** | `python/feature_engineering.py`, `kpi_calculation.py`, `customer_segmentation.py` | 1. Engineers `Revenue`, `Year`, `Quarter`, `Month`, `Week`, `DayOfWeek`, `Hour`, `InvoiceStatus`, `CustomerType`.<br>2. Computes all 11+ headline KPIs.<br>3. Runs quantile **RFM Segmentation** (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`).<br>4. Builds the **4-Quadrant Product Matrix** and **Country Market Summary**, exporting clean tables and populating the 9-sheet `Business_Analysis.xlsx` workbook. | `BR-08`, `BR-09`, `BR-10` (`FR-004`, `FR-005`, `FR-009`, `FR-012`..`016`) |
| **6** | **Power BI** | `powerbi/Retail_Business_Dashboard.pbix` | Power BI connects to the cleaned Star Schema (`FactSales`, `DimCustomer`, `DimProduct`, `DimDate`, `DimCountry`), evaluates verified DAX measures, and serves 4 role-tailored interactive pages (Executive, Sales, Customer, Product & Operations). | Star Schema & DAX consistency (`FR-017`, `FR-018`, `NFR-002`, `NFR-009`) |
| **7** | **Business Alerts & Recommendations** | `python/business_alerts.py` | Automatically scans KPI trends, SKU velocity, RFM recency, and cancellation rates to generate `business_alerts.csv` (`Low`, `Medium`, `High`, `Critical`) paired with deterministic `IF-THEN` business recommendations. | Exception-driven alerting (`FR-019`, `FR-020`) |
| **8** | **Management Decision** | Business Owner & Dept Managers (`STK-01`..`05`) | Leaders review unified KPIs, drill down interactively in Power BI or Excel, and execute targeted retention, inventory, and operational interventions based on automated alerts. | Strategic alignment (`BO-01`..`BO-06`) |

---

## 4. Exact Improvements Over the AS-IS Process (AS-IS vs. TO-BE Gap Analysis)

Below is the side-by-side analysis explaining **exactly how the TO-BE system solves every AS-IS failure** identified in Phase 7:

| Deficiency Dimension | Phase 7 AS-IS Process (Manual State) | Phase 8 TO-BE Process (Automated SROB-DSS) | Concrete Business Improvement & Value |
| :--- | :--- | :--- | :--- |
| **1. Manual Work** | Analysts manually open Excel files, apply dropdown filters, drag formulas across 500k+ rows, and copy-paste Pivot Tables every reporting cycle. | A single terminal command (`python pipeline.py`) executes ingestion, validation, cleaning, feature engineering, KPI calculation, RFM scoring, Excel generation, and alert creation automatically. | **~95%+ reduction in recurring manual data preparation effort**; analysts focus on high-value business insights rather than copy-pasting. |
| **2. Delays** | Merging and recalculating 1M+ cells in flat Excel causes freezes; answering custom multi-filter manager questions takes **1 to 3 days**. | Python vectorization processes all 1.06M+ rows in **$\le 120$ seconds** (`NFR-001`); indexed SQL queries finish in **$\le 5$ seconds**; Power BI slicers filter 4 dashboard pages in **$\le 2$ seconds** (`NFR-002`). | **Near-instant self-service decision velocity** during live executive and sales meetings. |
| **3. Errors** | Ad-hoc manual filtering leaves 34k+ duplicate rows, mixes `'C'` cancelled orders with sales, either deletes ~22% guest revenue or creates a fake "Blank VIP Customer," and ranks `POST` (Postage) as a top product. | Automated validation enforces `BR-01` to `BR-10` identically every run and outputs a **Data Quality Report** accounting for 100% of raw rows (`NFR-008`). | **Zero silent data loss** and complete elimination of manual formula, duplicate, and classification errors. |
| **4. Duplicate Work** | Sales, Finance, Operations, and Marketing each maintain separate private spreadsheets with conflicting filtering rules. | A centralized **MySQL Relational Database** and shared processed data layer feed both the **9-Sheet Excel Workbook** and the **4-Page Power BI Dashboard**. | **100% Single Source of Truth (SSOT)** with $< 0.01\%$ KPI variance across all departments (`NFR-009`). |
| **5. Lack of Real-Time / Proactive Visibility** | Passive, backward-looking tables; management only notices revenue drops, fading SKUs, or churning VIP buyers weeks after the period closes. | Automated **Business Alert Engine (`business_alerts.csv`)** and **Rule-Based Recommendation Engine** immediately flag MoM sales drops, declining products, `At Risk` VIP customers, and cancellation spikes. | Shifts management from **reactive post-mortems** to **proactive exception management** and revenue protection. |
| **6. Reporting Limitations** | Combined dataset (**1,067,371 rows**) breaks Excel's **1,048,576 single-sheet limit**; flat sheets cannot support relational integrity, SQL window functions, or quantile RFM modeling. | Python and MySQL handle multi-million-row scale effortlessly; Power BI uses an optimized **Star Schema**; Excel (`Business_Analysis.xlsx`) receives structured analytical tables, dynamic `XLOOKUP`/`SUMIFS` models, and pivots well within worksheet limits. | **Enterprise scalability (`NFR-006`)** combining heavy-duty Python/SQL data processing with intuitive Excel and Power BI user interfaces. |

---

## 5. Stakeholder-Specific Impact of the TO-BE Process

To answer *"Why would each business manager care about the TO-BE process?"*, here is how daily decision-making transforms for each key stakeholder:

1. **Business Owner (`STK-01`):**  
   *Before (AS-IS):* Waited days for conflicting departmental spreadsheets.  
   *After (TO-BE):* Opens **Power BI Page 1 (Executive Dashboard)** and reviews reconciled Net Revenue, Growth %, Cancellation Rate, and Critical Business Alerts in 60 seconds.
2. **Sales Manager (`STK-02`):**  
   *Before (AS-IS):* Could not easily compare MoM/QoQ growth or isolate UK vs. international wholesale country trends.  
   *After (TO-BE):* Uses **Power BI Page 2 (Sales Dashboard)** slicers (`Year`, `Month`, `Country`, `Product`) and SQL window-function reports to pinpoint growth drivers and declining markets immediately.
3. **Operations Manager (`STK-03`):**  
   *Before (AS-IS):* Customer cancellations (`C` invoices) were tangled up with internal warehouse damage write-offs, and high-volume/low-revenue SKUs strained packing lines unnoticed.  
   *After (TO-BE):* Monitors **Power BI Page 4 (Product & Operations Dashboard)**, uses the **4-Quadrant Product Matrix** and **Action-Required Table**, and receives automated **Cancellation Spike Alerts**.
4. **Finance Manager (`STK-04`):**  
   *Before (AS-IS):* Distrusted BI reports because ~22% guest revenue was dropped or postage/bad-debt codes distorted product revenue.  
   *After (TO-BE):* Audits the **Data Quality Report** (100% row accounting) and uses the 9-sheet **Excel Workbook (`Business_Analysis.xlsx`)** where Gross Revenue, Cancelled Revenue, Guest Revenue, and Net Merchandise Revenue reconcile to the penny.
5. **Marketing Manager (`STK-05`):**  
   *Before (AS-IS):* Had raw invoice lists with no way to score customer loyalty or detect top buyers slipping into inactivity.  
   *After (TO-BE):* Uses **Power BI Page 3 (Customer Dashboard)** and the automated **RFM Segmentation table** (`VIP`, `Loyal`, `Potential Loyal`, `New`, `At Risk`, `Lost`) to trigger immediate retention and win-back campaigns.
