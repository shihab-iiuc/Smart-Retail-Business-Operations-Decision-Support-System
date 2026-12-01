# Data Understanding & Complete Data Quality Report: Smart Retail Business Operations & Decision Support System (SROB-DSS)

> **Empirical Data Audit Notice:**  
> Every number, percentage, date boundary, and anomaly reported in this document has been **calculated directly from the actual UCI Online Retail II dataset (`online_retail_II.xlsx`)** via [python/phase9_data_understanding.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/phase9_data_understanding.py). Zero records were silently deleted.

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Empirical Data Understanding & Complete Data Quality Audit Report |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-009 |
| **Version** | 1.0 |
| **Phase** | Phase 9 — Data Understanding |
| **Source File** | `data/raw/online_retail_II.xlsx` (UCI Machine Learning Repository Dataset #502) |
| **Generated Profiles** | `data/processed/data_quality_profile.json`, `data/processed/data_quality_summary.csv` |

---

## 1. Executive Summary of Dataset Inspection

The **UCI Online Retail II** dataset contains real historical transaction lines from a UK-based non-store online retail business over a two-year period (**December 1, 2009 to December 9, 2011**).

Our automated profiling script (`python/phase9_data_understanding.py`) inspected **100% of the raw dataset** across both Excel worksheets (`Year 2009-2010` and `Year 2010-2011`) and uncovered critical structural findings that prove why rigorous Business Analysis and automated validation are mandatory:

1. **Combined Volume Exceeds Single-Sheet Excel Limit:** The two sheets contain **1,067,371 raw rows** (`525,461` + `541,910`), exceeding Microsoft Excel's single-sheet ceiling of `1,048,576` rows.
2. **9-Day Cross-Sheet Date Overlap (`2010-12-01` to `2010-12-09`):** Sheet 1 ends on `2010-12-09 20:01:00` while Sheet 2 starts on `2010-12-01 08:26:00`, creating **22,202 cross-sheet duplicate rows** on top of **12,133 internal duplicate rows** (**34,335 total exact duplicates**, or **£431,716.87** in duplicated revenue!).
3. **243,007 Missing Customer IDs (22.77% of Raw Data):** These include **236,121 valid completed sales rows** worth **£3,229,165.39** in gross revenue that would be lost if null rows were blindly dropped.
4. **Two Distinct Types of Negative Quantities (22,950 rows):** **19,493 rows** belong to customer order cancellations (`'C'`-prefixed invoices), whereas **3,457 rows** belong to non-`'C'` internal warehouse inventory write-offs (damaged/lost stock with `UnitPrice = 0`).
5. **5,931 Non-Merchandise Accounting & Fee Rows:** Stock codes such as `POST` (Postage), `DOT` (Dotcom Postage), `M` (Manual adjustment), `AMAZONFEE`, `BANK CHARGES`, and `B` (Adjust bad debt, including 5 negative price rows totaling **-£158,676.14**) must be separated from physical giftware products.

---

## 2. Empirical Inspection of the 12 Core Data Dimensions

### 2.1 Number of Rows
| Dataset Scope | Exact Row Count | Percentage of Total | Notes |
| :--- | ---: | ---: | :--- |
| **Sheet 1 (`Year 2009-2010`)** | **525,461** | 49.23% | Covers `2009-12-01` to `2010-12-09` |
| **Sheet 2 (`Year 2010-2011`)** | **541,910** | 50.77% | Covers `2010-12-01` to `2011-12-09` |
| **Combined Raw Dataset** | **1,067,371** | **100.00%** | Exceeds Excel's 1,048,576 row limit by 18,795 rows |
| **Deduplicated Dataset** | **1,033,036** | 96.78% | After removing 34,335 exact full-row duplicates |

---

### 2.2 Number of Columns & Schema
The raw dataset contains **8 core business columns** (note: in the raw Excel header, the unit price column is labeled `Price`, which our pipeline standardizes to `UnitPrice`):

1. `Invoice`
2. `StockCode`
3. `Description`
4. `Quantity`
5. `InvoiceDate`
6. `UnitPrice` (raw header: `Price`)
7. `Customer ID`
8. `Country`

---

### 2.3 Data Types
| Column Name | Raw Pandas Data Type | Observed Format & Anomalies | Target SQL / Cleaned Type |
| :--- | :--- | :--- | :--- |
| `Invoice` | `str` / `object` | 6-digit numeric strings (`489434`), `'C'`-prefixed cancellation strings (`C489449`), and `'A'`-prefixed accounting adjustment strings (`A506401`). | `VARCHAR(20)` |
| `StockCode` | `str` / `object` | 5-digit numbers (`85048`), 5-digit + letter suffixes (`85123A`, `85123a`), and alphabetic fee codes (`POST`, `DOT`, `M`, `B`, `AMAZONFEE`). | `VARCHAR(30)` (Uppercase) |
| `Description` | `object` (nullable string) | Product names plus warehouse notes (`"damages"`, `"lost"`, `"check"`, `"?"`) and `NaN` nulls. | `VARCHAR(255)` |
| `Quantity` | `int64` | Signed integers ranging from `-80,995` to `+80,995`. Zero never occurs (`0` rows). | `INT` |
| `InvoiceDate` | `datetime64[us]` | Full timestamp (`YYYY-MM-DD HH:MM:SS`). Zero invalid/unparseable dates. | `DATETIME` |
| `UnitPrice` | `float64` | Decimal GBP (£) values ranging from `-£53,594.36` to `+£38,970.00`. | `DECIMAL(12, 4)` |
| `Customer ID` | `float64` | Stored as `float64` in raw Pandas (e.g., `13085.0`) because of `243,007` `NaN` values. | `INT` (`0` for Guest) |
| `Country` | `str` / `object` | 43 distinct country/region names (including `'Unspecified'` and `'European Community'`). | `VARCHAR(100)` |

---

### 2.4 Missing Values
| Column Name | Missing Row Count | Missing Percentage (%) | Empirical Root Cause |
| :--- | ---: | ---: | :--- |
| `Invoice` | 0 | 0.0000% | Complete primary transaction identifier |
| `StockCode` | 0 | 0.0000% | Complete item/fee code |
| **`Description`** | **4,382** | **0.4105%** | Occur almost exclusively on unpriced (`UnitPrice = 0`) warehouse inventory adjustment rows |
| `Quantity` | 0 | 0.0000% | Complete |
| `InvoiceDate` | 0 | 0.0000% | Complete |
| `UnitPrice` | 0 | 0.0000% | Complete |
| **`Customer ID`** | **243,007** | **22.7669%** | Unregistered / guest checkout orders (`236,121` valid sale rows) plus internal inventory adjustment rows |
| `Country` | 0 | 0.0000% | Complete (though `756` rows carry literal string `'Unspecified'`) |

---

### 2.5 Duplicate Rows
| Duplicate Category | Exact Row Count | % of Raw Dataset | Financial Distortion (GBP £) |
| :--- | ---: | ---: | ---: |
| **Sheet 1 Internal Duplicates (`Year 2009-2010`)** | 6,865 | 0.6432% | Included below |
| **Sheet 2 Internal Duplicates (`Year 2010-2011`)** | 5,268 | 0.4935% | Included below |
| **Cross-Sheet Boundary Overlap (`2010-12-01` to `2010-12-09`)** | **22,202** | **2.0801%** | Caused by 9 days of Dec 2010 appearing in both sheets |
| **Total Combined Exact Duplicate Rows** | **34,335** | **3.2168%** | **£431,716.87** overstated revenue if not removed |

---

### 2.6 Unique Invoices
- **Total Unique Invoices:** **53,628**
  - **Unique Non-Cancelled Invoices:** **45,336** (including completed commercial invoices, bad-debt `'A'` invoices, and zero-price warehouse stock adjustment entries)
  - **Unique Cancelled Invoices (`'C'` prefix):** **8,292** distinct cancelled invoices comprising **19,494** transaction line items.

---

### 2.7 Unique Products & Non-Merchandise Codes
- **Unique `StockCode` (Raw Case-Sensitive):** **5,304**
- **Unique `StockCode` (Case-Normalized Uppercase):** **5,131**  
  *(Discovery: **173** apparent stock codes in the raw data are simply lowercase variants of existing uppercase codes, such as `'85123a'` vs `'85123A'`!)*
- **Unique Raw `Description` Values:** **5,655**
- **`StockCode`s with Multiple Different Descriptions:** **1,190 SKUs** have more than one text description across the two years (due to product renaming, extra spaces, or warehouse notes).
- **Non-Merchandise / Accounting / Postage / Test StockCodes:** **5,931 rows** across 25 special codes:

| Special `StockCode` | Meaning / Category | Raw Row Count | Net Raw Value (GBP £) |
| :--- | :--- | ---: | ---: |
| `POST` | Postage / Shipping Charges | 2,122 | £112,341.00 |
| `DOT` | Dotcom Postage Charges | 1,446 | £322,647.47 |
| `M` | Manual Accounting Adjustments / Credits | 1,426 | -£82,781.27 |
| `C2` | Carriage Fee | 282 | £13,386.00 |
| `D` | Promotional Discount Line | 177 | -£13,484.54 |
| `S` | Samples | 104 | -£6,065.80 |
| `BANK CHARGES` | Bank Transaction Fees | 102 | -£35,562.63 |
| `GIFT_0001_*` / `GIFT` | Gift Vouchers (10 distinct denominations) | 101 | £1,686.61 |
| `ADJUST` / `ADJUST2` | Accounting Adjustments | 70 | £7,566.29 |
| `AMAZONFEE` | Amazon Marketplace Platform Fees | 43 | -£260,763.58 |
| `PADS` | Pads to Match All Cushions (near-zero fractional price) | 19 | -£36.58 |
| `TEST001` / `TEST002` | System Test Records | 17 | £203.50 |
| `CRUK` | Cancer Research UK Charity Commission | 16 | -£7,933.43 |
| `B` | Adjust Bad Debt Write-Offs | 6 | -£147,614.08 |

---

### 2.8 Unique Customers
- **Unique Registered Customers (`Customer ID` present):** **5,942 distinct customers**
- **Missing `Customer ID` Records:** **243,007 rows (22.77%)**
  - Out of these 243,007 rows, **236,121 rows** are valid completed commercial sales (`Quantity > 0`, `UnitPrice > 0`, non-cancelled) generating **£3,229,165.39** in raw gross revenue (~15.3% of all gross commercial revenue).

---

### 2.9 Countries
- **Total Unique Country Values:** **43**
- **Top 10 Countries by Raw Transaction Row Count:**
  1. `United Kingdom`: 981,330 rows (91.94%)
  2. `EIRE` (Ireland): 17,866 rows (1.67%)
  3. `Germany`: 17,624 rows (1.65%)
  4. `France`: 14,330 rows (1.34%)
  5. `Netherlands`: 5,140 rows (0.48%)
  6. `Spain`: 3,811 rows (0.36%)
  7. `Switzerland`: 3,189 rows (0.30%)
  8. `Belgium`: 3,123 rows (0.29%)
  9. `Portugal`: 2,620 rows (0.25%)
  10. `Australia`: 1,913 rows (0.18%)
- **Remaining 33 Countries:** `Channel Islands`, `Italy`, `Norway`, `Sweden`, `Cyprus`, `Finland`, `Austria`, `Denmark`, `Unspecified` (756 rows), `Greece`, `Japan`, `USA`, `Poland`, `United Arab Emirates`, `Israel`, `Hong Kong`, `Singapore`, `Malta`, `Iceland`, `Canada`, `Lithuania`, `RSA` (South Africa), `Bahrain`, `Brazil`, `Thailand`, `Korea`, `European Community` (61 rows), `Lebanon`, `West Indies`, `Bermuda`, `Nigeria`, `Czech Republic`, `Saudi Arabia`.

---

### 2.10 Date Range
| Period Scope | Earliest Timestamp (`Min`) | Latest Timestamp (`Max`) | Calendar Span |
| :--- | :--- | :--- | :--- |
| **Sheet 1 (`Year 2009-2010`)** | `2009-12-01 07:45:00` | `2010-12-09 20:01:00` | 374 days |
| **Sheet 2 (`Year 2010-2011`)** | `2010-12-01 08:26:00` | `2011-12-09 12:50:00` | 374 days |
| **Combined Dataset** | **`2009-12-01 07:45:00`** | **`2011-12-09 12:50:00`** | **739 calendar days** |
| **Deterministic RFM Reference Date** | — | **`2011-12-10 00:00:00`** | $\max(\text{InvoiceDate}) + 1\text{ day}$ (`BR-10`) |

---

### 2.11 Negative Quantities
- **Total Negative Quantity Rows (`Quantity < 0`):** **22,950 rows** (`0` rows have `Quantity == 0`).
  1. **Customer Cancellations (`Invoice` starts with `'C'` and `Quantity < 0`):** **19,493 rows** (representing returned/cancelled customer orders). *(Note: Exactly **1** row with a `'C'` prefix—Invoice `C512770` for StockCode `D` Discount—has a positive quantity `+1`, which is an anomaly handled by our validation rule).*
  2. **Internal Warehouse Inventory Adjustments (`Invoice` does NOT start with `'C'` and `Quantity < 0`):** **3,457 rows**. Every single one of these 3,457 rows has `UnitPrice == 0.0` and missing `Customer ID`, representing warehouse stock write-offs (`"damages"`, `"lost"`, `"thrown away"`, `"missing"`).

---

### 2.12 Zero and Negative Prices
- **Zero Price Rows (`UnitPrice == 0.0`):** **6,202 rows** (comprising the `3,457` negative-quantity warehouse write-offs above plus `2,745` positive-quantity unpriced stock adjustments or free promotional replacements).
- **Negative Price Rows (`UnitPrice < 0.0`):** **5 rows** — all 5 are accounting bad-debt write-offs (`StockCode = 'B'`, `Description = 'Adjust bad debt'`, `Invoice` prefixed with `'A'`):
  1. `Invoice A506401` (`2010-04-29`): `UnitPrice = -£53,594.36`
  2. `Invoice A516228` (`2010-07-19`): `UnitPrice = -£44,031.79`
  3. `Invoice A528059` (`2010-10-20`): `UnitPrice = -£38,925.87`
  4. `Invoice A563186` (`2011-08-12`): `UnitPrice = -£11,062.06`
  5. `Invoice A563187` (`2011-08-12`): `UnitPrice = -£11,062.06`

---

## 3. Structured Cleaning Decisions (Problem → Reason → Business Impact → Treatment)

Per our core governance rule (**"Do not silently remove records"**), every single data quality anomaly is documented below using the 4-part Business Analyst decision framework:

### Decision 1 — Exact Duplicate Rows (34,335 Rows)
* **Problem:**  
  `34,335` rows (3.22% of the combined dataset) are exact 100% duplicates across all 8 columns (`6,865` inside Sheet 1, `5,268` inside Sheet 2, and `22,202` overlapping across the Dec 1–9, 2010 sheet boundary).
* **Reason:**  
  1. The UCI dataset export for `Year 2009-2010` ran through December 9, 2010, while `Year 2010-2011` started on December 1, 2010, duplicating 9 full days of transactions.  
  2. The legacy POS/invoicing system logged separate identical lines when cashiers scanned identical items individually instead of incrementing quantity, or during batch export retries.
* **Business Impact:**  
  Leaving these duplicates in the dataset artificially inflates revenue by **£431,716.87**, distorts December 2010 monthly growth by double-counting 9 days of Christmas shopping, and overstates unit volumes.
* **Treatment (`BR-01`):**  
  Deduplicate exact matches across `(Invoice, StockCode, Description, Quantity, InvoiceDate, UnitPrice, Customer ID, Country)` keeping the first occurrence (`keep='first'`), reducing total rows from **1,067,371** to **1,033,036**, and log the exact 34,335 removed rows in the Data Quality Audit Report.

---

### Decision 2 — Missing `Customer ID` Values (243,007 Raw Rows / 235,151 Deduplicated Rows)
* **Problem:**  
  `243,007` raw rows (22.77%) lack a `Customer ID`, including `236,121` raw (`229,063` deduplicated) valid positive-price commercial sales rows worth over **£3.19M+** in deduplicated gross revenue.
* **Reason:**  
  Customers placed orders via guest checkout, telephone/unlinked wholesale invoicing, or walk-in counter orders where no registered customer account ID was linked.
* **Business Impact:**  
  - **If deleted:** Total company revenue, monthly sales trends, country sales, and product sales are **under-reported by over £3.19 million (~15.6%)**!  
  - **If grouped into one dummy ID inside RFM:** Customer `0` falsely appears as the company's #1 VIP customer with thousands of orders, corrupting RFM quantile thresholds and Repeat Customer %.
* **Treatment (`BR-05` — Two-Tier Rule):**  
  1. **Do NOT delete** valid missing-customer sales rows. Assign `Customer_ID = 0` and `CustomerType = 'Guest'`.  
  2. **Include** `Customer_ID = 0` in all **Company-Wide Sales, Monthly/Quarterly Trend, Product, and Country KPIs**.  
  3. **Exclude** `Customer_ID = 0` strictly from **Customer RFM Segmentation, Total Registered Customer Count, Repeat Customer %, and Customer Retention %**.

---

### Decision 3 — Cancelled Invoices (`'C'`-Prefixed Invoices: 19,494 Raw Rows / 19,105 Deduplicated Rows)
* **Problem:**  
  `8,292` distinct invoices (`19,494` raw rows; `19,104` deduplicated negative-quantity rows with `UnitPrice > 0`, plus `1` positive-quantity row `C512770`) start with the letter `'C'`, carrying negative quantities and negative revenue (**-£1,462,050.61** all-inclusive, or **-£716,425.97** merchandise-only after deduplication).
* **Reason:**  
  In the retailer's ERP/invoicing system, whenever an order is cancelled or returned, a credit-note invoice prefixed with `'C'` is generated with negative quantities to reverse the original sale.
* **Business Impact:**  
  - Ignoring `'C'` invoices overstates actual kept revenue (reporting Gross instead of Net).  
  - Mixing `'C'` invoices into product unit sales without separating `InvoiceStatus` hides high-cancellation defect products and distorts Average Order Value (AOV).
* **Treatment (`BR-02`, `BR-08`):**  
  Retain all valid `'C'`-prefixed rows in the cleaned dataset and MySQL database with `InvoiceStatus = 'Cancelled'`. Explicitly calculate and report:
  - **Gross Revenue** (`InvoiceStatus = 'Completed'`)
  - **Cancelled Revenue / Loss** (`InvoiceStatus = 'Cancelled'`)
  - **Net Realized Revenue** ($\text{Gross Revenue} - |\text{Cancelled Revenue}|$)
  - **Cancellation Rate %** (tracked by both invoice count and revenue share).

---

### Decision 4 — Non-`'C'` Negative Quantities & Zero/Negative Unit Prices (6,207 Raw Rows / 6,019 Deduplicated Rows)
* **Problem:**  
  After deduplication, `6,019` rows (including `3,457` raw non-`'C'` negative quantities, `6,202` raw zero-price rows, `5` negative-price bad-debt `'B'` rows, and `1` positive-quantity `'C'` row) have `UnitPrice <= 0` or non-`'C'` negative quantities.
* **Reason:**  
  Warehouse staff used the invoice table to record physical stock write-offs (`UnitPrice = 0`, `Quantity < 0`, `Description` = `"damages"`, `"lost"`, `"wet/rusty"`, `"thrown away"`, or `NaN`), free sample replacements (`UnitPrice = 0`, `Quantity > 0`), and accounting bad-debt write-offs (`Invoice` starting with `'A'`, `StockCode = 'B'`, `UnitPrice < 0`).
* **Business Impact:**  
  These are internal inventory or general-ledger accounting entries, **not customer purchases or customer order cancellations**. Including them in commercial sales analytics corrupts Average Selling Price (ASP), unit volume, and order counts.
* **Treatment (`BR-04`):**  
  Classify these `6,019` deduplicated rows as `InvoiceStatus = 'Inventory_Adjustment'`, archive them in `data/processed/excluded_inventory_adjustments.csv` for Operations/Finance audit, and exclude them from commercial customer sales and cancellation KPIs.

---

### Decision 5 — Case-Insensitive `StockCode`s & Multiple `Description`s per SKU (173 Case Variants & 1,190 Multi-Description SKUs)
* **Problem:**  
  - `173` stock codes appear in both lowercase and uppercase forms (e.g., `'85123a'` vs `'85123A'`).  
  - `1,190` stock codes have 2 to 5 different text descriptions across the dataset (e.g., `"WHITE HANGING HEART T-LIGHT HOLDER"` vs `"CREAM HANGING HEART T-LIGHT HOLDER"`).
* **Reason:**  
  Manual catalog edits, trailing spaces, and inconsistent caps-lock entry in the legacy ERP product table.
* **Business Impact:**  
  Grouping by raw `(StockCode, Description)` in SQL, Excel, or Power BI splits a single physical product into multiple rows, fragmenting its revenue and potentially pushing a top-10 product out of the leaderboard!
* **Treatment (`BR-07`):**  
  1. Normalize all `StockCode` values to stripped uppercase (`str.strip().str.upper()`).  
  2. Clean `Description` strings (trim whitespace, uppercase) and assign **one canonical master `Description`** (the most frequent valid description) to each unique normalized `StockCode` across the entire dataset and the `Products` SQL dimension table.

---

### Decision 6 — Non-Merchandise Accounting, Postage & Test `StockCode`s (5,931 Raw Rows / 5,763 Deduplicated Valid Rows)
* **Problem:**  
  The dataset contains non-product operational codes: `POST` (Postage), `DOT` (Dotcom Postage), `M` (Manual adjustment), `C2` (Carriage), `BANK CHARGES`, `AMAZONFEE`, `D` (Discount), `S` (Samples), `CRUK` (Charity), `PADS`, `ADJUST`, `ADJUST2`, `B` (Bad debt), `GIFT*`, and `TEST001`/`TEST002`.
* **Reason:**  
  The e-commerce billing system records shipping charges, marketplace fees, manual credit notes, and developer test lines as line items on invoices using special stock codes.
* **Business Impact:**  
  - In particular, `DOT` (£322,647.47) and `POST` (£112,341.00) have huge positive dollar totals, while `M` (-£68,510 net after dedup; -£338,874 in cancelled manual credits!) and `AMAZONFEE` (-£234,606 net after dedup) have huge negative cancellation lines.  
  - If left inside **Product Performance Analysis**, `"DOTCOM POSTAGE"` and `"POSTAGE"` falsely rank among the company's "best-selling giftware products," while `"Manual"` and `"AMAZONFEE"` distort product cancellation rates!
* **Treatment (`BR-06`):**  
  Add an explicit boolean/integer flag `Is_Merchandise` (`1` for physical retail merchandise, `0` for the non-merchandise/fee/test codes above).  
  - **Core Retail Merchandise KPIs & Product/Customer/Country Analytics** filter to `Is_Merchandise = 1` (ensuring pure retail commercial accuracy).  
  - **Full Financial Reconciliation Tables** report both `Merchandise Revenue` (`Is_Merchandise = 1`) and `Non-Merchandise / Postage & Fee Revenue` (`Is_Merchandise = 0`) so Finance has 100% reconciliation to the raw ledger!

---

## 4. Complete 100% Raw Row Accounting Reconciliation Table

To satisfy **Non-Functional Requirement `NFR-008` (100% Raw Record Audit Accounting)**, every single one of the **1,067,371 raw rows** is accounted for below:

| Audit Stage / Record Category | Row Count | % of Raw Data | Gross / Net Value (GBP £) | Downstream Destination |
| :--- | ---: | ---: | ---: | :--- |
| **0. Initial Combined Raw Dataset (`2009–2011`)** | **1,067,371** | **100.00%** | — | `data/raw/online_retail_II_combined_raw.csv` |
| **1. Exact Full-Row Duplicates Removed (`BR-01`)** | **-34,335** | **3.22%** | £431,716.87 (removed inflation) | Logged in Data Quality Audit |
| **= Deduplicated Unique Transaction Lines** | **1,033,036** | **96.78%** | — | Enters Classification Engine |
| ├─ **2A. Valid Completed Retail Merchandise Sales** (`Completed`, `Is_Merchandise = 1`) | **1,003,340** | **94.00%** | **£19,643,861.62** (Gross Merch) | Loaded to `Sales` DB, Excel & Power BI |
| ├─ **2B. Valid Cancelled Retail Merchandise Orders** (`Cancelled` `'C'`, `Is_Merchandise = 1`) | **17,914** | **1.68%** | **-£716,425.97** (Cancelled Merch) | Loaded to `Sales` DB, Excel & Power BI |
| │  *↳ **Subtotal: Net Realized Retail Merchandise Scope*** | ***1,021,254*** | ***95.68%*** | ***£18,927,435.65 (Net Merch)*** | ***Primary Commercial Analytics Scope*** |
| ├─ **3A. Completed Non-Merchandise / Postage / Fees** (`Completed`, `Is_Merchandise = 0`) | **4,573** | **0.43%** | **£832,398.83** (Postage/Fees) | Flagged `Is_Merchandise = 0` for Finance Recon |
| ├─ **3B. Cancelled Non-Merchandise / Manual Credits** (`Cancelled` `'C'`, `Is_Merchandise = 0`) | **1,190** | **0.11%** | **-£745,624.64** (Amazon/Manual Fees) | Flagged `Is_Merchandise = 0` for Finance Recon |
| │  *↳ **Subtotal: All Valid Invoiced Lines (Merch + Fees)*** | ***1,027,017*** | ***96.22%*** | ***£19,014,209.84 (Total Ledger Net)*** | ***Full Ledger Reconciliation Scope*** |
| └─ **4. Internal Inventory Write-Offs & Zero/Neg Price Adjustments** (`BR-04`) | **6,019** | **0.56%** | -£158,676.14 (5 Bad Debt `'B'` rows; rest £0) | Archived to `excluded_inventory_adjustments.csv` |
| **TOTAL ACCOUNTED ROWS ($34,335 + 1,021,254 + 5,763 + 6,019$)** | **1,067,371** | **100.00%** | **0 Unexplained Rows** | **100% Audit Verification Passed (`NFR-008`)** |
