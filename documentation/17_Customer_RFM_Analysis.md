# Phase 17: Customer Analysis & RFM (Recency, Frequency, Monetary) Segmentation

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Dataset:** UCI Online Retail II (`1,067,371` raw rows $\rightarrow$ `1,033,036` deduplicated rows $\rightarrow$ `1,021,254` Layer 3 Commercial Merchandise rows)  
**Reference Snapshot Date:** `2011-12-10` ($\max(\text{InvoiceDate}) + 1\text{ day}$, per Business Rule `BR-10`)  
**Phase Status:** Completed & Verified  

---

## 1. Executive Summary & Population Reconciliation

In **Phase 17**, we transition from company-wide KPI monitoring (Phase 16) to **Customer-Level Behavioral Intelligence** using **RFM (`Recency`, `Frequency`, `Monetary`) Analysis**. Rather than treating all customers as an undifferentiated average, RFM scores every identifiable registered customer across three empirical behavioral dimensions and classifies them into **6 actionable CRM segments**: **`VIP`**, **`Loyal`**, **`Potential Loyal`**, **`New`**, **`At Risk`**, and **`Lost`**.

### 1.1 Complete Customer Population Reconciliation (Why Every Account Is Accounted For)
A common failure in portfolio analytics projects is silently dropping customers without reconciling the population against the raw database. Below is the exact mathematical reconciliation of every customer identifier in the `SROB-DSS` database:

| Population Tier | Unique Customer IDs | Completed Orders | Gross Merchandise Revenue (£) | Cancelled Merchandise Revenue (£) | Net Merchandise Revenue (£) | Analytical Treatment in Phase 17 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Scored Active Positive-Net Registered Buyers** | **`5,832`** | `36,573` | `£17,062,051.12` | `-£700,466.24` | **`£16,361,584.88`** | **Scored 1–5 via `NTILE(5)`** & assigned to the 6 core RFM segments (`VIP`, `Loyal`, `At Risk`, `New`, `Potential Loyal`, `Lost`). |
| **2. Net-Zero / Net-Negative Registered Buyers** | **`20`** | `21` | `£6,531.60` | `-£8,081.06` | **`-£1,549.46`** | Completed $\ge 1$ purchase (`21` orders), but subsequent returns equaled or exceeded gross spend. Tracked in Tier 8 (`Net-Negative / Full-Return Buyer`) for quality dispute resolution; excluded from `NTILE(5)` positive spend quantiles. |
| **3. Return-Only Registered Accounts (Pre-Window Origin)** | **`23`** | `0` | `£0.00` | `-£1,406.13` | **`-£1,406.13`** | Placed their original order prior to `2009-12-01` (before dataset start) and only appear in the 2009–2011 ledger with `'C'` credit returns. Tracked in Tier 7 (`Return-Only`). |
| **Total Layer 3 Commercial Registered Customers** | **`5,875`** | **`36,594`** | **`£17,068,582.72`** | **`-£709,953.43`** | **`£16,358,629.29`** | **100% of registered accounts active in physical merchandise (`Is_Merchandise = 1`).** |
| **4. Non-Merchandise-Only Registered IDs (Layer 2 Finance)** | **`67`** | `0` (Merch) | `£0.00` | `£0.00` | **`£0.00`** (Merch) | Appear only in Layer 2 `Analytics_Scope = 'Finance'` (manual discounts `'D'`, samples `'S'`, or postage/fee adjustments without merchandise). |
| **Total Registered Customer IDs in SQL `Customers` Table** | **`5,942`** | **`36,594`** | **`£17,068,582.72`** | **`-£709,953.43`** | **`£16,358,629.29`** | All identifiable registered accounts (`Customer_ID > 0`). |
| **5. Unregistered Guest Checkout Pool (`Customer_ID = 0`, `BR-05`)** | **`1` Surrogate Pool (`ID = 0`)** | **`2,922`** | **`£2,575,278.90`** | **`-£6,472.54`** | **`£2,568,806.36`** | **Retained in Total Company Sales (`13.57%` of Net Revenue)**, but **strictly excluded from individual RFM scoring** so `2,922` unlinked guest checkouts do not merge into a fake `"£2.57M Super-VIP"`. |
| **Grand Total Layer 3 Commercial Merchandise** | **`5,875` Reg + Guest Pool** | **`39,516`** | **`£19,643,861.62`** | **`-£716,425.97`** | **`£18,927,435.65`** | **100% reconciled with Phase 10, Phase 14 SQL, Phase 15 Excel, and Phase 16 KPIs.** |

---

## 2. RFM Methodology & Non-Arbitrary Threshold Justification

### 2.1 Defining the Three RFM Metrics
For every registered customer $i$ with at least one completed merchandise purchase (`Completed_Orders >= 1`) and positive net realized spend (`Monetary_Net_GBP > 0`, $N = 5,832$):

1. **Recency ($R_i$, in Calendar Days):**
   $$R_i = \text{DATEDIFF}\left(\text{'2011-12-10'}, \max_{t \in \text{Completed}_i}(\text{InvoiceDateKey}_{i,t})\right)$$
   - Measures how many days have elapsed since the customer's most recent completed purchase relative to our deterministic snapshot date **`2011-12-10`** (1 day after the dataset's final transaction on `2011-12-09`).
   - **Directionality:** **Lower $R_i$ is better** (a customer who bought 2 days ago is highly active and receives `R_Score = 5`; a customer who bought 600 days ago is dormant and receives `R_Score = 1`).

2. **Frequency ($F_i$, in Distinct Completed Merchandise Orders):**
   $$F_i = \text{COUNT}\left(\text{DISTINCT } \text{Invoice}_{i,t} \mid \text{InvoiceStatus} = \text{'Completed'} \land \text{Is\_Merchandise} = 1\right)$$
   - Counts distinct completed order invoices rather than line items, preventing a single 100-item basket from artificially inflating order frequency.
   - **Directionality:** **Higher $F_i$ is better** (`F_Score = 5` represents top-quintile repeat buyers).

3. **Monetary Value ($M_i$, in Net Realized Merchandise Spend £):**
   $$M_i = \sum_{t \in \text{Merch}_i} \text{Revenue}_{i,t} = \text{Gross\_Revenue}_i - \text{Cancelled\_Revenue}_i$$
   - Uses **Net Realized Merchandise Spend (£)** rather than Gross Spend. Why? Because customers such as `16446` (`PAPER CRAFT , LITTLE BIRDIE`, `£168,469.60` Gross $\rightarrow$ `-£168,469.60` Cancelled $\rightarrow$ `£2.90` Net!) or `12346` (`MEDIUM CERAMIC TOP STORAGE JAR`, `£77,556.48` Gross $\rightarrow$ `-£77,183.60` Cancelled $\rightarrow$ `£372.88` Net!) would falsely rank as top Monetary VIPs under Gross Revenue despite returning almost 100% of their purchases!
   - **Directionality:** **Higher $M_i$ is better** (`M_Score = 5` represents top-quintile revenue contributors).

---

### 2.2 Why We Use `NTILE(5)` Empirical Quintiles Instead of Arbitrary Cutoffs
In retail datasets with a hybrid B2B wholesale + B2C boutique customer base, **Frequency** and **Monetary Spend** follow a heavily right-skewed Pareto distribution:
- **Monetary Net Spend** spans from **`£2.90`** to **`£578,408.64`** (mean `£2,805.48` vs. median `£655.69`).
- **Order Frequency** spans from **`1` order** to **`373` completed orders** (mean `6.27` orders vs. median `3.0` orders).

If an analyst arbitrarily picked round numbers (e.g., *"Monetary > £10,000 = Score 5"*), fewer than 4% of customers would qualify. Instead, we use **non-parametric `NTILE(5)` quintile partitioning**, which sorts all **`5,832`** eligible buyers and divides them into **5 equal-sized 20% population buckets** (`1,167`, `1,167`, `1,166`, `1,166`, and `1,166` buyers per quintile):
- **Deterministic Tie-Breaking Rules (Identical in SQL and Python):**
  - `R_Score = NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC)`
  - `F_Score = NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net_gbp ASC, customer_id ASC)`
  - `M_Score = NTILE(5) OVER (ORDER BY monetary_net_gbp ASC, frequency_orders ASC, customer_id ASC)`
  - Note on `F_Score` tie-breaking: Because `1,600` positive-net buyers have exactly `1` completed order (`27.4%` of the scored base), ordering ties by `monetary_net_gbp ASC` places the lowest-spending 1-order buyers (`1,167` customers spending `£2.90–£336.44`) into `F_Score = 1`, while higher-spending 1-order buyers (`433` customers) and 2-order buyers (`734` customers) populate `F_Score = 2`.

### 2.3 Empirical `NTILE(5)` Quintile Cutoff Table (`N = 5,832` Scored Buyers)

| Quintile Score | Population Share | Buyers in Bucket | Recency ($R_i$) Range (Days Since Last Order) | Recency Median | Frequency ($F_i$) Range (Completed Orders) | Frequency Median | Monetary Net ($M_i$) Range (£ Net Spend) | Monetary Median (£) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Score 5 (Top 20%)** | `80% – 100%` | `1,166` | **`1` to `20` days** | `9.0` days | **`8` to `373` orders** | `13.0` orders | **`£2,849.83` to `£578,408.64`** | `£5,257.55` |
| **Score 4 (60% – 80%)** | `60% – 80%` | `1,166` | **`20` to `59` days** | `34.0` days | **`4` to `8` orders** | `6.0` orders | **`£1,180.47` to `£2,846.13`** | `£1,749.26` |
| **Score 3 (40% – 60%)** | `40% – 60%` | `1,166` | **`59` to `186` days** | `95.5` days | **`2` to `4` orders** | `3.0` orders | **`£594.00` to `£1,180.34`** | `£843.97` |
| **Score 2 (20% – 40%)** | `20% – 40%` | `1,167` | **`186` to `409` days** | `307.0` days | **`1` to `2` orders** | `2.0` orders | **`£278.34` to `£593.61`** | `£397.15` |
| **Score 1 (Bottom 20%)** | `0% – 20%` | `1,167` | **`409` to `739` days** | `531.0` days | **`1` order (One-Time)** | `1.0` order | **`£2.90` to `£277.94`** | `£159.55` |

---

## 3. Formal 6-Tier Customer Segmentation Rules & Empirical Results

### 3.1 Hierarchical Segment Assignment Logic (`CASE` Evaluation Order)
Each scored customer receives an individual 3-digit cell code (`RFM_Cell_Code` from `'111'` to `'555'`) and an additive total score (`RFM_Total_Score` from `3` to `15`). Customers are mapped into the **6 required business segments** using the following deterministic hierarchy:

| Priority | RFM Segment | Formal Mathematical Rule | Business Rationale |
| :---: | :--- | :--- | :--- |
| **1** | **`1. VIP`** | `R_Score >= 4 AND F_Score >= 4 AND M_Score >= 4` | Bought within the last `59` days, placed `4+` completed orders (typically `8–373`), and spent `£1,180.47+` net. These are our core B2B wholesale accounts and premier retail champions. |
| **2** | **`2. Loyal`** | `R_Score >= 3 AND F_Score >= 3 AND M_Score >= 3` *(and not VIP)* | Active within `186` days, `2+` completed orders, and `£594.00+` net spend. Consistent repeat buyers who form the stable backbone of recurring revenue and can be upsold into `VIP`. |
| **3** | **`3. At Risk`** | `R_Score <= 2 AND (F_Score >= 4 OR M_Score >= 4)` | Historically high-frequency (`4+` orders) or high-spending (`£1,180.47+`) customers who have **not placed an order in `186` to `739` days** (average `358.7` days inactive). High-priority retention emergencies. |
| **4** | **`4. New`** | `R_Score >= 4 AND F_Score = 1` | Acquired within the last `59` days (average `29.5` days) with **only `1` completed order** and modest initial basket size (`£2.90–£336.44`). In the critical 30-day onboarding window. |
| **5** | **`5. Potential Loyal`** | `R_Score >= 3 AND (F_Score >= 2 OR M_Score >= 2)` *(and not VIP/Loyal/New)* | Active within `186` days (average `64.4` days) with `1–3` orders or mid-tier initial spend (`£278+`). Promising accounts that need frequency nurturing to become `Loyal`. |
| **6** | **`6. Lost`** | `ELSE` *(Remaining low-R, low-F, low-M buyers)* | Dormant for `186–739` days (average `420.8` days) with low historical frequency (average `1.59` orders) and low spend (average `£373.70`). Low ROI for high-cost sales outreach. |

---

### 3.2 Empirical RFM Segment Performance Summary (`5,832` Scored Positive-Net Buyers)

| RFM Segment | Customer Count | % of Scored Customers | Completed Orders | % of Scored Orders | Avg Recency (Days) | Avg Frequency (Orders) | Avg Monetary Net (£) | Segment Gross Revenue (£) | Segment Cancelled Revenue (£) | Segment Net Revenue (£) | % of Registered Net Revenue | % of Total Company Net Revenue | Segment Gross AOV (£) | Cancel Loss Rate % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`1. VIP`** | **`1,327`** | **`22.75%`** | `21,973` | `60.08%` | `20.1` | `16.56` | `£8,597.69` | `£11,714,965.06` | `£305,826.46` | **`£11,409,138.60`** | **`69.73%`** | **`60.28%`** | `£533.15` | `2.61%` |
| **`2. Loyal`** | **`1,157`** | **`19.84%`** | `6,684` | `18.28%` | `73.8` | `5.78` | `£2,152.93` | `£2,535,139.09` | `£44,195.03` | **`£2,490,944.06`** | **`15.22%`** | **`13.16%`** | `£379.28` | `1.74%` |
| **`3. At Risk`** | **`476`** | **`8.16%`** | `3,004` | `8.21%` | `358.7` | `6.31` | `£2,789.56` | `£1,404,619.00` | `£76,786.31` | **`£1,327,832.69`** | **`8.12%`** | **`7.02%`** | `£467.58` | `5.47%` |
| **`4. New`** | **`165`** | **`2.83%`** | `165` | `0.45%` | `29.5` | `1.00` | `£192.05` | `£31,864.71` | `£175.65` | **`£31,689.06`** | **`0.19%`** | **`0.17%`** | `£193.12` | `0.55%` |
| **`5. Potential Loyal`** | **`724`** | **`12.41%`** | `1,589` | `4.34%` | `64.4` | `2.19` | `£498.53` | `£538,011.26` | `£177,075.16` | **`£360,936.10`** | **`2.21%`** | **`1.91%`** | `£338.58` | `32.91%`* |
| **`6. Lost`** | **`1,983`** | **`34.00%`** | `3,158` | `8.63%` | `420.8` | `1.59` | `£373.70` | `£837,452.00` | `£96,407.63` | **`£741,044.37`** | **`4.53%`** | **`3.92%`** | `£265.18` | `11.51%`* |
| **Total Scored Base** | **`5,832`** | **`100.00%`** | **`36,573`** | **`100.00%`** | **`201.3`** | **`6.27`** | **`£2,805.48`** | **`£17,062,051.12`** | **`£700,466.24`** | **`£16,361,584.88`** | **`100.00%`** | **`86.44%`** | **`£466.52`** | **`4.11%`** |

*> **Note on Segment Cancel Rates (`Potential Loyal = 32.91%` and `Lost = 11.51%`):** Why does `Potential Loyal` show `£177,075.16` in cancelled revenue? Because customer `16446` (`R=5, F=2, M=1`, net spend `£2.90`) placed and cancelled the single largest order in the dataset (`Invoice 581483 / C581484` on `2011-12-09` for `80,995` units of `23843 PAPER CRAFT , LITTLE BIRDIE` = `£168,469.60`), and customer `12346` (`R=2, F=2, M=2` in `Lost`, net spend `£372.88`) placed and cancelled `74,215` units of `23166 MEDIUM CERAMIC TOP STORAGE JAR` (`£77,183.60`). Because our Monetary score uses **Net Realized Spend**, neither account polluted the `VIP` tier!*

---

### 3.3 Pareto Concentration & Repeat vs. One-Time Structural Insights

```mermaid
flowchart LR
    subgraph TotalCo["Total Company Net Merchandise Revenue (£18,927,435.65)"]
        direction TB
        Reg["Registered Customers (Customer_ID > 0)\n5,875 Accounts | 36,594 Orders\n£16,358,629.29 Net (86.43%)"]
        Guest["Unregistered Guest Pool (Customer_ID = 0)\n2,922 Completed Orders\n£2,568,806.36 Net (13.57%)"]
    end

    subgraph RegSplit["Registered Loyalty Breakdown (BR-09)"]
        direction TB
        Rep["Repeat Buyers (>= 2 Orders)\n4,234 Buyers (72.35% of active)\n£15,817,407.62 Net (96.69% of Reg / 83.57% of Co.)"]
        One["One-Time Buyers (1 Order)\n1,618 Buyers (27.65% of active)\n£542,627.80 Net (3.32% of Reg / 2.87% of Co.)"]
        RetOnly["Return-Only Accounts (0 Completed)\n23 Accounts\n-£1,406.13 Net (-0.01%)"]
    end

    subgraph Pareto["Pareto Revenue Concentration (5,832 Positive-Net Buyers)"]
        direction TB
        P1["Top 1% (58 VIP Accounts) = £5,080,970.98 (31.05% of Reg Net)"]
        P5["Top 5% (292 VIP Accounts) = £8,367,699.02 (51.14% of Reg Net)"]
        P10["Top 10% (583 Accounts) = £10,336,230.30 (63.17% of Reg Net)"]
        P20["Top 20% (1,166 Accounts) = £12,548,577.16 (76.70% of Reg Net)"]
    end

    Reg --> RegSplit
    Rep --> Pareto
```

1. **Extreme B2B Pareto Concentration:**
   - The **Top 1% of registered buyers (`58` accounts)** generate **`£5,080,970.98` (`31.05%` of all registered net revenue)**.
   - The **Top 5% (`292` accounts)** generate **`£8,367,699.02` (`51.14%`)**—more than the remaining `5,540` customers combined!
   - The **Top 20% (`1,166` accounts)** generate **`£12,548,577.16` (`76.70%`)**, and the **`1,327` `VIP` segment buyers (`22.75%`)** together with **`1,157` `Loyal` buyers (`19.84%`)** account for **`84.95%` (`£13,900,082.66`)** of total registered net revenue.
2. **The Repeat Buyer Engine (`BR-09`):**
   - Out of `5,852` registered buyers with at least 1 completed order, **`4,234` (`72.35%`) are Repeat Buyers (`>= 2` orders)**, generating **`£15,817,407.62` (`83.57%` of Total Company Net Revenue / `96.69%` of Registered Net Revenue)**.
   - Conversely, **`1,618` One-Time Buyers (`27.65%`)** generate just **`£542,627.80` (`2.87%` of Company Net Revenue)**. Converting a 1st-time buyer into a 2nd-time buyer increases expected customer lifetime value (`LTV`) from **`£335.37`** (`One-Time` avg) to **`£3,735.81`** (`Repeat` avg)—an **`11.1x` lifetime revenue multiplier**!

---

## 4. Deliverable 1 — Python Implementation

The Python RFM segmentation engine is implemented in [customer_segmentation.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/customer_segmentation.py) and outputs three machine-readable artifacts:
1. [customer_rfm_segments.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/customer_rfm_segments.csv) (`5,875` rows $\times$ `29` columns — full customer master with `Recency_Days`, `Frequency_Orders`, `Monetary_Gross_GBP`, `Monetary_Cancelled_GBP`, `Monetary_Net_GBP`, `R_Score`, `F_Score`, `M_Score`, `RFM_Cell_Code`, `RFM_Total_Score`, `RFM_Segment`, `Avg_Interpurchase_Days`, and `Prescribed_Business_Action`).
2. [rfm_segment_summary.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/rfm_segment_summary.csv) (`6` rows $\times$ `24` columns — segment-level executive summary).
3. [rfm_analysis_profile.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/rfm_analysis_profile.json) (complete JSON audit profile including quintile cutoffs, Pareto metrics, Top 20 VIPs, and Top 20 At-Risk accounts).

---

## 5. Deliverable 2 — SQL Implementation

The production SQL implementation resides in [customer_analysis.sql](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/sql/customer_analysis.sql) and is verified against our local relational database [srob_dss.sqlite](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/srob_dss.sqlite). It uses a 3-stage Common Table Expression (`CTE`) pipeline (`CustomerRFMBase` $\rightarrow$ `CustomerRFMScores` via `NTILE(5)` window functions $\rightarrow$ `CustomerSegments` via hierarchical `CASE` rules):

```sql
WITH CustomerRFMBase AS (
    SELECT
        s.customer_id,
        DATEDIFF('2011-12-10', MAX(CASE WHEN s.invoice_status = 'Completed' THEN s.date_key END)) AS recency_days,
        COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) AS frequency_orders,
        ROUND(SUM(s.revenue), 2) AS monetary_net_gbp,
        ROUND(SUM(s.gross_revenue), 2) AS monetary_gross_gbp
    FROM Sales s
    WHERE s.customer_id > 0
      AND s.is_merchandise = 1
      AND s.analytics_scope IN ('Sales', 'Returns')
    GROUP BY s.customer_id
    HAVING COUNT(DISTINCT CASE WHEN s.invoice_status = 'Completed' THEN s.invoice_no END) >= 1
       AND SUM(s.revenue) > 0
),
CustomerRFMScores AS (
    SELECT
        customer_id,
        recency_days,
        frequency_orders,
        monetary_net_gbp,
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net_gbp ASC, customer_id ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary_net_gbp ASC, frequency_orders ASC, customer_id ASC) AS m_score
    FROM CustomerRFMBase
),
CustomerSegments AS (
    SELECT
        customer_id,
        recency_days,
        frequency_orders,
        monetary_net_gbp,
        r_score,
        f_score,
        m_score,
        (r_score + f_score + m_score) AS rfm_total_score,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '1. VIP'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN '2. Loyal'
            WHEN r_score <= 2 AND (f_score >= 4 OR m_score >= 4) THEN '3. At Risk'
            WHEN r_score >= 4 AND f_score = 1 THEN '4. New'
            WHEN r_score >= 3 AND (f_score >= 2 OR m_score >= 2) THEN '5. Potential Loyal'
            ELSE '6. Lost'
        END AS rfm_segment
    FROM CustomerRFMScores
)
SELECT
    rfm_segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency_orders), 2) AS avg_frequency_orders,
    ROUND(AVG(monetary_net_gbp), 2) AS avg_monetary_net_gbp,
    ROUND(SUM(monetary_net_gbp), 2) AS segment_total_net_rev_gbp,
    ROUND(SUM(monetary_net_gbp) * 100.0 / SUM(SUM(monetary_net_gbp)) OVER (), 2) AS pct_of_registered_net_rev
FROM CustomerSegments
GROUP BY rfm_segment
ORDER BY rfm_segment;
```

---

## 6. Deliverable 3 — Excel Analysis (`Business_Analysis.xlsx` $\rightarrow$ `Customer_Analysis` Tab)

In [Business_Analysis.xlsx](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/excel/Business_Analysis.xlsx) (built via [build_excel_workbook.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_excel_workbook.py)), **Sheet 6 (`Customer_Analysis`)** provides managers with three live, formula-driven analytical tools:

1. **Interactive VIP Customer Lookup Tool (`Rows 4–6`, Input Cell `A6` with Data Validation Dropdown):**
   - Selecting any `Customer_ID` from the Top 100 dropdown in yellow cell `A6` (default `18102`) dynamically retrieves:
     - **Country (`B6`):** `=IFERROR(INDEX($C$19:$C$118,MATCH($A$6,$B$19:$B$118,0)),"Not in Top 100")`
     - **Loyalty Type (`C6`):** `=IFERROR(INDEX($D$19:$D$118,MATCH($A$6,$B$19:$B$118,0)),"N/A")`
     - **Completed Orders (`D6`):** `=IFERROR(SUMIFS($E$19:$E$118,$B$19:$B$118,$A$6),0)`
     - **Recency Days (`E6`):** `=IFERROR(SUMIFS($G$19:$G$118,$B$19:$B$118,$A$6),0)`
     - **Net Spend £ (`H6`):** `=F6-G6`
     - **Customer Gross AOV £ (`I6`):** `=IFERROR(F6/D6,0)`
     - **Automated CRM Action Flag (`J6`):** `=IF(E6>90,"URGENT: High-Value At-Risk Outreach!",IF(H6>=50000,"Assign Dedicated VIP Account Manager","Standard Loyalty Program"))`
2. **Table 6A (`Rows 8–15`): 6-Tier RFM Segment Summary Table:**
   - Displays all 6 RFM segments with dynamic share formulas (`=B10/SUM($B$10:$B$15)` for `% of Registered Buyers` and `=G10/SUM($G$10:$G$15)` for `% Share of Registered Net Revenue`) plus an embedded horizontal **Bar Chart (`RFM Customer Segments — Net Revenue (£)`)** anchored at cell `K8`.
3. **Table 6B (`Rows 17–118`): Top 100 Registered Customers Leaderboard:**
   - Ranks the Top 100 registered accounts with live Excel formulas for `Net Revenue (£)` (`=H19-I19`), `Gross AOV (£)` (`=IFERROR(H19/E19,0)`), `Retention Risk Flag` (`=IF(G19>90,"AT-RISK (>90d Inactive)","ACTIVE VIP (<90d)")`), and Conditional Formatting Data Bars on `J19:J118`.

---

## 7. Deliverable 4 — Power BI Visualization & High-Resolution Dashboard Chart

### 7.1 Rendered RFM Customer Segmentation Visual Dashboard (`2400 × 1480` PNG)
We generated a high-resolution visual dashboard chart saved to both [documentation/RFM_Customer_Segmentation_Chart.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/RFM_Customer_Segmentation_Chart.png) and [screenshots/RFM_Customer_Segmentation_Chart.png](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/screenshots/RFM_Customer_Segmentation_Chart.png) via [generate_rfm_chart_png.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/generate_rfm_chart_png.py).

### 7.2 Power BI Page 3 (`Customer & RFM Intelligence Dashboard`) Specification
In our Power BI Data Model (Phases 20–22), **Page 3 (`Customer Dashboard`)** binds directly to `DimCustomer` (enriched with columns from `customer_rfm_segments.csv`) and `FactSales`:
- **Top Ribbon (`6 KPI Cards`):**
  1. `Active Registered Buyers` (`5,852` buyers with completed orders; `5,832` positive-net scored)
  2. `Repeat Customer %` (`72.35%`) & `Repeat Revenue Share %` (`83.57%` of company / `96.69%` of registered)
  3. `VIP Segment Net Revenue` (`£11.41M` / `69.73%` of registered net revenue)
  4. `At-Risk Revenue Exposure` (`£1.33M` across `476` dormant high-value accounts)
  5. `Annual Customer Retention Rate (2010 → 2011)` (`63.16%`)
  6. `Guest Checkout Net Revenue` (`£2.57M` / `13.57%` of company net revenue)
- **Visual 3A (Clustered Dual Bar Chart):** `RFM_Segment` on Y-axis comparing `% of Registered Customers` vs. `% of Registered Net Revenue` (exposing the `22.75% VIP customers → 69.73% revenue` vs. `34.00% Lost customers → 4.53% revenue` asymmetry).
- **Visual 3B (Scatter / Bubble Chart):** `Avg_Recency_Days` (X-axis) vs. `Avg_Frequency_Orders` (Y-axis), with bubble size = `Segment_Net_Revenue_GBP` and color = `RFM_Segment`.
- **Visual 3C (Donut Chart):** Revenue split by `CustomerLoyaltyType` (`Repeat = 83.57%`, `Guest = 13.57%`, `One-Time = 2.87%`).
- **Visual 3D (Interactive Action Matrix Table):** Top VIPs & High-Value At-Risk Watchlist with conditional background icons on `Recency_Days > 90` and `Customer_Cancel_Rate_Pct > 5.0%`.

---

## 8. Deliverable 5 — Segment-by-Segment Business Action Playbook & Priority Watchlists

### 8.1 Comprehensive CRM & Account Management Action Matrix

| RFM Segment | Headcount & Revenue | Core Behavioral Diagnosis | Prescribed Marketing, Sales & Operations Playbook | Target KPI & Expected Business Impact |
| :--- | :--- | :--- | :--- | :--- |
| **`1. VIP`**<br>(`R>=4, F>=4, M>=4`) | **`1,327` buyers (`22.75%`)**<br>**`£11,409,138.60` (`69.73%`)** | Ultra-frequent B2B wholesale & premier retail accounts (`16.56` avg orders, `20.1d` avg recency, `£533.15` AOV, low `2.61%` return rate). Losing even 10 VIP accounts costs `£86k+` in annual revenue. | **1. Dedicated B2B Key Account Management:** Assign named account managers to the Top 100 VIPs (`£50k+` lifetime spend).<br>**2. Q4 Priority Stock Ring-Fencing:** Reserve safety stock on Top 20 Core Star SKUs (`22423`, `85123A`, `85099B`) in Sep–Nov so VIP orders never suffer stockout cancellations.<br>**3. Automated 45-Day Early-Warning Trigger:** Alert account manager immediately if a VIP crosses 45 days without ordering. | **Target:** Maintain `>92%` annual VIP retention and reduce VIP Q4 stockout cancellations from `2.61%` to `<1.80%` (`+£95k/yr` protected). |
| **`2. Loyal`**<br>(`R>=3, F>=3, M>=3`) | **`1,157` buyers (`19.84%`)**<br>**`£2,490,944.06` (`15.22%`)** | Consistent multi-order buyers (`5.78` avg orders, `73.8d` avg recency, `£2,152.93` avg spend) with the **lowest cancellation loss rate (`1.74%`)** in the company, but lower basket size (`£379.28` AOV vs. VIP `£533.15`). | **1. Tiered Volume Rebate Ladder:** Offer a `5%` retrospective rebate when annual net spend crosses `£3,000` (the `M_Score = 5` VIP threshold of `£2,849.83`).<br>**2. Cross-Sell Merchandise Bundles:** Recommend complementary multi-SKU packs (e.g., *Regency 3-Tier Cakestand + Teatime Cake Cases*, or *Red Retrospot Jumbo Bag + Lunch Bag sets*) at checkout to lift AOV from `£379` toward `£480+`. | **Target:** Graduate `15%` of `Loyal` buyers (`~175` accounts) into `VIP` within 12 months (`+£350k–£500k` incremental net revenue). |
| **`3. At Risk`**<br>(`R<=2, F>=4 or M>=4`) | **`476` buyers (`8.16%`)**<br>**`£1,327,832.69` (`8.12%`)** | Historically high-value repeat customers (`6.31` avg orders, `£2,789.56` avg net spend, `£467.58` AOV) who have been **inactive for `186–739` days** (mean `358.7` days). Notice their cancellation rate (`5.47%`) is **more than double** the `VIP` (`2.61%`) and `Loyal` (`1.74%`) rate—indicating many churned after a bad return/fulfillment experience! | **1. 14-Day Executive Win-Back Sprint:** Export the `476` At-Risk accounts (starting with the `15` accounts over `£10,000` lifetime spend) for direct phone/email outreach.<br>**2. Service Recovery & Dispute Audit:** Review each At-Risk customer's last `'C'` cancellation invoice before calling; offer a quality replacement credit or waived restocking fee.<br>**3. Time-Limited Restocking Voucher:** Offer a `10%` reactivation credit on orders `>= £500` placed within 21 days. | **Target:** Reactivate `20%` of `At Risk` buyers (`~95` accounts), recovering **`~£265,000`** in annual recurring wholesale orders. |
| **`4. New`**<br>(`R>=4, F=1`) | **`165` buyers (`2.83%`)**<br>**`£31,689.06` (`0.19%`)** | Recently acquired first-time buyers (`29.5d` avg recency, `1.00` order, `£192.05` avg spend, `0.55%` cancel rate). Without intervention, 1-order buyers often drift into `Lost`. | **1. Automated 30-Day Second-Order Onboarding Sequence:** Send a triggered onboarding email at Day 14 and Day 28 after first purchase with a `£20` credit on their 2nd order (`>= £150`).<br>**2. "Bestseller Starter Kit" Catalog:** Curate the Top 25 fastest-reselling giftware SKUs so new boutique retailers know exactly what sells best. | **Target:** Convert `35%+` of `New` 1st-time buyers to a 2nd order within 60 days (unlocking the `11.1x` Repeat LTV multiplier). |
| **`5. Potential Loyal`**<br>(`R>=3, F>=2 or M>=2`) | **`724` buyers (`12.41%`)**<br>**`£360,936.10` (`2.21%`)** | Recent/warm accounts (`64.4d` avg recency, `2.19` avg orders, `£498.53` net spend). Already crossed the 2-order threshold or mid-tier basket size, but order cadence is irregular. | **1. 45-Day Replenishment Cadence Reminders:** Trigger automated reorder reminders 45 days after each invoice featuring their previously purchased SKUs.<br>**2. Free-Shipping Basket Threshold (`£350+`):** Incentivize consolidating small `£200–£250` orders into `£350+` wholesale baskets. | **Target:** Lift average order frequency from `2.19` to `3.5+` orders/year, advancing `25%` (`~180` accounts) into `Loyal`. |
| **`6. Lost`**<br>(`R<=2, Low F & M`) | **`1,983` buyers (`34.00%`)**<br>**`£741,044.37` (`4.53%`)** | Largest segment by headcount (`34.00%` of customers), but dormant for **`420.8` days on average** with only `1.59` historical orders and `£373.70` lifetime spend. | **1. Strict Marketing Cost Containment:** Immediately stop sending expensive printed catalogs or allocating telesales hours to `Lost` accounts.<br>**2. Low-Cost Digital Seasonal Blast:** Include only in automated twice-yearly (Spring & Q4 Pre-Christmas) digital email blasts; sunset unengaged emails after 24 months. | **Target:** Reallocate `100%` of direct sales/print budget from `Lost` (`1,983` low-value accounts) to `At Risk` (`476` high-value accounts) and `VIP` retention. |

---

### 8.2 Top 15 Active VIP Customers Leaderboard (`RFM_Segment = '1. VIP'`)

| Rank | Customer ID | Country | Completed Orders ($F$) | Cancelled Orders | First Order Date | Last Order Date | Recency Days ($R$) | Gross Spend (£) | Cancelled Returns (£) | Net Realized Spend (£) ($M$) | Gross AOV (£) | RFM Cell Code |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **`18102`** | United Kingdom | `145` | `2` | `2009-12-01` | `2011-12-09` | `1` | `£580,987.04` | `£2,578.40` | **`£578,408.64`** | `£4,006.81` | `'555'` |
| **2** | **`14646`** | Netherlands | `145` | `7` | `2009-12-02` | `2011-12-08` | `2` | `£526,751.52` | `£3,548.78` | **`£523,202.74`** | `£3,632.77` | `'555'` |
| **3** | **`14156`** | EIRE | `144` | `38` | `2009-12-01` | `2011-11-30` | `10` | `£303,069.88` | `£5,294.87` | **`£297,775.01`** | `£2,104.65` | `'555'` |
| **4** | **`14911`** | EIRE | `373` | `93` | `2009-12-01` | `2011-12-08` | `2` | `£272,252.79` | `£13,730.36` | **`£258,522.43`** | `£729.90` | `'555'` |
| **5** | **`17450`** | United Kingdom | `51` | `4` | `2010-09-27` | `2011-12-01` | `9` | `£244,784.25` | `£11,140.34` | **`£233,643.91`** | `£4,799.69` | `'555'` |
| **6** | **`13694`** | United Kingdom | `143` | `15` | `2009-12-04` | `2011-12-06` | `4` | `£195,640.69` | `£5,249.19` | **`£190,391.50`** | `£1,368.12` | `'555'` |
| **7** | **`17511`** | United Kingdom | `60` | `24` | `2009-12-02` | `2011-12-07` | `3` | `£172,132.87` | `£3,628.43` | **`£168,504.44`** | `£2,868.88` | `'555'` |
| **8** | **`12415`** | Australia | `24` | `4` | `2010-06-30` | `2011-11-15` | `25` | `£144,033.37` | `£926.35` | **`£143,107.02`** | `£6,001.39` | `'455'` |
| **9** | **`16684`** | United Kingdom | `55` | `9` | `2009-12-07` | `2011-12-05` | `5` | `£147,142.77` | `£5,612.48` | **`£141,530.29`** | `£2,675.32` | `'555'` |
| **10** | **`15061`** | United Kingdom | `127` | `10` | `2009-12-01` | `2011-12-06` | `4` | `£126,387.57` | `£1,405.44` | **`£124,982.13`** | `£995.18` | `'555'` |
| **11** | **`15311`** | United Kingdom | `207` | `62` | `2009-12-01` | `2011-12-09` | `1` | `£114,671.42` | `£3,227.06` | **`£111,444.36`** | `£553.97` | `'555'` |
| **12** | **`13089`** | United Kingdom | `203` | `44` | `2009-12-02` | `2011-12-07` | `3` | `£113,416.91` | `£3,523.67` | **`£109,893.24`** | `£558.70` | `'555'` |
| **13** | **`17949`** | United Kingdom | `116` | `12` | `2009-12-02` | `2011-12-08` | `2` | `£107,833.48` | `£9,364.42` | **`£98,469.06`** | `£929.60` | `'555'` |
| **14** | **`16029`** | United Kingdom | `106` | `6` | `2009-12-08` | `2011-11-01` | `39` | `£109,620.87` | `£12,554.16` | **`£97,066.71`** | `£1,034.16` | `'455'` |
| **15** | **`14298`** | United Kingdom | `82` | `2` | `2009-12-11` | `2011-12-01` | `9` | `£91,194.49` | `£705.18` | **`£90,489.31`** | `£1,112.13` | `'555'` |

---

### 8.3 High-Value At-Risk & Inactive Watchlist (`Net Spend >= £10,000`, `Orders >= 5`, `Recency > 90 Days`)

Notice how our complementary SQL (`Q16`) and RFM (`3. At Risk`) watchlists flag **15 major wholesale accounts** (`£13.5k` to `£54.7k` lifetime net spend) that have gone silent for **`101` to `633` days**:
- **Tier A — Critically Dormant (`R_Score <= 2`, Inactive `186+` Days, Classified in `'3. At Risk'`):**
  1. **`Customer_ID = 16754` (United Kingdom):** `29` completed orders, `£54,692.82` Net Spend (`£2,258.62` AOV), last ordered `2010-12-02` (**`373` days inactive**, RFM `'255'`). Notice `£10,807.25` in cancelled returns (`16.5%` cancel rate)—strong signal of a fulfillment/quality dispute prior to churn!
  2. **`Customer_ID = 13093` (United Kingdom):** `55` completed orders, `£53,283.30` Net Spend (`£984.44` AOV), last ordered `2011-03-09` (**`276` days inactive**, RFM `'255'`).
  3. **`Customer_ID = 17850` (United Kingdom):** `155` completed orders, `£50,407.77` Net Spend (`£330.38` AOV), last ordered `2010-12-02` (**`373` days inactive**, RFM `'255'`).
  4. **`Customer_ID = 13902` (Denmark):** `5` completed orders, `£30,375.26` Net Spend (`£6,804.65` AOV), last ordered `2010-03-17` (**`633` days inactive**, RFM `'145'`).
  5. **`Customer_ID = 12482` (Sweden):** `27` completed orders, `£21,941.72` Net Spend (`£812.66` AOV), last ordered `2010-05-12` (**`577` days inactive**, RFM `'155'`).
  6. **`Customer_ID = 15808` (United Kingdom):** `21` completed orders, `£17,038.95` Net Spend, last ordered `2011-02-06` (**`307` days inactive**, RFM `'255'`).
  7. **`Customer_ID = 13564` (United Kingdom):** `36` completed orders, `£15,613.10` Net Spend, last ordered `2010-12-20` (**`355` days inactive**, RFM `'255'`).
  8. **`Customer_ID = 17448` (United Kingdom):** `41` completed orders, `£14,375.01` Net Spend, last ordered `2010-06-28` (**`530` days inactive**, RFM `'155'`).
  9. **`Customer_ID = 18087` (United Kingdom):** `16` completed orders, `£13,563.62` Net Spend, last ordered `2011-02-22` (**`291` days inactive**, RFM `'255'`).
- **Tier B — Early-Warning Slipping Loyal Accounts (`R_Score = 3`, Inactive `91–185` Days — Catch Before They Fall Into `'At Risk'`!):**
  10. **`Customer_ID = 13802` (United Kingdom):** `19` orders, `£25,491.56` Net Spend (`£1,382.06` AOV), last ordered `2011-07-24` (**`139` days inactive**, RFM `'355'`).
  11. **`Customer_ID = 13027` (United Kingdom):** `19` orders, `£17,143.20` Net Spend (`£907.33` AOV), last ordered `2011-08-18` (**`114` days inactive**, RFM `'355'`).
  12. **`Customer_ID = 16553` (United Kingdom):** `33` orders, `£16,500.12` Net Spend (`£502.55` AOV), last ordered `2011-06-29` (**`164` days inactive**, RFM `'355'`).
  13. **`Customer_ID = 16180` (United Kingdom):** `13` orders, `£16,170.27` Net Spend (`£1,249.99` AOV), last ordered `2011-08-31` (**`101` days inactive**, RFM `'355'`).
  14. **`Customer_ID = 12980` (United Kingdom):** `21` orders, `£15,909.39` Net Spend (`£773.61` AOV), last ordered `2011-07-05` (**`158` days inactive**, RFM `'355'`).
  15. **`Customer_ID = 15768` (United Kingdom):** `34` orders, `£15,307.26` Net Spend (`£450.26` AOV), last ordered `2011-08-16` (**`116` days inactive**, RFM `'355'`).
  - *Strategic Insight:* Because these 6 Tier-B accounts missed the entire Q4 2011 peak holiday restocking season (`Sep–Nov 2011`), flagging them at `>90` days (`Q16`) lets account managers intervene **before** they cross `186` days into full `At Risk` dormancy!
