# Phase 28: Requirement Traceability Matrix (RTM)

## Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
**Phase:** 28 — Requirement Traceability Matrix
**Builder:** [build_rtm.py](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/python/build_rtm.py)
**Deliverables:** [RTM.xlsx](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/documentation/RTM.xlsx), [rtm.csv](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/rtm.csv), [rtm_summary.json](file:///c:/Users/User/Desktop/Smart%20Retail%20Business%20Operations%20&%20Decision%20Support%20System/data/processed/rtm_summary.json)

---

## 1. Purpose
An RTM proves that **every requirement the business asked for was built and tested, and nothing was built that nobody asked for**. It links four project artifacts in one row:

```mermaid
flowchart LR
    A["Requirement\n(FR / NFR — Phase 4)"] --> B["User Story\n(US — Phase 6)"]
    B --> C["Implementation\n(Python / SQL / Excel / Power BI)"]
    C --> D["UAT Test Case\n(Phase 27)"]
    D --> E["Status\n(derived from UAT result)"]
    D -. "backward trace" .-> A
```

- **Forward traceability:** Requirement → Story → Implementation → Test. Finds requirements that were never built or never tested.
- **Backward traceability:** Test → Requirement. Finds work that no baselined requirement asked for (scope creep).

## 2. How Status Is Derived (no manual ticking)
`build_rtm.py` reads `uat_test_cases.csv`, pulls out every `FR-xxx` / `NFR-xxx` ID in each test's `Requirement_ID` column, and sets the status like this:

| Linked UAT results | RTM Status |
| :--- | :--- |
| No linked test | NOT TESTED |
| Any linked test FAIL | FAILED |
| Any linked test CONDITIONAL PASS | VERIFIED (CONDITIONAL) |
| All linked tests PASS | VERIFIED |

## 3. Coverage Summary

| Metric | Result |
| :--- | :--- |
| Baselined requirements | **30** (20 Functional + 10 Non-Functional) |
| Requirements with ≥ 1 UAT test | **30 / 30 (100%)** |
| VERIFIED | **29** |
| VERIFIED (CONDITIONAL) | **1** — `NFR-006` Scalability |
| NOT TESTED / FAILED | **0 / 0** |
| User stories traced | **15 / 15** (`US-001` … `US-015`) |
| Tests not linked to a baselined requirement | **1** — `UAT-029` (Phase 26 optional forecasting, labelled `OPT-01`) |

> [!NOTE]
> `UAT-029` showing up as an "orphan test" is expected. Sales forecasting was always an **optional add-on** outside the baselined scope (Quality Rule 5). Listing it openly is how an RTM exposes scope creep. If management wants to keep it, the BA should raise a change request to add it as `FR-021`.

> [!WARNING]
> **NFR-006 (Scalability) is only conditionally verified.** The SQL and star schemas do not depend on any particular year (they use `DateKey`). However, (a) no load test above 1.07M rows was possible with this dataset, and (b) `sales_forecasting.py` hardcodes the `2011-12` partial-month cutoff. Before new years of data are loaded, this cutoff must move into `config.py`. This item is passed to the Phase 29 Risk Register.

## 4. Requirement Traceability Matrix

| Requirement_ID | Requirement | Priority | User_Story | Implementation | Test_Case | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FR-001 | Multi-Period Retail Transaction Data Import | Must Have | US-002 | python/load_data.py -> data/raw/online_retail_II_combined_raw.csv | UAT-001 | VERIFIED |
| FR-002 | Transaction Schema, Data Type & Domain Rule Validation | Must Have | US-002 | python/data_validation.py; canonical_products_master.csv | UAT-002 | VERIFIED |
| FR-003 | Cancelled Transaction & Adjustment Identification | Must Have | US-003 | python/data_cleaning.py -> Returns scope + audit_operations_inventory_adjustments.csv | UAT-003, UAT-004 | VERIFIED |
| FR-004 | Line-Item & Net Revenue Calculation | Must Have | US-001, US-003 | python/data_cleaning.py + feature_engineering.py (Revenue, Gross_Revenue, Cancelled_Revenue) | UAT-005 | VERIFIED |
| FR-005 | Monthly & Quarterly Sales KPI Generation | Must Have | US-001, US-005 | python/kpi_calculation.py -> kpi_monthly_series.csv, kpi_quarterly_series.csv | UAT-006 | VERIFIED |
| FR-006 | Two-Tier Missing Customer ID Treatment (Guest vs. Registered) | Must Have | US-004 | python/data_cleaning.py (Customer_ID 0 = Guest); customer_segmentation.py scope filter | UAT-007 | VERIFIED |
| FR-007 | Duplicate Removal & Non-Merchandise StockCode Classification | Must Have | US-003 | python/data_cleaning.py -> duplicate_records_audit.csv, audit_finance_non_merchandise_fees.csv | UAT-008, UAT-009 | VERIFIED |
| FR-008 | Automated Data Quality & Reconciliation Audit Report | Must Have | US-002 | python/phase9_data_understanding.py; cleaning_reconciliation_report.csv; docs 09 & 10 | UAT-010 | VERIFIED |
| FR-009 | Automated Time & Business Feature Engineering | Must Have | US-004, US-005 | python/feature_engineering.py -> clean_retail_transactions.csv (40 columns) | UAT-011 | VERIFIED |
| FR-010 | Relational SQL Database Storage (Normalized Schema) | Must Have | US-006 | sql/database_schema.sql, tables.sql, insert_data.sql, views.sql; python/build_sql_database.py -> srob_dss.sqlite | UAT-012 | VERIFIED |
| FR-011 | Comprehensive SQL Business Analysis Query Suite | Must Have | US-006 | sql/sales_analysis.sql, customer_analysis.sql, product_analysis.sql, advanced_analysis.sql; run_phase14_sql_questions.py | UAT-013 | VERIFIED |
| FR-012 | Standardized Enterprise KPI Calculation Engine | Must Have | US-007, US-011 | python/kpi_calculation.py -> kpi_summary.csv, kpi_framework.json | UAT-014 | VERIFIED |
| FR-013 | Customer RFM Analysis & Actionable Segmentation | Must Have | US-008, US-014 | python/customer_segmentation.py -> customer_rfm_segments.csv, rfm_segment_summary.csv | UAT-015 | VERIFIED |
| FR-014 | Product Performance 4-Quadrant Matrix & Velocity Analysis | Must Have | US-009, US-014 | python/product_analysis.py -> product_performance_matrix.csv, product_quadrant_summary.csv | UAT-016 | VERIFIED |
| FR-015 | Geographic & Country Market Performance Analysis | Must Have | US-010 | python/country_analysis.py -> country_market_analysis.csv, country_tier_summary.csv | UAT-017 | VERIFIED |
| FR-016 | Multi-Sheet Excel Business Analysis Workbook | Must Have | US-011 | python/build_excel_workbook.py -> excel/Business_Analysis.xlsx (9 sheets) | UAT-018 | VERIFIED |
| FR-017 | Power BI Star Schema Data Model & DAX Measure Library | Must Have | US-007, US-012 | python/build_powerbi_star_schema.py -> powerbi/star_schema/*.csv; powerbi/DAX_Measures.dax; verify_dax_measures.py | UAT-019, UAT-020 | VERIFIED |
| FR-018 | Four-Page Interactive Power BI Executive & Operational Dashboard Suite | Must Have | US-001, US-007, US-008, US-009, US-010, US-012 | documentation/21_Power_BI_Dashboard_Design.md; powerbi/SROB_DSS_Executive_Theme.json; screenshots/PowerBI_Page1-4 | UAT-021 | VERIFIED |
| FR-019 | Automated Business Alert System | Should Have | US-013 | python/business_alerts.py -> business_alerts.csv | UAT-022 | VERIFIED |
| FR-020 | Rule-Based Business Recommendation Engine & One-Command Pipeline Automation | Should Have | US-014, US-015 | python/recommendation_engine.py; python/pipeline.py | UAT-023, UAT-024 | VERIFIED |
| NFR-001 | Performance — Python ETL Batch Processing Speed | Must Have | US-015 | python/pipeline.py (pipeline_execution_log.json duration) | UAT-024 | VERIFIED |
| NFR-002 | Performance — SQL Query & Power BI Visual Responsiveness | Must Have | - | SQLite indexes (build_sql_database.py); star schema single-direction 1:* joins | UAT-013 | VERIFIED |
| NFR-003 | Reliability — Pipeline Fault Tolerance & Idempotency | Must Have | US-015 | python/pipeline.py (stage try/except, full table rebuild on every run) | UAT-024 | VERIFIED |
| NFR-004 | Usability — Executive & Managerial Ease of Use | Must Have | - | Excel £ formatting & Management_Report sheet; Power BI theme & 4-page layout | UAT-018, UAT-021 | VERIFIED |
| NFR-005 | Maintainability — Modular Codebase & Configuration Centralization | Must Have | US-015 | python/config.py + single-responsibility modules | UAT-025 | VERIFIED |
| NFR-006 | Scalability — Data Volume & Multi-Year Extensibility | Should Have | - | Year-agnostic DateKey schema (SQL + star schema) | UAT-026 | VERIFIED (CONDITIONAL) |
| NFR-007 | Security — Credential Isolation & Data Privacy | Must Have | - | No credentials in code; anonymous numeric Customer IDs only | UAT-027 | VERIFIED |
| NFR-008 | Data Accuracy — 100% Raw Record Audit Accounting | Must Have | - | cleaning_reconciliation_report.csv + duplicate_records_audit.csv | UAT-010 | VERIFIED |
| NFR-009 | Data Accuracy — Cross-Platform KPI Reconciliation | Must Have | - | verify_dax_measures.py; Q01 SQL; kpi_summary.csv; country/star-schema profiles | UAT-020, UAT-028 | VERIFIED |
| NFR-010 | Data Accuracy — Deterministic & Reproducible Calculations | Must Have | - | Fixed RFM reference date (max InvoiceDate + 1 day); deterministic NTILE ordering | UAT-028 | VERIFIED |

*`User_Story = -` means Phase 6 did not map that requirement to a user story. Non-functional quality attributes are often not written as stories. They are still traced through Implementation → Test.*

## 5. Workbook Structure (`RTM.xlsx`)
| Sheet | Contents |
| :--- | :--- |
| `RTM` | 30-row forward trace with colour-coded Status |
| `Backward_Trace` | 29 UAT cases → Requirement IDs (orphan-test check) |
| `Coverage_Summary` | Coverage %, status breakdown, user-story coverage, orphan tests |
