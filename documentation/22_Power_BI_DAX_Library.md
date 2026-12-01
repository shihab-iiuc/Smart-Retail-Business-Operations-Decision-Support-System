# Phase 22: Power BI DAX Measure Library & Plain-English Reference Guide

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**DAX Source File:** [powerbi/DAX_Measures.dax](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/DAX_Measures.dax)  
**Machine-Readable Catalog:** [data/processed/dax_measures_catalog.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/dax_measures_catalog.csv)  
**Verification Report:** [data/processed/dax_measures_verification.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/dax_measures_verification.json)  
**Target Star Schema:** `FactSales`, `DimDate`, `DimCustomer`, `DimProduct`, `DimCountry`, `_Measures`  
**Phase Status:** Completed & Verified (`25` DAX Measures Verified with `0.00` Variance)  

---

## 1. Executive Summary & How DAX Works in Simple Language

**DAX (`Data Analysis Expressions`)** is the formula language of Microsoft Power BI. Unlike Excel cell formulas (which reference grid coordinates like `=G19-H19`), **DAX measures operate dynamically on entire columns and tables inside the user's active "Filter Context"** (whatever combination of `Year`, `Month`, `Country`, `RFM Segment`, or `Product Quadrant` the user has clicked on the dashboard).

### 1.1 The 6 Core DAX Building Blocks Used in `SROB-DSS` (Beginner-Friendly Dictionary)
| DAX Function | Simple Plain-English Meaning | Why We Use It in `SROB-DSS` |
| :--- | :--- | :--- |
| **`CALCULATE( <Expression>, <Filter1>, ... )`** | *"The `WHERE` clause of DAX."* It evaluates a calculation (like `SUM` or `DISTINCTCOUNT`) after applying, modifying, or overriding specific filters. | Allows us to filter `FactSales` to physical merchandise (`FactSales[IsMerchandise] = 1`) or completed orders (`FactSales[InvoiceStatus] = "Completed"`) inside a measure. |
| **`DIVIDE( <Numerator>, <Denominator>, 0 )`** | *"Safe division."* Divides the top number by the bottom number, and automatically returns `0` (or `BLANK()`) if the bottom number is zero. | Prevents ugly `Infinity` or `NaN` errors on KPI cards when a user filters to a Saturday or a return-only SKU with `0` completed orders. |
| **`DISTINCTCOUNT( <Column> )`** | *"Count unique items only once."* Counts how many distinct IDs appear in a column. | Essential for `Total Orders` (`DISTINCTCOUNT(FactSales[InvoiceNo])`) because one order invoice has an average of `25.4` product rows in `FactSales`! |
| **`DATEADD( DimDate[Date], -1, MONTH )`** | *"Time-machine shift."* Moves the calendar filter window backward (or forward) by 1 Month, 1 Quarter, or 1 Year along our continuous `DimDate` table. | Powers `[Previous Month Revenue]`, `[Previous Quarter Revenue]`, and `[Revenue Growth %]`. |
| **`ALL( <Table> )`** | *"Ignore slicers on this table."* Temporarily removes user filters from a dimension table so we can calculate the grand total denominator. | Powers `[% of Global Net Revenue]` so when a user looks at Germany (`£374,573.51`), DAX divides by all 43 countries (`£18,927,435.65`) to return `1.98%`. |
| **`VAR ... RETURN`** | *"Step-by-step variables."* Stores intermediate numbers in named variables before returning the final answer. | Makes complex DAX formulas easy to read, easy to debug, and up to `2x` faster because Power BI evaluates each variable only once. |

---

## 2. Deep-Dive Explanation of the 9 Mandatory Core DAX Measures

Below is the step-by-step, beginner-friendly breakdown of every required DAX measure from the project specification, showing its exact code, line-by-line plain-English translation, and verified empirical output.

---

### 2.1 `Total Revenue` (`DAX-01` — Verified Output: `£18,927,435.65`)
```dax
Total Revenue = 
CALCULATE(
    SUM( FactSales[NetRevenue] ),
    FactSales[IsMerchandise] = 1,
    FactSales[AnalyticsScope] IN { "Sales", "Returns" }
)
```
- **What it means in simple language:**
  1. `SUM( FactSales[NetRevenue] )` adds up the signed `NetRevenue` column (`Quantity × UnitPrice`), where completed sales are positive (`+£19,643,861.62`) and `'C'` cancelled returns are negative (`-£716,425.97`).
  2. `FactSales[IsMerchandise] = 1` enforces Business Rule `BR-04`, keeping only physical retail merchandise (`1,021,254` rows) and excluding non-merchandise postage/fees (`POST`, `DOT`, `AMAZONFEE`, `M`, `B`).
  3. `FactSales[AnalyticsScope] IN { "Sales", "Returns" }` ensures unpriced warehouse inventory adjustments (`Operations`) and accounting write-offs (`Finance`) are excluded.
- **Why companion measures `[Gross Merchandise Revenue]` (`£19,643,861.62`) and `[Cancelled Revenue]` (`£716,425.97`) also exist:** Having all three lets management see Gross Demand (`£19.64M`), Return Leakage (`-£716.4k`), and Net Realized Revenue (`£18.93M`) side by side!

---

### 2.2 `Total Orders` (`DAX-08` — Verified Output: `39,516`)
```dax
Total Orders = 
CALCULATE(
    DISTINCTCOUNT( FactSales[InvoiceNo] ),
    FactSales[IsMerchandise] = 1,
    FactSales[InvoiceStatus] = "Completed"
)
```
- **What it means in simple language:**
  1. In `FactSales`, a single customer checkout basket containing 25 different products is stored as 25 rows sharing the same `InvoiceNo`.
  2. If you used `COUNTROWS(FactSales)`, you would count `1,003,340` line items instead of orders!
  3. `DISTINCTCOUNT( FactSales[InvoiceNo] )` counts each unique invoice number **once**, filtered to physical merchandise (`IsMerchandise = 1`) and completed purchases (`InvoiceStatus = "Completed"`), returning exactly **`39,516` completed orders**.

---

### 2.3 `Total Customers` (`DAX-19` — Verified Output: `5,852`)
```dax
Total Customers = 
CALCULATE(
    DISTINCTCOUNT( FactSales[CustomerID] ),
    FactSales[IsMerchandise] = 1,
    FactSales[InvoiceStatus] = "Completed",
    FactSales[CustomerID] > 0
)
```
- **What it means in simple language:**
  1. Counts unique registered buyers (`DISTINCTCOUNT(FactSales[CustomerID])`) who placed at least one completed physical merchandise order.
  2. Why `FactSales[CustomerID] > 0`? Remember our **Two-Tier Guest Rule (`BR-05`)**: all `2,922` unregistered guest orders share the surrogate key `CustomerID = 0` (`-1` is internal adjustments). Filtering `CustomerID > 0` counts only real, identifiable registered accounts (**`5,852` active registered customers**).

---

### 2.4 `Average Order Value` (`DAX-04` — Verified Output: `£497.11` Gross | `DAX-05`: `£478.98` Net)
```dax
Average Order Value = 
DIVIDE(
    [Gross Merchandise Revenue],
    [Total Orders],
    0
)
```
- **What it means in simple language:**
  1. Reuses our existing measures (**measure branching**): divides `[Gross Merchandise Revenue]` (`£19,643,861.62`) by `[Total Orders]` (`39,516`) to return **`£497.11`**.
  2. Using `DIVIDE(..., ..., 0)` guarantees that if a user filters to a period with `0` completed orders, the card displays `£0.00` instead of a division-by-zero error.
  3. We also provide `[Net Realized AOV] = DIVIDE([Total Revenue], [Total Orders], 0)` (**`£478.98`**), which shows average order value after deducting returns.

---

### 2.5 `Previous Month Revenue` (`DAX-13` — Verified Output: `£1,061,701.22` when viewing `Nov 2011`)
```dax
Previous Month Revenue = 
CALCULATE(
    [Total Revenue],
    DATEADD( DimDate[Date], -1, MONTH )
)
```
- **What it means in simple language:**
  1. When a chart or table row is evaluating **November 2011 (`2011-11`, `£1,427,124.54`)**, `DATEADD( DimDate[Date], -1, MONTH )` shifts the date filter window back by 1 calendar month to **October 2011 (`2011-10`)**.
  2. `CALCULATE` then evaluates `[Total Revenue]` inside October 2011, returning **`£1,061,701.22`**.
  3. *Why `DimDate` was mandatory in Phase 20:* `DATEADD` only works reliably when `DimDate[Date]` has all 365 continuous days per year with zero missing dates.

---

### 2.6 `Revenue Growth %` (`DAX-14` — Verified Output: `+34.42%` MoM in `Nov 2011` | `DAX-18`: `+5.58%` YoY)
```dax
Revenue Growth % = 
VAR CurrentMonthRev = [Total Revenue]
VAR PrevMonthRev = [Previous Month Revenue]
RETURN
    IF(
        NOT ISBLANK( PrevMonthRev ) && PrevMonthRev > 0,
        DIVIDE( CurrentMonthRev - PrevMonthRev, PrevMonthRev ),
        BLANK()
    )
```
- **What it means in simple language:**
  1. `VAR CurrentMonthRev = [Total Revenue]` stores the current month's net revenue (e.g., `Nov 2011 = £1,427,124.54`).
  2. `VAR PrevMonthRev = [Previous Month Revenue]` stores last month's net revenue (e.g., `Oct 2011 = £1,061,701.22`).
  3. The `IF` check ensures that for the very first month of our dataset (`Dec 2009`, where `Nov 2009` does not exist), the measure cleanly returns `BLANK()` instead of `-100%` or `0%`.
  4. Otherwise, it computes `(£1,427,124.54 - £1,061,701.22) / £1,061,701.22` = **`+34.42%` Month-over-Month growth**!
  5. Companion measures `[QoQ Revenue Growth %]` (`DAX-16`, e.g. `2011-Q4 = +22.59%`) and `[YoY Revenue Growth %]` (`DAX-18`, e.g. `Nov 2011 vs Nov 2010 = +5.58%`) apply the exact same pattern across Quarters and Years.

---

### 2.7 `Customer Count` (`DAX-20` — Verified Output: `5,875` Commercial | `5,832` in RFM Visuals)
```dax
Customer Count = 
CALCULATE(
    DISTINCTCOUNT( FactSales[CustomerID] ),
    FactSales[IsMerchandise] = 1,
    FactSales[AnalyticsScope] IN { "Sales", "Returns" },
    FactSales[CustomerID] > 0
)
```
- **What it means in simple language:**
  1. Counts all distinct registered customer IDs (`CustomerID > 0`) active in the commercial merchandise layer (`Sales` or `Returns`) within the current visual filter context.
  2. Across the entire commercial ledger, `[Customer Count]` returns **`5,875`** (`5,852` buyers with completed orders + `23` return-only accounts). When placed on Visual 3A (Page 3 RFM Segmentation chart filtered to the 6 scored RFM segments), it dynamically returns the exact segment headcounts (`1,327` VIP, `1,157` Loyal, `476` At Risk, `165` New, `724` Potential Loyal, `1,983` Lost = **`5,832` scored buyers**).

---

### 2.8 `Repeat Customer %` (`DAX-21` — Verified Output: `72.35%`)
```dax
Repeat Customer % = 
VAR TotalActiveRegCustomers = [Total Customers]
VAR RepeatRegCustomers =
    CALCULATE(
        DISTINCTCOUNT( FactSales[CustomerID] ),
        FactSales[IsMerchandise] = 1,
        FactSales[InvoiceStatus] = "Completed",
        FactSales[CustomerID] > 0,
        DimCustomer[CustomerLoyaltyType] = "Repeat"
    )
RETURN
    DIVIDE( RepeatRegCustomers, TotalActiveRegCustomers, 0 )
```
- **What it means in simple language:**
  1. `TotalActiveRegCustomers` fetches `[Total Customers]` (**`5,852`** registered buyers with $\ge 1$ completed order).
  2. `RepeatRegCustomers` counts how many of those active registered buyers have `DimCustomer[CustomerLoyaltyType] = "Repeat"` ($\ge 2$ completed orders = **`4,234`** buyers).
  3. `DIVIDE( 4234, 5852, 0 )` returns **`0.7235` (`72.35%`)**.

---

### 2.9 `Cancellation Rate` (`DAX-24` — Verified Output: `3.65%` Revenue Loss | `DAX-25`: `15.78%` Invoice Rate)
```dax
Cancellation Rate = 
DIVIDE(
    [Cancelled Revenue],
    [Gross Merchandise Revenue],
    0
)
```
- **What it means in simple language:**
  1. Divides `[Cancelled Revenue]` (`£716,425.97`) by `[Gross Merchandise Revenue]` (`£19,643,861.62`) to return **`3.65%`**—the exact percentage of gross invoiced merchandise value lost to customer cancellations and returns.
  2. We also provide `[Invoice Cancellation Rate %] = DIVIDE([Cancelled Orders], [Total Commercial Invoices], 0)` (`7,405 / 46,921` = **`15.78%`**) so operations managers can track how many credit documents are processed relative to total commercial invoices.

---

## 3. Master Catalog of All 25 Verified DAX Measures

| ID | Measure Name | Display Folder | Format | Verified Empirical Output | Plain-English Summary |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`DAX-01`** | **`Total Revenue`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£18,927,435.65`** | Net realized physical merchandise revenue (`Gross - Cancelled`). |
| **`DAX-02`** | **`Gross Merchandise Revenue`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£19,643,861.62`** | Completed physical merchandise sales before returns. |
| **`DAX-03`** | **`Cancelled Revenue`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£716,425.97`** | Positive pound magnitude of `'C'` cancelled merchandise returns. |
| **`DAX-04`** | **`Average Order Value`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£497.11`** | Gross Merchandise Revenue (`£19.64M`) $\div$ Total Orders (`39,516`). |
| **`DAX-05`** | **`Net Realized AOV`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£478.98`** | Total Net Revenue (`£18.93M`) $\div$ Total Orders (`39,516`). |
| **`DAX-06`** | **`Average Selling Price (ASP)`** | `01. Revenue & Basket Economics` | `£#,##0.00` | **`£1.76`** | Gross Merchandise Revenue (`£19.64M`) $\div$ Gross Units (`11.19M`). |
| **`DAX-07`** | **`% of Global Net Revenue`** | `01. Revenue & Basket Economics` | `0.00%` | **`100.00%`** (`UK = 85.43%`) | Entity share of total company Net Revenue via `ALL()`. |
| **`DAX-08`** | **`Total Orders`** | `02. Orders & Unit Volume` | `#,##0` | **`39,516`** | `DISTINCTCOUNT(InvoiceNo)` for completed merchandise orders. |
| **`DAX-09`** | **`Cancelled Orders`** | `02. Orders & Unit Volume` | `#,##0` | **`7,405`** | `DISTINCTCOUNT(InvoiceNo)` for `'C'` cancelled merchandise invoices. |
| **`DAX-10`** | **`Total Commercial Invoices`** | `02. Orders & Unit Volume` | `#,##0` | **`46,921`** | Total commercial invoices (`39,516` Completed $+$ `7,405` Cancelled). |
| **`DAX-11`** | **`Gross Units Sold`** | `02. Orders & Unit Volume` | `#,##0` | **`11,188,044`** | Total physical units shipped on completed orders. |
| **`DAX-12`** | **`Net Units Sold`** | `02. Orders & Unit Volume` | `#,##0` | **`10,720,305`** | Net physical units retained after subtracting `467,739` returned units. |
| **`DAX-13`** | **`Previous Month Revenue`** | `03. Time Intelligence & Growth` | `£#,##0.00` | **`£1,061,701.22`** *(in Nov 2011)* | Prior month Net Revenue via `DATEADD(DimDate[Date], -1, MONTH)`. |
| **`DAX-14`** | **`Revenue Growth %`** | `03. Time Intelligence & Growth` | `+0.00%;-0.00%` | **`+34.42%` MoM** *(Nov 2011)* | Month-over-Month (`MoM`) percentage Net Revenue change. |
| **`DAX-15`** | **`Previous Quarter Revenue`** | `03. Time Intelligence & Growth` | `£#,##0.00` | **`£2,389,441.75`** *(in 2011-Q4)* | Prior quarter Net Revenue via `DATEADD(DimDate[Date], -1, QUARTER)`. |
| **`DAX-16`** | **`QoQ Revenue Growth %`** | `03. Time Intelligence & Growth` | `+0.00%;-0.00%` | **`+22.59%` QoQ** *(2011-Q4)* | Quarter-over-Quarter (`QoQ`) percentage Net Revenue change. |
| **`DAX-17`** | **`Previous Year Revenue`** | `03. Time Intelligence & Growth` | `£#,##0.00` | **`£1,351,636.68`** *(in Nov 2011)* | Prior year Net Revenue via `SAMEPERIODLASTYEAR(DimDate[Date])`. |
| **`DAX-18`** | **`YoY Revenue Growth %`** | `03. Time Intelligence & Growth` | `+0.00%;-0.00%` | **`+5.58%` YoY** *(Nov 2011)* | Year-over-Year (`YoY`) percentage Net Revenue change. |
| **`DAX-19`** | **`Total Customers`** | `04. Customers, Loyalty & RFM` | `#,##0` | **`5,852`** | Active registered buyers (`CustomerID > 0`) with $\ge 1$ completed order. |
| **`DAX-20`** | **`Customer Count`** | `04. Customers, Loyalty & RFM` | `#,##0` | **`5,875`** (`5,832` in RFM) | Registered customers active in Sales or Returns in current context. |
| **`DAX-21`** | **`Repeat Customer %`** | `04. Customers, Loyalty & RFM` | `0.00%` | **`72.35%`** (`4,234 / 5,852`) | Share of active registered buyers with $\ge 2$ completed orders. |
| **`DAX-22`** | **`Average Revenue per Customer`** | `04. Customers, Loyalty & RFM` | `£#,##0.00` | **`£2,795.39` Net** (`£2,916.71` Gross) | Registered Net Revenue (`£16,358,629.29`) $\div$ Active Buyers (`5,852`). |
| **`DAX-23`** | **`Guest Revenue Share %`** | `04. Customers, Loyalty & RFM` | `0.00%` | **`13.57%`** (`£2,568,806.36`) | Share of company Net Revenue from Guest checkouts (`CustomerID = 0`). |
| **`DAX-24`** | **`Cancellation Rate`** | `05. Cancellations & Operations` | `0.00%` | **`3.65%`** (`£716.4k / £19.64M`) | Financial cancellation loss rate (`Cancelled Revenue / Gross Revenue`). |
| **`DAX-25`** | **`Invoice Cancellation Rate %`** | `05. Cancellations & Operations` | `0.00%` | **`15.78%`** (`7,405 / 46,921`) | Operational invoice cancellation rate (`Cancelled Orders / Total Invoices`). |
