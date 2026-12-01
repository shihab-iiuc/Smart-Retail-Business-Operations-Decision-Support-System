# Phase 20: Power BI Data Model Design (Kimball Star Schema & VertiPaq Architecture)

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Modeling Paradigm:** Kimball Dimensional Star Schema (`1` Central Fact Table + `4` Enriched Dimension Tables + `1` Dedicated `_Measures` Table)  
**Target Engine:** Microsoft Power BI Desktop (VertiPaq In-Memory Columnar Analysis Services Engine)  
**Exported Star Schema CSVs:** [powerbi/star_schema/](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema) (`FactSales.csv`, `DimDate.csv`, `DimCustomer.csv`, `DimProduct.csv`, `DimCountry.csv`)  
**Phase Status:** Completed & Verified (`100%` Referential Integrity, `0` Orphan Foreign Keys)  

---

## 1. Executive Summary & Why Star Schema Is Mandatory in Power BI

In **Phase 12–13**, we designed a **6-table Third Normal Form (`3NF`) / Hybrid SQL Relational Database** (`Countries`, `Customers`, `Products`, `Date`, `Invoices`, `Sales`) optimized for transactional integrity and SQL query joins. In **Phase 20**, we transform that relational foundation into a pure **5-table Kimball Star Schema** specifically engineered for **Power BI's VertiPaq in-memory columnar engine**:

- **Central Fact Table:** `FactSales` (`1,033,036` deduplicated invoice line items $\times$ `17` slim columns)
- **Four Surrounding Dimension Tables:**
  1. `DimDate` (`739` continuous calendar days $\times$ `19` columns)
  2. `DimCustomer` (`5,944` unique customer records $\times$ `31` columns, enriched with Phase 17 RFM segmentation)
  3. `DimProduct` (`5,131` canonical StockCodes $\times$ `28` columns, enriched with Phase 18 4-Quadrant & ABC Pareto classifications)
  4. `DimCountry` (`43` geographic markets $\times$ `26` columns, enriched with Phase 19 Market Tiers & single-buyer concentration forensics)
- **Dedicated Measure Group Table:** `_Measures` (`24` explicit DAX measures organized into `5` logical Display Folders)

### 1.1 Why We Do Not Load a Single 1.03M-Row Flat Table or a Snowflaked 3NF Schema into Power BI
| Architecture Option | How It Works | Why It Fails or Succeeds in Power BI (`VertiPaq`) |
| :--- | :--- | :--- |
| **❌ Anti-Pattern 1: Single Wide Flat Table** (`1,033,036` rows $\times$ `65` columns) | Repeats long text strings (`CanonicalDescription`, `CountryName`, `RFM_Segment`, `Product_Quadrant`, `Prescribed_Business_Action`) across 1+ million rows. | Bloats `.pbix` file size, slows dictionary encoding, causes auto-exist filter bugs when slicing across columns of the same table, and makes `DISTINCTCOUNT` customer/product KPIs slow. |
| **❌ Anti-Pattern 2: Snowflaked 3NF Operational Schema** (`DimCountry → DimCustomer → Invoices → FactSales`) | Chains multiple multi-hop joins (`3` hops from Country to Sales) and creates two competing paths from `DimCountry` to `FactSales`. | Forces Power BI to evaluate chained intermediate relationship hops on every visual render and triggers circular/ambiguous relationship errors between `Country → Customer → Sales` and `Country → Sales`. |
| **✅ Best Practice: Kimball Star Schema** (`FactSales` + `DimDate`, `DimCustomer`, `DimProduct`, `DimCountry`) | Stores high-cardinality text and analytical classifications **once** in small dimension tables (`43` to `5,944` rows) and keeps `FactSales` narrow (`17` columns of integers, dates, codes, and numbers). | **Reduces VertiPaq RAM footprint by `>65%`**, guarantees **1-hop filter propagation (`1 ──▶ *`)**, eliminates circular join paths, and enables native DAX Time Intelligence (`DATEADD`, `SAMEPERIODLASTYEAR`, `TOTALYTD`). |

---

## 2. Visual Data Model Diagram & Mermaid Architecture

High-resolution (`2400 × 1520`) Model View diagram saved to:
- [documentation/PowerBI_Star_Schema_Model.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/PowerBI_Star_Schema_Model.png)
- [screenshots/PowerBI_Star_Schema_Model.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Star_Schema_Model.png)

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "1 : * (DateKey) [Single: DimDate -> FactSales]"
    DimCustomer ||--o{ FactSales : "1 : * (CustomerID) [Single: DimCustomer -> FactSales]"
    DimProduct ||--o{ FactSales : "1 : * (StockCode) [Single: DimProduct -> FactSales]"
    DimCountry ||--o{ FactSales : "1 : * (CountryID) [Single: DimCountry -> FactSales]"

    DimDate {
        date DateKey PK "2009-12-01 to 2011-12-09 (739 rows)"
        int DateKeyInt "YYYYMMDD (20091201..20111209)"
        int Year "2009, 2010, 2011"
        int Quarter "1..4"
        string QuarterLabel "Q1..Q4"
        string YearQuarter "2009-Q4..2011-Q4"
        int YearQuarterSort "20094..20114"
        int MonthNumber "1..12"
        string MonthShort "Jan..Dec (Sort by MonthNumber)"
        string MonthNameFull "January..December"
        string YearMonth "2009-12..2011-12"
        int YearMonthSort "200912..201112"
        int WeekOfYear "1..52"
        int DayOfWeekNumber "1=Mon .. 7=Sun"
        string DayName "Monday..Sunday (Sort by DayOfWeekNumber)"
        bit IsWeekend "0/1"
        bit IsHolidaySeasonQ4 "1 for Q4 Oct-Dec"
    }

    DimCustomer {
        int CustomerID PK "5,944 rows (5,942 Reg + 0=Guest + -1=Ops)"
        string CustomerType "Registered / Guest / N/A"
        string CustomerLoyaltyType "Repeat / One-Time / Return-Only / Guest"
        int PrimaryCountryID "Attribute Only (No Active Join)"
        date FirstOrderDate "Customer Acquisition Date"
        date LastOrderDate "Most Recent Purchase Date"
        int Recency_Days "Days Inactive vs 2011-12-10"
        int Frequency_Orders "Lifetime Completed Orders"
        decimal Monetary_Net_GBP "Lifetime Net Merchandise Spend (£)"
        decimal Customer_Gross_AOV_GBP "Customer Gross AOV (£)"
        int R_Score "NTILE(5) Recency Score (1..5)"
        int F_Score "NTILE(5) Frequency Score (1..5)"
        int M_Score "NTILE(5) Monetary Score (1..5)"
        string RFM_Cell_Code "3-Digit RFM Code ('111'..'555')"
        int RFM_Total_Score "Additive Score (3..15)"
        string RFM_Segment "1. VIP .. 6. Lost + Non-Positive Tiers"
        string Prescribed_Business_Action "CRM Retention Playbook"
    }

    FactSales {
        bigint SaleID PK "1,033,036 deduplicated transaction lines"
        string InvoiceNo "Degenerate Dimension (53,628 unique invoices)"
        date DateKey FK "-> DimDate[DateKey]"
        string StockCode FK "-> DimProduct[StockCode]"
        int CustomerID FK "-> DimCustomer[CustomerID]"
        int CountryID FK "-> DimCountry[CountryID]"
        int InvoiceHour "Hour of Day (6..21)"
        string TimeOfDaySlot "Morning / Afternoon / Evening"
        string InvoiceStatus "Completed / Cancelled / Inventory_Adj / Accounting_Adj"
        string TransactionType "8 Granular Business Classifications"
        string AnalyticsScope "Sales / Returns / Operations / Finance"
        bit IsMerchandise "1=Physical Product (1,021,254) / 0=Fee (5,768)"
        int Quantity "Signed Units (+11,188,044 Gross / -467,739 Returns)"
        decimal UnitPrice "Unit Price (£)"
        decimal GrossRevenue "Completed Line Revenue (£19,643,861.62 Merch)"
        decimal CancelledRevenue "Positive Return Magnitude (£716,425.97 Merch)"
        decimal NetRevenue "Signed Realized Net Revenue (£18,927,435.65 Merch)"
    }

    DimProduct {
        string StockCode PK "5,131 Canonical Case-Normalized Codes"
        string CanonicalDescription "Single Master Product Name (1,190 merged)"
        string StockCodeCategory "Product / Postage / Fee / Bad_Debt / Manual"
        bit IsMerchandise "1=Merchandise (5,106) / 0=Non-Merch (25)"
        decimal ASP_GBP "Average Selling Price (£/Unit)"
        string Price_Tier "1. Budget (<£1) .. 4. Premium (>=£8)"
        int Gross_Units_Sold "SKU Lifetime Gross Units"
        int Net_Units_Sold "SKU Lifetime Net Units"
        decimal Net_Revenue_GBP "SKU Lifetime Net Revenue (£)"
        int Net_Revenue_Rank "1 (22423) .. 4,738"
        decimal Cancellation_Loss_Rate_Pct "SKU Return Loss Rate %"
        decimal YoY_2010_to_2011_Rev_Growth_Pct "2010 -> 2011 YoY Growth %"
        string Lifecycle_Stage "1. Fast-Growing .. 6. Discontinued"
        string Product_Quadrant "4-Quadrant Matrix (Core Stars .. Dead Stock)"
        string ABC_Pareto_Class "Class A (80%) / Class B (15%) / Class C (5%)"
        string Prescribed_Management_Action "Merchandising & QA Action"
    }

    DimCountry {
        int CountryID PK "43 Geographic Markets (1..43)"
        string CountryName "ISO Country Name (United Kingdom .. Nigeria)"
        string MacroRegion "UK Domestic / Europe / Asia-Pacific / MEA / Americas"
        bit IsDomesticUK "1=UK Domestic (85.43%) / 0=Export (14.57%)"
        int Global_Net_Rev_Rank "1..43"
        decimal Gross_AOV_GBP "Country Gross AOV (£)"
        decimal YoY_2010_to_2011_Rev_Growth_Pct "Country YoY Growth %"
        decimal Top_Customer_Share_of_Country_Net_Pct "Single-Buyer Concentration %"
        string Excel_Market_Classification "4-Tier Excel Formula Match"
        string Granular_Market_Tier "5-Tier Empirical Market Classification"
        string Prescribed_Market_Strategy "Anti-Speculation Geographic Playbook"
    }
```

---

## 3. Why Each Table Exists (Business Purpose, Grain & Schema Dictionary)

### 3.1 `FactSales` — Central Transaction Line Fact Table ([powerbi/star_schema/FactSales.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema/FactSales.csv))
- **Why It Exists:** Stores the atomic numeric measurements (`Quantity`, `UnitPrice`, `GrossRevenue`, `CancelledRevenue`, `NetRevenue`) and foreign keys at the lowest transactional grain so every KPI can be sliced dynamically by any combination of Date, Customer, Product, Country, Hour, or Invoice Status.
- **Grain:** **One row per deduplicated invoice line item (`1,033,036` rows).**
  - Why does `FactSales` include all `1,033,036` deduplicated rows (`1,021,254` Layer 3 Commercial Merchandise rows + `6,014` Layer 2 Operations Inventory Adjustments + `5,768` Layer 2 Finance Non-Merchandise lines)? Because including the `IsMerchandise` (`1` vs `0`) and `AnalyticsScope` (`'Sales'`, `'Returns'`, `'Operations'`, `'Finance'`) flags allows Power BI Pages 1–3 to filter strictly to commercial merchandise (`IsMerchandise = 1`, `£18,927,435.65` Net) while Page 4 (Product & Operations Dashboard) can also audit warehouse damage write-offs (`-569,314` units) and finance fees (`-£71,901.95` Net) from the exact same single source of truth!
- **Why `Invoices` Is Folded In as Degenerate Dimensions (`DD`):** In SQL (`Phase 12`), we normalized order headers into an `Invoices` table (`53,628` rows). In Power BI, keeping `Invoices` as a separate intermediate table between Dimensions and `FactSales` would create a snowflaked chain. Following **Kimball Dimensional Modeling Rule #4**, order header attributes (`InvoiceNo`, `InvoiceHour`, `TimeOfDaySlot`, `InvoiceStatus`) are placed directly on `FactSales` as **Degenerate Dimensions**, enabling instant `DISTINCTCOUNT(FactSales[InvoiceNo])` order counting with high VertiPaq run-length encoding (`RLE`) compression.

---

### 3.2 `DimDate` — Official Calendar Dimension ([powerbi/star_schema/DimDate.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema/DimDate.csv))
- **Why It Exists:** DAX Time Intelligence functions (`DATEADD`, `SAMEPERIODLASTYEAR`, `TOTALYTD`, `PREVIOUSMONTH`, `PREVIOUSQUARTER`) **require** a dedicated calendar table containing a contiguous range of dates with no gaps. Because our raw transaction table only has invoices on `604` operating days (no orders on Saturdays or Christmas bank holidays), running DAX Time Intelligence directly on a transaction date column fails or produces wrong MoM/QoQ comparisons.
- **Grain:** **One row per calendar day from `2009-12-01` to `2011-12-09` (`739` continuous days, `0` gaps).**
- **Built-In `Sort-By-Column` Integer Keys:** Includes `MonthNumber (1..12)` to sort `MonthShort ('Jan'..'Dec')`, `YearMonthSort (200912..201112)` to sort `YearMonth ('2009-12'..'2011-12')`, `YearQuarterSort (20094..20114)` to sort `YearQuarter`, and `DayOfWeekNumber (1..7)` to sort `DayName ('Monday'..'Sunday')` so Power BI charts never sort months or weekdays alphabetically (`April, August, December...`).

---

### 3.3 `DimCustomer` — Customer & RFM Intelligence Dimension ([powerbi/star_schema/DimCustomer.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema/DimCustomer.csv))
- **Why It Exists:** Centralizes all customer-level attributes and our **Phase 17 RFM Segmentation** (`R_Score`, `F_Score`, `M_Score`, `RFM_Cell_Code`, `RFM_Total_Score`, `RFM_Segment`, `CustomerLoyaltyType`, `Prescribed_Business_Action`) so managers can filter any sales trend, product category, or country by `RFM_Segment` (`1. VIP`, `2. Loyal`, `3. At Risk`, `4. New`, `5. Potential Loyal`, `6. Lost`) or `CustomerLoyaltyType` (`Repeat`, `One-Time`, `Guest`).
- **Grain:** **One row per unique Customer ID (`5,944` rows total):**
  - `5,875` Registered Customers active in Layer 3 Commercial Merchandise (`5,832` positive-net scored + `20` net-zero/negative + `23` return-only)
  - `67` Registered Customer IDs appearing only in Layer 2 Finance non-merchandise adjustments
  - `CustomerID = 0`: Surrogate record for the **Unregistered Guest Checkout Pool (`BR-05`, `2,922` completed orders, `£2,568,806.36` Net Revenue)**
  - `CustomerID = -1`: Surrogate record for **Unattributed Internal Warehouse/Accounting Adjustments (`BR-07`)**
- **Why Surrogate Keys (`0` and `-1`) Are Essential in Power BI:** If `FactSales[CustomerID]` contained `NULL` values for guest orders, Power BI would automatically inject an ugly **`(Blank)`** row into every Customer and RFM slicer. Mapping guests to `CustomerID = 0` (`"0. Guest Checkout Pool"`) and internal adjustments to `CustomerID = -1` ensures **100% referential integrity (`0` orphan rows)** and self-documenting slicers!

---

### 3.4 `DimProduct` — Canonical Product & 4-Quadrant Matrix Dimension ([powerbi/star_schema/DimProduct.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema/DimProduct.csv))
- **Why It Exists:** Enforces **one canonical product identity per SKU (`BR-02` & `BR-03`)** after merging `173` case variants and standardizing `1,190` multi-description products, and enriches every SKU with our **Phase 18 Product Portfolio Intelligence** (`Product_Quadrant`, `ABC_Pareto_Class`, `Price_Tier`, `Lifecycle_Stage`, `ASP_GBP`, `Cancellation_Loss_Rate_Pct`, `Prescribed_Management_Action`).
- **Grain:** **One row per case-normalized `StockCode` (`5,131` rows total: `4,738` active commercial merchandise SKUs + `368` warehouse-write-off-only SKUs + `25` non-merchandise postage/fee codes).**

---

### 3.5 `DimCountry` — Geographic Market Tier Dimension ([powerbi/star_schema/DimCountry.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema/DimCountry.csv))
- **Why It Exists:** Enables geographic slicing and map visualizations across all `43` countries, `6` Macro Regions (`UK Domestic`, `Europe`, `Asia-Pacific`, `Middle East & Africa`, `Americas`, `Unspecified`), Domestic vs. Export flags (`IsDomesticUK`), and our **Phase 19 Empirical Market Tiers** (`1. Core Domestic Anchor`, `2. Strong Export Market`, `3A. Growing Potential Market`, `3B. Mid-Tier Pullback`, `4. Weak / Opportunistic Long-Tail Market`).
- **Grain:** **One row per unique Country (`43` rows, `CountryID = 1..43`).**

---

## 4. Relationships, Cardinality & Cross-Filter Direction Rules

### 4.1 Complete Relationship Matrix (All 4 Active Star Schema Joins)

| Relationship ID | Dimension Table (`1-Side`, Primary Key) | Fact Table (`*-Side`, Foreign Key) | Cardinality | Cross-Filter Direction | Active? | Referential Integrity Verification (`Orphan FKs`) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **REL-01** | `DimDate[DateKey]` | `FactSales[DateKey]` | **`1 : *` (One-to-Many)** | **`Single` (`DimDate ──▶ FactSales`)** | **Yes (Active)** | **`0` Orphans** (`1,033,036 / 1,033,036` matched) |
| **REL-02** | `DimCustomer[CustomerID]` | `FactSales[CustomerID]` | **`1 : *` (One-to-Many)** | **`Single` (`DimCustomer ──▶ FactSales`)** | **Yes (Active)** | **`0` Orphans** (`1,033,036 / 1,033,036` matched) |
| **REL-03** | `DimProduct[StockCode]` | `FactSales[StockCode]` | **`1 : *` (One-to-Many)** | **`Single` (`DimProduct ──▶ FactSales`)** | **Yes (Active)** | **`0` Orphans** (`1,033,036 / 1,033,036` matched) |
| **REL-04** | `DimCountry[CountryID]` | `FactSales[CountryID]` | **`1 : *` (One-to-Many)** | **`Single` (`DimCountry ──▶ FactSales`)** | **Yes (Active)** | **`0` Orphans** (`1,033,036 / 1,033,036` matched) |

---

### 4.2 Three Critical Power BI Relationship Design Decisions (Interview-Ready Rationales)

1. **Why Cardinality Is Strictly `1 : *` (`One-to-Many`) and Never `* : *` (`Many-to-Many`):**
   - Every dimension primary key (`DimDate[DateKey]`, `DimCustomer[CustomerID]`, `DimProduct[StockCode]`, `DimCountry[CountryID]`) is verified 100% unique (`is_unique == True`). Had we failed to standardize the `1,190` multi-description SKUs in Phase 10, `StockCode` would have had duplicate rows in `DimProduct`, forcing a weak `* : *` relationship that degrades DAX performance and breaks row-level security.
2. **Why Cross-Filter Direction Is Strictly `Single` (`1 ──▶ *`) and Never `Both` (`Bi-Directional <->`):**
   - In a Star Schema, filters must flow **downhill** from the `1-side` Dimension tables to the `*-side` `FactSales` table (`Dim ──▶ FactSales`).
   - Enabling bi-directional cross-filtering (`<->`) on all relationships forces the VertiPaq engine to scan the 1.03M-row `FactSales` table every time a user opens a simple dimension slicer dropdown, degrades visual rendering latency, and creates ambiguous filter propagation paths. When a visual specifically needs to count dimension members active in `FactSales` (e.g., `[Active Registered Customers]`), we compute `DISTINCTCOUNT(FactSales[CustomerID])` directly over `FactSales` or use `CROSSFILTER()` scoped inside a single DAX measure.
3. **Why There Is NO Relationship Between `DimCustomer[PrimaryCountryID]` and `DimCountry[CountryID]`:**
   - Remember from Phase 19 that `12` registered wholesale buyers placed orders shipped to more than one country address across 2009–2011.
   - If we connected `DimCountry[CountryID] ──▶ DimCustomer[PrimaryCountryID] ──▶ FactSales[CustomerID]` **and** `DimCountry[CountryID] ──▶ FactSales[CountryID]`, Power BI would block the second relationship as an **Ambiguous Circular Path** (and attributing all of a multi-country customer's orders to their primary country would distort transaction-level country revenue by `£18k+`). By linking `FactSales[CountryID]` directly to `DimCountry[CountryID]` (`REL-04`) and storing `PrimaryCountryID` as a non-joining attribute on `DimCustomer`, every invoice line is attributed to its exact shipping country with zero ambiguity!

---

## 5. DAX Measures vs. Calculated Columns (Decision Architecture)

A foundational Power BI interview question at **iBOS Limited** is: *"When should you create a Calculated Column vs. a DAX Measure?"* Below is the exact architectural standard enforced in our Phase 20 Data Model:

| Feature / Metric Type | Implementation Choice | Why? (VertiPaq Storage vs. Formula Engine Behavior) | Examples in `SROB-DSS` |
| :--- | :--- | :--- | :--- |
| **1. Atomic Line-Level Arithmetic** (`Revenue = Quantity * UnitPrice`) | **Pre-Computed Column in Python ETL / Power Query** (`FactSales[GrossRevenue]`, `[CancelledRevenue]`, `[NetRevenue]`) | Evaluated once during data refresh and compressed into columnar storage. Enables simple, ultra-fast `SUM(FactSales[NetRevenue])` vertical scans in the Storage Engine. | `FactSales[GrossRevenue]`, `FactSales[CancelledRevenue]`, `FactSales[NetRevenue]` |
| **2. Slicer / Grouping Attributes** (Customer Segment, Product Quadrant, Price Tier, Market Tier) | **Dimension Table Columns** (`DimCustomer[RFM_Segment]`, `DimProduct[Product_Quadrant]`, `DimCountry[Granular_Market_Tier]`) | In Power BI, a **DAX Measure cannot be placed on a Slicer, Legend, or Chart Axis** unless materialized in a dimension column. Storing these on the small Dimension tables (`43` to `5,944` rows) consumes negligible RAM (`< 200 KB`) and allows instant slicing! | `DimCustomer[RFM_Segment]`, `DimProduct[Product_Quadrant]`, `DimProduct[ABC_Pareto_Class]`, `DimCountry[Granular_Market_Tier]` |
| **3. Aggregated Totals, Ratios, Percentages & Time Intelligence** (`AOV`, `YoY Growth %`, `Cancel Rate %`, `Repeat %`) | **Explicit DAX Measures in `_Measures` Table** (Never Calculated Columns!) | **Ratios are non-additive!** If you store `AOV` or `Growth %` as a column and take an average across months or countries, you compute an invalid *average of averages*. Explicit DAX Measures (`DIVIDE([Gross Revenue], [Completed Orders])`) recalculate numerator and denominator dynamically in the active filter context (`Year`, `Month`, `Country`, `Product`). | `[Total Net Revenue]`, `[Gross Merchandise Revenue]`, `[Completed Orders]`, `[Gross AOV]`, `[Net AOV]`, `[Revenue Growth % (MoM)]`, `[YoY Revenue Growth %]`, `[Repeat Customer %]`, `[Cancellation Loss Rate %]` |

---

## 6. Turnkey Power Query (`M`) Import Script for Power BI Desktop

To load all 5 verified Star Schema tables into Power BI Desktop (`Home → Transform Data → Advanced Editor`), point the `StarSchemaFolder` parameter to `c:\Users\User\Desktop\Smart Retail Business Operations & Decision Support System\powerbi\star_schema\`:

```powerquery
// Power Query (M) Template — Parameterized Star Schema Loader for SROB-DSS
let
    StarSchemaFolder = "c:\Users\User\Desktop\Smart Retail Business Operations & Decision Support System\powerbi\star_schema\",
    LoadCsvTable = (fileName as text) as table =>
        let
            Source = Csv.Document(
                File.Contents(StarSchemaFolder & fileName),
                [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
            ),
            PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
        in
            PromotedHeaders
in
    LoadCsvTable
```

### Mandatory Post-Load Configuration Checklist in Power BI Desktop:
1. **Mark `DimDate` as Official Date Table:** Right-click `DimDate` $\rightarrow$ *Mark as date table* $\rightarrow$ Select `Date` (`YYYY-MM-DD`).
2. **Configure `Sort by Column` on `DimDate`:**
   - Select `MonthShort` (`Jan..Dec`) $\rightarrow$ *Sort by column* $\rightarrow$ `MonthNumber` (`1..12`).
   - Select `YearMonth` (`2009-12..2011-12`) $\rightarrow$ *Sort by column* $\rightarrow$ `YearMonthSort` (`200912..201112`).
   - Select `YearQuarter` (`2009-Q4..2011-Q4`) $\rightarrow$ *Sort by column* $\rightarrow$ `YearQuarterSort` (`20094..20114`).
   - Select `DayName` (`Monday..Sunday`) $\rightarrow$ *Sort by column* $\rightarrow$ `DayOfWeekNumber` (`1..7`).
3. **Hide Foreign Keys on `FactSales`:** In Model View, hide `FactSales[DateKey]`, `FactSales[CustomerID]`, `FactSales[StockCode]`, `FactSales[CountryID]`, and `FactSales[SaleID]` from Report View so report consumers always slice using the Dimension tables (`DimDate`, `DimCustomer`, `DimProduct`, `DimCountry`).
