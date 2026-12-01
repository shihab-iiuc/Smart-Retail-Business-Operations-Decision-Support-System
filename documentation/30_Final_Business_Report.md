# Phase 30: Executive Final Business Report

## Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
**Phase:** 30 — Final Business Report (Executive Decision Brief)  
**Target Role Alignment:** Trainee Business Analyst — iBOS Limited, Bangladesh  
**Prepared For:** `STK-01` Business Owner / Managing Director & Executive Leadership Team (`STK-02` through `STK-09`)  
**Empirical Data Foundation:** UCI Online Retail II (`1,067,371` raw rows $\to$ `1,033,036` deduplicated rows $\to$ `1,021,254` Layer 3 commercial merchandise rows across `2009-12-01` to `2011-12-09`)

---

## Executive Summary

Over the 24.3-month operating period from **December 1, 2009 to December 9, 2011**, the company generated **`£19,643,861.62` in Gross Merchandise Revenue** across **`39,516` completed orders** and **`11,188,044` gross units sold**. After deducting **`£716,425.97` in cancelled merchandise returns** (`7,405` cancelled `'C'` invoices, a **`3.65%` revenue cancellation loss rate**), the business retained **`£18,927,435.65` in Net Realized Merchandise Revenue** (`10,720,305` net units). Including isolated non-merchandise postage, manual fees, and bad-debt write-offs (`5,768` rows = `-£71,901.95` net), the full enterprise general ledger reconciles to **`£18,855,533.70`** with **`£0.00` variance** across Python, SQLite, Excel, and Power BI DAX.

This Final Business Report synthesizes our 29-phase analytical and governance engagement into the **five core executive questions** that drive management action:
1. **What happened?** *(Descriptive Performance & Financial Reconciliation)*
2. **Why did it happen?** *(Diagnostic Root-Cause Drivers)*
3. **Where is the problem?** *(Operational, Commercial & Data Leakage Localization)*
4. **What should management do?** *(Prescriptive 30/60/90-Day Action Plan & Quantified ROI)*
5. **What should be monitored?** *(Ongoing KPI, Alert, Dashboard & Risk Governance Cadence)*

---

## 1. What Happened? (Descriptive Analytics & Financial Performance)

### 1.1 Three-Layer Enterprise Financial Reconciliation (`100%` Row Accounting)
Before analytics could be trusted, our Three-Layer Data Architecture resolved four critical data distortions in the raw `1,067,371`-row dataset:

| Accounting Layer | Target Dataset File | Line-Item Rows | Unique Invoices | Physical Units | Gross Revenue (£) | Cancelled / Credit (£) | Net Realized Revenue (£) | Business Purpose |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Layer 1: Raw Input** | `online_retail_II.xlsx` (2 sheets) | `1,067,371` | `53,628` | `10,526,093` | — | — | `£19,287,250.57` *(uncleaned)* | Immutable raw ERP archive (`NFR-003`) |
| **Removed Duplicates (`BR-01`)** | `duplicate_records_audit.csv` | `-34,335` *(`67,242` archived)* | — | `-356,092` | — | — | `-£431,716.87` *(inflation removed)* | Eliminates Dec 1–9, 2010 cross-sheet overlap & double-clicks |
| **Layer 2: Deduplicated Master** | `audit_classified_transactions.csv` | **`1,033,036`** | **`53,628`** | **`10,170,001`** | **`£20,465,198.39`** | **`-£1,609,664.69`** | **`£18,855,533.70`** | Complete general-ledger transaction baseline |
| **Layer 3: Commercial Merchandise (`BR-02..06`)** | `clean_retail_transactions.csv` | **`1,021,254`** | **`46,921`** | **`10,720,305`** | **`£19,643,861.62`** | **`-£716,425.97`** | **`£18,927,435.65`** | Primary BI baseline (`39,516` completed + `7,405` cancelled orders) |
| **Layer 2A: Operations Write-Offs (`BR-03`)** | `audit_operations_inventory_adjustments.csv` | `6,014` | `5,379` | `-558,399` *(`-569,314` write-offs)* | `£0.00` | `£0.00` | `£0.00` | Isolates `3,393` damaged/lost stock write-offs & `2,621` zero-price promos |
| **Layer 2B: Finance Non-Merch Fees (`BR-04`)** | `audit_finance_non_merchandise_fees.csv` | `5,768` | `2,794` | `8,095` | `£821,336.77` | `-£893,238.72` | `-£71,901.95` | Isolates `POST`, `DOT`, `M`, `BANK CHARGES`, `AMAZONFEE` & `B` bad debt |

### 1.2 Headline Commercial KPI Scorecard (Layer 3 Merchandise)
- **Net Realized Merchandise Revenue (`KPI-01`):** **`£18,927,435.65`** (`£19,643,861.62` Gross `- £716,425.97` Cancelled), broken down by calendar year as **`£778,343.08`** in Dec 2009 (`1` month), **`£9,135,864.91`** in 2010 (`12` complete months), and **`£9,013,227.66`** in 2011 (`11` complete months + `9`-day Dec 2011 cutoff of `£440,399.56`).
- **Comparable YoY Revenue Growth (`KPI-07`):** Comparing identical 11-month complete calendar windows (**Jan–Nov 2011 vs. Jan–Nov 2010**), Net Merchandise Revenue grew **`+2.33%` YoY** (`£8,572,828.10` vs. `£8,377,774.41`, `+£195,053.69`), while Gross Merchandise Revenue grew **`+3.00%` YoY** (`£8,857,090.04` vs. `£8,598,741.14`, `+£258,348.90`) and Full-Year Gross Revenue grew **`+1.04%` YoY** (`£9,471,580.96` vs. `£9,374,379.50`) despite missing 22 days of December 2011!
- **Order Volume & Basket Economics (`KPI-02`, `KPI-05`, `KPI-06`):** **`39,516` completed orders** (`46,921` total commercial invoices); **`£497.11` Gross AOV** | **`£478.98` Net Realized AOV** | **`283.1` units/order** | **`£1.76` Weighted ASP**.
- **Customer Loyalty & Retention (`KPI-03`, `KPI-08`, `KPI-09`, `KPI-11`):** Out of **`5,852` active registered buyers** (`5,875` total registered in Layer 3), **`4,234` (`72.35%`) are Repeat Customers** and **`63.16%`** of active 2010 buyers (`2,656 / 4,205`) returned in 2011. Average Net Revenue per Registered Buyer is **`£2,795.39`** (`£16,358,629.29` total registered net revenue).
- **Guest Checkout Channel (`BR-05`):** Unregistered Guest checkouts (`Customer_ID = 0`) generated **`£2,568,806.36` Net Revenue** (`£2,575,278.90` Gross across `2,922` completed orders), representing **`13.57%` of Total Company Net Revenue** with a Gross AOV of **`£881.34`** (`£879.13` Net AOV).

---

## 2. Why Did It Happen? (Diagnostic Analytics & Root-Cause Drivers)

1. **B2B Wholesale Economics Drive High AOV (`£497.11`) and Extreme Repeat Concentration (`83.57%` of Company Net):**
   - Although the company sells low-ticket giftware and home decor (`Weighted ASP = £1.76/unit`), average order quantity is **`283.1` units per order**, confirming a **B2B wholesale trade and bulk reseller model**.
   - Repeat buyers (`4,234` accounts, `72.35%` of registered buyers) generate **`£15,817,407.62`** (**`83.57%` of Total Company Net Revenue** and **`96.69%` of Registered Net Revenue**), with an average lifetime value of **`£3,735.81`** vs. **`£335.37`** for one-time buyers (**an `11.1x` LTV multiplier**).
2. **Severe Q4 Pre-Holiday Wholesale Stocking Cycle (`Sep–Nov` Surge vs. `Jan–Feb` Trough):**
   - Wholesale retail buyers stock up ahead of Christmas during September (`Seasonal Index = 1.2027`), October (`1.3830`), and November (`1.8316`, reaching an all-time monthly record of **`£1,427,124.54` Net Revenue** in `2011-11`).
   - Once holiday retail inventory is delivered by early December (`Seasonal Index = 0.9973`), wholesale reorders drop sharply in January (`0.7683`) and hit an annual trough in February (`0.6652`, e.g., `£499,464.35` in `2011-02`).
3. **Pareto Concentration in Both Customers (`VIP`) and Products (`Core Stars`):**
   - **Customer Pareto:** In our 6-segment RFM model (`5,832` positive-net scored buyers), **`1,327` `VIP` buyers (`22.75%`)** generate **`£11,409,138.60` (`69.73%` of registered net revenue)**, and the **top 10 whale accounts alone contribute `£2,660,068.11` (`14.05%` of company net revenue)**. Combined with **`1,157` `Loyal` buyers (`£2,490,944.06`, `15.22%`)**, the top two segments drive **`84.95%` of registered net sales**.
   - **Product Pareto:** In our 4-Quadrant Product Matrix (`4,705` positive-net SKUs), **`1,953` `Core Stars` (`41.51%` of SKUs)** generate **`£17,031,323.00` (`89.98%` of net revenue)** and **`89.70%` of physical volume**, while the top **`1,037` ABC Class A SKUs (`22.04%`)** drive **`79.99%` (`£15,140,029.08`)** of revenue.
4. **International Export Orders Carry `1.84x` Higher Basket Size Than UK Domestic Orders:**
   - Because cross-border wholesale buyers consolidate shipments to amortize freight costs, international export Gross AOV reaches **`£853.19`** (`£909.86` across the 5 Strong Export Markets: `EIRE`, `Netherlands`, `Germany`, `France`, `Australia`) compared to **`£464.32`** in the UK domestic market—and export orders suffer a lower cancellation loss rate (**`2.97%` vs. `3.76%` in the UK**).

---

## 3. Where Is the Problem? (Problem Localization & Value Leakage Map)

Our diagnostic audit localized **five major profit, cash-flow, and operational leakages** across the enterprise:

| Problem Domain | Localized Entity / Segment | Empirical Magnitude of Leakage | Specific Evidence from Dataset |
| :--- | :--- | :---: | :--- |
| **1. Mega-Order & Merchandise Cancellations (`BP-SAL-02`, `RSK-003`)** | `7,405` Cancelled `'C'` Invoices (`15.78%` of invoices) | **`-£716,425.97`** (`3.65%` of Gross Demand) | Two single whale order cancellations—SKU `23843` *Paper Craft Little Birdie* (`£168,469.60` in Dec 2011, `100%` cancel rate) and SKU `23166` *Medium Ceramic Top Storage Jar* (`£77,183.60` in Jan 2011, `98.8%` cancel rate)—account for **`£245,653.20` (`34.29%`)** of all company cancellations! |
| **2. High-Value Customer Churn in `At Risk` & `Lost` Segments (`BP-CUS-02`, `RSK-004`)** | `476` `At Risk` Buyers + `1,983` `Lost` Buyers | **`£1,327,832.69`** At-Risk Pool (`+ £741,044.37` Lost) | `476` `At Risk` accounts have high historical frequency (`6.31` orders) and high spend (`£2,789.56` avg LTV) but have not ordered in **`358.7` days on average** and suffered a **`5.47%` return rate** (`3.1x` higher than `Loyal` `1.74%`). |
| **3. Catalog Bloat & Dead-Stock Working Capital Lock-Up (`BP-PRD-02`, `RSK-008`)** | `1,954` Quadrant 4 `Dead Stock` SKUs (`41.53%` of catalog) | **`£607,275.76`** (`3.21%` of Net Rev across `41.53%` of SKUs) | `1,954` Low-Revenue / Low-Volume SKUs have a median revenue of just `£205.68/SKU` (`2,411` Class-C SKUs = `51.24%` of catalog yield only `5.00%` of sales, and `999` SKUs had `£0` sales in 2011). |
| **4. Unmonitored Warehouse Shrinkage & Non-Merchandise Deficit (`BP-OPS-01`, `RSK-009/010`)** | `3,393` Write-Off Rows + `5,768` Finance Fee Rows | **`-569,314` Written-Off Units** & **`-£71,901.95` Net Fee Deficit** | `3,393` warehouse damage/lost write-off transactions (`Price = £0.00`) destroyed `569,314` physical units without cost valuation in ERP, while manual credits (`M = -£83.3k` net on commercial accounts / `-£594.8k` total manual adjustments) and bad debt (`B = -£147,614.08`) erased postage fee collections. |
| **5. UK Geographic Over-Reliance & Tier 3B Export Pullback (`BP-SAL-05`, `RSK-006/016`)** | UK (`85.43%` share) & Tier 3B Exports (`Sweden, Denmark, Channel Islands, Austria`) | **`85.43%` Single-Market Risk** & **`-39.16%` Tier 3B YoY Drop** | Despite export baskets being `1.84x` larger than UK baskets, `42` export countries generate only `14.57%` (`£2,758,493.12`) of company net revenue, and 4 Tier 3B mid-tier European markets declined `-39.16%` YoY (`£127,543.30` $\to$ `£77,598.89`). |

---

## 4. What Should Management Do? (Prescriptive 30/60/90-Day Action Plan)

Grounded in our **Phase 25 Rule-Based Recommendation Engine ([business_recommendations.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/business_recommendations.csv) — `24` prescriptions across `12` `IF-AND-THEN` rules)** and **Phase 26 Statistical Sales Forecast (`SA-ES`)**, management should execute the following **prioritized 30/60/90-day roadmap**:

```mermaid
flowchart LR
    A["DAYS 1-30: PROTECT & STOP BLEEDING\n• Whale Order Verification Gate (REC-007)\n• Quarantine Defective Cherry Lights (REC-008)\n• 476 At-Risk Buyer Win-Back Sprint (REC-010)\n• Q1 2012 SA-ES Purchasing Cap (£1.86M)"] --> B["DAYS 31-60: OPTIMIZE & CROSS-SELL\n• Bundle Decaying Flagships (REC-001/002)\n• Motif Collection Packs for Loyal (REC-003)\n• Freeze POs on 1,500 Class-C SKUs (REC-005)\n• Convert Guest Whales to Trade IDs (REC-014)"]
    B --> C["DAYS 61-90: EXPAND & SCALE\n• Protect EIRE/NL Distributors (REC-015)\n• Scale 5 Strong & 9 Growing Exports (REC-016)\n• Stabilize 4 Tier 3B Markets (REC-017)\n• Parameterize Dynamic Cutoff (RSK-014)"]
```

### Priority Action Matrix by Department Owner

| Horizon | Recommendation IDs & Rules | Prescribed Management Intervention | Assigned Owner | Quantified Annual Impact (*Proposed / Assumed*) |
| :---: | :---: | :--- | :--- | :---: |
| **Days 1–30 (`Critical`)** | `REC-007..009` (`RULE-REC-06..08`) | **Enforce B2B Whale Order Verification Gate & Packaging/QA Controls:** Require written buyer confirmation + `25%` deposit on single lines `> £5,000` or `> 2,500` units (`23843`, `23166`); quarantine defective `79323W`/`79323P` Cherry Lights (`35.6%` cancel rate); upgrade to double-wall cartons on fragile glass/cabinets. | `STK-03` Operations Mgr & `STK-02` Sales Mgr | **`£160,000 – £250,000`** *(avoided whale returns & breakage credit notes)* |
| **Days 1–30 (`Critical`)** | `REC-010..011` (`RULE-REC-09`) | **Launch 14-Day 'At Risk' Win-Back Sprint & Early Churn Trigger:** Deploy personal account-manager service recovery to the **`476` `At Risk` buyers** (`£1,327,832.69` pool, starting with return-impacted accounts `#16754`, `#13093`, `#17850`) + set 45-day VIP / 90-day Loyal inactivity alerts. | `STK-05` Marketing Mgr & `STK-02` Sales Mgr | **`£370,000`** *(`£265k` At-Risk reactivation at 20% + `£105k` VIP/Loyal protection)* |
| **Days 1–30 (`Critical`)** | `Phase 26 SA-ES` & `REC-019..020` | **Align `2012-Q1` Procurement with `SA-ES` Forecast (`£1,862,091.29`) & Ring-Fence Q4 Stock:** Scale down Jan/Feb 2012 purchasing using seasonal indices (`Jan = 0.7683`, `Feb = 0.6652`, `Mar = 0.9291`) rather than flat `SMA-3` (`£3.50M`), while ring-fencing `+25%` Class-A safety stock ahead of Q4. | `STK-03` Operations Mgr & `STK-04` Finance Mgr | **`£1,638,074.20` Q1 over-order avoided** + **`£340k–£390k`** seasonal protection |
| **Days 31–60 (`High`)** | `REC-001..005` (`RULE-REC-01..04`) | **Revitalize Flagships, Cross-Sell Bundles & Clear Dead Stock:** Bundle `#2` SKU `85123A` (`-37.87%` YoY) with companion `21733` (`1,242` shared baskets) and `#1` SKU `22423` with `22699`; launch 4-SKU Jumbo/Lunch Bag packs (`REC-003`); enforce inner-carton MOQs on sub-`£1.00` Traffic Builders (`REC-004`); freeze reorders on `1,500` Class-C Dead-Stock SKUs (`REC-005`). | `STK-02` Sales Mgr & `STK-03` Operations Mgr | **`£325,000 – £415,000`** *(recovered flagship sales, cross-sell lift & picking/carrying savings)* |
| **Days 31–60 (`High`)** | `REC-012..014`, `REC-022`, `REC-024` | **Convert Guest Whales (`£2.57M`), Nurture One-Time Buyers & Govern Write-Offs/Credits:** Offer trade-account credit terms to high-AOV Guest checkouts (`£881.34` Gross AOV); automate 30-day 2nd-order nursery for `1,618` one-time buyers; require ERP reason codes/unit cost on `Price = £0` write-offs and Finance sign-off on Manual `'M'` credits `> £1,000`. | `STK-05` Marketing Mgr & `STK-04` Finance Mgr | **`£463,311+`** *(repeat LTV conversion, Guest retention, print savings & credit governance)* |
| **Days 61–90 (`High / Medium`)** | `REC-015..018` & `RSK-014` | **Expand Strong/Growing EU Exports, Stabilize Tier 3B & Close `RSK-014`:** Protect master distributors in `EIRE` & `Netherlands` (`£1.22M` protected); scale euro freight tiers across the `5` Strong (`+12.03%` YoY) and `9` Growing (`+63.26%` YoY) export markets; run distributor check-ins in Sweden/Denmark/Channel Islands/Austria (`-39.16%` YoY); parameterize dynamic partial-month cutoff in `config.py`. | `STK-02` Sales Mgr, `STK-09` IT Team & `STK-01` Owner | **`£372,000+` export lift/avoided waste** + **`£1.22M` distributor base protected** |

---

## 5. What Should Be Monitored? (Continuous Governance & Early-Warning Control)

To ensure these gains are sustained in daily operations, management will govern the business through a **four-tier automated monitoring cadence**:

1. **Daily & Weekly Automated Exception Alerts ([business_alerts.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/business_alerts.csv) — `49` Active Triggers):**
   - **`Cancellation_Alert` (`13` active):** Immediate escalation to `STK-03` (Operations Manager) whenever any SKU's cancellation rate exceeds threshold or monthly company cancellation loss exceeds `4.0%`.
   - **`Customer_Alert` (`15` active):** Weekly CRM digest to `STK-05` (Marketing Manager) flagging high-value accounts crossing inactivity thresholds (`45` days for `VIP`, `90–180` days for `Loyal`/`At Risk`).
   - **`Product_Alert` (`13` active):** Monthly merchandising alert to `STK-02/03` whenever any top Core Star SKU drops `>= 20.0%` YoY (`ALT-PRD-001` on `85123A`, `ALT-PRD-002` on `22423`).
   - **`Sales_Alert` (`8` active):** Monthly executive alert to `STK-01/02` whenever full-month Net Revenue drops `>= 10.0%` MoM (`Partial_Cutoff_Month` `2011-12` automatically excluded).
2. **Weekly & Monthly Power BI 4-Page Dashboard Review ([21_Power_BI_Dashboard_Design.md](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/21_Power_BI_Dashboard_Design.md)):**
   - **Monday Morning Commercial Standup:** Review **Page 1 (Executive Dashboard)** and **Page 2 (Sales & Geographic Dashboard)** across the 12 core KPIs and 25 verified DAX measures.
   - **Bi-Weekly CRM & Operations Review:** Review **Page 3 (Customer RFM Dashboard)** to track `At Risk` $\to$ `Loyal` reactivation and **Page 4 (Product & Operations Dashboard)** to track Quadrant 4 Dead-Stock liquidation and cancellation rates.
3. **Monthly Single-Command Pipeline, UAT & RTM Gate ([pipeline.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/pipeline.py), [run_uat_suite.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/run_uat_suite.py), [build_rtm.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_rtm.py)):**
   - Execute `python python/pipeline.py` (`23.17s` end-to-end SLA) followed by `run_uat_suite.py` (`29` UAT checks: `28 PASS`, `1 CONDITIONAL PASS`, `0 FAIL`) and `build_rtm.py` (`30/30` baselined requirements covered = `100.0%`) at every month-end close to guarantee **`£0.00` cross-platform revenue variance**.
4. **Quarterly Risk Register Governance ([29_Risk_Register.md](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/29_Risk_Register.md)):**
   - Track the **`8` Open Business & Technical Risks** (`RSK-003..006`, `RSK-008`, `RSK-012`, `RSK-014`, `RSK-016`), including closing out `RSK-014` (`UAT-026` dynamic partial-month cutoff parameterization in `config.py`) before onboarding 2012+ transaction batches.
