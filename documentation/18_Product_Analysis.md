# Phase 18: Product & Merchandising Portfolio Analysis (4-Quadrant Matrix & ABC Pareto Strategy)

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Dataset:** UCI Online Retail II (`1,067,371` raw rows $\rightarrow$ `1,033,036` deduplicated rows $\rightarrow$ `1,021,254` Layer 3 Commercial Merchandise rows)  
**Canonical Catalog Scope:** `5,131` case-normalized `CanonicalStockCode`s (`4,738` Layer 3 Active Commercial Merchandise SKUs; `4,705` Positive-Net Scored SKUs)  
**Phase Status:** Completed & Verified  

---

## 1. Executive Summary & Full Catalog Reconciliation

In **Phase 18**, we evaluate the entire physical merchandise catalog across **7 core merchandising dimensions** (**Revenue**, **Quantity**, **Orders**, **Customers**, **YoY Growth**, **Cancellation Rate**, and **Average Selling Price [`ASP`]**) and classify every active positive-net product into the **4-Quadrant Product Performance Matrix (`High/Low Revenue × High/Low Volume`)** alongside an **ABC (`80 / 15 / 5`) Pareto Classification**.

### 1.1 Complete Product Catalog Reconciliation (`5,131` Canonical StockCodes)
From our Phase 10 Three-Layer Cleaning Architecture (`BR-02`, `BR-03`, `BR-04`), raw case-sensitive stock codes (`5,304` variants) were normalized (`173` case variants merged) and mapped to a single master description (`1,190` multi-description SKUs standardized in [canonical_products_master.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/canonical_products_master.csv)). Every single canonical code is accounted for below:

| Catalog Layer & Analytical Tier | Canonical SKU Count | Completed Orders | Gross Units Sold | Net Units Sold | Gross Revenue (£) | Cancelled Revenue (£) | Net Realized Revenue (£) | Phase 18 Treatment |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Scored Positive-Net Merchandise SKUs** (`Net_Rev > 0` & `Gross_Units > 0`) | **`4,705`** | `39,516` | `11,106,413` | `10,720,398` | `£19,474,324.02` | `-£546,360.69` | **`£18,927,963.33`** | **Classified into the 4-Quadrant Matrix (`NTILE(2)`) & ABC Pareto Tiers (`A / B / C`).** |
| **2. Net-Zero / Net-Negative Merchandise SKUs** (`Completed_Orders >= 1`, `Net_Rev <= 0`) | **`19`** | `28` | `81,631` | `-25` | `£169,537.60` | `-£169,801.40` | **`-£263.80`** | Includes `23843 PAPER CRAFT , LITTLE BIRDIE` (`80,995` units / `£168,469.60` Gross $\rightarrow$ `100%` cancelled). Tracked in Tier 5 (`Zero/Negative Net`). |
| **3. Return-Only Merchandise SKUs** (`Completed_Orders = 0`, `Cancelled_Orders >= 1`) | **`14`** | `0` | `0` | `-68` | `£0.00` | `-£263.88` | **`-£263.88`** | Pre-Dec-2009 sales returned during 2009–2011. Tracked in Tier 6 (`Return-Only SKU`). |
| **Total Layer 3 Commercial Merchandise SKUs** ([product_performance_matrix.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/product_performance_matrix.csv)) | **`4,738`** | **`39,516`** | **`11,188,044`** | **`10,720,305`** | **`£19,643,861.62`** | **`-£716,425.97`** | **`£18,927,435.65`** | **100% of commercial physical merchandise sales & returns.** |
| **4. Warehouse-Operations-Only Merchandise SKUs** (Layer 2 `Operations` only) | **`368`** | `0` | `0` | `-70,112` (Write-offs) | `£0.00` | `£0.00` | **`£0.00`** | Appear only in unpriced inventory write-off/adjustment records (`UnitPrice = 0`). |
| **5. Non-Merchandise Finance & Accounting Codes** (`Is_Merchandise = 0`, `BR-04`) | **`25`** | `4,572` (Fee lines) | N/A | N/A | `£821,336.77` | `-£893,238.72` (incl. Bad Debt) | **`-£71,901.95`** | `POST`, `DOT`, `C2`, `M`, `AMAZONFEE`, `BANK CHARGES`, `B`, `D`, `S`, `CRUK`, `PADS`, `ADJUST`, `TEST*`, `GIFT*`. Separated into Layer 2 Finance so postage/fees never pollute product rankings! |
| **Grand Total Canonical Catalog (`Products` Table)** | **`5,131`** | — | — | — | **`£20,465,198.39`** | **`-£1,609,664.69`** | **`£18,855,533.70`** | **100% reconciled with Phase 10, Phase 13 SQL, Phase 15 Excel, and Phase 16 KPIs.** |

---

## 2. 4-Quadrant Product Performance Matrix (`High/Low Revenue × High/Low Volume`)

### 2.1 Non-Arbitrary Threshold Methodology (`NTILE(2)` Empirical Medians)
To classify products into a **4-Quadrant Performance Matrix** without arbitrary subjective cutoffs, we partition all **`4,705` active positive-net merchandise SKUs** along two orthogonal empirical medians (`NTILE(2)` in SQL and Python):

1. **Net Realized Revenue Median Split (`rev_half = NTILE(2) OVER (ORDER BY Net_Revenue_GBP ASC)`):**
   - **Low-Revenue Half (`rev_half = 1`):** `2,353` SKUs with lifetime Net Revenue from **`£0.38` to `£1,089.73`**.
   - **High-Revenue Half (`rev_half = 2`):** `2,352` SKUs with lifetime Net Revenue from **`£1,092.71` to `£314,045.02`**.
   - **Empirical Revenue Median Threshold:** **`£1,089.73` / `£1,092.71`**.
2. **Gross Unit Volume Median Split (`vol_half = NTILE(2) OVER (ORDER BY Gross_Units_Sold ASC)`):**
   - **Low-Volume Half (`vol_half = 1`):** `2,353` SKUs with lifetime Gross Units Sold from **`1` to `657` units**.
   - **High-Volume Half (`vol_half = 2`):** `2,352` SKUs with lifetime Gross Units Sold from **`659` to `106,139` units**.
   - **Empirical Volume Median Threshold:** **`657` / `659` Gross Units**.

---

### 2.2 Empirical 4-Quadrant Product Portfolio Summary (`4,705` Positive-Net SKUs)

| Product Quadrant | Formal Median Rule (`NTILE(2)`) | SKU Count | % of Active SKUs | Gross Units Sold | Cancelled Units | Net Units Sold | % of Gross Unit Volume | Gross Revenue (£) | Cancelled Revenue (£) | Net Realized Revenue (£) | % of Net Revenue | Avg Net Rev / SKU (£) | Weighted ASP (£/Unit) | Cancel Loss Rate % |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1. High Revenue / High Volume (Core Stars)`** | `Net_Rev >= £1,092.71` **AND** `Gross_Units >= 659` | **`1,953`** | **`41.51%`** | `9,962,089` | `306,611` | `9,655,478` | **`89.70%`** | `£17,503,221.88` | `£471,898.88` | **`£17,031,323.00`** | **`89.98%`** | `£8,720.60` | `£1.76` | `2.70%` |
| **`2. High Revenue / Low Volume (Premium Anchors)`** | `Net_Rev >= £1,092.71` **AND** `Gross_Units <= 657` | **`399`** | **`8.48%`** | `151,193` | `3,784` | `147,409` | **`1.36%`** | `£1,049,102.24` | `£34,179.62` | **`£1,014,922.62`** | **`5.36%`** | `£2,543.67` | `£6.94` | `3.26%` |
| **`3. Low Revenue / High Volume (Traffic Builders)`** | `Net_Rev <= £1,089.73` **AND** `Gross_Units >= 659` | **`399`** | **`8.48%`** | `694,917` | `67,196` | `627,721` | **`6.26%`** | `£293,684.82` | `£19,242.87` | **`£274,441.95`** | **`1.45%`** | `£687.82` | `£0.42` | `6.55%` |
| **`4. Low Revenue / Low Volume (Dead Stock / Rationalize)`** | `Net_Rev <= £1,089.73` **AND** `Gross_Units <= 657` | **`1,954`** | **`41.53%`** | `298,214` | `8,424` | `289,790` | **`2.69%`** | `£628,315.08` | `£21,039.32` | **`£607,275.76`** | **`3.21%`** | `£310.79` | `£2.11` | `3.35%` |
| **Total Positive-Net Catalog** | **All `4,705` Scored SKUs** | **`4,705`** | **`100.00%`** | **`11,106,413`** | **`386,015`** | **`10,720,398`** | **`100.00%`** | **`£19,474,324.02`** | **`£546,360.69`** | **`£18,927,963.33`** | **`100.00%`** | **`£4,022.95`** | **`£1.75`** | **`2.81%`** |

---

### 2.3 ABC Pareto (`80 / 15 / 5`) Catalog Concentration Analysis
In addition to the 2D Quadrant Matrix, we classify all `4,705` positive-net SKUs by cumulative revenue contribution (`Q21`):

| ABC Pareto Class | Cumulative Net Revenue Band | SKU Count | % of Active SKUs | Gross Units Sold | Net Realized Revenue (£) | % of Positive Net Revenue | Strategic Inventory Policy |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`Class A` (Top ~80% Revenue Drivers)** | `0.00% – 80.00%` | **`1,037`** | **`22.04%`** | `7,689,632` | **`£15,140,029.08`** | **`79.99%`** | **Zero-Stockout Policy:** Daily automated ERP reorder triggers + `25%` Q4 safety-stock buffer in Sep–Nov. |
| **`Class B` (Middle 15% Contributors)** | `80.01% – 95.00%` | **`1,257`** | **`26.72%`** | `2,350,412` | **`£2,841,199.22`** | **`15.01%`** | **Standard Replenishment:** Bi-weekly inventory review; bundle with Class A items to lift order value. |
| **`Class C` (Bottom 5% Long-Tail SKUs)** | `95.01% – 100.00%` | **`2,411`** | **`51.24%`** | `1,066,369` | **`£946,735.03`** | **`5.00%`** | **Rationalization Target:** Over half of the catalog (`51.24%`) generates only `5.00%` of revenue! Prune bottom 1,500 SKUs. |

---

## 3. Deep-Dive Across All 7 Required Product Analytical Dimensions

### 3.1 Dimension 1 & 3 & 4: Revenue, Orders & Customers (Top 15 Revenue-Generating SKUs)

| Rev Rank | StockCode | Canonical Description | Completed Orders | Unique Reg Customers | Gross Units Sold | Net Units Sold | Gross Revenue (£) | Cancelled Revenue (£) | Net Realized Revenue (£) | ASP (£) | Cancel Loss % | 2010 Net Rev (£) | 2011 Net Rev (£) | YoY Growth % |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **`22423`** | `REGENCY CAKESTAND 3 TIER` | `3,918` | `1,314` | `26,478` | `25,028` | `£330,590.32` | `£16,545.30` | **`£314,045.02`** | `£12.49` | `5.00%` | `£176,307.69` | `£137,737.33` | `-21.88%` |
| **2** | **`85123A`** | `WHITE HANGING HEART T-LIGHT HOLDER` | `5,464` | `1,490` | `94,719` | `91,082` | `£261,168.73` | `£9,387.10` | **`£251,781.63`** | `£2.76` | `3.59%` | `£144,723.07` | `£89,913.11` | `-37.87%` |
| **3** | **`85099B`** | `JUMBO BAG RED RETROSPOT` | `4,013` | `1,158` | `97,176` | `95,963` | `£182,680.98` | `£2,168.82` | **`£180,512.16`** | `£1.88` | `1.19%` | `£85,321.14` | `£87,250.61` | `+2.26%` |
| **4** | **`47566`** | `PARTY BUNTING` | `2,674` | `1,004` | `28,200` | `27,915` | `£148,318.28` | `£1,238.55` | **`£147,079.73`** | `£5.26` | `0.84%` | `£49,455.54` | `£97,036.14` | **`+96.21%`** |
| **5** | **`84879`** | `ASSORTED COLOUR BIRD ORNAMENT` | `2,807` | `1,012` | `80,082` | `79,571` | `£129,324.49` | `£774.07` | **`£128,550.42`** | `£1.61` | `0.60%` | `£66,818.89` | `£56,515.17` | `-15.42%` |
| **6** | **`22086`** | `PAPER CHAIN KIT 50'S CHRISTMAS` | `2,018` | `864` | `35,084` | `34,494` | `£117,760.29` | `£1,461.70` | **`£116,298.59`** | `£3.36` | `1.24%` | `£54,849.55` | `£56,089.36` | `+2.26%` |
| **7** | **`79321`** | `CHILLI LIGHTS` | `1,135` | `370` | `15,841` | `15,696` | `£80,540.88` | `£635.75` | **`£79,905.13`** | `£5.08` | `0.79%` | `£31,498.22` | `£46,240.22` | **`+46.80%`** |
| **8** | **`22197`** | `SMALL POPCORN HOLDER` | `2,322` | `676` | `88,499` | `87,695` | `£79,520.20` | `£616.58` | **`£78,903.62`** | `£0.90` | `0.78%` | `£29,366.10` | `£48,343.67` | **`+64.62%`** |
| **9** | **`22386`** | `JUMBO BAG PINK POLKADOT` | `2,245` | `681` | `39,437` | `38,955` | `£76,324.62` | `£866.98` | **`£75,457.64`** | `£1.94` | `1.14%` | `£37,717.85` | `£37,739.79` | `+0.06%` |
| **10** | **`84347`** | `ROTATING SILVER ANGELS T-LIGHT HLDR` | `756` | `384` | `31,409` | `22,028` | `£71,300.40` | `£330.45` | **`£70,969.95`** | `£2.27` | `0.46%` | `£46,944.60` | `£19,675.72` | `-58.09%` |
| **11** | **`20725`** | `LUNCH BAG RED RETROSPOT` | `3,056` | `828` | `40,317` | `39,386` | `£71,106.29` | `£1,383.75` | **`£69,722.54`** | `£1.76` | `1.95%` | `£33,735.11` | `£34,394.68` | `+1.96%` |
| **12** | **`85099F`** | `JUMBO BAG STRAWBERRY` | `1,855` | `591` | `37,061` | `36,778` | `£69,002.13` | `£512.24` | **`£68,489.89`** | `£1.86` | `0.74%` | `£35,436.26` | `£30,451.73` | `-14.07%` |
| **13** | **`23084`** | `RABBIT NIGHT LIGHT` | `994` | `434` | `30,739` | `30,631` | `£66,870.03` | `£208.40` | **`£66,661.63`** | `£2.18` | `0.31%` | `£0.00` | `£66,661.63` | **`New 2011`** |
| **14** | **`48138`** | `DOORMAT UNION FLAG` | `1,664` | `660` | `10,077` | `10,026` | `£67,010.31` | `£359.41` | **`£66,650.90`** | `£6.65` | `0.54%` | `£42,842.10` | `£23,794.93` | `-44.46%` |
| **15** | **`20685`** | `DOORMAT RED RETROSPOT` | `1,725` | `692` | `9,783` | `9,692` | `£66,417.47` | `£632.53` | **`£65,784.94`** | `£6.79` | `0.95%` | `£38,162.89` | `£24,845.60` | `-34.90%` |

---

### 3.2 Dimension 2 & 7: Quantity (Unit Volume) vs. Average Selling Price (`ASP`) & Price Tiers

#### A. Top 10 Unit Volume Leaders (Highlighting the Volume-vs-Margin Trade-off)
| Vol Rank | StockCode | Canonical Description | Gross Units Sold | Cancelled Units | Net Units Sold | Completed Orders | Net Realized Revenue (£) | ASP (£/Unit) | Price Tier |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | **`84077`** | `WORLD WAR 2 GLIDERS ASSTD DESIGNS` | `106,139` | `1,704` | **`104,435`** | `1,019` | `£24,083.93` | **`£0.23`** | `1. Budget (<£1.00)` |
| **2** | **`85099B`** | `JUMBO BAG RED RETROSPOT` | `97,176` | `1,213` | **`95,963`** | `4,013` | `£180,512.16` | **`£1.88`** | `2. Standard (£1.00-£2.99)` |
| **3** | **`21212`** | `PACK OF 72 RETROSPOT CAKE CASES` | `94,884` | `1,110` | **`93,774`** | `3,118` | `£51,275.49` | **`£0.55`** | `1. Budget (<£1.00)` |
| **4** | **`85123A`** | `WHITE HANGING HEART T-LIGHT HOLDER` | `94,719` | `3,637` | **`91,082`** | `5,464` | `£251,781.63` | **`£2.76`** | `2. Standard (£1.00-£2.99)` |
| **5** | **`22197`** | `SMALL POPCORN HOLDER` | `88,499` | `804` | **`87,695`** | `2,322` | `£78,903.62` | **`£0.90`** | `1. Budget (<£1.00)` |
| **6** | **`84879`** | `ASSORTED COLOUR BIRD ORNAMENT` | `80,082` | `511` | **`79,571`** | `2,807` | `£128,550.42` | **`£1.61`** | `2. Standard (£1.00-£2.99)` |
| **7** | **`17003`** | `BROCADE RING PURSE` | `70,369` | `740` | **`69,629`** | `456` | `£14,550.64` | **`£0.21`** | `1. Budget (<£1.00)` |
| **8** | **`21977`** | `PACK OF 60 PINK PAISLEY CAKE CASES` | `56,061` | `219` | **`55,842`** | `1,993` | `£27,964.43` | **`£0.50`** | `1. Budget (<£1.00)` |
| **9** | **`84991`** | `60 TEATIME FAIRY CAKE CASES` | `54,028` | `350` | **`53,678`** | `2,127` | `£26,853.26` | **`£0.50`** | `1. Budget (<£1.00)` |
| **10** | **`15036`** | `ASSORTED COLOURS SILK FAN` | `44,272` | `929` | **`43,343`** | `991` | `£32,323.00` | **`£0.74`** | `1. Budget (<£1.00)` |

#### B. Price Tier Portfolio Distribution (`4,705` Positive-Net SKUs)
| Price Tier (`ASP`) | SKU Count | % of Active SKUs | Gross Units Sold | % of Unit Volume | Net Realized Revenue (£) | % of Net Revenue | Weighted ASP (£) | Merchandising Insight |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`1. Budget (<£1.00)`** | `1,191` | `25.31%` | `4,527,131` | **`40.76%`** | `£2,293,204.20` | `12.12%` | `£0.52` | Consumes **`40.76%` of warehouse unit picking volume** for only **`12.12%` of revenue**! Must be sold in pre-packed case-pack minimums (`MOQ = 12 or 24 units`). |
| **`2. Standard (£1.00–£2.99)`** | `1,982` | `42.13%` | `5,045,766` | **`45.43%`** | `£8,569,973.65` | **`45.28%`** | `£1.75` | Core sweet spot of the catalog (Jumbo Bags, Lunch Bags, Heart T-Lights): balanced volume (`45.43%`) and revenue (`45.28%`). |
| **`3. Mid-Tier (£3.00–£7.99)`** | `1,107` | `23.53%` | `1,335,774` | `12.03%` | `£5,892,615.33` | **`31.13%`** | `£4.52` | High margin contribution (`31.13%` of revenue on `12.03%` of units), led by Party Bunting (`£5.26`), Chilli Lights (`£5.08`), and Doormats (`£6.65–£6.79`). |
| **`4. Premium (>=£8.00)`** | `425` | `9.03%` | `197,742` | `1.78%` | `£2,172,170.15` | `11.48%` | `£11.46` | Generates `11.48%` of revenue on less than `2%` of unit volume, anchored by `#1` SKU `22423 REGENCY CAKESTAND 3 TIER` (`£12.49` ASP). |

---

### 3.3 Dimension 5: YoY Product Growth & Lifecycle Analysis (2010 vs. 2011)

| Lifecycle Stage (2010 $\rightarrow$ 2011 Full-Year Trajectory) | SKU Count | % of Active SKUs | 2010 Net Revenue (£) | 2011 Net Revenue (£) | Two-Year Net Revenue (£) | % of Company Net Revenue | Strategic Merchandising Action |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`1. Fast-Growing (>= +25% YoY)`** | `638` | `13.47%` | `£1,028,866.97` | `£2,078,756.19` | `£3,151,902.59` | `16.65%` | Expand warehouse bin allocation & feature prominently in 2012 catalog (`47566 PARTY BUNTING` `+96.2%`, `22502 PICNIC BASKET` `+373.4%`, `22197 POPCORN HOLDER` `+64.6%`). |
| **`2. Moderately Growing (0% to +25% YoY)`** | `272` | `5.74%` | `£993,008.61` | `£1,101,099.59` | `£2,155,498.99` | `11.39%` | Maintain automated reorder levels (`85099B JUMBO BAG RED RETROSPOT` `+2.26%`, `22086 PAPER CHAIN KIT` `+2.26%`). |
| **`3. Moderately Declining (0% to -40% YoY)`** | `900` | `19.00%` | `£3,482,480.38` | `£2,731,579.81` | `£6,490,010.46` | **`34.29%`** | **Critical Warning:** Includes our #1 and #2 products (`22423 REGENCY CAKESTAND` `-21.88%` and `85123A WHITE HANGING HEART` `-37.87%`)! Refresh designs and bundle with newer fast-growing items (`22699 ROSES REGENCY TEACUP` `+148.8%`). |
| **`4. Steeply Declining (< -40% YoY)`** | `1,258` | `26.55%` | `£2,973,511.92` | `£1,119,709.29` | `£4,333,175.55` | `22.89%` | Cut safety-stock levels by 50% and phase out aging motifs (`84347 ROTATING SILVER ANGELS` `-58.1%`, `21843 RED RETROSPOT CAKE STAND` `-55.8%`). |
| **`5. New Launch in 2011`** | `638` | `13.47%` | `£0.00` | `£1,982,363.44` | `£1,982,380.15` | `10.47%` | 2011 product launches generated nearly `£2.0M` (`10.47%` of two-year sales), led by `23084 RABBIT NIGHT LIGHT` (`£66,661.63` in its debut year!). Double down on hit 2011 cohorts. |
| **`6. Discontinued / Inactive in 2011`** | `999` | `21.08%` | `£658,163.92` | `-£280.66` | `£814,995.59` | `4.31%` | Already retired or out-of-stock in 2011 (e.g., `37503 TEA TIME CAKE STAND IN GIFT BOX`, `£20.65k` in 2010 $\rightarrow$ `£0` in 2011). Purge inactive SKUs from ERP master. |
| **`7. Non-Positive / Full-Return`** | `33` | `0.70%` | `-£166.89` | `£0.00` | `-£527.68` | `0.00%` | Quality/cancellation hold. |

---

### 3.4 Dimension 6: Cancellation & Return Forensics (Whale Anomalies vs. Chronic Defect SKUs)
Total commercial merchandise cancellations equal **`£716,425.97` (`3.65%` of Gross Merchandise Revenue)**. However, our SKU-level analysis (`Q19`) proves that product cancellations split into **two completely different root causes** requiring different operational fixes:

| Root Cause Category | Representative SKUs (`Gross Rev >= £10,000`) | Completed Orders | Cancelled Orders | Gross Revenue (£) | Cancelled Revenue (£) | Net Revenue (£) | Cancel Loss % | Root-Cause Diagnosis & Prescribed Fix |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Type A: B2B Whale Single-Order Cancellations** (`34.33%` of all company returns from just 2 orders!) | **`23843` (`PAPER CRAFT , LITTLE BIRDIE`)**<br>**`23166` (`MEDIUM CERAMIC TOP STORAGE JAR`)** | `1`<br>`247` | `1`<br>`10` | `£168,469.60`<br>`£81,700.92` | **`£168,469.60`**<br>**`£77,479.64`** | `£0.00`<br>`£4,221.28` | **`100.00%`**<br>**`94.83%`** | Single massive B2B orders (`80,995` units on `2011-12-09` and `74,215` units on `2011-01-18`) were invoiced and immediately voided via `'C'` credit notes. **Fix:** Implement a mandatory **ERP Order Verification Hold** on any single line item `> £5,000` or `> 2,500 units` before invoicing. |
| **Type B: Chronic Quality / Fragile Transit Defect SKUs** (Repeated multi-customer returns) | **`79323W` (`WHITE CHERRY LIGHTS`)**<br>**`79323P` (`PINK CHERRY LIGHTS`)**<br>**`21735` (`TWO DOOR CURIO CABINET`)**<br>**`71477` (`COLOUR GLASS. STAR T-LIGHT HOLDER`)**<br>**`22423` (`REGENCY CAKESTAND 3 TIER`)** | `349`<br>`265`<br>`262`<br>`809`<br>`3,918` | **`124`**<br>**`86`**<br>**`37`**<br>**`67`**<br>**`341`** | `£18,048.72`<br>`£13,787.93`<br>`£11,112.85`<br>`£44,680.75`<br>`£330,590.32` | `£6,421.10`<br>`£4,021.35`<br>`£2,535.60`<br>`£7,164.12`<br>`£16,545.30` | `£11,627.62`<br>`£9,766.58`<br>`£8,577.25`<br>`£37,516.63`<br>`£314,045.02` | **`35.58%`**<br>**`29.17%`**<br>**`22.82%`**<br>**`16.03%`**<br>**`5.00%`** | Electrical light strings (`79323W`, `79323P`), glass T-light holders (`71477`), cabinets (`21735`, `22655`), and 3-tier ceramic cakestands (`22423`) suffer recurring multi-order damage/defect returns. **Fix:** Audit supplier electrical QC on Cherry Lights and upgrade inner foam/corrugated packaging on fragile glass/ceramic SKUs. |

---

## 4. Quadrant-by-Quadrant Management Action Playbook

| Product Quadrant | Portfolio Footprint | Prescribed Procurement, Pricing, Warehouse & Marketing Actions | Quantified Business Target |
| :--- | :--- | :--- | :--- |
| **`Q1: High Revenue / High Volume (Core Stars)`** | **`1,953` SKUs (`41.51%`)**<br>**`£17,031,323.00` (`89.98%` Rev)**<br>`9,962,089` Gross Units (`89.70%` Vol)<br>Weighted ASP: `£1.76` | **1. Q4 Ring-Fenced Safety Stock:** Increase safety stock by `+25%` ahead of the Sep–Nov wholesale surge for top Core Stars (`22423`, `85123A`, `85099B`, `47566`, `84879`, `22086`).<br>**2. Flagship Lifecycle Defense:** Counter the 2011 revenue decline on `#1 22423 REGENCY CAKESTAND` (`-21.88%`) and `#2 85123A WHITE HANGING HEART` (`-37.87%`) by bundling them with surging 2011 companions (`22699 ROSES REGENCY TEACUP` `+148.8%` and `21733 RED HANGING HEART`).<br>**3. Fast-Pick Warehouse Slotting:** Slot the Top 200 Core Stars in primary ground-level Golden Zone picking bays. | Eliminate Q4 stockouts on Class-A Core Stars and reduce fragile Core Star transit damage from `2.70%` to `<2.00%` (**`+£120,000/yr`** saved). |
| **`Q2: High Revenue / Low Volume (Premium Anchors)`** | **`399` SKUs (`8.48%`)**<br>**`£1,014,922.62` (`5.36%` Rev)**<br>`151,193` Gross Units (`1.36%` Vol)<br>Weighted ASP: `£6.94` | **1. Selective Just-in-Time Depth:** Keep lean unit buffer stock (median `389` units per SKU) to avoid tying up working capital while maintaining `>95%` availability for VIP/Loyal orders.<br>**2. VIP Catalog Showcase & Reinforced Packaging:** Feature high-ASP homeware/cabinets (`£6.94` weighted ASP) in VIP lookbooks and reinforce outer cartons to drop their `3.26%` return rate. | Lift Premium Anchor attachment rate on VIP orders from `12%` to `18%` (**`+£150,000/yr`** high-margin revenue). |
| **`Q3: Low Revenue / High Volume (Traffic Builders)`** | **`399` SKUs (`8.48%`)**<br>**`£274,441.95` (`1.45%` Rev)**<br>`694,917` Gross Units (`6.26%` Vol)<br>Weighted ASP: `£0.42` | **1. Enforce Case-Pack Minimum Order Quantities (`MOQs`):** Ultra-cheap items (`£0.42` ASP, e.g., gliders, ring purses, paper napkins, single cake cases) consume `694,917` unit picks for just `1.45%` of revenue. Require B2B buyers to order in sealed factory packs of `12`, `24`, or `48` units.<br>**2. Add-On Checkout Threshold Boosters:** Use Traffic Builders as `"Spend £15 more for free shipping"` checkout add-ons for `Potential Loyal` buyers. | Reduce single-unit warehouse picking labor on sub-`£0.50` SKUs by **`35%`** while raising average line-item value. |
| **`Q4: Low Revenue / Low Volume (Dead Stock / Rationalize)`** | **`1,954` SKUs (`41.53%`)**<br>**`£607,275.76` (`3.21%` Rev)**<br>`298,214` Gross Units (`2.69%` Vol)<br>Weighted ASP: `£2.11` | **1. Catalog Rationalization & Reorder Freeze:** **`41.53%` of our active catalog generates only `3.21%` of revenue** (median `£205.68` over two years and `93` units!), plus `999` SKUs had zero sales in 2011. Immediately freeze purchasing on the bottom `1,500` Class-C Dead Stock SKUs.<br>**2. Clearance Bundle Liquidation:** Clear remaining warehouse inventory via seasonal *"Boutique Mystery Assortment Boxes"* at `30%` discount and reallocate freeing warehouse bins to `638` Fast-Growing and `638` New-2011 SKUs. | Shrink active SKU count by **`~30%` (`1,500` SKUs)**, freeing warehouse capacity and reducing annual inventorywrite-offs (`-569,314` damaged/lost units in Layer 2 Operations). |

---

## 5. Multi-Tool Synchronization (Python, SQL, Excel & Power BI)

1. **Python Implementation:** [product_analysis.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/product_analysis.py) generates [product_performance_matrix.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/product_performance_matrix.csv) (`4,738` rows $\times$ `30` columns), [product_quadrant_summary.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/product_quadrant_summary.csv) (`4` rows $\times$ `19` columns), and [product_analysis_profile.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/product_analysis_profile.json).
2. **SQL Implementation:** [product_analysis.sql](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/sql/product_analysis.sql) executes Top Revenue (`Q03`), Top Volume (`Q04`), YoY Declining Flagships (`Q10`), 4-Quadrant Matrix via `NTILE(2)` (`Q18`), High-Cancellation SKUs (`Q19`), Dead Stock (`Q20`), and ABC Pareto (`Q21` in `advanced_analysis.sql`).
3. **Excel Implementation:** Sheet 5 (`Product_Analysis`) in [Business_Analysis.xlsx](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/excel/Business_Analysis.xlsx) features **Table 5A** (4-Quadrant Summary with live share and ASP formulas), **Table 5B** (Top 100 Revenue SKUs with live `Net Revenue`, `ASP`, `Cancel Rate %`, and `IF` Quadrant classification formulas), an **Interactive SKU Lookup Tool** in cell `A6`, and an embedded horizontal bar chart.
4. **Power BI Visual Chart PNG:** High-resolution (`2400 × 1480`) dashboard chart rendered via [generate_product_chart_png.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/generate_product_chart_png.py) and saved to [documentation/Product_Portfolio_Matrix_Chart.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/Product_Portfolio_Matrix_Chart.png) and [screenshots/Product_Portfolio_Matrix_Chart.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/Product_Portfolio_Matrix_Chart.png).
