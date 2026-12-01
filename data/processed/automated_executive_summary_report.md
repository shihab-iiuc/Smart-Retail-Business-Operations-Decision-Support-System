# Automated Pipeline Execution & Executive Business Summary Report

**System:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Entry-Point Command:** `python python/pipeline.py`  
**Total Pipeline Runtime:** `23.17 seconds` (`9 / 9` Stages Passed with `0` Errors)  
**Deterministic Dataset Reference Date:** `2011-12-10` (`BR-10`)  

---

## 1. End-to-End Pipeline Execution Telemetry (`9 Stages`)

| Stage # | Pipeline Stage Name | Python Module | Status | Runtime | Verified Stage Output Summary |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **Stage 1** | `Load Data` | `python/load_data.py` | **PASS** | `1.72s` | Loaded 1,067,371 raw rows across 2 sheets (2009-12-01 to 2011-12-09). |
| **Stage 2** | `Validate Data` | `python/data_validation.py` | **PASS** | `5.74s` | Schema valid (8 cols); detected 34,335 exact duplicates, 243,007 missing Customer IDs, 19,494 raw cancelled lines. |
| **Stage 3** | `Clean Data` | `python/data_cleaning.py` | **PASS** | `0.00s` | Archived 34,335 duplicates; partitioned 1,033,036 rows into Layer 3 Commercial (1,021,254), Ops (6,014), Finance (5,768). |
| **Stage 4** | `Transform Data` | `python/feature_engineering.py` | **PASS** | `0.03s` | Engineered 18 temporal & commercial features (33 total columns across 1,021,254 Layer 3 rows). |
| **Stage 5** | `Calculate KPIs` | `python/kpi_calculation.py (+ Phases 17-19)` | **PASS** | `12.49s` | Calculated 19 KPIs (£18,927,435.65 Net, £497.11 Gross AOV, 72.35% Repeat %, 63.16% Retention %), 5,875 Customer RFM rows, 4,738 Product rows, 43 Country rows. |
| **Stage 6** | `Update SQL & Star Schema` | `python/build_sql_database.py + verify_dax_measures.py` | **PASS** | `3.09s` | Verified 6 SQL tables in srob_dss.sqlite, 5 Power BI Star Schema CSVs (0 orphan FKs), and 25 DAX measures. |
| **Stage 7** | `Generate Excel` | `python/build_excel_workbook.py` | **PASS** | `0.00s` | Verified 9-sheet Business_Analysis.xlsx (198,050 bytes) with live SUMIFS, COUNTIFS, INDEX/MATCH, IF & charts. |
| **Stage 8** | `Generate Business Alerts` | `python/business_alerts.py` | **PASS** | `0.10s` | Generated 49 alerts across 4 types (13 Critical, 20 High, 15 Medium, 1 Low). |
| **Stage 9** | `Generate Summary Report` | `python/pipeline.py` | **PASS** | `0.00s` | Exported automated_executive_summary_report.md and pipeline_execution_log.json. |

---

## 2. Three-Layer Data Reconciliation Audit Trail

| Data Layer | Artifact File | Record Count | Unique Invoices | Gross Revenue (£) | Cancelled Revenue (£) | Net Realized Revenue (£) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Layer 1: Raw Input** | `data/raw/online_retail_II.xlsx` | `1,067,371` | `53,628` | `£20,972,965.22` | `-£1,685,714.66` | `£19,287,250.56` |
| **Layer 2: Duplicates Archived & Removed (`BR-01`)** | `data/processed/duplicate_records_audit.csv` | `-34,335` removed (`67,242` archived) | — | `-£443,006.91` | `+£11,290.04` | `-£431,716.87` (Inflation Prevented) |
| **Layer 2: Deduplicated Master Ledger** | `data/processed/audit_classified_transactions.csv` | **`1,033,036`** | **`53,628`** | **`£20,465,198.39`** | **`-£1,609,664.69`** | **`£18,855,533.70`** |
| **Layer 3: Commercial Physical Merchandise (`BR-04`)** | `data/processed/clean_retail_transactions.csv` | **`1,021,254`** | **`46,921`** (`39,516` Comp / `7,405` Canc) | **`£19,643,861.62`** | **`-£716,425.97`** | **`£18,927,435.65`** |
| **Layer 2: Operations Inventory Write-Offs (`BR-06`)** | `data/processed/audit_operations_inventory_adjustments.csv` | `6,014` | `5,379` | `£0.00` | `£0.00` (`-569,314` units) | `£0.00` |
| **Layer 2: Finance Non-Merchandise Fees (`BR-07`)** | `data/processed/audit_finance_non_merchandise_fees.csv` | `5,768` | `5,693` | `£821,336.77` | `-£893,238.72` | `-£71,901.95` |

---

## 3. Headline Enterprise KPI Scorecard (Layer 3 Commercial Merchandise)

- **Total Net Realized Merchandise Revenue:** **`£18,927,435.65`** (`£19,643,861.62` Gross Completed Sales $-$ `£716,425.97` Cancelled Returns)
- **Total Completed Merchandise Orders:** **`39,516`** (`36,594` Registered Orders + `2,922` Guest Orders)
- **Average Order Value (`AOV`):** **`£497.11` Gross AOV** | **`£478.98` Net Realized AOV** (`283.1` gross units/order)
- **Active Registered Customers (`Customer_ID > 0`):** **`5,852`** with completed orders (`5,832` positive-net scored in RFM; `5,875` total in Layer 3)
- **Repeat Customer Rate % (`BR-09`):** **`72.35%`** (`4,234` Repeat Buyers generating **`£15,817,407.62` — `83.57%` of Company Net Revenue / `96.69%` of Registered Net Revenue**)
- **Annual Customer Retention Rate % (`2010 → 2011`):** **`63.16%`** (`2,656` of `4,205` active 2010 buyers returned in 2011)
- **Average Revenue per Registered Customer (`LTV`):** **`£2,795.39` Net** (`£2,916.71` Gross; Repeat LTV `£3,735.81` vs. One-Time LTV `£335.37` = **`11.1x` Multiplier**)
- **Active Merchandise Catalog (`BR-02/03`):** **`4,738` SKUs** (`4,705` positive-net SKUs; **`1,953` `Core Stars` drive `89.98%` [`£17,031,323.00`] of revenue**; **`1,037` `Class A` Pareto SKUs drive `79.99%` [`£15,140,029.08`]**)
- **Geographic Footprint:** **`43` Countries** (`United Kingdom` = **`£16,168,942.53` / `85.43%`** at `£464.32` Gross AOV; `42` International Export Markets = **`£2,758,493.12` / `14.57%`** at **`£853.19` Gross AOV**)
- **Cancellation Loss Rate %:** **`3.65%` Revenue Loss Rate** (`15.78%` Invoice Cancellation Rate: `7,405 / 46,921`)

---

## 4. Active Critical Business Alerts Requiring Immediate Executive Action (`13` Critical of `49` Total Alerts)

| Alert_ID | Alert_Type | Entity | Metric | Current_Value | Severity | Recommended_Action |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| `ALT-SAL-006` | `Sales_Alert` | Country: Denmark (Top Buyer #13902) | `YoY_Country_Net_Revenue_GBP` | `16904.64` | **Critical** | Urgent Export Account Review in Denmark: Top buyer #13902 represents 47.9% of country sales. Execute B2B distributor win-back call. |
| `ALT-PRD-001` | `Product_Alert` | SKU 85123A: WHITE HANGING HEART T-LIGHT HOLDER | `YoY_SKU_Net_Revenue_GBP` | `89913.11` | **Critical** | Bundle 85123A with surging 2011 co-purchase companions (Q23 Market Basket) or cut safety stock by 40%. |
| `ALT-PRD-002` | `Product_Alert` | SKU 22423: REGENCY CAKESTAND 3 TIER | `YoY_SKU_Net_Revenue_GBP` | `137737.33` | **Critical** | Bundle 22423 with surging 2011 co-purchase companions (Q23 Market Basket) or cut safety stock by 40%. |
| `ALT-CUS-001` | `Customer_Alert` | Customer #16754 (United Kingdom, £54,692.82 Net, 29 Orders) | `Customer_Inactive_Recency_Days_vs_90d_SLA` | `373.0` | **Critical** | Urgent Key Account Win-Back Call to Customer #16754 (inactive 373d, last order 2010-12-02): audit return history (£10,807.25 cancelled) and offer 10% restocking credit. |
| `ALT-CUS-002` | `Customer_Alert` | Customer #13093 (United Kingdom, £53,283.30 Net, 55 Orders) | `Customer_Inactive_Recency_Days_vs_90d_SLA` | `276.0` | **Critical** | Urgent Key Account Win-Back Call to Customer #13093 (inactive 276d, last order 2011-03-09): audit return history (£860.95 cancelled) and offer 10% restocking credit. |
| `ALT-CUS-003` | `Customer_Alert` | Customer #17850 (United Kingdom, £50,407.77 Net, 155 Orders) | `Customer_Inactive_Recency_Days_vs_90d_SLA` | `373.0` | **Critical** | Urgent Key Account Win-Back Call to Customer #17850 (inactive 373d, last order 2010-12-02): audit return history (£801.10 cancelled) and offer 10% restocking credit. |
| `ALT-CUS-004` | `Customer_Alert` | Customer #13902 (Denmark, £30,375.26 Net, 5 Orders) | `Customer_Inactive_Recency_Days_vs_90d_SLA` | `633.0` | **Critical** | Urgent Key Account Win-Back Call to Customer #13902 (inactive 633d, last order 2010-03-17): audit return history (£3,648.00 cancelled) and offer 10% restocking credit. |
| `ALT-CAN-001` | `Cancellation_Alert` | Monthly Cancellation Spike (2011-12: £174,091.36 Cancelled) | `Monthly_Revenue_Cancellation_Rate_Pct` | `28.33` | **Critical** | Investigate 2011-12 return spike (28.33% vs 3.65% baseline, £174,091.36 lost across 137 credit invoices) and enforce pre-dispatch verification on orders > £5,000. |
| `ALT-CAN-002` | `Cancellation_Alert` | Monthly Cancellation Spike (2011-01: £91,525.05 Cancelled) | `Monthly_Revenue_Cancellation_Rate_Pct` | `13.65` | **Critical** | Investigate 2011-01 return spike (13.65% vs 3.65% baseline, £91,525.05 lost across 247 credit invoices) and enforce pre-dispatch verification on orders > £5,000. |
| `ALT-CAN-005` | `Cancellation_Alert` | Whale Order Cancel SKU 23843: PAPER CRAFT , LITTLE BIRDIE (£168,469.60) | `SKU_Cancellation_Loss_Rate_Pct` | `100.0` | **Critical** | Implement mandatory 24h ERP B2B order verification hold before invoicing single lines > £5,000 (SKU 23843 lost £168,469.60 / 100.00% to whale cancellation). |
| `ALT-CAN-006` | `Cancellation_Alert` | Whale Order Cancel SKU 23166: MEDIUM CERAMIC TOP STORAGE JAR (£77,479.64) | `SKU_Cancellation_Loss_Rate_Pct` | `94.83` | **Critical** | Implement mandatory 24h ERP B2B order verification hold before invoicing single lines > £5,000 (SKU 23166 lost £77,479.64 / 94.83% to whale cancellation). |
| `ALT-CAN-007` | `Cancellation_Alert` | Chronic Defect SKU 79323W: WHITE CHERRY LIGHTS (124 Cancels) | `SKU_Cancellation_Loss_Rate_Pct` | `35.58` | **Critical** | Quarantine SKU 79323W (35.58% return rate across 124 cancelled orders, £6,421.10 lost): run supplier QA defect audit and upgrade fragile transit packaging. |
| `ALT-CAN-008` | `Cancellation_Alert` | Chronic Defect SKU 79323P: PINK CHERRY LIGHTS (86 Cancels) | `SKU_Cancellation_Loss_Rate_Pct` | `29.17` | **Critical** | Quarantine SKU 79323P (29.17% return rate across 86 cancelled orders, £4,021.35 lost): run supplier QA defect audit and upgrade fragile transit packaging. |
