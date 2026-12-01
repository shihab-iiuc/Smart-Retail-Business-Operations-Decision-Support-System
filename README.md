# Smart Retail Business Operations & Decision Support System (`SROB-DSS`)

> **End-to-End Business Analysis, Python ETL Automation, 3NF SQL Warehouse, 9-Sheet Executive Excel Model, 4-Page Power BI Star Schema/DAX Suite, Automated Exception Alerts, Prescriptive Recommendation Engine & Formal BA Governance (`BRD`, `UAT`, `RTM`, `Risk Register`)**  
> **Empirical Dataset:** Real [UCI Online Retail II Dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (`1,067,371` Raw Rows | `£19.64M` Gross / `£18.93M` Net Merchandise Revenue | `2009-12-01` to `2011-12-09`)  
> **Author:** **Md. Shihab Uddin Chy.** ([github.com/shihab-iiuc](https://github.com/shihab-iiuc))

---

## Table of Contents (21 Sections)
1. [Executive Summary](#1-executive-summary)
2. [Business Context & Problem Statement](#2-business-context--problem-statement)
3. [Project Objectives & Success Criteria](#3-project-objectives--success-criteria)
4. [Stakeholder Analysis & Governance Matrix](#4-stakeholder-analysis--governance-matrix)
5. [Business Requirements, User Stories & Process Architecture](#5-business-requirements-user-stories--process-architecture)
6. [Dataset Overview & Source Citation](#6-dataset-overview--source-citation)
7. [Three-Layer Data Architecture & Cleaning Pipeline](#7-three-layer-data-architecture--cleaning-pipeline)
8. [Feature Engineering Specification](#8-feature-engineering-specification)
9. [Relational SQL Database Design & 26 Business Queries](#9-relational-sql-database-design--26-business-queries)
10. [Multi-Sheet Executive Excel Workbook](#10-multi-sheet-executive-excel-workbook)
11. [Enterprise KPI Framework & Reconciled Scorecard](#11-enterprise-kpi-framework--reconciled-scorecard)
12. [Customer RFM Segmentation Analysis](#12-customer-rfm-segmentation-analysis)
13. [Product Portfolio 4-Quadrant & ABC Pareto Matrix](#13-product-portfolio-4-quadrant--abc-pareto-matrix)
14. [Geographic & Country Market Analysis](#14-geographic--country-market-analysis)
15. [Power BI Star Schema Data Model & 25 DAX Measures](#15-power-bi-star-schema-data-model--25-dax-measures)
16. [Power BI 4-Page Interactive Dashboard Suite](#16-power-bi-4-page-interactive-dashboard-suite)
17. [Automated Business Alert System & Single-Command Pipeline](#17-automated-business-alert-system--single-command-pipeline)
18. [Rule-Based Recommendation Engine & Optional Sales Forecasting](#18-rule-based-recommendation-engine--optional-sales-forecasting)
19. [Formal BA Governance: UAT, Bidirectional RTM & Risk Register](#19-formal-ba-governance-uat-bidirectional-rtm--risk-register)
20. [Repository Structure & Quick-Start Reproduction Guide](#20-repository-structure--quick-start-reproduction-guide)
21. [Executive Action Roadmap, Limitations & Author](#21-executive-action-roadmap-limitations--author)

---

## 1. Executive Summary

The **Smart Retail Business Operations & Decision Support System (`SROB-DSS`)** transforms **`1,067,371` raw, noisy e-commerce/wholesale ERP transaction rows** from a UK-based giftware and home-decor distributor into an **audit-grade, single-command Decision Support System** with **`£0.00` financial variance** across Python, SQL, Excel, and Power BI DAX.

- **Reconciled Commercial Performance (`Layer 3` Merchandise):** **`£19,643,861.62` Gross Merchandise Revenue** across **`39,516` completed orders** (`11,188,044` gross units), minus **`£716,425.97` in cancelled returns** (`7,405` `'C'` invoices = **`3.65%` cancellation loss rate**), yielding **`£18,927,435.65` in Net Realized Merchandise Revenue** (`£18,855,533.70` full ledger net after `-£71,901.95` non-merchandise postage/manual/bad-debt adjustments).
- **Comparable Growth:** Adjusting for the 9-day December 2011 dataset cutoff (`2011-12-09`), comparable `Jan–Nov` Net Merchandise Revenue grew **`+2.33%` YoY** (`£8,377,774.41` $\to$ `£8,572,828.10`) and Gross Merchandise Revenue grew **`+3.00%` YoY**.
- **Transparency Note:** Every financial and operational figure in this repository is computed empirically from the real UCI Online Retail II dataset (**zero fabricated data**). All stakeholder personas, SLAs, alert thresholds, and target benchmarks are clearly labelled as **Proposed / Assumed Business Requirements** designed to demonstrate enterprise Business Analysis governance.

---

## 2. Business Context & Problem Statement

Prior to `SROB-DSS`, management relied on manual spreadsheet exports plagued by **22 documented business problems** ([documentation/02_Business_Problem_Analysis.md](documentation/02_Business_Problem_Analysis.md)) across four operational domains:
- **Sales & Revenue (`BP-SAL-01..05`):** Cross-sheet duplicate rows (`34,335` copies, including `22,202` Dec 1–9, 2010 boundary overlap rows inflating revenue by **`£431,716.87`**), silent mixing of `'C'` cancellations (`-£716,425.97`), and **`85.43%` UK domestic revenue concentration**.
- **Product & Inventory (`BP-PRD-01..06`):** `5,304` case-sensitive raw `StockCode`s masking `5,131` canonical items (`173` case variants), `1,190` multi-description SKUs, **`1,954` Dead-Stock SKUs (`41.53%` of catalog yielding just `3.21%` of revenue)**, and decaying flagship items (`85123A` down `-37.87%` YoY).
- **Customer & CRM (`BP-CUS-01..05`):** `243,007` rows (`22.77%`) missing Customer IDs (`£2,568,806.36` Guest Net Revenue), **`476` high-LTV `At Risk` buyers (`£1,327,832.69` historical pool)** inactive for `358.7` days on average, and **`69.73%` VIP revenue concentration**.
- **Operations & Governance (`BP-OPS-01..06`):** `3,393` uncosted warehouse damage write-offs (`-569,314` units at `£0.00`), `5,768` commingled non-merchandise fee/bad-debt lines (`-£71,901.95` net), and zero automated exception alerting.

---

## 3. Project Objectives & Success Criteria

1. **100% Row & Financial Auditability:** Account for every single one of the `1,067,371` raw rows across immutable raw, deduplicated general-ledger, and clean commercial layers (`UAT-010`, `NFR-008`).
2. **Zero Cross-Platform KPI Variance (`£0.00`):** Guarantee identical Net Revenue (`£18,927,435.65`), Gross AOV (`£497.11`), Repeat Customer % (`72.35%`), and Cancellation Rate (`3.65%`) across Python, SQLite, Excel, and Power BI DAX (`UAT-028`, `NFR-009`).
3. **Single-Command End-to-End Automation (`< 180s` SLA):** Execute ingestion, validation, cleaning, feature engineering, SQL database build, KPIs, RFM, alerts, and executive summary generation in one command (`23.17s` actual runtime via `python python/pipeline.py`).
4. **Actionable Decision Support:** Pair descriptive dashboards with `49` automated breach alerts (`business_alerts.csv`) and `24` deterministic `IF-AND-THEN` prescriptions (`business_recommendations.csv`).

---

## 4. Stakeholder Analysis & Governance Matrix

Documented in [documentation/03_Stakeholder_Analysis.md](documentation/03_Stakeholder_Analysis.md) (*Proposed / Assumed Enterprise Governance*):

| Stakeholder ID | Role | Category | Core Decision & Reporting Need | UAT Sign-Off |
| :---: | :--- | :--- | :--- | :---: |
| **`STK-01`** | **Business Owner** | Executive / Sponsor | One-page company health, ROI roadmap & strategic risk visibility | `APPROVED` |
| **`STK-02`** | **Sales Manager** | Commercial | Monthly/quarterly revenue growth, UK vs. Export tiers & flagship velocity | `APPROVED` |
| **`STK-03`** | **Operations Manager** | Fulfillment / Stock | Cancellation root causes, Dead-Stock rationalization & write-off audit | `APPROVED` |
| **`STK-04`** | **Finance Manager** | Finance / Audit | Deduplication, Gross-to-Net reconciliation, fee isolation & `£0.00` variance | `APPROVED` |
| **`STK-05`** | **Marketing Manager** | CRM / Retention | 6-segment RFM scoring, `476` At-Risk win-back list & Guest conversion | `APPROVED` |
| **`STK-06`** | **Business Analyst** | Delivery Bridge | BRD, business rules (`BR-01..10`), AS-IS/TO-BE maps, UAT, RTM & Risk Register | `APPROVED` |
| **`STK-07`** | **Data Analyst** | Technical / Analytics | Python ETL, feature engineering, 26 SQL queries & Excel modeling | `APPROVED` |
| **`STK-08`** | **BI Developer** | Visualization | Power BI Star Schema (`1:*`), 25 DAX measures & 4-page dashboard suite | `APPROVED WITH CONDITIONS` |
| **`STK-09`** | **IT / Software Team** | Infrastructure | Relational DB schema, `<180s` idempotent pipeline & security compliance | `APPROVED WITH CONDITIONS` |

---

## 5. Business Requirements, User Stories & Process Architecture

- **Master BRD ([documentation/05_BRD.md](documentation/05_BRD.md)):** 19-section Business Requirements Document governing **`20` Functional Requirements (`FR-001..020`)**, **`10` Non-Functional Requirements (`NFR-001..010`)**, and **`10` Deterministic Business Rules (`BR-01..10`)**.
- **Agile User Stories ([documentation/06_User_Stories.md](documentation/06_User_Stories.md)):** **`15` User Stories (`US-001..015`)** written with MoSCoW prioritization and Given/When/Then Gherkin acceptance criteria.
- **Process Re-Engineering ([07_AS_IS_Process.md](documentation/07_AS_IS_Process.md) $\to$ [08_TO_BE_Process.md](documentation/08_TO_BE_Process.md)):** Replaces manual 5-day spreadsheet consolidation with an automated 9-stage pipeline (`23.17s`), cutting reporting latency by `>99%` and eliminating manual copy-paste errors.

---

## 6. Dataset Overview & Source Citation

- **Dataset:** [UCI Machine Learning Repository — Online Retail II (ID 502)](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (`data/raw/online_retail_II.xlsx`).
- **Structure:** Two Excel worksheets (`Year 2009-2010` = `525,461` rows + `Year 2010-2011` = `541,910` rows = **`1,067,371` total raw rows**) across `8` columns (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`/`UnitPrice`, `Customer ID`, `Country`).
- **Time Span:** `2009-12-01 07:45:00` to `2011-12-09 12:50:00` (`739` calendar days; `604` active trading dates; `24` complete calendar months + `1` partial 9-day December 2011 cutoff).

---

## 7. Three-Layer Data Architecture & Cleaning Pipeline

```mermaid
flowchart LR
    L1["Layer 1: Immutable Raw\nonline_retail_II.xlsx\n1,067,371 Rows"] -->|"BR-01: Remove 34,335 Exact Duplicates\n(Archive 67,242 Involved Rows)"| L2["Layer 2: Deduplicated Ledger\naudit_classified_transactions.csv\n1,033,036 Rows | £18,855,533.70 Net"]
    L2 -->|"BR-02, BR-05, BR-06:\nCommercial Merchandise"| L3["Layer 3: Clean Commercial BI\nclean_retail_transactions.csv\n1,021,254 Rows | £18,927,435.65 Net"]
    L2 -->|"BR-03: Price <= £0"| OPS["Layer 2A: Operations Audit\naudit_operations_inventory_adjustments.csv\n6,014 Rows | -569,314 Write-Off Units"]
    L2 -->|"BR-04: POST, DOT, M, B..."| FIN["Layer 2B: Finance Fee Audit\naudit_finance_non_merchandise_fees.csv\n5,768 Rows | -£71,901.95 Net"]
```

| Layer / Partition | Row Count | Unique Invoices | Gross Revenue (£) | Cancelled / Credit (£) | Net Revenue (£) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Layer 3 — Completed Merchandise (`Sales`)** | `1,003,340` | `39,516` | `£19,643,861.62` | `£0.00` | `£19,643,861.62` |
| **Layer 3 — Cancelled Merchandise (`Returns`)** | `17,914` | `7,405` | `£0.00` | `-£716,425.97` | `-£716,425.97` |
| **Layer 3 Commercial Merchandise Subtotal** | **`1,021,254`** | **`46,921`** | **`£19,643,861.62`** | **`-£716,425.97`** | **`£18,927,435.65`** |
| **Layer 2A — Operations Adjustments (`Price <= 0`)** | `6,014` | `5,379` | `£0.00` | `£0.00` | `£0.00` |
| **Layer 2B — Finance Non-Merchandise Fees & Bad Debt** | `5,768` | `2,794` | `£821,336.77` | `-£893,238.72` | `-£71,901.95` |
| **Layer 2 Full Deduplicated Ledger Total** | **`1,033,036`** | **`53,628`** | **`£20,465,198.39`** | **`-£1,609,664.69`** | **`£18,855,533.70`** |

---

## 8. Feature Engineering Specification

Implemented in [python/feature_engineering.py](python/feature_engineering.py) ([documentation/11_Feature_Engineering_Report.md](documentation/11_Feature_Engineering_Report.md)), enriching `clean_retail_transactions.csv` (`1,021,254` rows $\times$ **`40` columns**, `0` nulls in engineered attributes, `£0.0000` revenue drift):
- **Financial Measures:** `Revenue`, `Gross_Revenue`, `Cancelled_Revenue`.
- **Calendar & Intraday Hierarchy:** `InvoiceDateKey`, `Year`, `Quarter`, `QuarterLabel`, `YearQuarter`, `Month`, `MonthName`, `YearMonth`, `Week`, `Day`, `DayOfWeek`, `DayName`, `IsWeekend`, `Hour`, `TimeOfDaySlot` (`Midday Peak 12:00–13:59` + `Morning 09:00–11:59` drive `78%+` of B2B order volume).
- **Commercial & Loyalty Attributes:** `CanonicalStockCode`, `CanonicalDescription`, `CustomerType` (`Registered` vs. `Guest`), `CustomerLoyaltyType` (`Repeat` vs. `One-Time`), `TransactionType`, `Analytics_Scope`.

---

## 9. Relational SQL Database Design & 26 Business Queries

Implemented across `8` SQL scripts in [sql/](sql/) and verified in local relational database `data/processed/srob_dss.sqlite` (`6` normalized tables: `Countries = 43`, `Customers = 5,944`, `Products = 5,131`, `Date = 739`, `Invoices = 53,628`, `Sales = 1,033,036` + `5` analytical views; `0` foreign-key orphans). All **`26` business SQL queries (`Q01`–`Q26`)** using CTEs, multi-table JOINs, and Window Functions (`RANK`, `NTILE`, `LAG`, cumulative Pareto sums, and self-join Market Basket co-occurrence) are documented with outputs in [documentation/14_SQL_Business_Questions.md](documentation/14_SQL_Business_Questions.md).

![SQL Relational Database ERD](screenshots/ERD_Database_Schema.png)

---

## 10. Multi-Sheet Executive Excel Workbook

Generated programmatically via [python/build_excel_workbook.py](python/build_excel_workbook.py) into [excel/Business_Analysis.xlsx](excel/Business_Analysis.xlsx) ([documentation/15_Excel_Analysis_Report.md](documentation/15_Excel_Analysis_Report.md)) containing **`9` structured worksheets in exact executive order** with live formulas (`SUM`, `AVERAGE`, `IFERROR`, percentage shares) and conditional formatting:
`Raw_Data` $\to$ `Clean_Data` $\to$ `KPI` $\to$ `Sales_Analysis` $\to$ `Product_Analysis` $\to$ `Customer_Analysis` $\to$ `Country_Analysis` $\to$ `Pivot_Analysis` $\to$ `Management_Report`.

---

## 11. Enterprise KPI Framework & Reconciled Scorecard

Documented in [documentation/16_KPI_Framework.md](documentation/16_KPI_Framework.md) (`data/processed/kpi_summary.csv`):

| KPI ID | KPI Name | Verified Empirical Value | Formula Summary |
| :---: | :--- | :--- | :--- |
| **`KPI-01`** | **Net Realized Merchandise Revenue** | **`£18,927,435.65`** | `Gross Merchandise (£19,643,861.62) - Cancelled (£716,425.97)` |
| **`KPI-01B`** | **Gross Merchandise Revenue** | **`£19,643,861.62`** | `SUM(Quantity * UnitPrice)` on `Completed` merchandise |
| **`KPI-02`** | **Completed Commercial Orders** | **`39,516` orders** | `COUNT(DISTINCT Invoice)` where `Completed` (`46,921` total invoices) |
| **`KPI-03`** | **Active Registered Customers** | **`5,852` buyers** | Registered buyers (`ID > 0`) with `>= 1` completed order (`5,875` in Layer 3) |
| **`KPI-04`** | **Active Merchandise SKUs** | **`4,738` SKUs** | `4,705` positive-net SKUs (`5,131` total canonical `StockCode`s) |
| **`KPI-05`** | **Total Merchandise Units Sold** | **`10,720,305` net units** | `11,188,044` gross units `- 467,739` cancelled units |
| **`KPI-06`** | **Average Order Value (AOV)** | **`£497.11` Gross / `£478.98` Net** | `Revenue / 39,516 Completed Orders` (`283.1` units/order, `£1.76` ASP) |
| **`KPI-07`** | **Comparable YoY Net Growth** | **`+2.33%` (`Jan–Nov` YoY)** | `Jan–Nov 2011 (£8,572,828.10) vs Jan–Nov 2010 (£8,377,774.41)` |
| **`KPI-08`** | **Annual Customer Retention Rate** | **`63.16%`** | `2,656` of `4,205` active 2010 buyers repurchased in 2011 |
| **`KPI-09`** | **Repeat Customer Rate** | **`72.35%` (`83.57%` of Net Rev)** | `4,234 / 5,852` buyers (`£3,735.81` Repeat LTV vs `£335.37` One-Time = `11.1x`) |
| **`KPI-10`** | **Cancellation Loss Rate** | **`3.65%` Rev / `15.78%` Inv** | `£716,425.97 / £19,643,861.62` (`7,405 / 46,921` invoices) |
| **`KPI-11`** | **Net Revenue per Registered Buyer** | **`£2,795.39`** | `£16,358,629.29 Registered Net / 5,852 Active Buyers` (`Guest = 13.57%`) |

---

## 12. Customer RFM Segmentation Analysis

Implemented in [python/customer_segmentation.py](python/customer_segmentation.py) ([documentation/17_Customer_RFM_Analysis.md](documentation/17_Customer_RFM_Analysis.md)) using deterministic reference anchor `2011-12-10` across **`5,832` positive-net registered buyers** (`£16,361,584.88` Net):
- **`1. VIP` (`1,327` buyers / `22.75%`):** **`£11,409,138.60` (`69.73%` of scored net)** | Avg Recency `20.1d` | Avg Frequency `16.56` | Avg Monetary `£8,597.69`.
- **`2. Loyal` (`1,157` buyers / `19.84%`):** **`£2,490,944.06` (`15.22%`)** | Avg R `73.8d` | Avg F `5.78` | Avg M `£2,152.93`.
- **`3. At Risk` (`476` buyers / `8.16%`):** **`£1,327,832.69` (`8.12%`)** | Avg R `358.7d` | Avg F `6.31` | Avg M `£2,789.56` *(Priority Win-Back Pool!)*.
- **`4. New` (`165` / `2.83%` = `£31,689.06`)**, **`5. Potential Loyal` (`724` / `12.41%` = `£360,936.10`)**, and **`6. Lost` (`1,983` / `34.00%` = `£741,044.37`)**.

![RFM Customer Segmentation Chart](screenshots/RFM_Customer_Segmentation_Chart.png)

---

## 13. Product Portfolio 4-Quadrant & ABC Pareto Matrix

Implemented in [python/product_analysis.py](python/product_analysis.py) ([documentation/18_Product_Analysis.md](documentation/18_Product_Analysis.md)) across **`4,705` positive-net SKUs** (`NTILE(2)` medians: Net Revenue `£1,089.73`, Gross Units `657`):
- **`1. Core Stars (High Rev / High Vol)`:** `1,953` SKUs (`41.51%`) $\to$ **`£17,031,323.00` (`89.98%` of Net Revenue)** & `89.70%` of volume.
- **`2. Premium Anchors (High Rev / Low Vol)`:** `399` SKUs (`8.48%`) $\to$ **`£1,014,922.62` (`5.36%`)** at `£6.94` Weighted ASP.
- **`3. Traffic Builders (Low Rev / High Vol)`:** `399` SKUs (`8.48%`) $\to$ **`£274,441.95` (`1.45%`)** across `694,917` units (`£0.42` ASP).
- **`4. Dead Stock (Low Rev / Low Vol)`:** `1,954` SKUs (`41.53%`) $\to$ **`£607,275.76` (`3.21%`)** *(Freeze reorders & clear bins)*.
- **ABC Pareto:** `Class A` (`1,037` SKUs / `22.04%` = `79.99%` rev) | `Class B` (`1,257` SKUs = `15.01%`) | `Class C` (`2,411` SKUs / `51.24%` = `5.00%`).

![Product Portfolio 4-Quadrant Matrix](screenshots/Product_Portfolio_Matrix_Chart.png)

---

## 14. Geographic & Country Market Analysis

Implemented in [python/country_analysis.py](python/country_analysis.py) ([documentation/19_Country_Analysis.md](documentation/19_Country_Analysis.md)) across all **`43` countries**:
- **`1. Core Domestic Anchor (United Kingdom)`:** `£16,168,942.53` Net (**`85.43%` global share**, `£464.32` Gross AOV).
- **`2. Strong Export Market` (`5` countries: `EIRE, Netherlands, Germany, France, Australia`):** `£1,983,498.90` Net (**`10.48%` global / `71.90%` export share**, `+12.03%` YoY, **`£909.86` Gross AOV**).
- **`3A. Growing Potential Market` (`9` countries):** `£436,500.97` Net (`2.31%` share, **`+63.26%` YoY surge**).
- **`3B. Mid-Tier Pullback` (`4` countries: `Sweden, Denmark, Channel Islands, Austria`):** `£209,614.17` Net (`-39.16%` YoY — stabilize).
- **`4. Opportunistic Long-Tail` (`24` countries `< £20k`):** `£128,879.08` Net (`0.68%` share).

![Country Market Analysis Chart](screenshots/Country_Market_Analysis_Chart.png)

---

## 15. Power BI Star Schema Data Model & 25 DAX Measures

Built via [python/build_powerbi_star_schema.py](python/build_powerbi_star_schema.py) and verified via [python/verify_dax_measures.py](python/verify_dax_measures.py) ([powerbi/DAX_Measures.dax](powerbi/DAX_Measures.dax)):
- **Star Schema (`powerbi/star_schema/`):** Central `FactSales` (`1,033,036` rows) joined via strict `1:*` single-direction relationships (`0` orphan keys) to `DimDate` (`604` active trading dates / `739` calendar span), `DimCustomer` (`5,944` rows), `DimProduct` (`5,131` rows), and `DimCountry` (`43` rows).
- **DAX Library:** **`25` verified explicit DAX measures** organized across `5` Display Folders (`01. Revenue & Basket Economics`, `02. Customer & Loyalty Metrics`, `03. Time Intelligence & Growth`, `04. Cancellations & Operations`, `05. Ranking & Pareto`), reconciled with `0.00` variance.

![Power BI Star Schema Model](screenshots/PowerBI_Star_Schema_Model.png)

---

## 16. Power BI 4-Page Interactive Dashboard Suite

Designed with corporate JSON theme [powerbi/SROB_DSS_Executive_Theme.json](powerbi/SROB_DSS_Executive_Theme.json) ([documentation/21_Power_BI_Dashboard_Design.md](documentation/21_Power_BI_Dashboard_Design.md)):

### Page 1 — Executive Command Center
![Power BI Page 1 Executive Dashboard](screenshots/PowerBI_Page1_Executive_Dashboard.png)

### Page 2 — Sales & Geographic Performance
![Power BI Page 2 Sales Dashboard](screenshots/PowerBI_Page2_Sales_Dashboard.png)

### Page 3 — Customer RFM & Retention Intelligence
![Power BI Page 3 Customer Dashboard](screenshots/PowerBI_Page3_Customer_Dashboard.png)

### Page 4 — Product Portfolio & Operations Audit
![Power BI Page 4 Product & Operations Dashboard](screenshots/PowerBI_Page4_Product_Operations_Dashboard.png)

---

## 17. Automated Business Alert System & Single-Command Pipeline

- **Automated Business Alert Engine ([python/business_alerts.py](python/business_alerts.py)):** Generates **`49` empirical breach alerts** into `data/processed/business_alerts.csv` across exact 10 governance columns (`8` `Sales_Alert`, `13` `Product_Alert`, `15` `Customer_Alert`, `13` `Cancellation_Alert`; `13` `Critical`, `20` `High`, `15` `Medium`, `1` `Low`).
- **Single-Command End-to-End Pipeline ([python/pipeline.py](python/pipeline.py)):** Executes all `9` stages (`Load` $\to$ `Validate` $\to$ `Clean` $\to$ `Transform` $\to$ `SQL Load` $\to$ `KPIs` $\to$ `RFM` $\to$ `Alerts` $\to$ `Executive Report`) in **`23.17` seconds** (`9/9 PASS`).

---

## 18. Rule-Based Recommendation Engine & Optional Sales Forecasting

- **Deterministic Recommendation Engine ([python/recommendation_engine.py](python/recommendation_engine.py)):** Evaluates **`12` multi-condition `IF-AND-THEN` business rules** (`RULE-REC-01..12`) to output **`24` prioritized prescriptions** (`8` `Critical`, `11` `High`, `5` `Medium`) with named owners and quantified impact ranges in `data/processed/business_recommendations.csv`.
- **Optional Lightweight Statistical Sales Forecasting ([python/sales_forecasting.py](python/sales_forecasting.py)):** Trains classical Moving Average (`SMA-3`, `WMA-3`) and Exponential Smoothing (`SES`, `SA-ES`) strictly on the **`24` complete calendar months** (`2009-12` to `2011-11`, excluding the 9-day `2011-12` cutoff). **Seasonal-Adjusted Exponential Smoothing (`SA-ES`, $\alpha=0.35$)** ranks `#1` with **`MAPE = 4.85%`** (`MAE = £35,706.09`), projecting Full-Month Dec 2011 at **`£786,025.41`** and **`2012-Q1` at `£1,862,091.29` (`+5.94%` YoY)**—preventing `£1.64M` in Q1 over-ordering vs. flat `SMA-3`.

![Sales Forecasting Comparison Chart](screenshots/Sales_Forecasting_Comparison_Chart.png)

---

## 19. Formal BA Governance: UAT, Bidirectional RTM & Risk Register

- **User Acceptance Testing ([documentation/UAT.xlsx](documentation/UAT.xlsx), [27_UAT_Test_Plan.md](documentation/27_UAT_Test_Plan.md)):** **`29` programmatic UAT cases** executed via `python/run_uat_suite.py` (`28 PASS`, `1 CONDITIONAL PASS` on `UAT-026`/`NFR-006` >5M-row load test & dynamic cutoff parameterization, `0 FAIL`).
- **Bidirectional Requirement Traceability Matrix ([documentation/RTM.xlsx](documentation/RTM.xlsx), [28_Requirement_Traceability_Matrix.md](documentation/28_Requirement_Traceability_Matrix.md)):** **`30 / 30` baselined requirements (`100.0%` coverage)** and **`15 / 15` User Stories** traced forward and backward (`UAT-029` transparently flagged as optional `OPT-01` add-on).
- **Enterprise Risk Register ([documentation/Risk_Register.xlsx](documentation/Risk_Register.xlsx), [29_Risk_Register.md](documentation/29_Risk_Register.md)):** **`16` empirical risks (`RSK-001..016`)** scored on a $5 \times 5$ matrix (`5` `Critical`, `6` `High`, `5` `Medium`; `8` mitigated in code, `8` actively monitored).

---

## 20. Repository Structure & Quick-Start Reproduction Guide

```text
Smart-Retail-Business-Operations-Decision-Support-System/
├── documentation/    # Phases 01–33 Markdown Reports + UAT.xlsx, RTM.xlsx, Risk_Register.xlsx
├── data/raw/         # Original online_retail_II.xlsx (43.51 MB) + lossless raw CSV archive
├── data/processed/   # Reconciled CSVs, JSON profiles, SQLite DB (.zip) & SQL table loads
├── python/           # 31 Modular ETL, Analytics, BI Verification, UAT/RTM/Risk & Packaging scripts
├── sql/              # 8 Normalized DDL/DML, Analytical Views & 26 Business Query scripts
├── excel/            # 9-Sheet Executive Business_Analysis.xlsx Workbook
├── powerbi/          # Star Schema CSVs, 25 DAX_Measures.dax & Corporate JSON Theme
├── screenshots/      # 10 High-Resolution (2400x1440) Dashboard & Architecture Previews
└── requirements.txt  # Locked Python dependencies (pandas, numpy, openpyxl)
```

### Reproduce Everything Locally in 4 Commands
```powershell
# 1. Clone the repository & install dependencies
git clone https://github.com/shihab-iiuc/Smart-Retail-Business-Operations-Decision-Support-System.git
cd Smart-Retail-Business-Operations-Decision-Support-System
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# 2. Unpack lossless >85 MB dataset archives (instant) OR rebuild everything from raw Excel
.\.venv\Scripts\python.exe python\unpack_github_archives.py

# 3. Run the 9-stage automated end-to-end pipeline (~23 seconds)
.\.venv\Scripts\python.exe python\pipeline.py

# 4. Run programmatic UAT (29 checks), RTM (30 requirements) & DAX reconciliation (25 measures)
.\.venv\Scripts\python.exe python\run_uat_suite.py
.\.venv\Scripts\python.exe python\build_rtm.py
.\.venv\Scripts\python.exe python\verify_dax_measures.py
```

---

## 21. Executive Action Roadmap, Limitations & Author

### Priority 30/60/90-Day Management Actions ([documentation/30_Final_Business_Report.md](documentation/30_Final_Business_Report.md))
- **Days 1–30 (Protect):** Enforce ERP `25%` Deposit Gate on bulk lines `> £5,000` (`REC-007`), quarantine defective `79323W/P` Cherry Lights (`REC-008`), run the 14-day Win-Back Sprint on **`476` `At Risk` buyers** (`£1.33M` pool, `REC-010`), and cap `2012-Q1` purchasing at the **`SA-ES` forecast (`£1,862,091.29`)** to avoid `£1.64M` in Q1 overstocking.
- **Days 31–60 (Optimize):** Bundle decaying flagships (`85123A`, `22423`) with surging companions (`REC-001/002`), freeze reorders on `1,500` Class-C Dead-Stock SKUs (`REC-005`), convert high-AOV Guest checkouts (`£881.34` Gross AOV, `REC-014`), and mandate unit-cost capture on warehouse write-offs (`REC-022`).
- **Days 61–90 (Expand & Scale):** Protect `EIRE`/`Netherlands` master distributors (`£1.22M`, `REC-015`), expand `5` Strong (`+12.03%` YoY) and `9` Growing (`+63.26%` YoY) export markets (`REC-016`), stabilize Tier 3B Nordic/European accounts (`REC-017`), and parameterize dynamic partial-month detection (`RSK-014`).

### Known Dataset Limitations
- No unit COGS/gross margin column exists in UCI Online Retail II (analyses reflect top-line Gross/Cancelled/Net revenue).
- `Customer ID` is anonymous (`22.77%` missing routed to `Guest_Customer = 0` per `BR-05`), and December 2011 ends on `2011-12-09` (`9` days).

### Author
- **Md. Shihab Uddin Chy.** — GitHub: [@shihab-iiuc](https://github.com/shihab-iiuc)
