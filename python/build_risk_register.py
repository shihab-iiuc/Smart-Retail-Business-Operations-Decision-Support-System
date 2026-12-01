"""
build_risk_register.py — Phase 29: Enterprise Project & Operational Risk Register Builder
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Purpose:
    Builds a comprehensive, empirically grounded 16-item Risk Register (RSK-001 through RSK-016)
    covering Data Quality & Governance, Commercial & Revenue Concentration, Customer Retention & CRM,
    Product Catalog & Inventory Operations, and Technical Architecture & Scalability risks discovered
    across Phases 1–28.

Required 8-Column Schema:
    Risk ID | Risk | Probability | Impact | Risk Level | Mitigation | Owner | Status

Outputs:
    - data/processed/risk_register.csv
    - data/processed/risk_register_summary.json
    - documentation/Risk_Register.xlsx
"""

import json
import time
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import BASE_DIR, PROCESSED_DATA_DIR

RISK_CSV = PROCESSED_DATA_DIR / "risk_register.csv"
RISK_JSON = PROCESSED_DATA_DIR / "risk_register_summary.json"
RISK_XLSX = BASE_DIR / "documentation" / "Risk_Register.xlsx"


def get_risk_register_records() -> list[dict]:
    """Return 16 empirically grounded project and operational risks across exact 8 required columns."""
    return [
        {
            "Risk ID": "RSK-001",
            "Risk": "Cross-Sheet & Intra-Batch Duplicate Invoice Inflation: Raw ERP exports contain 34,335 redundant duplicate rows (including 22,202 overlap rows from Dec 1–9, 2010), risking £431,716.87 in overstated revenue if ingested directly.",
            "Probability": "High (4/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "Critical (20/25)",
            "Mitigation": "Enforce BR-01 automated composite-key deduplication in python/data_cleaning.py before analytics ingestion and archive all 67,242 involved duplicate rows in duplicate_records_audit.csv.",
            "Owner": "STK-04 Finance Manager & STK-07 Data Analyst",
            "Status": "Mitigated (Closed in ETL)",
        },
        {
            "Risk ID": "RSK-002",
            "Risk": "Missing Customer ID Attribution Blindness: 243,007 raw rows (22.77%) lack a Customer ID, representing £2,568,806.36 in net merchandise revenue (13.57% of company total) that would be lost if rows with nulls were dropped.",
            "Probability": "High (5/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "Critical (25/25)",
            "Mitigation": "Enforce BR-05 Two-Tier Customer Rule: map commercial missing-ID invoices to Customer_ID = 0 (Guest_Customer) to preserve 100% of company revenue while excluding ID 0 from individual RFM scoring.",
            "Owner": "STK-04 Finance Manager & STK-05 Marketing Manager",
            "Status": "Mitigated (Active Control)",
        },
        {
            "Risk ID": "RSK-003",
            "Risk": "Whale & Mega-Order Cancellation Shock: Single bulk B2B orders (e.g., Dec 2011 Paper Craft Little Birdie £168,469.60 and Jan 2011 Medium Ceramic Jar £77,183.60) were cancelled entirely, causing 34.29% (£245,653.20) of all £716,425.97 cancelled merchandise.",
            "Probability": "High (4/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "Critical (20/25)",
            "Mitigation": "Implement pre-shipment B2B Whale Order Verification Gate and 25% deposit hold on single lines > £5,000 or > 2,500 units (REC-007) plus automated Cancellation_Alert triggers when monthly cancel rate exceeds 4.0%.",
            "Owner": "STK-03 Operations Manager & STK-02 Sales Manager",
            "Status": "Open (Active Monitoring)",
        },
        {
            "Risk ID": "RSK-004",
            "Risk": "High-Value Customer Churn in 'At Risk' RFM Segment: 476 previously frequent buyers (avg 6.31 orders, £2,789.56 LTV) have gone 358.7 days without purchasing, putting £1,327,832.69 (8.12% of registered net revenue) at immediate churn risk.",
            "Probability": "High (4/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "Critical (20/25)",
            "Mitigation": "Trigger automated inactivity Customer_Alert (ALT-CUS) and launch the 14-day Executive Win-Back & Service Recovery Sprint for the 476 At-Risk accounts (REC-010, REC-011).",
            "Owner": "STK-05 Marketing Manager & STK-02 Sales Manager",
            "Status": "Open (Campaign Prescribed)",
        },
        {
            "Risk ID": "RSK-005",
            "Risk": "Extreme VIP Customer Concentration Risk: Top 1,327 VIP customers (22.75% of scored buyers) generate £11,409,138.60 (69.73% of registered net revenue), and top 10 whale buyers alone account for £2,660,068.11 (14.05% of company net).",
            "Probability": "Medium (3/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "High (15/25)",
            "Mitigation": "Assign dedicated key-account executives, priority Q4 stock allocation, and Net-30 credit terms to VIP accounts while accelerating graduation of 1,157 Loyal and 724 Potential Loyal buyers (REC-003, REC-012).",
            "Owner": "STK-02 Sales Manager & STK-01 Business Owner",
            "Status": "Open (Active Monitoring)",
        },
        {
            "Risk ID": "RSK-006",
            "Risk": "Severe UK Domestic Geographic Dependency: 85.43% of net revenue (£16,168,942.53) comes from the UK domestic market, exposing the company to UK macroeconomic downturns while 42 export markets (Gross AOV £853.19 = 1.84x UK) represent only 14.57%.",
            "Probability": "High (4/5)",
            "Impact": "High (4/5)",
            "Risk Level": "High (16/25)",
            "Mitigation": "Protect master distributors and expand B2B wholesale distribution in the 5 Strong Export Markets (£1,983,498.90, +12.03% YoY) and 9 Growing Potential Markets (£436,500.97, +63.26% YoY) via localized euro freight tiers (REC-015, REC-016).",
            "Owner": "STK-02 Sales Manager & STK-01 Business Owner",
            "Status": "Open (Strategic Initiative)",
        },
        {
            "Risk ID": "RSK-007",
            "Risk": "Acute Q4 Holiday Seasonality & Q1 Cash-Flow Trough: Q4 (Sep–Nov) seasonal indices surge to 1.20x–1.83x monthly average (Nov 2011 peak = £1,427,124.54), followed by a -59.5% January/February revenue drop (Feb index = 0.6652).",
            "Probability": "High (5/5)",
            "Impact": "High (4/5)",
            "Risk Level": "Critical (20/25)",
            "Mitigation": "Use Seasonal-Adjusted Exponential Smoothing (SA-ES, MAPE = 4.85%) instead of flat rolling averages to prevent £1.64M in excess Q1 purchasing, and ring-fence Core Star Q4 safety stock by August 15.",
            "Owner": "STK-03 Operations Manager & STK-04 Finance Manager",
            "Status": "Mitigated (Forecast Active)",
        },
        {
            "Risk ID": "RSK-008",
            "Risk": "Catalog Bloat & Dead-Stock Working Capital Lock-Up: 1,954 SKUs (41.53% of active catalog) sit in Quadrant 4 (Dead Stock), generating just 3.21% of net revenue (£607,275.76), while 2,411 ABC Class C SKUs (51.24%) contribute only 5.00%.",
            "Probability": "High (4/5)",
            "Impact": "High (4/5)",
            "Risk Level": "High (16/25)",
            "Mitigation": "Freeze automatic purchase orders on Quadrant 4 Dead Stock, bundle slow movers with Quadrant 3 Traffic Builders for clearance, and reallocate warehouse bin space to 1,953 Core Stars (89.98% of revenue).",
            "Owner": "STK-03 Operations Manager",
            "Status": "Open (Rationalization Planned)",
        },
        {
            "Risk ID": "RSK-009",
            "Risk": "Unmonitored Warehouse Damage & Inventory Shrinkage: 3,393 negative-quantity write-off rows (Price = £0.00) represent -569,314 physical units written off as damaged, lost, or missing across 368+ SKUs without financial valuation in raw logs.",
            "Probability": "High (4/5)",
            "Impact": "High (4/5)",
            "Risk Level": "High (16/25)",
            "Mitigation": "Isolate all 6,014 adjustment rows in audit_operations_inventory_adjustments.csv (BR-03), enforce cycle-count audits on top shrinkage SKUs, and require unit-cost valuation on ERP write-off codes.",
            "Owner": "STK-03 Operations Manager & STK-04 Finance Manager",
            "Status": "Mitigated (Audit Layer Live)",
        },
        {
            "Risk ID": "RSK-010",
            "Risk": "Non-Merchandise Fee & Bad-Debt Revenue Contamination: 5,768 rows of postage (POST), manual adjustments (M), Dotcom fees (DOT), bank charges, and bad debt (B) net to -£71,901.95 (+£821.3k charges / -£893.2k credits & write-offs), distorting product margin if mixed with merchandise.",
            "Probability": "Medium (3/5)",
            "Impact": "High (4/5)",
            "Risk Level": "Medium (12/25)",
            "Mitigation": "Enforce BR-04 non-merchandise isolation into audit_finance_non_merchandise_fees.csv (`Is_Merchandise = 0`) so Layer 3 reflects pure physical merchandise (£18,927,435.65) while full ledger reconciles to £18,855,533.70.",
            "Owner": "STK-04 Finance Manager",
            "Status": "Mitigated (Closed in ETL)",
        },
        {
            "Risk ID": "RSK-011",
            "Risk": "SKU Master Fragmentation (Case Variants & Multi-Descriptions): Raw data contains 5,304 case-sensitive StockCodes for 5,131 true items (173 case variants like 85123a/85123A) and 1,190 SKUs with multiple inconsistent descriptions.",
            "Probability": "High (4/5)",
            "Impact": "Medium (3/5)",
            "Risk Level": "Medium (12/25)",
            "Mitigation": "Enforce BR-06 uppercase StockCode canonicalization and modal description standardization in canonical_products_master.csv before loading SQL Products and Power BI DimProduct.",
            "Owner": "STK-07 Data Analyst & STK-08 BI Developer",
            "Status": "Mitigated (Closed in ETL)",
        },
        {
            "Risk ID": "RSK-012",
            "Risk": "Core Star Flagship SKU Demand Decay: #2 company SKU 85123A (White Hanging Heart T-Light Holder) dropped -37.87% YoY (from £144,723.07 in 2010 to £89,913.11 in 2011 = -£54,809.96), signalling maturing product lifecycle on flagship items.",
            "Probability": "Medium (3/5)",
            "Impact": "High (4/5)",
            "Risk Level": "Medium (12/25)",
            "Mitigation": "Trigger Product_Alert (ALT-PRD-001) when any Class A SKU drops >20% YoY and cross-merchandise 85123A with co-purchased companion SKU 21733 (1,242 shared baskets in SQL Q23).",
            "Owner": "STK-02 Sales Manager & STK-05 Marketing Manager",
            "Status": "Open (Action Prescribed)",
        },
        {
            "Risk ID": "RSK-013",
            "Risk": "Partial Cutoff Month Time-Series Distortion: The raw dataset ends on Dec 9, 2011 (9 calendar days = £440,399.56 net revenue). Feeding partial 2011-12 into forecasting or MoM trend alerts falsely registers a -69.14% crash.",
            "Probability": "High (4/5)",
            "Impact": "High (4/5)",
            "Risk Level": "High (16/25)",
            "Mitigation": "Flag 2011-12 as Partial_Cutoff_Month across kpi_monthly_series.csv, business_alerts.py, and sales_forecasting.py; fit statistical models strictly on the 24 complete months (2009-12 to 2011-11).",
            "Owner": "STK-07 Data Analyst & STK-06 Business Analyst",
            "Status": "Mitigated (Closed in Code)",
        },
        {
            "Risk ID": "RSK-014",
            "Risk": "Multi-Year Scalability & Hardcoded Cutoff Filter (UAT-026 Conditional Pass): While the SQL and Star Schema models are year-agnostic, sales_forecasting.py hardcodes '2011-12' as the partial-month exclusion and full >5M-row load testing was not possible with the 1.07M-row dataset.",
            "Probability": "Medium (3/5)",
            "Impact": "Medium (3/5)",
            "Risk Level": "Medium (9/25)",
            "Mitigation": "Parameterize partial-month detection dynamically in config.py (auto-detecting any trailing month where max(day) < 28) and benchmark chunked MySQL/Parquet ingestion before scaling beyond 5M rows.",
            "Owner": "STK-09 IT / Software Team & STK-08 BI Developer",
            "Status": "Open (Tracked from UAT-026)",
        },
        {
            "Risk ID": "RSK-015",
            "Risk": "Cross-Platform KPI Drift Between Excel, SQL, Python, and Power BI: Independent formula authoring across 4 tools can cause Net Revenue, AOV, or Repeat % to diverge across executive reports, eroding stakeholder trust.",
            "Probability": "Medium (3/5)",
            "Impact": "Critical (5/5)",
            "Risk Level": "High (15/25)",
            "Mitigation": "Enforce automated cross-platform reconciliation assertions in verify_dax_measures.py, pipeline.py, and UAT-028 verifying £0.00 variance (£18,927,435.65 Net Revenue) across all platforms on every build.",
            "Owner": "STK-06 Business Analyst & STK-08 BI Developer",
            "Status": "Mitigated (Automated Gate)",
        },
        {
            "Risk ID": "RSK-016",
            "Risk": "Mid-Tier Export Market Pullback (Sweden, Denmark, Channel Islands, Austria): 4 established Tier 3B export markets (£209,614.17 two-year net revenue) declined -39.16% YoY in 2011 (from £127,543.30 to £77,598.89) due to irregular wholesale reorder cadence.",
            "Probability": "Medium (3/5)",
            "Impact": "Medium (3/5)",
            "Risk Level": "Medium (9/25)",
            "Mitigation": "Assign quarterly distributor check-ins and automated country YoY pullback alerts to stabilize Tier 3B accounts before they lapse into Lost status (REC-017).",
            "Owner": "STK-02 Sales Manager",
            "Status": "Open (Active Monitoring)",
        },
    ]


def build_risk_excel_workbook(df_risk: pd.DataFrame, summary: dict) -> None:
    """Create a formatted Excel workbook at documentation/Risk_Register.xlsx."""
    RISK_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    navy = PatternFill("solid", start_color="0F172A")
    blue = PatternFill("solid", start_color="1E40AF")
    zebra = PatternFill("solid", start_color="F8FAFC")
    crit_fill = PatternFill("solid", start_color="FEE2E2")
    high_fill = PatternFill("solid", start_color="FEF3C7")
    med_fill = PatternFill("solid", start_color="E0F2FE")
    mit_fill = PatternFill("solid", start_color="DCFCE7")
    open_fill = PatternFill("solid", start_color="FFEDD5")

    side = Side(border_style="thin", color="CBD5E1")
    border = Border(left=side, right=side, top=side, bottom=side)

    ws = wb.active
    ws.title = "Risk_Register"
    ws.views.sheetView[0].showGridLines = True

    ncol = len(df_risk.columns)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    ws["A1"] = "SMART RETAIL BUSINESS OPERATIONS & DECISION SUPPORT SYSTEM (SROB-DSS) — ENTERPRISE RISK REGISTER"
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].fill = navy
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
    ws["A2"] = (
        f"Phase 29 Formal Risk Register | Total Risks: {summary['total_risks']} | "
        f"Critical: {summary['by_risk_level'].get('Critical', 0)} | High: {summary['by_risk_level'].get('High', 0)} | "
        f"Medium: {summary['by_risk_level'].get('Medium', 0)} | Mitigated: {summary['mitigated_count']} | Open/Monitored: {summary['open_count']}"
    )
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    ws["A2"].fill = navy
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    ws.row_dimensions[4].height = 26
    for j, col in enumerate(df_risk.columns, 1):
        c = ws.cell(row=4, column=j, value=col)
        c.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        c.fill = blue
        c.border = border
        c.alignment = Alignment(horizontal="center" if j in (1, 3, 4, 5, 8) else "left", vertical="center", wrap_text=True)

    for i, row in enumerate(df_risk.itertuples(index=False), 5):
        ws.row_dimensions[i].height = 54
        is_even = i % 2 == 0
        for j, val in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=val)
            c.border = border
            c.fill = zebra if is_even else PatternFill(fill_type=None)
            c.font = Font(name="Calibri", size=10, bold=(j in (1, 5, 8)), color="0F172A")
            c.alignment = Alignment(
                horizontal="center" if j in (1, 3, 4, 5, 8) else "left",
                vertical="top",
                wrap_text=True,
            )
            if j == 5:
                s_val = str(val)
                if s_val.startswith("Critical"):
                    c.fill = crit_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="B91C1C")
                elif s_val.startswith("High"):
                    c.fill = high_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="B45309")
                else:
                    c.fill = med_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="0369A1")
            elif j == 8:
                s_val = str(val)
                if s_val.startswith("Mitigated"):
                    c.fill = mit_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="15803D")
                else:
                    c.fill = open_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="C2410C")

    col_widths = [12, 54, 16, 16, 18, 56, 34, 26]
    for j, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A5"

    # Sheet 2: Risk_Matrix_Summary
    ws2 = wb.create_sheet("Risk_Matrix_Summary")
    ws2.views.sheetView[0].showGridLines = True
    ws2.merge_cells("A1:D1")
    ws2["A1"] = "PHASE 29: RISK LEVEL & MITIGATION STATUS SUMMARY"
    ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws2["A1"].fill = navy
    ws2.row_dimensions[1].height = 26

    ws2.append([])
    ws2.append(["Risk Level Tier", "Risk Count", "Share of Total Risks", "Governance Escalation SLA"])
    for c in ws2[3]:
        c.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        c.fill = blue
        c.border = border

    tiers = [
        ("Critical (Score 20–25)", summary["by_risk_level"].get("Critical", 0), f"{summary['by_risk_level'].get('Critical', 0)*100/summary['total_risks']:.1f}%", "Immediate Executive & Automated ETL/Alert Control Required"),
        ("High (Score 15–19)", summary["by_risk_level"].get("High", 0), f"{summary['by_risk_level'].get('High', 0)*100/summary['total_risks']:.1f}%", "Department Head Weekly Review & Monthly Dashboard Tracking"),
        ("Medium (Score 8–14)", summary["by_risk_level"].get("Medium", 0), f"{summary['by_risk_level'].get('Medium', 0)*100/summary['total_risks']:.1f}%", "Quarterly Governance Audit & Preventative Pipeline Control"),
    ]
    for t in tiers:
        ws2.append(list(t))
    for j, w in enumerate([26, 16, 22, 56], 1):
        ws2.column_dimensions[get_column_letter(j)].width = w

    wb.save(RISK_XLSX)
    print(f"[RISK-XLSX] Saved formatted workbook -> {RISK_XLSX} ({RISK_XLSX.stat().st_size:,} bytes)")


def run_phase29_risk_register() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 29 — ENTERPRISE RISK REGISTER BUILDER")
    print("=" * 88)

    records = get_risk_register_records()
    df_risk = pd.DataFrame(records)
    df_risk.to_csv(RISK_CSV, index=False, encoding="utf-8-sig")

    level_buckets = df_risk["Risk Level"].apply(lambda s: str(s).split(" ")[0]).value_counts().to_dict()
    mitigated = int(df_risk["Status"].str.startswith("Mitigated").sum())
    open_cnt = int(len(df_risk) - mitigated)

    summary = {
        "total_risks": len(df_risk),
        "by_risk_level": {str(k): int(v) for k, v in level_buckets.items()},
        "mitigated_count": mitigated,
        "open_count": open_cnt,
        "schema_columns": list(df_risk.columns),
    }

    with open(RISK_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    build_risk_excel_workbook(df_risk, summary)

    elapsed = time.time() - t0
    print(
        f"[RISK] Generated {len(df_risk)} Risk Register entries in {elapsed:.2f}s | "
        f"Levels: {summary['by_risk_level']} | Mitigated: {mitigated} | Open/Monitored: {open_cnt}"
    )
    return summary


if __name__ == "__main__":
    run_phase29_risk_register()
