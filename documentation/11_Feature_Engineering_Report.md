# Phase 11 — Business & Temporal Feature Engineering Report (SROB-DSS)

> **Empirical Feature Engineering Notice:**  
> All engineered features and distribution statistics in this report were computed directly on the **1,021,254** Layer 3 Business-Ready Commercial Merchandise transactions (`data/processed/clean_retail_transactions.csv`) via [python/feature_engineering.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/feature_engineering.py).

---

## Document Control

| Field | Details |
| :--- | :--- |
| **Document Title** | Business & Temporal Feature Engineering Specification |
| **Project Name** | Smart Retail Business Operations & Decision Support System (SROB-DSS) |
| **Document ID** | DOC-SROB-011 |
| **Version** | 1.0 |
| **Phase** | Phase 11 — Feature Engineering |
| **Python Module** | `python/feature_engineering.py` |
| **Target Dataset** | `data/processed/clean_retail_transactions.csv` (`1,021,254` rows, `40` columns) |

---

## 1. Executive Summary of Engineered Features

Raw transaction logs only provide an atomic timestamp (`InvoiceDate`), a quantity (`Quantity`), a unit price (`UnitPrice`), an invoice string (`Invoice`), and a nullable customer identifier (`Customer ID`). By itself, raw atomic data cannot answer seasonal, operational, or customer-loyalty questions without repeated ad-hoc formulas.

In **Phase 11**, `python/feature_engineering.py` enriches every single transaction record with **18 standardized business and temporal features** (covering all 10 mandatory core fields plus 8 companion sorting/dimensional keys for SQL, Excel, and Power BI).

---

## 2. Detailed Feature Dictionary & Business Explanations

Below is the complete explanation of every required feature, its mathematical/logical derivation, and **why a business manager cares about it**:

| # | Feature Name | Formula / Derivation Logic | Data Type | Business Meaning & Why a Manager Cares |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **`Revenue`** *(plus `Gross_Revenue` & `Cancelled_Revenue`)* | $\text{Revenue} = \text{Quantity} \times \text{UnitPrice}$<br>• `Gross_Revenue`: $\text{Revenue}$ if `Completed` else $0$<br>• `Cancelled_Revenue`: $|\text{Revenue}|$ if `Cancelled` else $0$ | `Float (GBP £)` | **Primary Financial Metric:** Measures line-item monetary value. Separating Gross, Cancelled, and Net components allows Finance and Sales to sum net realized sales or audit cancellation losses in a single step. |
| **2** | **`Year`** | $\text{YEAR}(\text{InvoiceDate}) \in \{2009, 2010, 2011\}$ | `Integer` | **Annual Strategic Pacing:** Enables Year-over-Year (YoY) comparisons and annual executive filtering on Power BI Page 1 & Page 2. |
| **3** | **`Month`** *(plus `MonthName` & `YearMonth`)* | • `Month`: $1 \dots 12$<br>• `MonthName`: `'Jan' \dots 'Dec'`<br>• `YearMonth`: `'2009-12' \dots '2011-12'` | `Int / String` | **Monthly Growth & Seasonality Tracking:** Powers Month-over-Month (MoM) revenue growth calculations (`FR-005`) and identifies pre-Christmas peak stocking months (September–November). |
| **4** | **`Quarter`** *(plus `QuarterLabel` & `YearQuarter`)* | • `Quarter`: $\lceil \text{Month} / 3 \rceil \in \{1, 2, 3, 4\}$<br>• `QuarterLabel`: `'Q1' \dots 'Q4'`<br>• `YearQuarter`: `'2010-Q1' \dots '2011-Q4'` | `Int / String` | **Medium-Term Commercial Trajectory:** Smooths out weekly noise so the Business Owner and Sales Manager can evaluate Quarter-over-Quarter (QoQ) growth (`BP-SAL-03`). |
| **5** | **`Week`** | ISO Week of Year ($1 \dots 52$) extracted via `InvoiceDate.dt.isocalendar().week` | `Integer` | **Operational & Promotional Pacing:** Tracks weekly warehouse order throughput and weekly promotional campaign spikes. |
| **6** | **`Day`** *(plus `InvoiceDateKey`)* | • `Day`: Day of Month ($1 \dots 31$)<br>• `InvoiceDateKey`: `'YYYY-MM-DD'` | `Int / String` | **Daily Granularity & Star Schema Join Key:** `InvoiceDateKey` serves as the Foreign Key joining `FactSales` to `DimDate` in MySQL and Power BI; `Day` identifies beginning-of-month vs. end-of-month billing surges. |
| **7** | **`DayOfWeek`** *(plus `DayName` & `IsWeekend`)* | • `DayOfWeek`: $1 (\text{Monday}) \dots 7 (\text{Sunday})$<br>• `DayName`: `'Monday' \dots 'Sunday'`<br>• `IsWeekend`: $1$ if Sat/Sun else $0$ | `Int / String` | **Warehouse Staffing & Shift Planning:** Reveals which days of the week carry the heaviest order load (e.g., **Thursday is #1 with £3.91M**, while **Saturday has almost zero invoicing**). |
| **8** | **`Hour`** *(plus `TimeOfDaySlot`)* | • `Hour`: $0 \dots 23$ (observed $6 \dots 21$)<br>• `TimeOfDaySlot`: `Morning (06-11)`, `Afternoon (12-16)`, `Evening (17-21)` | `Int / String` | **Intraday Fulfillment & Server Scheduling:** Shows when B2B/B2C buyers place orders during the day (peaking between **10:00 AM and 3:59 PM**, with **12:00 PM Noon** as the single busiest hour at **£2.74M**). |
| **9** | **`InvoiceStatus`** | • `'Completed'`: Valid sale ($\text{Qty}>0, \text{Price}>0$)<br>• `'Cancelled'`: `'C'`-prefixed return<br>• `'Inventory_Adjustment'` / `'Accounting_Adjustment'` (in Layer 2) | `String` | **Order Fulfillment & Return Isolation:** Separates positive sales from cancelled credit notes (`BR-02`), enabling accurate Cancellation Rate % KPIs and return defect alerts. |
| **10** | **`CustomerType`** & **`CustomerLoyaltyType`** | • `CustomerType`: `'Registered'` ($\text{ID}>0$) vs `'Guest'` ($\text{ID}=0$)<br>• `CustomerLoyaltyType`: `'Repeat'` ($\ge 2$ completed orders), `'One-Time'` ($1$ order), `'Guest'`, or `'Return-Only'` | `String` | **Customer Retention & Two-Tier Governance:** Enforces `BR-05` and `BR-09`, proving that **`4,234` Repeat Customers generate £15.82M (83.57%) of company Net Merchandise Revenue**. |

---

## 3. Empirical Feature Distributions (Calculated from the 1,021,254 Commercial Rows)

### 3.1 Annual Performance Breakdown (`Year` & `Revenue`)
| Year | Commercial Rows | Unique Invoices | Gross Merchandise Revenue (£) | Cancelled Merchandise Revenue (£) | Net Merchandise Revenue (£) | Cancellation Loss % of Gross |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **2009** *(Dec only)* | 44,302 | 2,045 | £797,901.16 | £19,558.08 | **£778,343.08** | 2.45% |
| **2010** *(Full Year)* | 487,262 | 23,532 | £9,374,379.50 | £238,514.59 | **£9,135,864.91** | 2.54% |
| **2011** *(Jan–Dec 9)* | 489,690 | 21,344 | £9,471,580.96 | £458,353.30 | **£9,013,227.66** | **4.84%** |
| **Total** | **1,021,254** | **46,921** | **£19,643,861.62** | **£716,425.97** | **£18,927,435.65** | **3.65%** |

> **Key Business Analyst Insight:** Notice that Gross Merchandise Revenue actually grew in 2011 (`£9.47M` even without the final 3 weeks of December, vs `£9.37M` in all of 2010), **but Cancelled Merchandise Revenue nearly doubled from `£238.5k` (2.54%) in 2010 to `£458.4k` (4.84%) in 2011**, dragging 2011 Net Revenue down! This is a prime finding for our Executive Report and Cancellation Alert System.

---

### 3.2 Quarterly Performance Breakdown (`YearQuarter`)
| Year-Quarter | Transaction Rows | Unique Invoices | Net Merchandise Revenue (£) | Seasonal Pattern |
| :---: | ---: | ---: | ---: | :--- |
| **2009-Q4** *(Dec 2009)* | 44,302 | 2,045 | £778,343.08 | Single-month holiday partial quarter |
| **2010-Q1** | 99,535 | 4,696 | £1,882,268.15 | Post-holiday Q1 baseline |
| **2010-Q2** | 106,352 | 5,499 | £1,912,861.14 | Steady spring/summer growth (+1.63% QoQ) |
| **2010-Q3** | 106,289 | 5,573 | £2,119,058.41 | Early autumn wholesale stocking (+10.78% QoQ) |
| **2010-Q4** | 175,086 | 7,764 | **£3,221,677.21** | **Peak Q4 holiday surge (+52.03% QoQ)** |
| **2011-Q1** | 97,675 | 4,333 | £1,757,648.75 | Post-holiday seasonal reset (-45.44% QoQ) |
| **2011-Q2** | 101,741 | 5,214 | £1,936,911.84 | Spring recovery (+10.20% QoQ; +1.26% YoY vs 2010-Q2) |
| **2011-Q3** | 123,008 | 5,384 | £2,389,441.75 | Strong Q3 wholesale growth (+23.36% QoQ; **+12.76% YoY** vs 2010-Q3) |
| **2011-Q4** *(to Dec 9)* | 167,266 | 6,413 | **£2,929,225.32** | Strong Q4 peak (+22.59% QoQ; truncated on Dec 9, 2011) |

---

### 3.3 Day-of-Week Operational Distribution (`DayOfWeek` & `DayName`)
| DayOfWeek | DayName | Transaction Rows | Unique Invoices | Net Merchandise Revenue (£) | % of Weekly Net Revenue |
| :---: | :--- | ---: | ---: | ---: | ---: |
| **1** | **Monday** | 181,504 | 7,394 | £3,316,715.84 | 17.52% |
| **2** | **Tuesday** | 189,380 | 8,743 | £3,694,296.51 | 19.52% |
| **3** | **Wednesday** | 175,429 | 8,436 | £3,301,275.30 | 17.44% |
| **4** | **Thursday** | **193,939** | **9,984** | **£3,905,502.39** | **20.63% (Peak Day)** |
| **5** | **Friday** | 147,925 | 7,110 | £2,932,095.02 | 15.49% |
| **6** | **Saturday** | 400 | 30 | £9,803.05 | 0.05% (Warehouse Closed) |
| **7** | **Sunday** | 132,677 | 5,224 | £1,767,747.54 | 9.34% |

---

### 3.4 Customer Loyalty Distribution (`CustomerType` & `CustomerLoyaltyType`)
| CustomerType | CustomerLoyaltyType | Unique Registered Customers | Transaction Rows | Unique Invoices | Gross Revenue (£) | Cancelled Revenue (£) | Net Revenue (£) | % Share of Total Net Revenue |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Registered** | **`Repeat` ($\ge 2$ orders)** | **4,234** | 758,560 | 41,997 | £16,512,582.75 | £695,175.13 | **£15,817,407.62** | **83.57%** |
| **Registered** | **`One-Time` ($1$ order)** | **1,618** | 35,518 | 1,854 | £555,999.97 | £13,372.17 | **£542,627.80** | **2.87%** |
| **Registered** | **`Return-Only`** | **23** | 87 | 25 | £0.00 | £1,406.13 | **-£1,406.13** | -0.01% |
| **Guest** | **`Guest` (`ID = 0`)** | *Unregistered* | 227,089 | 3,045 | £2,575,278.90 | £6,472.54 | **£2,568,806.36** | **13.57%** |
| **TOTAL** | — | **5,875** *(5,852 active buyers)* | **1,021,254** | **46,921** | **£19,643,861.62** | **£716,425.97** | **£18,927,435.65** | **100.00%** |
