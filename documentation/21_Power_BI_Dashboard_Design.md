# Phase 21: Power BI 4-Page Executive & Operational Dashboard Design Specification

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Data Model Source:** Phase 20 Kimball Star Schema ([powerbi/star_schema/](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/star_schema) — `FactSales`, `DimDate`, `DimCustomer`, `DimProduct`, `DimCountry`, `_Measures`)  
**Custom Theme File:** [powerbi/SROB_DSS_Executive_Theme.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/powerbi/SROB_DSS_Executive_Theme.json)  
**Rendered 2400×1440 Dashboard Previews:**
- **Page 1:** [screenshots/PowerBI_Page1_Executive_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page1_Executive_Dashboard.png)
- **Page 2:** [screenshots/PowerBI_Page2_Sales_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page2_Sales_Dashboard.png)
- **Page 3:** [screenshots/PowerBI_Page3_Customer_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page3_Customer_Dashboard.png)
- **Page 4:** [screenshots/PowerBI_Page4_Product_Operations_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page4_Product_Operations_Dashboard.png)  
**Phase Status:** Completed & Verified  

---

## 1. Executive Summary & UX Design Philosophy

In **Phase 21**, we design the **4-Page Power BI Decision Support Dashboard Suite** tailored to our stakeholder personas from Phase 3 (`Managing Director`, `Head of Sales`, `Marketing & CRM Manager`, and `Operations & Inventory Manager`). Every visual on all 4 pages follows a strict **3-Level Information Hierarchy**:
1. **Top Navigation & Synchronized Slicer Ribbon (`Y = 0..174 px`):** Dark Slate app banner (`#0F172A`), 4 one-click page navigation buttons, and 4 synchronized global dropdown slicers (**`Year`**, **`Month`**, **`Country`**, **`Product`**).
2. **Executive KPI Ribbon (`Y = 184..300 px`):** 6 high-contrast KPI cards per page displaying primary metric value, target/comparison subtitle, and semantic color accent (`Cobalt Blue #1E40AF` for core totals, `Teal #0F766E` for net realized efficiency, `Emerald #15803D` for positive growth, `Amber #D97706` for watchlist exposure, and `Crimson #E11D48` for cancellations/risks).
3. **2×2 Analytical Canvas Grid (`Y = 318..1403 px`):** Four balanced visual containers per page transitioning from macro trends (top-left) to structural segments (top-right), ranked leaderboards (bottom-left), and actionable watchlists/exception tables (bottom-right).

---

## 2. Page 1 — Executive Dashboard

**Rendered Preview:** [PowerBI_Page1_Executive_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page1_Executive_Dashboard.png)  
**Primary Audience:** Managing Director / CEO (`STK-01`), Finance Controller (`STK-05`)  
**Business Goal:** Provide a 30-second health check of commercial net revenue, order volume, customer base, basket economics (`AOV`), seasonal growth momentum, and cancellation leakage.

### 2.1 Page 1 — 6 Required KPI Cards
| Card Slot | KPI Title | DAX Measure Bound | Empirical Value | Subtitle / Comparison Context | Accent Color |
| :---: | :--- | :--- | :---: | :--- | :---: |
| **Card 1** | **`Total Revenue`** | `[Total Net Revenue]` | **`£18,927,435.65`** | `Gross: £19,643,861.62 | Cancelled: -£716,425.97` | Cobalt `#1E40AF` |
| **Card 2** | **`Total Orders`** | `[Completed Orders]` | **`39,516`** | `36,594 Registered + 2,922 Guest Orders` | Teal `#0F766E` |
| **Card 3** | **`Total Customers`** | `[Active Registered Customers]` | **`5,852`** | `4,234 Repeat (72.35%) | 1,618 One-Time` | Emerald `#15803D` |
| **Card 4** | **`AOV (Average Order Value)`** | `[Gross AOV]` & `[Net AOV]` | **`£497.11` Gross** | `Net Realized AOV: £478.98 (+8.82% YoY in 2011)` | Purple `#6D28D9` |
| **Card 5** | **`Revenue Growth %`** | `[QoQ Net Revenue Growth %]` | **`+22.59%` (Q4 Peak)** | `Nov 2011 Record Month: £1,427,124.54 (+5.58% YoY)` | Royal `#2563EB` |
| **Card 6** | **`Cancellation Rate`** | `[Revenue Cancellation Rate %]` | **`3.65%` Rev Loss** | `15.78% Invoice Rate (7,405 / 46,921 Invoices)` | Crimson `#E11D48` |

### 2.2 Page 1 — 4 Required Visuals & Field Bindings

| Visual ID & Title | Power BI Visual Type | Axis / Category Field | Values / Measures Bound | Empirical Insight Displayed |
| :--- | :--- | :--- | :--- | :--- |
| **1A. Monthly Revenue Trend** (`Top-Left`) | **Line & Clustered Column Chart** | `DimDate[YearMonth]` *(Sorted by `YearMonthSort`)* | Columns: `[Total Net Revenue]`<br>Line: `[MoM Revenue Growth %]` | Shows the 25-month trajectory (`2009-12` to `2011-12`). Conditional formatting highlights months `>= £1.0M` in Teal: **`2010-10` (`£1.07M`)**, **`2010-11` (`£1.35M`)**, **`2011-09` (`£1.01M`)**, **`2011-10` (`£1.06M`)**, and all-time peak **`2011-11` (`£1.43M`)**. |
| **1B. Customer Split** (`Top-Right`) | **Donut / Horizontal Bar Matrix** | `DimCustomer[CustomerLoyaltyType]` | `[Total Net Revenue]`, `[% of Total Net Revenue]`, `[Completed Orders]` | Visualizes our Two-Tier Guest & Loyalty Rule (`BR-05` & `BR-09`): **`Repeat Registered` (`£15,817,407.62` / `83.57%`)**, **`Guest Checkout Pool` (`£2,568,806.36` / `13.57%`)**, **`One-Time Registered` (`£542,627.80` / `2.87%`)**, and **`Return-Only` (`-£1,406.13` / `-0.01%`)**. |
| **1C. Top Products** (`Bottom-Left`) | **Clustered Bar Chart (Top 10)** | `DimProduct[StockCode]` + `[CanonicalDescription]` | `[Total Net Revenue]`, Tooltip: `[Completed Orders]`, `[Net Units Sold]`, `[ASP]` | Ranks Top 10 physical merchandise SKUs (`IsMerchandise = 1`): **#1 `22423` (`REGENCY CAKESTAND 3 TIER`, `£314,045.02`)**, **#2 `85123A` (`WHITE HANGING HEART T-LIGHT HOLDER`, `£251,781.63`)**, **#3 `85099B` (`JUMBO BAG RED RETROSPOT`, `£180,512.16`)**, **#4 `47566` (`PARTY BUNTING`, `£147,079.73`)**. |
| **1D. Top Countries** (`Bottom-Right`) | **Filled Map + Ranked Table** | `DimCountry[CountryName]`, `[Granular_Market_Tier]` | `[Total Net Revenue]`, `[% of Global Revenue]`, `[Completed Orders]`, `[Gross AOV]` | Contrasts **United Kingdom (`£16,168,942.53` / `85.43%`, `£464.32` AOV)** against Top 9 International Export Markets led by **EIRE (`£603,116.61` / `3.19%`, `£1,073.00` AOV)**, **Netherlands (`£546,095.43` / `2.89%`, `£2,545.25` AOV)**, **Germany (`£374,573.51`)**, and **France (`£293,431.20`)**. |

---

## 3. Page 2 — Sales Dashboard

**Rendered Preview:** [PowerBI_Page2_Sales_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page2_Sales_Dashboard.png)  
**Primary Audience:** Head of Sales & Commercial (`STK-02`), Regional Export Coordinator  
**Business Goal:** Enable interactive drill-down into temporal seasonality (Monthly & Quarterly), geographic export performance, and operational day-of-week / hour-of-day ordering patterns.

### 3.1 Page 2 — 4 Required Interactive Slicers (Filters)
| Slicer Name | Bound Star Schema Column | Slicer Style | Sync Scope | How It Filters `FactSales` (`1 ──▶ *`) |
| :--- | :--- | :--- | :---: | :--- |
| **1. `Year` Filter** | `DimDate[Year]` (`2009`, `2010`, `2011`) | Horizontal Tile Buttons / Dropdown | Synced Across All 4 Pages | Filters `FactSales[DateKey]` via `REL-01`. |
| **2. `Month` Filter** | `DimDate[MonthShort]` (`Jan`..`Dec`, sorted by `MonthNumber`) | Multi-Select Dropdown | Synced Across All 4 Pages | Filters `FactSales[DateKey]` via `REL-01` for same-month YoY comparisons. |
| **3. `Country` Filter** | `DimCountry[MacroRegion]` $\rightarrow$ `DimCountry[CountryName]` | Hierarchical Dropdown with Search | Synced Across All 4 Pages | Filters `FactSales[CountryID]` via `REL-04` (e.g., isolate `Europe Ex-UK` or `Germany`). |
| **4. `Product` Filter** | `DimProduct[Product_Quadrant]` $\rightarrow$ `DimProduct[CanonicalDescription]` | Hierarchical Searchable Dropdown | Synced Across All 4 Pages | Filters `FactSales[StockCode]` via `REL-03` (default page filter: `DimProduct[IsMerchandise] = 1`). |

### 3.2 Page 2 — 4 Required Visuals & Field Bindings

| Visual ID & Title | Power BI Visual Type | Axis / Category Field | Values / Measures Bound | Empirical Insight Displayed |
| :--- | :--- | :--- | :--- | :--- |
| **2A. Monthly & Quarterly Sales** (`Top-Left`) | **Matrix + Combo Chart with Drill-Down (`YearQuarter` $\rightarrow$ `YearMonth`)** | `DimDate[YearQuarter]` $\rightarrow$ `DimDate[YearMonth]` | `[Gross Merchandise Revenue]`, `[Cancelled Revenue]`, `[Total Net Revenue]`, `[QoQ Revenue Growth %]` | Displays all 9 Quarters (`2009-Q4` to `2011-Q4`) with drill-down to 25 Months. Highlights Q4 peaks (`2010-Q4` `£3,221,677.21` `+52.03% QoQ`; `2011-Q4` `£2,929,225.32` `+22.59% QoQ`) and Q1 post-holiday reset (`2011-Q1` `£1,757,648.75`). |
| **2B. Country Sales** (`Top-Right`) | **Matrix Table with Data Bars & Drill-Down (`MacroRegion` $\rightarrow$ `CountryName`)** | `DimCountry[MacroRegion]` $\rightarrow$ `DimCountry[CountryName]` | `[Completed Orders]`, `[Active Registered Customers]`, `[Gross Merchandise Revenue]`, `[Total Net Revenue]`, `[% of Global Revenue]`, `[Gross AOV]`, `[YoY Revenue Growth %]` | Shows the 6 Macro Regions (`UK Domestic 85.43%`, `Europe Ex-UK 13.04%`, `Asia-Pacific 1.25%` at `£1,691.17` AOV, `MEA 0.15%`, `Americas 0.07%`, `Unspecified 0.06%`) and drills down into all 43 individual countries. |
| **2C. Day-of-Week Sales** (`Bottom-Left`) | **Clustered Column / Bar Chart** | `DimDate[DayName]` *(Sorted by `DayOfWeekNumber 1..7`)* | `[Total Net Revenue]`, `[Completed Orders]`, `[% of Weekly Revenue]` | Proves mid-week B2B wholesale ordering dominance: **Thursday (`#1` at `£3,905,502.39` / `20.63%`, `8,167` orders)** and **Tuesday (`#2` at `£3,694,296.51` / `19.52%`, `7,147` orders)** lead the week; **Saturday is closed (`30` orders / `0.05%`)**; **Sunday captures `£1,767,747.54` (`9.34%`)**. |
| **2D. Hour-of-Day / Time-Slot Sales** (`Bottom-Right`) | **Area / Column Chart** | `FactSales[TimeOfDaySlot]` $\rightarrow$ `FactSales[InvoiceHour]` (`6..21`) | `[Total Net Revenue]`, `[Completed Orders]`, `[% of Daily Revenue]` | Proves **86.18% of daily sales occur in the 6-hour midday window (`10:00–15:59`)**, peaking at **`12:00 Noon` (`6,368` orders / `£2,742,017.18` / `14.49%`)** and **`13:00` (`5,638` orders / `£2,410,573.28` / `12.74%`)**. Guides warehouse picking shift rosters. |

---

## 4. Page 3 — Customer Dashboard

**Rendered Preview:** [PowerBI_Page3_Customer_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page3_Customer_Dashboard.png)  
**Primary Audience:** Marketing & CRM Manager (`STK-03`), Key Account Management Team  
**Business Goal:** Operationalize our Phase 17 RFM segmentation (`5,832` scored buyers), track Repeat vs. New buyer conversion and YoY cohort retention (`63.16%`), celebrate top VIP champions, and trigger urgent outreach to At-Risk high-value accounts.

### 4.1 Page 3 — 4 Required Visuals & Field Bindings

| Visual ID & Title | Power BI Visual Type | Axis / Category Field | Values / Measures Bound | Empirical Insight Displayed |
| :--- | :--- | :--- | :--- | :--- |
| **3A. RFM Segmentation** (`Top-Left`) | **Clustered Dual Bar Chart** | `DimCustomer[RFM_Segment]` (`1. VIP` .. `6. Lost`) | Bar 1: `[% of Scored Customers]`<br>Bar 2: `[% of Registered Net Revenue]`<br>Tooltip: `[Avg Recency Days]`, `[Avg Frequency]`, `[Avg Monetary Net]` | Visually exposes the Pareto gap across our `5,832` positive-net buyers: **`1. VIP` is `22.75%` of buyers (`1,327`) yet drives `69.73%` (`£11,409,138.60`) of registered net revenue**, whereas **`6. Lost` is `34.00%` of buyers (`1,983`) yet generates only `4.53%` (`£741,044.37`)**! |
| **3B. Repeat vs New Customers** (`Top-Right`) | **KPI Matrix + Combo Cohort Chart** | `DimCustomer[CustomerLoyaltyType]` (`Repeat`, `One-Time`, `Guest`) | `[Customer Count]`, `[Repeat Customer %]`, `[Total Net Revenue]`, `[Avg LTV per Customer]`, `[Annual Retention Rate %]` | Highlights that **`4,234` Repeat Buyers (`72.35%`)** generate **`£3,735.81` average Net LTV** vs. **`£335.37`** for **`1,618` One-Time Buyers (`27.65%`)**—an **`11.1x` LTV multiplier**—and tracks the **`63.16%` YoY Cohort Retention Rate** (`2,656` of `4,205` active 2010 buyers retained in 2011, plus `1,537` newly acquired 2011 buyers). |
| **3C. Top Customers** (`Bottom-Left`) | **Ranked Table with Data Bars** | `DimCustomer[CustomerID]`, `[PrimaryCountryName]`, `[RFM_Cell_Code]` | `[Completed Orders]`, `[Recency Days]`, `[Gross Merchandise Revenue]`, `[Total Net Revenue]`, `[Gross AOV]` | Displays the Top VIP Leaderboard led by **`#18102` (UK, `145` orders, `1d` recency, `£578,408.64` Net, RFM `'555'`)**, **`#14646` (Netherlands, `145` orders, `2d` recency, `£523,202.74` Net, RFM `'555'`)**, **`#14156` (EIRE, `£297,775.01`)**, and **`#14911` (EIRE, `373` orders, `£258,522.43`)**. |
| **3D. At-Risk Customers Watchlist** (`Bottom-Right`) | **Conditional-Formatted Action Table** | `DimCustomer[CustomerID]`, `[PrimaryCountryName]`, `[RFM_Cell_Code]`, `[Prescribed_Business_Action]` | `[Completed Orders]`, `[Recency Days]` *(Red Flag `> 90d`)*, `[Total Net Revenue]` *(Filter `>= £10,000`)* | Flags the 15 high-value accounts (`>= £10k` net spend, `>= 5` orders) inactive `> 90` days, led by **`#16754` (UK, `£54,692.82`, `373d` inactive)**, **`#13093` (UK, `£53,283.30`, `276d` inactive)**, **`#17850` (UK, `£50,407.77`, `373d` inactive)**, **`#13902` (Denmark, `£30,375.26`, `633d` inactive)**, and **`#12482` (Sweden, `£21,941.72`, `577d` inactive)**. |

---

## 5. Page 4 — Product & Operations Dashboard

**Rendered Preview:** [PowerBI_Page4_Product_Operations_Dashboard.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/PowerBI_Page4_Product_Operations_Dashboard.png)  
**Primary Audience:** Operations & Inventory Manager (`STK-04`), Merchandising & Quality Assurance Team  
**Business Goal:** Manage product portfolio health across the 4-Quadrant Matrix (`Core Stars` vs. `Dead Stock`), arrest YoY decline on eroding flagships, separate B2B whale cancellation anomalies from chronic defect SKUs, and assign owners via the **Action-Required Table**.

### 5.1 Page 4 — 4 Required Visuals & Field Bindings

| Visual ID & Title | Power BI Visual Type | Axis / Category Field | Values / Measures Bound | Empirical Insight Displayed |
| :--- | :--- | :--- | :--- | :--- |
| **4A. Top Products & 4-Quadrant Matrix** (`Top-Left`) | **Matrix + Scatter Plot (`Gross Units` vs `Net Revenue`)** | `DimProduct[Product_Quadrant]`, `DimProduct[ABC_Pareto_Class]` | `[Active SKU Count]`, `[% of Active SKUs]`, `[Gross Units Sold]`, `[Total Net Revenue]`, `[% of Net Revenue]`, `[Weighted ASP]` | Shows **`Q1: Core Stars` (`1,953` SKUs / `41.51%`) driving `89.98%` (`£17,031,323.00`) of revenue and `89.70%` of units**, **`Q2: Premium Anchors` (`399` SKUs, `£6.94` ASP) driving `5.36%` (`£1,014,922.62`)**, **`Q3: Traffic Builders` (`399` SKUs, `£0.42` ASP) driving `1.45%` (`£274,441.95`)**, and **`Q4: Dead Stock` (`1,954` SKUs / `41.53%`) driving only `3.21%` (`£607,275.76`)**. |
| **4B. Low-Performing & Declining Products** (`Top-Right`) | **Dual-Tab Table (`YoY Declining Flagships` & `Bottom Class-C Dead Stock`)** | `DimProduct[StockCode]`, `[CanonicalDescription]`, `[Lifecycle_Stage]` | `[2010 Net Revenue]`, `[2011 Net Revenue]`, `[YoY Revenue Change £]`, `[YoY Growth %]`, `[Completed Orders]` | Flags major revenue drops on **#2 SKU `85123A WHITE HANGING HEART T-LIGHT HOLDER` (`-£54,809.96` / `-37.87% YoY`)**, **#1 SKU `22423 REGENCY CAKESTAND 3 TIER` (`-£38,570.36` / `-21.88% YoY`)**, and **`84347 ROTATING SILVER ANGELS` (`-£27,268.88` / `-58.09%`)**, alongside bottom Class-C Dead Stock (`35930`, `84205C` at `£0.38` over 24 months) and `999` SKUs inactive in 2011. |
| **4C. High-Cancellation Products** (`Bottom-Left`) | **Conditional-Formatted Bar & Table (`Gross Rev >= £10,000`)** | `DimProduct[StockCode]`, `[CanonicalDescription]` | `[Completed Orders]`, `[Cancelled Orders]`, `[Gross Merchandise Revenue]`, `[Cancelled Revenue]`, `[Revenue Cancellation Rate %]` | Separates **B2B Whale Single-Order Cancellations** (`23843 PAPER CRAFT , LITTLE BIRDIE` `£168,469.60 / 100.00%` & `23166 MEDIUM CERAMIC TOP STORAGE JAR` `£77,479.64 / 94.83%` = `34.33%` of all company returns!) from **Chronic Multi-Order Defect SKUs** (`79323W WHITE CHERRY LIGHTS` `35.58%` across `124` cancels, `79323P PINK CHERRY LIGHTS` `29.17%` across `86` cancels, `21735 CURIO CABINET` `22.82%`, `71477 GLASS STAR T-LIGHT` `16.03%`). |
| **4D. Action-Required Table** (`Bottom-Right`) | **Executive Exception Action Matrix** | `Action_ID`, `Severity`, `Target_Entity`, `Owner_Department`, `Prescribed_Management_Action` | Bound to Consolidated Operational Exceptions & Phase 23/25 Rule Engine | Hands management a prioritized 10-point operational checklist (`ACT-01` to `ACT-10`) linking every major data anomaly to an owner and concrete operational fix (detailed in Table 5.2 below). |

### 5.2 Page 4 — Consolidated `Action-Required Table` Specification (`ACT-01` to `ACT-10`)

| Action ID | Severity | Target Entity / Scope | Empirical Problem Metric | Assigned Owner | Prescribed Management Action |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **`ACT-01`** | **CRITICAL** | `SKU 23843` & `SKU 23166` (B2B Whale Orders) | `£245,949.24` Cancelled (`34.33%` of all company returns from 2 orders) | Sales Operations / ERP Admin | Implement mandatory 24-hour B2B pre-dispatch verification hold on any single line item `> £5,000` or `> 2,500 units`. |
| **`ACT-02`** | **CRITICAL** | `SKU 79323W` (`35.58%`) & `SKU 79323P` (`29.17%`) | `210` cancelled orders (`£10,442.45` lost) on electrical Cherry Lights | Supplier Quality Assurance (QA) | Quarantine current Cherry Lights inventory batch, audit electrical transformer failure rate, and claim vendor defect credit. |
| **`ACT-03`** | **HIGH** | `SKU 85123A` (`-37.87%`) & `SKU 22423` (`-21.88%`) | Top 2 flagship products lost `-£93,380.32` combined YoY in 2011 | Merchandising Lead | Launch 1-click *"Complete the Collection"* co-purchase bundles (`22423 + 22699 Regency Teacup`; `85123A + 21733 Red Heart`). |
| **`ACT-04`** | **HIGH** | `Q4: Dead Stock Pool` (`1,954` SKUs / `41.53%`) | `41.53%` of active catalog generates only `3.21%` (`£607,275.76`) of revenue | Inventory & Purchasing | Freeze reorders on bottom `1,500` Class-C SKUs, purge `999` inactive 2011 SKUs, and liquidate stock via seasonal clearance boxes. |
| **`ACT-05`** | **HIGH** | `Q3: Traffic Builders` (`399` SKUs, `£0.42` ASP) | `694,917` gross unit picks (`6.26%` of volume) yield only `1.45%` of revenue | B2B Pricing & Web Admin | Enforce sealed factory case-pack Minimum Order Quantities (`MOQ = 12 or 24 units`) on all sub-`£1.00` items (`84077`, `17003`, cake cases). |
| **`ACT-06`** | **CRITICAL** | `3. At Risk RFM Segment` (`476` Buyers) | `£1,327,832.69` lifetime net revenue dormant `186–739` days (avg `358.7d`) | Key Account Managers | Execute 14-day executive win-back call sprint starting with Top 15 At-Risk whales (`#16754` `£54.7k`, `#13093` `£53.3k`, `#17850` `£50.4k`, `#13902` `£30.4k`). |
| **`ACT-07`** | **MEDIUM** | `SKU 71477`, `21735`, `22655`, `22191` | `16.0%–22.8%` cancellation loss on glass T-lights, clocks, and cabinets | Warehouse Packing Ops | Upgrade to double-wall corrugated cartons and die-cut foam inserts for fragile glass, ceramic, and cabinet shipments. |
| **`ACT-08`** | **MEDIUM** | Layer 2 Warehouse Write-Offs (`3,393` rows) | `-569,314` net units written off at `£0.00` with free-text notes (`?`, `wet`, `smashed`) | Warehouse Manager | Replace free-text `Description` damage notes with standardized ERP Inventory Adjustment Reason Codes (`DAMAGED`, `SHRINKAGE`, `OBSOLETE`). |
| **`ACT-09`** | **HIGH** | Guest Checkout Pool (`CustomerID = 0`) | `£2,568,806.36` Net Revenue (`13.57%`) across `2,922` unlinked guest orders | Digital & CRM Team | Add a `"Create B2B Trade Account for 5% Reorder Rebate"` prompt at checkout to convert high-AOV (`£879.13`) guest buyers into trackable registered IDs. |
| **`ACT-10`** | **HIGH** | `Netherlands` (`95.8%`) & `Australia` (`86.1%`) | Single master distributor accounts drive `86%–96%` of country sales | International Export Director | Lock in multi-year supply agreements with `#14646` (NL), `#14156`/`#14911` (EIRE), and `#12415` (AU) while onboarding secondary trade buyers. |
