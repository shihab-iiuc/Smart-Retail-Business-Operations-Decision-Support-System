# Phase 31: GitHub Project Organization & Repository Architecture

## Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
**Phase:** 31 — GitHub Project Packaging & Repository Architecture  
**Author:** Md. Shihab Uddin Chy. ([github.com/shihab-iiuc](https://github.com/shihab-iiuc))  
**Repository Name:** `Smart-Retail-Business-Operations-Decision-Support-System` *(GitHub URL-safe mapping of folder name `Smart Retail Business Operations & Decision Support System`)*  
**Target Role Alignment:** Trainee Business Analyst — iBOS Limited, Bangladesh

---

## 1. Executive Summary & Portfolio Engineering Standards

A recruiter, hiring manager, or senior Business Analyst lead reviewing a portfolio on GitHub ([github.com/shihab-iiuc](https://github.com/shihab-iiuc)) evaluates **repository hygiene and reproducibility** within the first 30 seconds:
1. **Clean Separation of Concerns (`7` Domain Directories):** Documentation, raw immutable inputs, processed outputs, Python ETL/analytics modules, normalized SQL scripts, executive Excel workbooks, Power BI Star Schema/DAX assets, and high-resolution dashboard screenshots each reside in dedicated top-level folders.
2. **100% Inclusion of All Project Files Within GitHub's `100 MB` Limit (`0` Files `> 50 MB`):**
   - GitHub strictly blocks pushes containing individual blobs over **`100.00 MB`** (and warns above `50.00 MB`).
   - In our workspace, `data/raw/online_retail_II.xlsx` is **`43.51 MB`** (tracked directly in Git!), while 6 generated full-detail tables range from `88.40 MB` to `326.78 MB` uncompressed.
   - Our packaging script ([python/prepare_github_repository.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/prepare_github_repository.py)) compresses all 6 large tables into lossless single-file `.github_archive.zip` archives ranging from **`11.26 MB` to `38.04 MB`** (`0` files `> 50 MB` across the entire repository!), paired with a 1-command restorer ([python/unpack_github_archives.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/unpack_github_archives.py)). Every single file and dataset in the project is included directly in the repository without requiring external Google Drive links or burning Git LFS quota.

---

## 2. Verified Repository Directory Tree (`157+` Tracked Files, `214.7 MB` Total)

```text
Smart-Retail-Business-Operations-Decision-Support-System/
│
├── .gitignore                                    # Ignores .venv/, __pycache__/, and uncompressed >85 MB raw blobs
├── LICENSE                                       # MIT License — Md. Shihab Uddin Chy. (shihab-iiuc)
├── requirements.txt                              # Locked Python dependencies (pandas, numpy, openpyxl)
├── push_to_github.ps1                            # One-command GitHub repo creation & push script
├── README.md                                     # Master 21-section project overview (Phase 32)
│
├── documentation/                                # Complete BA Governance, Technical Reports, Excel Matrices & Charts
│   ├── 01_Project_Definition.md                  # Phase 1: Charter, Objectives & Scope
│   ├── 02_Business_Problem_Analysis.md           # Phase 2: 22 Structured Business Problems (BP-SAL/PRD/CUS/OPS)
│   ├── 03_Stakeholder_Analysis.md                # Phase 3: 9 Stakeholders (STK-01..09), RACI & Mendelow Grid
│   ├── 04_Requirement_Gathering.md               # Phase 4: FR-001..020 & NFR-001..010
│   ├── 05_BRD.md                                 # Phase 5: 19-Section Master Business Requirements Document
│   ├── 06_User_Stories.md                        # Phase 6: 15 Agile User Stories (US-001..015) + Gherkin ACs
│   ├── 07_AS_IS_Process.md                       # Phase 7: Current-State Process & Bottlenecks
│   ├── 08_TO_BE_Process.md                       # Phase 8: Automated Future-State Architecture
│   ├── 09_Data_Understanding_and_Quality_Report.md
│   ├── 10_Python_Data_Cleaning_Report.md
│   ├── 11_Feature_Engineering_Report.md
│   ├── 12_SQL_Database_Design.md
│   ├── 13_SQL_Implementation_Report.md
│   ├── 14_SQL_Business_Questions.md              # 26 Executed Business SQL Queries & Results
│   ├── 15_Excel_Analysis_Report.md
│   ├── 16_KPI_Framework.md
│   ├── 17_Customer_RFM_Analysis.md
│   ├── 18_Product_Analysis.md
│   ├── 19_Country_Analysis.md
│   ├── 20_Power_BI_Data_Model.md
│   ├── 21_Power_BI_Dashboard_Design.md
│   ├── 22_Power_BI_DAX_Library.md
│   ├── 23_Business_Alert_System.md
│   ├── 24_Automated_Reporting_Pipeline.md
│   ├── 25_Business_Recommendation_Engine.md
│   ├── 26_Optional_Sales_Forecasting.md
│   ├── 27_UAT_Test_Plan.md                       # 29 Automated UAT Cases
│   ├── 28_Requirement_Traceability_Matrix.md     # Bidirectional RTM (30/30 Requirements Covered)
│   ├── 29_Risk_Register.md                       # 16 Quantified Enterprise Risks (RSK-001..016)
│   ├── 30_Final_Business_Report.md               # Executive 5-Question Decision Brief
│   ├── 31_GitHub_Project_Structure.md            # Repository Packaging & Governance Guide
│   ├── UAT.xlsx                                  # Formatted 2-Sheet UAT Execution & Sign-Off Workbook
│   ├── RTM.xlsx                                  # Formatted 3-Sheet Requirement Traceability Matrix Workbook
│   └── Risk_Register.xlsx                        # Formatted 2-Sheet Enterprise Risk Register Workbook
│
├── data/
│   ├── raw/
│   │   ├── online_retail_II.xlsx                 # Original UCI Online Retail II Workbook (43.51 MB — tracked!)
│   │   └── online_retail_II_combined_raw.csv.github_archive.zip  # Lossless raw CSV cache (15.11 MB)
│   └── processed/                                # All Reconciled CSVs, JSON Profiles, SQLite DB & SQL Table Loads
│       ├── clean_retail_transactions.csv.github_archive.zip      # Layer 3 Commercial Merch (34.20 MB)
│       ├── audit_classified_transactions.csv.github_archive.zip  # Layer 2 Deduplicated Ledger (31.90 MB)
│       ├── srob_dss.sqlite.github_archive.zip                    # Verified Relational SQLite DB (38.04 MB)
│       ├── duplicate_records_audit.csv           # 67,242 Archived Duplicate Involvement Rows (6.88 MB)
│       ├── audit_operations_inventory_adjustments.csv
│       ├── audit_finance_non_merchandise_fees.csv
│       ├── canonical_products_master.csv
│       ├── cleaning_reconciliation_report.csv
│       ├── kpi_summary.csv, kpi_monthly_series.csv, kpi_quarterly_series.csv
│       ├── customer_rfm_segments.csv, rfm_segment_summary.csv
│       ├── product_performance_matrix.csv, product_quadrant_summary.csv
│       ├── country_market_analysis.csv, country_tier_summary.csv
│       ├── business_alerts.csv, business_recommendations.csv
│       ├── sales_forecast_monthly.csv, sales_forecast_model_metrics.csv
│       ├── uat_test_cases.csv, rtm.csv, risk_register.csv
│       ├── automated_executive_summary_report.md
│       └── sql_tables/                           # Normalized CSV loads (Countries, Customers, Products, Date, Invoices, Sales.zip)
│
├── python/                                       # Modular Python ETL, Analytics, BI Verification & Governance Suite
│   ├── config.py, load_data.py, data_validation.py, data_cleaning.py, feature_engineering.py
│   ├── phase9_data_understanding.py, build_sql_database.py, run_phase14_sql_questions.py
│   ├── build_excel_workbook.py, kpi_calculation.py, customer_segmentation.py
│   ├── product_analysis.py, country_analysis.py, build_powerbi_star_schema.py
│   ├── verify_dax_measures.py, business_alerts.py, pipeline.py, recommendation_engine.py
│   ├── sales_forecasting.py, run_uat_suite.py, build_rtm.py, build_risk_register.py
│   ├── generate_final_business_report.py, prepare_github_repository.py, unpack_github_archives.py
│   └── generate_*_png.py                         # High-resolution 2400x1440 visual diagram & dashboard renderers
│
├── sql/                                          # 8 Production SQL Scripts (Schema, Tables, Load, Views & 26 Queries)
│   ├── database_schema.sql, tables.sql, insert_data.sql, views.sql
│   └── sales_analysis.sql, customer_analysis.sql, product_analysis.sql, advanced_analysis.sql
│
├── excel/
│   └── Business_Analysis.xlsx                    # 9-Sheet Executive Analysis Workbook (Live Formulas & Formatting)
│
├── powerbi/
│   ├── DAX_Measures.dax                          # 25 Verified DAX Measures Across 5 Display Folders
│   ├── SROB_DSS_Executive_Theme.json             # Corporate Power BI JSON Visual Theme
│   └── star_schema/                              # DimDate, DimCustomer, DimProduct, DimCountry & FactSales.zip
│
└── screenshots/                                  # 10 High-Resolution (2400x1440) PNG Previews & Architecture Diagrams
    ├── ERD_Database_Schema.png
    ├── PowerBI_Star_Schema_Model.png
    ├── PowerBI_Page1_Executive_Dashboard.png
    ├── PowerBI_Page2_Sales_Dashboard.png
    ├── PowerBI_Page3_Customer_Dashboard.png
    ├── PowerBI_Page4_Product_Operations_Dashboard.png
    ├── RFM_Customer_Segmentation_Chart.png
    ├── Product_Portfolio_Matrix_Chart.png
    ├── Country_Market_Analysis_Chart.png
    └── Sales_Forecasting_Comparison_Chart.png
```

---

## 3. Lossless Compression Summary for `>85 MB` Tables

| Dataset Path | Uncompressed Size | Packaged Archive Included in Repo | Compressed Size | Compression Ratio |
| :--- | :---: | :--- | :---: | :---: |
| `data/processed/clean_retail_transactions.csv` | `326.78 MB` | `clean_retail_transactions.csv.github_archive.zip` | **`34.20 MB`** | `9.55x` smaller |
| `data/processed/audit_classified_transactions.csv` | `228.75 MB` | `audit_classified_transactions.csv.github_archive.zip` | **`31.90 MB`** | `7.17x` smaller |
| `data/processed/srob_dss.sqlite` | `193.79 MB` | `srob_dss.sqlite.github_archive.zip` | **`38.04 MB`** | `5.09x` smaller |
| `powerbi/star_schema/FactSales.csv` | `115.19 MB` | `FactSales.csv.github_archive.zip` | **`11.98 MB`** | `9.62x` smaller |
| `data/raw/online_retail_II_combined_raw.csv` | `106.74 MB` | `online_retail_II_combined_raw.csv.github_archive.zip` | **`15.11 MB`** | `7.06x` smaller |
| `data/processed/sql_tables/Sales.csv` | `88.40 MB` | `Sales.csv.github_archive.zip` | **`11.26 MB`** | `7.85x` smaller |

To unpack all 6 files immediately after cloning:
```powershell
python python/unpack_github_archives.py
```
