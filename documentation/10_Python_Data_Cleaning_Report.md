# Phase 10 — Python Data Cleaning & Three-Layer ETL Architecture Report (SROB-DSS)

> **Central Business Analyst Principle:**  
> *"Never delete a record merely because it looks unusual. First determine what the record represents from a business perspective."*  
> **Workflow:** `Detect → Understand → Classify → Transform/Exclude from specific analysis → Preserve audit trail`

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Python Three-Layer Data Cleaning & Reconciliation Specification |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-010 |
| **Version** | 1.0 |
| **Phase** | Phase 10 — Python Data Cleaning |
| **Python Modules** | `python/config.py`, `python/load_data.py`, `python/data_validation.py`, `python/data_cleaning.py` |
| **Execution Time** | `54.24 seconds` for `1,067,371` raw rows (Pass: `NFR-001` target $\le 120\text{s}$) |

---

## 1. Three-Layer Data Architecture

Instead of a naive `clean = good / dirty = delete` approach, **SROB-DSS** implements an enterprise **Three-Layer Data Architecture**:

```text
                  LAYER 1: RAW DATA (IMMUTABLE)
                  data/raw/online_retail_II.xlsx (1,067,371 rows)
                                   │
                                   ▼
             ┌───────────────────────────────────────────┐
             │       LAYER 2: AUDIT & CLASSIFICATION     │
             │  • duplicate_records_audit.csv (67,242)   │
             │  • Remove 34,335 redundant duplicate rows │
             │  • Normalize StockCodes & Descriptions    │
             │  • Classify all 1,033,036 unique rows     │
             └─────────────────────┬─────────────────────┘
                                   │
          ┌────────────────────────┼────────────────────────┐
          ▼                        ▼                        ▼
┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐
│  COMMERCIAL LAYER │    │ OPERATIONS AUDIT  │    │   FINANCE AUDIT   │
│ (Sales + Returns) │    │  (6,014 rows)     │    │   (5,768 rows)    │
│  1,021,254 rows   │    │ Warehouse damage  │    │ Postage, Amazon   │
│  Is_Merchandise=1 │    │ & £0 promo items  │    │ fees & Bad Debt B │
└─────────┬─────────┘    └───────────────────┘    └───────────────────┘
          │
          ▼
  LAYER 3: BUSINESS-READY ANALYTICS MODEL
  (clean_retail_transactions.csv + canonical_products_master.csv)
          │
          ├──────────► MySQL Relational Database (Phase 12–14)
          ├──────────► 9-Sheet Excel Workbook (Phase 15)
          └──────────► Power BI Star Schema & Alerts (Phase 20–25)
```

---

## 2. How Each of the 10 Dataset Anomalies Was Treated

| # | Anomaly Detected in Phase 9 | Raw Row Count | Business Meaning | Phase 10 Python Treatment |
| :-: | :--- | ---: | :--- | :--- |
| **1** | **Exact Duplicate Rows** | `34,335` (`67,242` involved) | 9-day Dec 2010 sheet boundary overlap (`22,202`) + POS repeat scans (`12,133`), inflating revenue by `£431,716.87`. | Archived all `67,242` involved rows to `duplicate_records_audit.csv`, then removed `34,335` redundant copies (`keep='first'`), leaving `1,033,036` unique rows. |
| **2** | **Missing `Customer ID`** | `243,007` (`22.77%`) | Unregistered / guest checkout orders (`226,761` deduplicated merchandise sales worth `£2,575,278.90`) plus internal adjustments. | **Kept 100% of rows.** Tagged valid commercial rows with `Customer_ID = 0` and `CustomerType = 'Guest'`. Included in Company/Product/Country sales; excluded from RFM. |
| **3** | **Cancelled Invoices (`'C'` prefix)** | `19,494` raw (`19,104` dedup) | Customer order cancellations and returns (`17,914` merchandise returns worth `-£716,425.97` + `1,190` fee credits). | **Kept 100% of rows.** Flagged `InvoiceStatus = 'Cancelled'` and `Analytics_Scope = 'Returns'` (for merchandise) or `'Finance'` (for non-merchandise fees). |
| **4** | **Negative Quantities** | `22,950` raw | Split between customer cancellations (`'C'` invoices: `19,493` raw) and internal warehouse damage/loss write-offs (non-`'C'`: `3,457` raw). | Separated `'C'` customer returns (`InvoiceStatus = 'Cancelled'`) from non-`'C'` warehouse stock write-offs (`InvoiceStatus = 'Inventory_Adjustment'`, `TransactionType = 'Warehouse_Damage_WriteOff'`). |
| **5** | **Zero `UnitPrice` (`£0.00`)** | `6,202` raw (`6,014` dedup) | Warehouse damage write-offs (`Quantity < 0`: `3,393` dedup rows) and unpriced stock adjustments / free promotional items (`Quantity > 0`: `2,621` dedup rows). | Flagged `InvoiceStatus = 'Inventory_Adjustment'` and `Analytics_Scope = 'Operations'`. Exported to `audit_operations_inventory_adjustments.csv`. |
| **6** | **Negative `UnitPrice` (`< £0`)** | `5` raw (`6` total `'A'`/`'B'` rows) | General-ledger bad-debt write-offs (`StockCode = 'B'`, `Invoice = 'A506401'..'A563187'`, net `-£147,614.08`). | Flagged `InvoiceStatus = 'Accounting_Adjustment'`, `TransactionType = 'Bad_Debt_Accounting_Adj'`, and `Analytics_Scope = 'Finance'`. |
| **7** | **Inconsistent `StockCode` Case** | `173` case variants | Lowercase vs. uppercase suffixes (`'85123a'` vs `'85123A'`). | Preserved `Raw_StockCode` and normalized `CanonicalStockCode` via `.str.strip().str.upper()`, consolidating `5,304` raw codes into `5,131` canonical SKUs. |
| **8** | **Multiple Descriptions per SKU** | `1,190` SKUs | Product renames, typos, or warehouse notes on existing SKUs. | Assigned one master `CanonicalDescription` per `CanonicalStockCode` (most frequent valid commercial description) in `canonical_products_master.csv`. |
| **9** | **Non-Merchandise Codes** | `5,931` raw (`5,819` dedup) | Postage (`POST`, `DOT`, `C2`), Manual (`M`), Fees (`AMAZONFEE`, `BANK CHARGES`), Bad Debt (`B`), Discounts (`D`), Samples (`S`), Test (`TEST*`), Gift (`GIFT*`). | Flagged `Is_Merchandise = 0`, mapped `StockCode_Category`, and routed to `Analytics_Scope = 'Finance'` (`audit_finance_non_merchandise_fees.csv`). |
| **10** | **Missing `Description`** | `4,382` raw | Unpriced warehouse adjustments whose description was left blank. | Flagged `Was_Description_Missing = 1`, preserved null in `Raw_Description`, mapped known SKU names where available, and labeled pure adjustment SKUs `'UNSPECIFIED / INVENTORY ADJUSTMENT'`. |

---

## 3. Complete Post-Cleaning Classification & Reconciliation Table

Generated automatically by `python/data_cleaning.py` and saved to [data/processed/cleaning_reconciliation_report.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/cleaning_reconciliation_report.csv):

| Analytics Scope | Transaction Type | Invoice Status | Customer Type | Is Merchandise | Row Count | Unique Invoices | Total Units | Total Revenue (GBP £) |
| :--- | :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: |
| **Sales** | `Normal_Sale` | `Completed` | `Registered` | `1` | **776,579** | 36,594 | 10,498,738 | **£17,068,582.72** |
| **Sales** | `Guest_Sale` | `Completed` | `Guest` | `1` | **226,761** | 2,922 | 689,306 | **£2,575,278.90** |
| **Returns** | `Customer_Return` | `Cancelled` | `Registered` | `1` | **17,586** | 7,282 | -464,292 | **-£709,953.43** |
| **Returns** | `Guest_Return` | `Cancelled` | `Guest` | `1` | **328** | 123 | -3,447 | **-£6,472.54** |
| **Operations** | `Warehouse_Damage_WriteOff` | `Inventory_Adjustment` | `N/A` | `1` | **3,392** | 3,392 | -569,305 | £0.00 |
| **Operations** | `Zero_Price_Promo_Or_Adjustment` | `Inventory_Adjustment` | `N/A` | `1` | **2,511** | 1,887 | 228,907 | £0.00 |
| **Operations** | `Zero_Price_Promo_Or_Adjustment` | `Inventory_Adjustment` | `Registered` | `1` | **60** | 51 | 14,735 | £0.00 |
| **Operations** | `Zero_Price_Promo_Or_Adjustment` | `Inventory_Adjustment` | `N/A` | `0` | **40** | 40 | 7,099 | £0.00 |
| **Operations** | `Zero_Price_Promo_Or_Adjustment` | `Inventory_Adjustment` | `Registered` | `0` | **10** | 10 | 18 | £0.00 |
| **Operations** | `Warehouse_Damage_WriteOff` | `Inventory_Adjustment` | `N/A` | `0` | **1** | 1 | -9 | £0.00 |
| **Finance** | `Non_Merchandise_Charge` | `Completed` | `Registered` | `0` | **2,846** | 2,783 | 15,214 | £306,221.55 |
| **Finance** | `Non_Merchandise_Charge` | `Completed` | `Guest` | `0` | **1,726** | 1,623 | 1,889 | £515,115.22 |
| **Finance** | `Non_Merchandise_Credit` | `Cancelled` | `Registered` | `0` | **804** | 741 | -8,684 | -£374,859.55 |
| **Finance** | `Non_Merchandise_Credit` | `Cancelled` | `Guest` | `0` | **386** | 284 | -396 | -£370,765.09 |
| **Finance** | `Bad_Debt_Accounting_Adj` | `Accounting_Adjustment` | `N/A` | `0` | **6** | 6 | 6 | -£147,614.08 |
| **TOTAL DEDUPLICATED** | — | — | — | — | **1,033,036** | **53,628** | **10,398,779** | **£18,855,533.70** |

### Headline Commercial Merchandise Totals (Layer 3: `clean_retail_transactions.csv`)
- **Total Commercial Merchandise Rows (`Sales` + `Returns`):** `1,021,254` rows
- **Gross Merchandise Revenue (`Sales` — Completed):** `£19,643,861.62` (`£17,068,582.72` Registered + `£2,575,278.90` Guest)
- **Cancelled Merchandise Revenue (`Returns` — Cancelled):** `-£716,425.97` (`-£709,953.43` Registered + `-£6,472.54` Guest)
- **Net Realized Merchandise Revenue:** **`£18,927,435.65`**
