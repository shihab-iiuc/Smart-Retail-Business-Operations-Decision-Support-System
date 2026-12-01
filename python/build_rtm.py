"""
build_rtm.py — Phase 28: Requirement Traceability Matrix (RTM) Builder
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Purpose:
    Builds a bidirectional Requirement Traceability Matrix that links every baselined requirement
    (FR-001..FR-020 from Phase 4, NFR-001..NFR-010 from Phase 4) to:
        - the User Stories that express it (Phase 6 mapping table),
        - the Implementation artifacts that deliver it (scripts, SQL, Excel, Power BI files),
        - the UAT Test Cases that verify it (data/processed/uat_test_cases.csv, Phase 27),
        - a Status derived automatically from the linked UAT results.

    Forward traceability : Requirement -> Story -> Implementation -> Test
    Backward traceability: Test -> Requirement (flags orphan tests not linked to a baselined requirement)

Run AFTER python/run_uat_suite.py.

Outputs:
    - data/processed/rtm.csv
    - data/processed/rtm_summary.json
    - documentation/RTM.xlsx
"""

import json
import re

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import BASE_DIR, PROCESSED_DATA_DIR

UAT_CSV = PROCESSED_DATA_DIR / "uat_test_cases.csv"
RTM_CSV = PROCESSED_DATA_DIR / "rtm.csv"
RTM_JSON = PROCESSED_DATA_DIR / "rtm_summary.json"
RTM_XLSX = BASE_DIR / "documentation" / "RTM.xlsx"

# (ID, Requirement name [Phase 4], MoSCoW [Phase 4], User Stories [Phase 6 mapping], Implementation, Delivered in Phase)
REQUIREMENTS = [
    ("FR-001", "Multi-Period Retail Transaction Data Import", "Must Have", "US-002",
     "python/load_data.py -> data/raw/online_retail_II_combined_raw.csv", "9, 10"),
    ("FR-002", "Transaction Schema, Data Type & Domain Rule Validation", "Must Have", "US-002",
     "python/data_validation.py; canonical_products_master.csv", "9, 10"),
    ("FR-003", "Cancelled Transaction & Adjustment Identification", "Must Have", "US-003",
     "python/data_cleaning.py -> Returns scope + audit_operations_inventory_adjustments.csv", "10"),
    ("FR-004", "Line-Item & Net Revenue Calculation", "Must Have", "US-001, US-003",
     "python/data_cleaning.py + feature_engineering.py (Revenue, Gross_Revenue, Cancelled_Revenue)", "10, 11"),
    ("FR-005", "Monthly & Quarterly Sales KPI Generation", "Must Have", "US-001, US-005",
     "python/kpi_calculation.py -> kpi_monthly_series.csv, kpi_quarterly_series.csv", "16"),
    ("FR-006", "Two-Tier Missing Customer ID Treatment (Guest vs. Registered)", "Must Have", "US-004",
     "python/data_cleaning.py (Customer_ID 0 = Guest); customer_segmentation.py scope filter", "10, 17"),
    ("FR-007", "Duplicate Removal & Non-Merchandise StockCode Classification", "Must Have", "US-003",
     "python/data_cleaning.py -> duplicate_records_audit.csv, audit_finance_non_merchandise_fees.csv", "10"),
    ("FR-008", "Automated Data Quality & Reconciliation Audit Report", "Must Have", "US-002",
     "python/phase9_data_understanding.py; cleaning_reconciliation_report.csv; docs 09 & 10", "9, 10"),
    ("FR-009", "Automated Time & Business Feature Engineering", "Must Have", "US-004, US-005",
     "python/feature_engineering.py -> clean_retail_transactions.csv (40 columns)", "11"),
    ("FR-010", "Relational SQL Database Storage (Normalized Schema)", "Must Have", "US-006",
     "sql/database_schema.sql, tables.sql, insert_data.sql, views.sql; python/build_sql_database.py -> srob_dss.sqlite", "12, 13"),
    ("FR-011", "Comprehensive SQL Business Analysis Query Suite", "Must Have", "US-006",
     "sql/sales_analysis.sql, customer_analysis.sql, product_analysis.sql, advanced_analysis.sql; run_phase14_sql_questions.py", "13, 14"),
    ("FR-012", "Standardized Enterprise KPI Calculation Engine", "Must Have", "US-007, US-011",
     "python/kpi_calculation.py -> kpi_summary.csv, kpi_framework.json", "16"),
    ("FR-013", "Customer RFM Analysis & Actionable Segmentation", "Must Have", "US-008, US-014",
     "python/customer_segmentation.py -> customer_rfm_segments.csv, rfm_segment_summary.csv", "17"),
    ("FR-014", "Product Performance 4-Quadrant Matrix & Velocity Analysis", "Must Have", "US-009, US-014",
     "python/product_analysis.py -> product_performance_matrix.csv, product_quadrant_summary.csv", "18"),
    ("FR-015", "Geographic & Country Market Performance Analysis", "Must Have", "US-010",
     "python/country_analysis.py -> country_market_analysis.csv, country_tier_summary.csv", "19"),
    ("FR-016", "Multi-Sheet Excel Business Analysis Workbook", "Must Have", "US-011",
     "python/build_excel_workbook.py -> excel/Business_Analysis.xlsx (9 sheets)", "15"),
    ("FR-017", "Power BI Star Schema Data Model & DAX Measure Library", "Must Have", "US-007, US-012",
     "python/build_powerbi_star_schema.py -> powerbi/star_schema/*.csv; powerbi/DAX_Measures.dax; verify_dax_measures.py", "20, 22"),
    ("FR-018", "Four-Page Interactive Power BI Executive & Operational Dashboard Suite", "Must Have", "US-001, US-007, US-008, US-009, US-010, US-012",
     "documentation/21_Power_BI_Dashboard_Design.md; powerbi/SROB_DSS_Executive_Theme.json; screenshots/PowerBI_Page1-4", "21"),
    ("FR-019", "Automated Business Alert System", "Should Have", "US-013",
     "python/business_alerts.py -> business_alerts.csv", "23"),
    ("FR-020", "Rule-Based Business Recommendation Engine & One-Command Pipeline Automation", "Should Have", "US-014, US-015",
     "python/recommendation_engine.py; python/pipeline.py", "24, 25"),
    ("NFR-001", "Performance — Python ETL Batch Processing Speed", "Must Have", "US-015",
     "python/pipeline.py (pipeline_execution_log.json duration)", "24"),
    ("NFR-002", "Performance — SQL Query & Power BI Visual Responsiveness", "Must Have", "-",
     "SQLite indexes (build_sql_database.py); star schema single-direction 1:* joins", "13, 20"),
    ("NFR-003", "Reliability — Pipeline Fault Tolerance & Idempotency", "Must Have", "US-015",
     "python/pipeline.py (stage try/except, full table rebuild on every run)", "24"),
    ("NFR-004", "Usability — Executive & Managerial Ease of Use", "Must Have", "-",
     "Excel £ formatting & Management_Report sheet; Power BI theme & 4-page layout", "15, 21"),
    ("NFR-005", "Maintainability — Modular Codebase & Configuration Centralization", "Must Have", "US-015",
     "python/config.py + single-responsibility modules", "10–25"),
    ("NFR-006", "Scalability — Data Volume & Multi-Year Extensibility", "Should Have", "-",
     "Year-agnostic DateKey schema (SQL + star schema)", "12, 20"),
    ("NFR-007", "Security — Credential Isolation & Data Privacy", "Must Have", "-",
     "No credentials in code; anonymous numeric Customer IDs only", "10, 13"),
    ("NFR-008", "Data Accuracy — 100% Raw Record Audit Accounting", "Must Have", "-",
     "cleaning_reconciliation_report.csv + duplicate_records_audit.csv", "10"),
    ("NFR-009", "Data Accuracy — Cross-Platform KPI Reconciliation", "Must Have", "-",
     "verify_dax_measures.py; Q01 SQL; kpi_summary.csv; country/star-schema profiles", "13–22"),
    ("NFR-010", "Data Accuracy — Deterministic & Reproducible Calculations", "Must Have", "-",
     "Fixed RFM reference date (max InvoiceDate + 1 day); deterministic NTILE ordering", "17"),
]


def _ids_in(text: str) -> set[str]:
    """Extract requirement IDs from a Requirement_ID cell; expands NFR-009 / NFR-010 style lists."""
    return set(re.findall(r"(?:FR|NFR)-\d{3}", str(text)))


def build_rtm() -> dict:
    uat = pd.read_csv(UAT_CSV, encoding="utf-8-sig")
    uat["_ids"] = uat["Requirement_ID"].apply(_ids_in)

    rows = []
    for rid, name, moscow, stories, impl, phase in REQUIREMENTS:
        linked = uat[uat["_ids"].apply(lambda s: rid in s)]
        tests = ", ".join(linked["Test_ID"]) if not linked.empty else "—"
        statuses = set(linked["Status"])
        if linked.empty:
            status = "NOT TESTED"
        elif "FAIL" in statuses:
            status = "FAILED"
        elif "CONDITIONAL PASS" in statuses:
            status = "VERIFIED (CONDITIONAL)"
        else:
            status = "VERIFIED"
        rows.append({
            "Requirement_ID": rid,
            "Requirement": name,
            "Type": "Functional" if rid.startswith("FR") else "Non-Functional",
            "Priority": moscow,
            "User_Story": stories,
            "Implementation": impl,
            "Phase": phase,
            "Test_Case": tests,
            "Status": status,
        })
    rtm = pd.DataFrame(rows)
    rtm.to_csv(RTM_CSV, index=False, encoding="utf-8-sig")

    baselined = {r[0] for r in REQUIREMENTS}
    orphan_tests = uat[uat["_ids"].apply(lambda s: len(s & baselined) == 0)]["Test_ID"].tolist()
    stories_covered = sorted({s.strip() for v in rtm["User_Story"] for s in v.split(",") if s.strip().startswith("US-")})
    summary = {
        "total_requirements": len(rtm),
        "functional": int((rtm.Type == "Functional").sum()),
        "non_functional": int((rtm.Type == "Non-Functional").sum()),
        "status_counts": {k: int(v) for k, v in rtm["Status"].value_counts().items()},
        "test_coverage_pct": round(100.0 * (rtm.Test_Case != "—").sum() / len(rtm), 2),
        "user_stories_traced": len(stories_covered),
        "user_story_ids": stories_covered,
        "total_uat_cases": len(uat),
        "orphan_tests_not_linked_to_baseline": orphan_tests,
    }
    with open(RTM_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    _write_xlsx(rtm, uat, summary)
    return summary


def _write_xlsx(rtm: pd.DataFrame, uat: pd.DataFrame, summary: dict) -> None:
    wb = Workbook()
    navy = PatternFill("solid", start_color="0F172A")
    blue = PatternFill("solid", start_color="1E40AF")
    fills = {"VERIFIED": "DCFCE7", "VERIFIED (CONDITIONAL)": "FEF3C7", "FAILED": "FEE2E2", "NOT TESTED": "E2E8F0"}
    side = Side(border_style="thin", color="CBD5E1")
    border = Border(left=side, right=side, top=side, bottom=side)

    ws = wb.active
    ws.title = "RTM"
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(rtm.columns))
    ws["A1"] = "SROB-DSS — REQUIREMENT TRACEABILITY MATRIX (Requirement → User Story → Implementation → UAT Test → Status)"
    ws["A1"].font = Font(size=13, bold=True, color="FFFFFF")
    ws["A1"].fill = navy
    for j, col in enumerate(rtm.columns, 1):
        c = ws.cell(row=3, column=j, value=col.replace("_", " "))
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = blue
        c.border = border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for i, row in enumerate(rtm.itertuples(index=False), 4):
        ws.row_dimensions[i].height = 45
        for j, val in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=val)
            c.border = border
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if rtm.columns[j - 1] == "Status":
                c.fill = PatternFill("solid", start_color=fills[val])
                c.font = Font(bold=True)
    for j, w in enumerate([14, 44, 15, 13, 22, 60, 9, 22, 22], 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "B4"

    ws2 = wb.create_sheet("Backward_Trace")
    ws2.append(["Test_ID", "Requirement_ID", "Module", "Status"])
    for r in uat.itertuples(index=False):
        ws2.append([r.Test_ID, r.Requirement_ID, r.Module, r.Status])
    for c in ws2[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = blue
    for j, w in enumerate([10, 32, 40, 18], 1):
        ws2.column_dimensions[get_column_letter(j)].width = w

    ws3 = wb.create_sheet("Coverage_Summary")
    ws3.append(["Metric", "Value"])
    for k, v in [
        ("Baselined requirements", summary["total_requirements"]),
        ("Functional / Non-Functional", f"{summary['functional']} / {summary['non_functional']}"),
        ("Requirements with >= 1 UAT test", f"{summary['test_coverage_pct']}%"),
        ("Status breakdown", ", ".join(f"{k}: {v}" for k, v in summary["status_counts"].items())),
        ("User stories traced", f"{summary['user_stories_traced']} of 15"),
        ("UAT cases", summary["total_uat_cases"]),
        ("Tests not linked to a baselined requirement", ", ".join(summary["orphan_tests_not_linked_to_baseline"]) or "none"),
    ]:
        ws3.append([k, v])
    for c in ws3[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = blue
    ws3.column_dimensions["A"].width = 44
    ws3.column_dimensions["B"].width = 70
    wb.save(RTM_XLSX)
    print(f"[RTM-XLSX] Saved -> {RTM_XLSX.name} ({RTM_XLSX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    s = build_rtm()
    print(f"[RTM] {s['total_requirements']} requirements ({s['functional']} FR / {s['non_functional']} NFR) | "
          f"Test coverage {s['test_coverage_pct']}% | Status {s['status_counts']} | "
          f"User stories traced {s['user_stories_traced']}/15 | Orphan tests {s['orphan_tests_not_linked_to_baseline']}")
