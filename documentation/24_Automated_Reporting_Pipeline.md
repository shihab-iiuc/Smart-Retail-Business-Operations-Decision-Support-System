# Phase 24: Automated End-to-End Reporting & Analytics Pipeline

**Project:** Smart Retail Business Operations & Decision Support System (`SROB-DSS`)  
**Master Orchestrator Script:** [python/pipeline.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/pipeline.py)  
**Single-Command Execution:** `python python/pipeline.py` (or `.\.venv\Scripts\python.exe python\pipeline.py`)  
**Generated Executive Summary Report:** [data/processed/automated_executive_summary_report.md](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/automated_executive_summary_report.md)  
**Generated Pipeline Execution Telemetry Log:** [data/processed/pipeline_execution_log.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/pipeline_execution_log.json)  
**Phase Status:** Completed & Verified (`9 / 9` Stages Passed with `0` Errors)  

---

## 1. Executive Summary & Why End-to-End Automation Matters

In **Phase 7 (`AS-IS Process Analysis`)**, we documented how the manual retail reporting process failed: an analyst had to manually open two 500k-row Excel sheets (`1,067,371` combined rows exceeding Excel's `1,048,576`-row single-sheet limit), run ad-hoc filters without deduplicating the `34,335` exact duplicates (`£431,716.87` revenue inflation), and spend days rebuilding charts every month.

In **Phase 24**, we operationalize our **Phase 8 (`TO-BE Automated Architecture`)** by building a single-command Python master orchestrator ([python/pipeline.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/pipeline.py)) that executes the entire **9-Stage Enterprise Data & Reporting Workflow** deterministically:

$$\text{Load} \longrightarrow \text{Validate} \longrightarrow \text{Clean} \longrightarrow \text{Transform} \longrightarrow \text{Calculate KPIs} \longrightarrow \text{Update SQL \& Star Model} \longrightarrow \text{Generate Excel} \longrightarrow \text{Generate Alerts} \longrightarrow \text{Generate Summary Report}$$

---

## 2. 9-Stage Pipeline Architecture & Module Contracts

```mermaid
flowchart TD
    CMD["Command Line Entry Point:\npython python/pipeline.py"] --> S1["Stage 1: Load Data (load_data.py)\nIngests 1,067,371 raw rows across both sheets"]
    S1 --> S2["Stage 2: Validate Data (data_validation.py)\nVerifies 8 required columns & runs 10-point anomaly audit"]
    S2 --> S3["Stage 3: Clean Data (data_cleaning.py)\nArchives 34,335 duplicates -> 1,033,036 deduplicated rows\nPartitions Layer 3 Commercial (1,021,254) | Ops (6,014) | Finance (5,768)"]
    S3 --> S4["Stage 4: Transform Data (feature_engineering.py)\nEngineers 18 temporal & business features (33 total columns)"]
    S4 --> S5["Stage 5: Calculate KPIs (kpi_calculation.py + Phases 17-19)\n19 Enterprise KPIs + 5,875 Customer RFM + 4,738 Product Matrix + 43 Country Tiers"]
    S5 --> S6["Stage 6: Update SQL & Star Schema (build_sql_database.py + verify_dax_measures.py)\nPopulates srob_dss.sqlite (6 tables), powerbi/star_schema/*.csv (5 tables) & verifies 25 DAX measures"]
    S6 --> S7["Stage 7: Generate Excel (build_excel_workbook.py)\nBuilds 9-sheet excel/Business_Analysis.xlsx with live formulas & embedded charts"]
    S7 --> S8["Stage 8: Generate Business Alerts (business_alerts.py)\nEvaluates 8 deterministic rules -> 49 alerts in business_alerts.csv"]
    S8 --> S9["Stage 9: Generate Summary Report (pipeline.py)\nExports automated_executive_summary_report.md & pipeline_execution_log.json"]
```

### 2.1 Detailed Stage-by-Stage Execution Matrix

| Stage # | Pipeline Stage | Underlying Python Module(s) | Input Artifact(s) | Output Artifact(s) Verified / Updated | Core Verification Gate |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Load Data** | [load_data.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/load_data.py) | `data/raw/online_retail_II.xlsx` / `online_retail_II_combined_raw.csv` | In-memory `df_raw` (`1,067,371` rows $\times$ `9` columns) | Exact row count `== 1,067,371` (`525,461` Sheet 1 $+$ `541,910` Sheet 2). |
| **2** | **Validate Data** | [data_validation.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/data_validation.py) | `df_raw` (`1,067,371` rows) | Schema & 10-Point Pre-Cleaning Audit dictionary | `0` unparseable numeric/date rows; `34,335` exact duplicates & `243,007` missing Customer IDs detected. |
| **3** | **Clean Data** | [data_cleaning.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/data_cleaning.py) | `df_raw` | `duplicate_records_audit.csv`, `audit_classified_transactions.csv` (`1,033,036`), `clean_retail_transactions.csv` (`1,021,254`), `audit_operations_inventory_adjustments.csv` (`6,014`), `audit_finance_non_merchandise_fees.csv` (`5,768`), `canonical_products_master.csv` (`5,131`) | `1,021,254 + 6,014 + 5,768 == 1,033,036` deduplicated rows (`100%` row accounting). |
| **4** | **Transform Data** | [feature_engineering.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/feature_engineering.py) | `clean_retail_transactions.csv` | Enriched `clean_retail_transactions.csv` (`33` cols) + `feature_engineering_profile.json` | All `18` engineered features (`Revenue`, `Gross_Revenue`, `Cancelled_Revenue`, `Year`, `Quarter`, `Month`, `Week`, `DayOfWeek`, `Hour`, `TimeOfDaySlot`, `CustomerLoyaltyType`, etc.) present. |
| **5** | **Calculate KPIs** | [kpi_calculation.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/kpi_calculation.py), [customer_segmentation.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/customer_segmentation.py), [product_analysis.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/product_analysis.py), [country_analysis.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/country_analysis.py) | Layer 3 Commercial Merchandise & `srob_dss.sqlite` | `kpi_summary.csv`, `kpi_monthly_series.csv`, `kpi_quarterly_series.csv`, `customer_rfm_segments.csv` (`5,875`), `product_performance_matrix.csv` (`4,738`), `country_market_analysis.csv` (`43`) | Net Merchandise Revenue `== £18,927,435.65`, Completed Orders `== 39,516`, Gross AOV `== £497.11`, Repeat Customer % `== 72.35%`, YoY Retention `== 63.16%`. |
| **6** | **Update SQL & Star Schema** | [build_sql_database.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_sql_database.py), [build_powerbi_star_schema.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_powerbi_star_schema.py), [verify_dax_measures.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/verify_dax_measures.py) | Layer 2/3 CSVs & Analytical Outputs | `data/processed/srob_dss.sqlite` (`6` tables), `powerbi/star_schema/*.csv` (`5` tables), `dax_measures_catalog.csv` (`25` DAX measures) | `0` orphan foreign keys across all 4 Star Schema joins; `25/25` DAX assertions pass. |
| **7** | **Generate Excel** | [build_excel_workbook.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_excel_workbook.py) | `srob_dss.sqlite` & `sql_question_results.json` | [excel/Business_Analysis.xlsx](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/excel/Business_Analysis.xlsx) (`9` sheets) | Exact 9-sheet order verified (`Raw_Data`, `Clean_Data`, `KPI`, `Sales_Analysis`, `Product_Analysis`, `Customer_Analysis`, `Country_Analysis`, `Pivot_Analysis`, `Management_Report`). |
| **8** | **Generate Business Alerts** | [business_alerts.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/business_alerts.py) | Monthly KPIs, Country, Product & Customer CSVs | [data/processed/business_alerts.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/business_alerts.csv) (`49` alerts) + `business_alerts_summary.json` | All `10` required columns present (`13` Critical, `20` High, `15` Medium, `1` Low). |
| **9** | **Generate Summary Report** | [pipeline.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/pipeline.py) | Live telemetry from Stages 1–8 | [data/processed/automated_executive_summary_report.md](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/automated_executive_summary_report.md) & [data/processed/pipeline_execution_log.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/pipeline_execution_log.json) | `9 / 9` stages logged with `status == "PASS"`. |

---

## 3. Execution Modes (`Smart Fast-Verified Run` vs. `--full-rebuild`)

Our pipeline supports two CLI execution modes via `argparse`:
1. **Default Smart Fast-Verified Mode (`python python/pipeline.py` — finishes in `~25 seconds`):**
   - Loads all `1,067,371` raw rows into RAM, runs full schema validation and the 10-point pre-cleaning anomaly audit, verifies the integrity of existing 200MB Layer 2/3 CSVs and SQLite/Excel artifacts, re-executes live KPI calculations, country market analysis, DAX measure assertions, and business alert generation, and compiles a fresh Executive Summary Report.
2. **Full Heavy Rebuild Mode (`python python/pipeline.py --full-rebuild`):**
   - Forces a complete re-write from scratch of every CSV (`duplicate_records_audit.csv`, `audit_classified_transactions.csv`, `clean_retail_transactions.csv`), re-populates `srob_dss.sqlite`, rebuilds all 5 Power BI Star Schema CSVs, and regenerates `excel/Business_Analysis.xlsx`.
