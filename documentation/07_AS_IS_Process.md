# AS-IS Business Process Analysis: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Document Notice (Portfolio Simulation):**  
> This AS-IS Process Analysis describes a **Proposed / Assumed Current Business Process Scenario** representing a traditional manual spreadsheet-driven retail reporting environment prior to implementing **SROB-DSS**. It is grounded in the structural constraints of the **UCI Online Retail II** dataset (1,067,371 rows across two yearly sheets) and does not represent internal workflows of iBOS Limited.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Current State (AS-IS) Business Process Mapping & Bottleneck Analysis |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-007 |
| **Version** | 1.0 |
| **Phase** | Phase 7 — AS-IS Process |
| **Author** | Trainee Business Analyst Candidate (`STK-06`) |
| **Target Audience** | Business Stakeholders (`STK-01`..`STK-05`), Engineering & BI Teams (`STK-07`..`STK-09`) |

---

## 1. Executive Summary of the AS-IS Process

Before designing a new software or Business Intelligence system, a Business Analyst must document the **AS-IS Process** (how work is currently performed today) to expose operational bottlenecks, manual effort, human errors, and reporting limitations.

In the **AS-IS state** (**Proposed / Assumed Baseline**), the retail company captures transaction lines in its operational order system and exports them as multi-sheet raw Excel files (`Year 2009-2010` and `Year 2010-2011`). Because there is no automated ETL pipeline, centralized SQL database, or interactive Power BI model, analysts and department managers rely entirely on **manual Excel collection, manual filtering, manual formula calculations, and static email reporting**.

---

## 2. AS-IS Process Workflow Diagrams

### 2.1 High-Level AS-IS Linear Process Flow

```text
┌─────────────────────────────┐
│  1. Raw Transaction Data    │  (Unvalidated exports: '2009-2010' & '2010-2011' sheets; 1.06M+ rows)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ 2. Manual Excel Collection  │  (Analysts download & open massive Excel files on local desktops)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│    3. Manual Cleaning       │  (Ad-hoc AutoFilter to hide 'C' invoices, negative qty, or blank IDs)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│  4. Manual Calculations     │  (Dragging '=Quantity*Price' across 500k+ rows; manual VLOOKUPs)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ 5. Manual Report Prep       │  (Static Pivot Tables copied into separate departmental spreadsheets)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│    6. Manager Review        │  (Sales, Finance, Ops & Marketing review conflicting numbers in meetings)
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│   7. Business Decision      │  (Delayed, reactive decisions made weeks after trends or issues occur)
└─────────────────────────────┘
```

---

### 2.2 Detailed Cross-Functional AS-IS Swimlane Diagram

```text
====================================================================================================
ACTOR / LANE       |  AS-IS CURRENT MANUAL REPORTING WORKFLOW
====================================================================================================
                   |
ORDER / POS SYSTEM |  [Generate Raw Invoice Lines] ──► [Export Raw Multi-Sheet Excel Files]
                   |                                    (525k rows Sheet 1 + 541k rows Sheet 2)
-------------------+-----------------------------------------------------│--------------------------
                   |                                                     ▼
REPORTING / DATA   |  [1. Open & Copy Files Manually] ──► [2. Apply Ad-Hoc Excel AutoFilters]
ANALYST (MANUAL)   |   (Hits Excel 1,048,576 row limit     (Inconsistent handling of 'C' cancellations,
                   |    when trying to combine years!)      missing Customer IDs & 'POST'/'M' codes)
                   |                                                     │
                   |                                                     ▼
                   |  [4. Build Static Summary Tabs]  ◄── [3. Drag Revenue Formulas & Refresh Pivots]
                   |   (Copy-paste charts into emails)     (Frequent Excel freezes; duplicate rows
                   |                │                       across sheets remain unremoved)
-------------------+----------------│---------------------------------------------------------------
                   |                ▼
DEPARTMENT         |  [5. Sales, Finance, Ops & Marketing Receive Separate Static Spreadsheets]
MANAGERS           |                │
(STK-02..STK-05)   |                ├──► Sales Mgr number != Finance Mgr number (Conflict!)
                   |                ├──► Marketing Mgr has no RFM scores (VIP churn goes unseen)
                   |                └──► Request custom re-cuts from Analyst (2–4 day delay loop)
-------------------+-----------------------------------------------------│--------------------------
                   |                                                     ▼
BUSINESS OWNER     |                                      [6. Reactive Management Decision]
(STK-01)           |                                       (No automated alerts; action taken only
                   |                                        after month/quarter already closed)
====================================================================================================
```

---

## 3. Step-by-Step AS-IS Process Walkthrough

| Step | Process Stage | Owner | Current Manual Activity | Primary Failure Mode / Pain Point |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Raw Transaction Data Generation** | Order System | System logs every transaction line item (`Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `Customer ID`, `Country`), including cancellations (`C` prefix), guest orders (null `Customer ID`), postage fees (`POST`), manual adjustments (`M`), and bad-debt write-offs (`B`). | Raw operational logs are designed for transaction capture, not direct business reporting. |
| **2** | **Manual Excel Collection** | Data / Reporting Analyst | Analyst manually downloads and opens the multi-sheet Excel file (`online_retail_II.xlsx`). | Combined volume (**1,067,371 rows**) exceeds a single Microsoft Excel worksheet's maximum limit (**1,048,576 rows**), making single-sheet multi-year analysis impossible in standard Excel grids. |
| **3** | **Manual Cleaning** | Data / Reporting Analyst | Analyst uses Excel's dropdown `AutoFilter` to manually uncheck blanks, negative quantities, or `'C'` invoices depending on who asked for the report. | **No standardized business rules:** One analyst deletes missing `Customer ID` rows (losing ~22% of company revenue), while another leaves `'C'` cancellations or exact duplicates inside the table. |
| **4** | **Manual Calculations** | Data / Reporting Analyst | Analyst inserts helper columns (`=D2*F2` for Revenue, `=YEAR(E2)`, `=MONTH(E2)`) and drags formulas down 500,000+ rows per sheet. | Heavy volatile formulas across 1M+ cells cause severe CPU spikes, file bloat (50MB–100MB+ files), and accidental formula overwrites. |
| **5** | **Manual Report Preparation** | Data / Reporting Analyst | Analyst creates separate Pivot Tables for Sales, Products, Countries, and Customers, then copy-pastes values into departmental presentation sheets. | **Zero automation:** Every time new transactions arrive or a manager asks for a different filter, the entire manual cycle must be repeated from scratch. |
| **6** | **Manager Review** | Sales, Finance, Ops, Marketing Managers | Managers review static tables in weekly/monthly review meetings. | **Data discrepancy arguments:** Because Finance excluded postage/cancellations while Sales included them, managers spend meeting time debating whose spreadsheet is right instead of making decisions. |
| **7** | **Business Decision** | Business Owner & Dept Heads | Leadership makes commercial, inventory, and marketing decisions based on historical static summaries. | **High decision latency:** By the time a monthly sales decline, cancellation spike, or VIP customer defection is spotted manually, the revenue loss has already occurred. |

---

## 4. Detailed Analysis of AS-IS Process Deficiencies

Per Business Analysis standards, we categorize the current process failures across **6 critical operational dimensions**:

### 4.1 Manual Work
* **What is happening:**  
  100% of data ingestion, merging, filtering, formula creation, pivot generation, and report distribution is performed by human mouse clicks and keyboard shortcuts in Excel.
* **Why a Business Manager cares (Business Impact):**  
  Skilled analysts spend 80% of their week acting as "human copy-paste machines" rather than analyzing why sales changed or which customers are churning. High labor cost with low analytical output.

---

### 4.2 Delays (High Reporting & Decision Latency)
* **What is happening:**  
  - Opening, filtering, and recalculating two 500,000+ row Excel tabs takes minutes per operation and frequently freezes standard office laptops.
  - When the Sales Manager asks, *"Why did revenue dip last month in European export markets, and which products caused it?"*, the analyst needs **1 to 3 days** to manually filter, cross-tabulate, and verify a custom report.
* **Why a Business Manager cares (Business Impact):**  
  Slow information equals slow action. Seasonal giftware windows (such as Q4 holiday stock purchasing) are short; a multi-day reporting lag means missed sales opportunities.

---

### 4.3 Errors (Data Quality & Financial Distortion)
* **What is happening:**  
  Manual Excel handling fails to systematically catch or treat the 6 operational anomalies identified in Phase 2 (`BP-OPS-01` to `BP-OPS-06`):
  1. **Duplicate Rows Double-Counted:** Over 34,000 exact duplicate transaction lines across the two sheets cannot be easily audited by eye, inflating reported revenue.
  2. **Cancelled Invoices (`C` prefix) Miscounted:** Forgetting to separate `'C'` invoices mixes gross orders with returns, or double-subtracts cancellations.
  3. **Missing `Customer ID` Trap (~22.7% of rows):** Deleting rows with blank `Customer ID` wipes out over £2M+ of legitimate guest sales; conversely, leaving blanks grouped together in a Customer Pivot Table creates a single massive "Blank Customer" row at the top of the VIP list.
  4. **Non-Merchandise Codes Polluting Product Rankings:** Codes like `POST` (Postage), `DOT` (Dotcom Postage), `M` (Manual adjustment), `AMAZONFEE`, and `B` (Adjust bad debt) are summed alongside physical giftware products.
  5. **Inconsistent Product Descriptions:** A single `StockCode` with 3 slightly different text descriptions splits into 3 separate rows in an Excel Pivot Table.
* **Why a Business Manager cares (Business Impact):**  
  Inaccurate numbers destroy executive trust and can lead to wrong inventory purchases, misstated financial performance, and flawed customer targeting.

---

### 4.4 Duplicate Work (Departmental Silos)
* **What is happening:**  
  Because there is no central MySQL database or shared Power BI semantic model:
  - The **Sales team** maintains `Sales_Tracker_Final_v3.xlsx`.
  - The **Finance team** maintains `Finance_Revenue_Audit_v5.xlsx`.
  - The **Operations team** maintains `Warehouse_Cancellations.xlsx`.
  - The **Marketing team** maintains `Customer_List.xlsx`.
  Each department independently downloads and cleans the same raw data using slightly different rules.
* **Why a Business Manager cares (Business Impact):**  
  Quadruples staff effort while guaranteeing that no two departments ever report the same `Total Revenue` or `Total Orders` number.

---

### 4.5 Lack of Real-Time / Proactive Visibility
* **What is happening:**  
  The current process is entirely **passive and backward-looking**. There is no automated mechanism scanning the transaction stream for:
  - Sudden month-over-month revenue drops (`Sales Alert`)
  - Core best-selling products entering a steep sales decline (`Product Alert`)
  - High-value `VIP` wholesale buyers going 60–90+ days without re-ordering (`Customer Alert`)
  - Abnormal spikes in order cancellation rates (`Cancellation Alert`)
* **Why a Business Manager cares (Business Impact):**  
  Management only discovers that a major VIP customer left or that a product batch has high cancellation defects *after* the quarter ends, when it is too late to prevent the loss.

---

### 4.6 Reporting Limitations (Technical & Analytical Ceiling)
* **What is happening:**  
  1. **Hard Row Limit:** Excel's hard ceiling of **1,048,576 rows per worksheet** prevents combining `Year 2009-2010` (525,461 rows) and `Year 2010-2011` (541,910 rows = **1,067,371 total rows**) into a single flat worksheet.
  2. **Lack of Relational Integrity:** Flat spreadsheets do not enforce Primary Keys or Foreign Keys between `Customers`, `Products`, `Invoices`, `Sales`, `Countries`, and `Date`.
  3. **Inability to Perform Advanced Analytics Easily:** Running multi-tier quantile **RFM Customer Segmentation**, SQL window functions (`LAG` for MoM growth, `DENSE_RANK`, cumulative running totals), or a 4-page interactive cross-filtered dashboard across 1M+ rows is impractical in manual flat sheets.
* **Why a Business Manager cares (Business Impact):**  
  The business is trapped in basic descriptive totals and cannot scale its analytics as transaction volume grows year over year.

---

## 5. AS-IS Pain Point to TO-BE Requirement Traceability Matrix

| AS-IS Deficiency Category | Specific AS-IS Bottleneck / Failure | Phase 2 Problem ID | Addressed by TO-BE Requirement ID |
| :--- | :--- | :--- | :--- |
| **1. Manual Work** | Manual opening, merging, and formula dragging across two 500k+ row sheets | `BP-SAL-01`, `BP-OPS-05` | `FR-001`, `FR-009`, `FR-020` (`python pipeline.py`) |
| **2. Delays** | Multi-day turnaround for period comparisons and slow Excel recalculation | `BP-SAL-02`, `BP-SAL-03` | `FR-005`, `FR-017`, `FR-018`, `NFR-001`, `NFR-002` |
| **3. Errors** | Unremoved duplicates, mixed `'C'` cancellations, missing Customer ID distortion, and `POST`/`M` fee pollution | `BP-OPS-01` through `BP-OPS-06` | `FR-002`, `FR-003`, `FR-006`, `FR-007`, `FR-008`, `NFR-008` |
| **4. Duplicate Work** | Sales, Finance, Marketing, and Ops maintaining conflicting departmental spreadsheets | `BP-SAL-01`, `BP-OPS-04` | `FR-010` (Central MySQL DB), `FR-012` (Unified KPI Engine), `NFR-009` |
| **5. Lack of Visibility** | Zero automated warnings for revenue dips, SKU declines, VIP churn, or cancellation spikes | `BP-SAL-04`, `BP-PRD-06`, `BP-CUS-04`, `BP-OPS-01` | `FR-013` (RFM), `FR-019` (Automated Alerts), `FR-020` (Recommendations) |
| **6. Reporting Limits** | Combined 1,067,371 rows exceed Excel's 1,048,576 single-sheet limit; no Star Schema or window functions | `BP-SAL-02`..`05`, `BP-PRD-01`..`05`, `BP-CUS-01`..`05` | `FR-010`, `FR-011` (25+ SQL Queries), `FR-016` (Scoped 9-Sheet Excel), `FR-017` (Power BI Star Schema) |
