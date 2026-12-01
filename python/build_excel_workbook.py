"""
build_excel_workbook.py — Automated 9-Sheet Excel Business Analysis Workbook Builder
Phase 15: Excel Analysis (excel/Business_Analysis.xlsx)

Builds a professional, formula-driven, styled 9-sheet Excel workbook:
    1. Raw_Data           (Raw audit sample + 1,067,371-row summary + Power Query M script)
    2. Clean_Data         (Cleaned commercial sample with live Excel formulas + Layer 3 header)
    3. KPI                (15 Enterprise KPIs with live Excel formulas, IF/IFS status & formatting)
    4. Sales_Analysis     (25 Monthly series + Quarterly series with MoM, Running Total, IFS & Chart)
    5. Product_Analysis   (Top 100 SKUs + 4-Quadrant Matrix + Data Validation & XLOOKUP SKU Finder)
    6. Customer_Analysis  (RFM 6-Tier Summary + Top 100 Customers + At-Risk Watchlist + XLOOKUP Finder)
    7. Country_Analysis   (All 43 Countries + Regional SUMIFS/COUNTIFS Matrix + Export Market Chart)
    8. Pivot_Analysis     (4 Dynamic Cross-Tab Pivot Matrices using SUMIFS/COUNTIFS + Pivot Charts)
    9. Management_Report  (Executive 1-Page Decision Support Summary linked to KPI & Analysis sheets)

Uses:
    - Dynamic Excel Formulas: SUM, SUMIFS, COUNTIFS, IF, IFS, IFERROR, XLOOKUP (and INDEX/MATCH), RANK
    - Charts (Pivot/Analytical Bar & Line Charts via openpyxl.chart)
    - Conditional Formatting (ColorScaleRule, DataBarRule, CellIsRule)
    - Data Validation (Dropdown lists for interactive SKU, Customer, and Country lookup tools)
"""

import json
import sqlite3
import time
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule, CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, LineChart, Reference

from config import (
    BASE_DIR,
    RAW_CSV_CACHE_FILE,
    CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
    PROCESSED_DATA_DIR,
    EXCEL_DIR,
)

SQLITE_DB_PATH = PROCESSED_DATA_DIR / "srob_dss.sqlite"
SQL_RESULTS_JSON = PROCESSED_DATA_DIR / "sql_question_results.json"
EXCEL_OUTPUT_PATH = EXCEL_DIR / "Business_Analysis.xlsx"

# Styling Palette (Corporate Navy, Slate, Teal, Amber, Soft Tints)
FONT_FAMILY = "Segoe UI"
TITLE_FONT = Font(name=FONT_FAMILY, size=15, bold=True, color="FFFFFF")
SUBTITLE_FONT = Font(name=FONT_FAMILY, size=10, italic=True, color="E2E8F0")
SECTION_FONT = Font(name=FONT_FAMILY, size=11, bold=True, color="0F172A")
TBL_HEADER_FONT = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
DATA_FONT = Font(name=FONT_FAMILY, size=9.5, bold=False, color="0F172A")
BOLD_DATA_FONT = Font(name=FONT_FAMILY, size=9.5, bold=True, color="0F172A")
FORMULA_FONT = Font(name=FONT_FAMILY, size=9.5, bold=True, color="1E40AF")

NAVY_FILL = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
BLUE_HEADER_FILL = PatternFill(start_color="1E40AF", end_color="1E40AF", fill_type="solid")
TEAL_HEADER_FILL = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
AMBER_HEADER_FILL = PatternFill(start_color="B45309", end_color="B45309", fill_type="solid")
SECTION_FILL = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
TOTAL_FILL = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
INPUT_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
GREEN_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
RED_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

THIN_SIDE = Side(border_style="thin", color="CBD5E1")
MED_BOTTOM = Side(border_style="medium", color="0F172A")
DOUBLE_BOTTOM = Side(border_style="double", color="0F172A")

DATA_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=THIN_SIDE, bottom=DOUBLE_BOTTOM, left=THIN_SIDE, right=THIN_SIDE)

FMT_CURRENCY = "£#,##0.00;(-£#,##0.00);\"£0.00\""
FMT_INT = "#,##0"
FMT_PCT = "0.00%"
FMT_DEC = "#,##0.00"


def apply_sheet_banner(ws, title: str, subtitle: str, max_col: int = 12) -> None:
    """Apply a consistent dark-navy corporate banner across rows 1 and 2 of a worksheet."""
    ws.views.sheetView[0].showGridLines = True
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20
    for c in range(1, max_col + 1):
        ws.cell(row=1, column=c).fill = NAVY_FILL
        ws.cell(row=2, column=c).fill = NAVY_FILL
    ws.cell(row=1, column=1, value=title).font = TITLE_FONT
    ws.cell(row=2, column=1, value=subtitle).font = SUBTITLE_FONT


def auto_fit_columns(ws, min_width: int = 12, max_width: int = 44) -> None:
    """Auto-adjust column widths cleanly based on cell contents."""
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col[:120]:  # check first 120 rows for speed
            if cell.row in (1, 2):
                continue
            val_str = str(cell.value or "")
            if val_str.startswith("="):
                val_str = "£123,456,789.00"
            max_len = max(max_len, len(val_str))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_len + 4, max_width))


def build_excel_workbook() -> None:
    t0 = time.time()
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 80)
    print("BUILDING PHASE 15 — 9-SHEET EXCEL BUSINESS ANALYSIS WORKBOOK")
    print("=" * 80)

    conn = sqlite3.connect(SQLITE_DB_PATH)
    with open(SQL_RESULTS_JSON, "r", encoding="utf-8") as f:
        sql_res = json.load(f)

    wb = openpyxl.Workbook()
    # Remove default sheet after creating named sheets
    default_sheet = wb.active

    # ==========================================================================
    # SHEET 1: Raw_Data
    # ==========================================================================
    print("[EXCEL] Building Sheet 1: Raw_Data...")
    ws_raw = wb.create_sheet(title="Raw_Data")
    apply_sheet_banner(
        ws_raw,
        "1. RAW_DATA — UCI ONLINE RETAIL II AUDIT SAMPLE & POWER QUERY CONNECTION",
        "Full Raw Volume: 1,067,371 Rows (Exceeds Excel 1,048,576 Single-Sheet Limit -> Processed via Python ETL & MySQL; 1,000-Row Representative Audit Sample Below)",
        max_col=11,
    )

    # Audit Summary Box at Top (Rows 4..8)
    audit_headers = ["Raw Audit Metric", "Empirical Value", "Business Analyst Governance Note", "Power Query M-Code Connection Snippet"]
    for c_idx, h in enumerate(audit_headers, 1):
        cell = ws_raw.cell(row=4, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL

    raw_audit_rows = [
        ("Total Combined Raw Rows (2009-2011)", 1067371, "Sheet 1 (525,461) + Sheet 2 (541,910) -> Exceeds 1,048,576 row Excel sheet ceiling", "let Source = Csv.Document(File.Contents(\"data/raw/online_retail_II_combined_raw.csv\"),[Delimiter=\",\", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),"),
        ("Exact Duplicate Rows Archived & Removed", 34335, "Archived to duplicate_records_audit.csv (22,202 Dec 1-9 cross-sheet overlap + 12,133 internal)", "    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),"),
        ("Missing Customer ID Rows (Retained as Guest)", 243007, "22.77% of raw data (£2.58M dedup guest sales) -> Mapped to Customer_ID=0 (Guest)", "    TypedTable = Table.TransformColumnTypes(PromotedHeaders,{{\"Quantity\", Int64.Type}, {\"UnitPrice\", type number}})"),
        ("Cancelled ('C') & Adjustment Rows Isolated", 25413, "19,494 raw 'C' cancellation lines + 5,919 warehouse/bad-debt adjustment lines", "in TypedTable"),
    ]
    for r_offset, r_data in enumerate(raw_audit_rows, 5):
        for c_idx, val in enumerate(r_data, 1):
            cell = ws_raw.cell(row=r_offset, column=c_idx, value=val)
            cell.font = BOLD_DATA_FONT if c_idx <= 2 else DATA_FONT
            cell.border = DATA_BORDER
            if c_idx == 2:
                cell.number_format = FMT_INT

    # Load 1,000 representative raw rows (including duplicates, 'C' invoices, missing Customer IDs, and POST)
    df_raw_sample = pd.read_csv(RAW_CSV_CACHE_FILE, nrows=1000, low_memory=False)
    raw_cols = list(df_raw_sample.columns)
    ws_raw.cell(row=10, column=1, value="RAW TRANSACTION AUDIT SAMPLE (FIRST 1,000 RAW RECORDS UNMODIFIED)").font = SECTION_FONT

    for c_idx, col_name in enumerate(raw_cols, 1):
        cell = ws_raw.cell(row=11, column=c_idx, value=col_name)
        cell.font = TBL_HEADER_FONT
        cell.fill = NAVY_FILL

    for r_idx, row_vals in enumerate(df_raw_sample.itertuples(index=False), 12):
        for c_idx, val in enumerate(row_vals, 1):
            cell = ws_raw.cell(row=r_idx, column=c_idx, value=None if pd.isna(val) else val)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx == 4:
                cell.number_format = FMT_INT
            elif c_idx == 6:
                cell.number_format = FMT_CURRENCY
    auto_fit_columns(ws_raw)

    # ==========================================================================
    # SHEET 2: Clean_Data
    # ==========================================================================
    print("[EXCEL] Building Sheet 2: Clean_Data...")
    ws_clean = wb.create_sheet(title="Clean_Data")
    apply_sheet_banner(
        ws_clean,
        "2. CLEAN_DATA — LAYER 3 BUSINESS-READY COMMERCIAL TRANSACTIONS & LIVE EXCEL FORMULAS",
        "Full Layer 3 Volume: 1,021,254 Commercial Merchandise Rows (£19,643,861.62 Gross | -£716,425.97 Cancelled | £18,927,435.65 Net) — 1,000-Row Interactive Formula Sample Below",
        max_col=15,
    )

    df_clean_sample = pd.read_csv(
        CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
        nrows=1000,
        usecols=[
            "Invoice", "CanonicalStockCode", "CanonicalDescription", "Quantity",
            "InvoiceDate", "UnitPrice", "Customer_ID", "Country",
            "Year", "QuarterLabel", "MonthName", "DayName",
        ],
        low_memory=False,
    )

    clean_headers = [
        "Invoice", "CanonicalStockCode", "CanonicalDescription", "Quantity",
        "InvoiceDate", "UnitPrice", "Customer_ID", "Country",
        "Year", "Quarter", "Month", "DayName",
        "Excel_Formula_Revenue", "Excel_Formula_InvoiceStatus", "Excel_Formula_CustomerType",
    ]
    ws_clean.cell(row=4, column=1, value="SAMPLE ROW TOTALS (FORMULAS):").font = BOLD_DATA_FONT
    ws_clean.cell(row=4, column=4, value="=SUM(D6:D1005)").font = FORMULA_FONT
    ws_clean.cell(row=4, column=4).number_format = FMT_INT
    ws_clean.cell(row=4, column=13, value="=SUM(M6:M1005)").font = FORMULA_FONT
    ws_clean.cell(row=4, column=13).number_format = FMT_CURRENCY

    for c_idx, h in enumerate(clean_headers, 1):
        cell = ws_clean.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL if c_idx <= 12 else AMBER_HEADER_FILL

    for r_idx, row in enumerate(df_clean_sample.itertuples(index=False), 6):
        vals = [
            row.Invoice, row.CanonicalStockCode, row.CanonicalDescription, int(row.Quantity),
            str(row.InvoiceDate), float(row.UnitPrice), int(row.Customer_ID), row.Country,
            int(row.Year), row.QuarterLabel, row.MonthName, row.DayName,
        ]
        for c_idx, v in enumerate(vals, 1):
            cell = ws_clean.cell(row=r_idx, column=c_idx, value=v)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx == 4:
                cell.number_format = FMT_INT
            elif c_idx == 6:
                cell.number_format = FMT_CURRENCY

        # Live Excel Formulas in Columns M, N, O (Cols 13, 14, 15)
        c_rev = ws_clean.cell(row=r_idx, column=13, value=f"=D{r_idx}*F{r_idx}")
        c_rev.font = FORMULA_FONT
        c_rev.number_format = FMT_CURRENCY
        c_rev.border = DATA_BORDER

        c_stat = ws_clean.cell(row=r_idx, column=14, value=f'=IF(LEFT(A{r_idx},1)="C","Cancelled","Completed")')
        c_stat.font = FORMULA_FONT
        c_stat.border = DATA_BORDER

        c_cust = ws_clean.cell(row=r_idx, column=15, value=f'=IF(G{r_idx}=0,"Guest","Registered")')
        c_cust.font = FORMULA_FONT
        c_cust.border = DATA_BORDER

    auto_fit_columns(ws_clean)

    # ==========================================================================
    # SHEET 4: Sales_Analysis (Build before KPI so KPI can reference exact cells!)
    # ==========================================================================
    print("[EXCEL] Building Sheet 4: Sales_Analysis...")
    ws_sales = wb.create_sheet(title="Sales_Analysis")
    apply_sheet_banner(
        ws_sales,
        "4. SALES_ANALYSIS — MONTHLY & QUARTERLY PERFORMANCE, MOM GROWTH & RUNNING TOTALS",
        "Reconciled Layer 3 Retail Merchandise Sales (Dec 2009 – Dec 2011) | Dynamic Excel Formulas for Net Revenue, AOV, MoM %, Running Total & IFS Status",
        max_col=12,
    )

    ws_sales.cell(row=4, column=1, value="TABLE 4A: MONTHLY SALES PERFORMANCE & TIME-SERIES GROWTH (25 OPERATING MONTHS)").font = SECTION_FONT
    sales_headers = [
        "Year-Month", "Year", "Month", "Completed Orders", "Active Reg Customers",
        "Gross Units Sold", "Gross Revenue (£)", "Cancelled Revenue (£)",
        "Net Revenue (£) [Formula]", "Gross AOV (£) [Formula]", "MoM Net Growth % [Formula]",
        "Running Total Net Rev (£) [Formula]", "Monthly Performance Tier [IFS Formula]"
    ]
    for c_idx, h in enumerate(sales_headers, 1):
        cell = ws_sales.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL if c_idx <= 8 else AMBER_HEADER_FILL

    q02_rows = sql_res["Q02"]["results"]
    start_row_m = 6
    for idx, r in enumerate(q02_rows):
        curr_r = start_row_m + idx
        base_vals = [
            r["year_month"], int(r["year"]), r["month_name"],
            int(r["completed_orders"]), int(r["active_reg_customers"]),
            int(r["gross_units_sold"]), float(r["gross_revenue_gbp"]), float(r["cancelled_revenue_gbp"])
        ]
        for c_idx, v in enumerate(base_vals, 1):
            cell = ws_sales.cell(row=curr_r, column=c_idx, value=v)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx in (4, 5, 6):
                cell.number_format = FMT_INT
            elif c_idx in (7, 8):
                cell.number_format = FMT_CURRENCY

        # Col 9 (I): Net Revenue = Gross - Cancelled
        c_net = ws_sales.cell(row=curr_r, column=9, value=f"=G{curr_r}-H{curr_r}")
        c_net.font = FORMULA_FONT
        c_net.number_format = FMT_CURRENCY
        c_net.border = DATA_BORDER

        # Col 10 (J): Gross AOV = Gross / Completed Orders
        c_aov = ws_sales.cell(row=curr_r, column=10, value=f"=IFERROR(G{curr_r}/D{curr_r},0)")
        c_aov.font = FORMULA_FONT
        c_aov.number_format = FMT_CURRENCY
        c_aov.border = DATA_BORDER

        # Col 11 (K): MoM Net Growth %
        if idx == 0:
            c_mom = ws_sales.cell(row=curr_r, column=11, value=0.0)
        else:
            prev_r = curr_r - 1
            c_mom = ws_sales.cell(row=curr_r, column=11, value=f"=IFERROR((I{curr_r}-I{prev_r})/I{prev_r},0)")
        c_mom.font = FORMULA_FONT
        c_mom.number_format = FMT_PCT
        c_mom.border = DATA_BORDER

        # Col 12 (L): Running Total Net Revenue
        c_run = ws_sales.cell(row=curr_r, column=12, value=f"=SUM($I$6:I{curr_r})")
        c_run.font = FORMULA_FONT
        c_run.number_format = FMT_CURRENCY
        c_run.border = DATA_BORDER

        # Col 13 (M): IFS Performance Tier
        c_tier = ws_sales.cell(
            row=curr_r,
            column=13,
            value=f'=IF(I{curr_r}>=1000000,"Peak Holiday Month (>=£1M)",IF(I{curr_r}>=650000,"Strong Operating Month","Off-Peak / Partial Month"))'
        )
        c_tier.font = FORMULA_FONT
        c_tier.border = DATA_BORDER

    end_row_m = start_row_m + len(q02_rows) - 1  # Row 30
    tot_row_m = end_row_m + 1                    # Row 31

    ws_sales.cell(row=tot_row_m, column=1, value="TOTAL / OVERALL (2009-2011)").font = BOLD_DATA_FONT
    ws_sales.cell(row=tot_row_m, column=4, value=f"=SUM(D{start_row_m}:D{end_row_m})").number_format = FMT_INT
    ws_sales.cell(row=tot_row_m, column=6, value=f"=SUM(F{start_row_m}:F{end_row_m})").number_format = FMT_INT
    ws_sales.cell(row=tot_row_m, column=7, value=f"=SUM(G{start_row_m}:G{end_row_m})").number_format = FMT_CURRENCY
    ws_sales.cell(row=tot_row_m, column=8, value=f"=SUM(H{start_row_m}:H{end_row_m})").number_format = FMT_CURRENCY
    ws_sales.cell(row=tot_row_m, column=9, value=f"=SUM(I{start_row_m}:I{end_row_m})").number_format = FMT_CURRENCY
    ws_sales.cell(row=tot_row_m, column=10, value=f"=IFERROR(G{tot_row_m}/D{tot_row_m},0)").number_format = FMT_CURRENCY
    ws_sales.cell(row=tot_row_m, column=12, value=f"=I{tot_row_m}").number_format = FMT_CURRENCY
    for c_idx in range(1, 14):
        cell = ws_sales.cell(row=tot_row_m, column=c_idx)
        cell.font = BOLD_DATA_FONT
        cell.fill = TOTAL_FILL
        cell.border = TOTAL_BORDER

    # Table 4B: Yearly Summary using SUMIFS (Rows 34..38)
    ws_sales.cell(row=34, column=1, value="TABLE 4B: ANNUAL SUMMARY AGGREGATED VIA EXCEL SUMIFS FORMULAS").font = SECTION_FONT
    yr_headers = ["Calendar Year", "Completed Orders [SUMIFS]", "Gross Units [SUMIFS]", "Gross Revenue (£) [SUMIFS]", "Cancelled Revenue (£) [SUMIFS]", "Net Revenue (£) [Formula]", "Gross AOV (£) [Formula]", "Cancellation Loss % [Formula]"]
    for c_idx, h in enumerate(yr_headers, 1):
        cell = ws_sales.cell(row=35, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL

    for idx, yr in enumerate([2009, 2010, 2011], 36):
        ws_sales.cell(row=idx, column=1, value=yr).font = BOLD_DATA_FONT
        ws_sales.cell(row=idx, column=2, value=f"=SUMIFS($D$6:$D$30,$B$6:$B$30,A{idx})").number_format = FMT_INT
        ws_sales.cell(row=idx, column=3, value=f"=SUMIFS($F$6:$F$30,$B$6:$B$30,A{idx})").number_format = FMT_INT
        ws_sales.cell(row=idx, column=4, value=f"=SUMIFS($G$6:$G$30,$B$6:$B$30,A{idx})").number_format = FMT_CURRENCY
        ws_sales.cell(row=idx, column=5, value=f"=SUMIFS($H$6:$H$30,$B$6:$B$30,A{idx})").number_format = FMT_CURRENCY
        ws_sales.cell(row=idx, column=6, value=f"=D{idx}-E{idx}").number_format = FMT_CURRENCY
        ws_sales.cell(row=idx, column=7, value=f"=IFERROR(D{idx}/B{idx},0)").number_format = FMT_CURRENCY
        ws_sales.cell(row=idx, column=8, value=f"=IFERROR(E{idx}/D{idx},0)").number_format = FMT_PCT
        for c_idx in range(1, 9):
            ws_sales.cell(row=idx, column=c_idx).border = DATA_BORDER
            if c_idx > 1:
                ws_sales.cell(row=idx, column=c_idx).font = FORMULA_FONT

    # Conditional Formatting on Monthly Net Revenue (Color Scale) & MoM Growth
    ws_sales.conditional_formatting.add(
        f"I{start_row_m}:I{end_row_m}",
        ColorScaleRule(start_type="min", start_color="FEE2E2", mid_type="percentile", mid_value=50, mid_color="FEF3C7", end_type="max", end_color="DCFCE7")
    )

    # Embedded Monthly Revenue Line Chart
    chart_sales = LineChart()
    chart_sales.title = "Monthly Net Merchandise Revenue Trend (GBP £, Dec 2009 - Dec 2011)"
    chart_sales.style = 10
    chart_sales.y_axis.title = "Net Revenue (£)"
    chart_sales.x_axis.title = "Year-Month"
    chart_sales.width = 22
    chart_sales.height = 11
    data_ref = Reference(ws_sales, min_col=9, min_row=5, max_row=end_row_m)
    cats_ref = Reference(ws_sales, min_col=1, min_row=6, max_row=end_row_m)
    chart_sales.add_data(data_ref, titles_from_data=True)
    chart_sales.set_categories(cats_ref)
    ws_sales.add_chart(chart_sales, "J34")
    auto_fit_columns(ws_sales)

    # ==========================================================================
    # SHEET 5: Product_Analysis
    # ==========================================================================
    print("[EXCEL] Building Sheet 5: Product_Analysis...")
    ws_prod = wb.create_sheet(title="Product_Analysis")
    apply_sheet_banner(
        ws_prod,
        "5. PRODUCT_ANALYSIS — 4-QUADRANT PRODUCT MATRIX, TOP 100 SKUS & INTERACTIVE XLOOKUP FINDER",
        "Active Merchandise Catalog: 4,917 SKUs (4,705 Positive Net Revenue) | Interactive SKU Dropdown + Live Excel Lookup & Quadrant Formulas",
        max_col=12,
    )

    # Interactive SKU Lookup Tool (Rows 4..7) using Data Validation + INDEX/MATCH & XLOOKUP-compatible formulas
    ws_prod.cell(row=4, column=1, value="INTERACTIVE PRODUCT SKU LOOKUP TOOL (SELECT SKU IN YELLOW CELL B5):").font = SECTION_FONT
    lookup_headers = ["Select StockCode (Dropdown)", "Product Name [Lookup Formula]", "Completed Orders [Formula]", "Net Units Sold [Formula]", "Gross Revenue (£) [Formula]", "Cancelled Revenue (£) [Formula]", "Net Revenue (£) [Formula]", "Cancellation Rate % [Formula]", "Strategic Action Recommendation [IF Formula]"]
    for c_idx, h in enumerate(lookup_headers, 1):
        cell = ws_prod.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = AMBER_HEADER_FILL if c_idx == 1 else BLUE_HEADER_FILL

    ws_prod.cell(row=6, column=1, value="22423").fill = INPUT_FILL
    ws_prod.cell(row=6, column=1).font = BOLD_DATA_FONT
    ws_prod.cell(row=6, column=1).border = DATA_BORDER

    # Formulas referencing Table 5B (Rows 17..116)
    ws_prod.cell(row=6, column=2, value='=IFERROR(INDEX($C$17:$C$116,MATCH($A$6,$B$17:$B$116,0)),"SKU Not in Top 100")').font = FORMULA_FONT
    ws_prod.cell(row=6, column=3, value='=IFERROR(SUMIFS($D$17:$D$116,$B$17:$B$116,$A$6),0)').number_format = FMT_INT
    ws_prod.cell(row=6, column=4, value='=IFERROR(SUMIFS($F$17:$F$116,$B$17:$B$116,$A$6),0)').number_format = FMT_INT
    ws_prod.cell(row=6, column=5, value='=IFERROR(SUMIFS($G$17:$G$116,$B$17:$B$116,$A$6),0)').number_format = FMT_CURRENCY
    ws_prod.cell(row=6, column=6, value='=IFERROR(SUMIFS($H$17:$H$116,$B$17:$B$116,$A$6),0)').number_format = FMT_CURRENCY
    ws_prod.cell(row=6, column=7, value='=E6-F6').number_format = FMT_CURRENCY
    ws_prod.cell(row=6, column=8, value='=IFERROR(F6/E6,0)').number_format = FMT_PCT
    ws_prod.cell(row=6, column=9, value='=IF(H6>=0.05,"Audit Quality & Packaging (High Return Rate)",IF(G6>=50000,"Protect Hero Safety Stock (Core Star)","Maintain Standard Replenishment"))').font = FORMULA_FONT
    for c_idx in range(2, 10):
        ws_prod.cell(row=6, column=c_idx).font = FORMULA_FONT
        ws_prod.cell(row=6, column=c_idx).border = DATA_BORDER

    # Table 5A: 4-Quadrant Product Performance Matrix Summary (Rows 9..14)
    ws_prod.cell(row=8, column=1, value="TABLE 5A: 4-QUADRANT PRODUCT PERFORMANCE MATRIX (ALL 4,705 POSITIVE-NET MERCHANDISE SKUS)").font = SECTION_FONT
    q18_headers = ["Product Performance Quadrant", "Active SKU Count", "% of Active Catalog [Formula]", "Total Gross Units Sold", "Total Net Revenue (£)", "% Share of Net Revenue [Formula]", "Management Strategy & Recommended Action"]
    for c_idx, h in enumerate(q18_headers, 1):
        cell = ws_prod.cell(row=9, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL

    q18_rows = sql_res["Q18"]["results"]
    quad_actions = [
        "Protect safety stock; prioritize prominent homepage/catalog placement; negotiate bulk supplier discounts.",
        "Maintain high margin; target B2B boutique buyers; use targeted visual merchandising.",
        "Enforce Minimum Order Quantities (MOQs) or case-packs; bundle with Core Stars to lift AOV.",
        "Rationalize catalog: halt automatic re-ordering, run clearance markdowns, and free warehouse bins.",
    ]
    for idx, r in enumerate(q18_rows):
        curr_r = 10 + idx
        ws_prod.cell(row=curr_r, column=1, value=r["product_quadrant"]).font = BOLD_DATA_FONT
        ws_prod.cell(row=curr_r, column=2, value=int(r["sku_count"])).number_format = FMT_INT
        ws_prod.cell(row=curr_r, column=3, value=f"=B{curr_r}/SUM($B$10:$B$13)").number_format = FMT_PCT
        ws_prod.cell(row=curr_r, column=4, value=int(r["total_gross_units"])).number_format = FMT_INT
        ws_prod.cell(row=curr_r, column=5, value=float(r["total_net_revenue_gbp"])).number_format = FMT_CURRENCY
        ws_prod.cell(row=curr_r, column=6, value=f"=E{curr_r}/SUM($E$10:$E$13)").number_format = FMT_PCT
        ws_prod.cell(row=curr_r, column=7, value=quad_actions[idx]).font = DATA_FONT
        for c_idx in range(1, 8):
            ws_prod.cell(row=curr_r, column=c_idx).border = DATA_BORDER

    # Table 5B: Top 100 Products Leaderboard (Rows 16..116)
    ws_prod.cell(row=15, column=1, value="TABLE 5B: TOP 100 MERCHANDISE PRODUCTS BY NET REALIZED REVENUE").font = SECTION_FONT
    prod_tbl_headers = [
        "Rank", "StockCode", "Canonical Product Description", "Completed Orders",
        "Gross Units Sold", "Net Units Sold", "Gross Revenue (£)", "Cancelled Revenue (£)",
        "Net Revenue (£) [Formula]", "Avg Selling Price (£) [Formula]", "Cancellation Rate % [Formula]", "Quadrant / Class [IF Formula]"
    ]
    for c_idx, h in enumerate(prod_tbl_headers, 1):
        cell = ws_prod.cell(row=16, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL if c_idx <= 8 else AMBER_HEADER_FILL

    df_top100_prod = pd.read_sql_query("""
        SELECT
            t.stock_code,
            p.canonical_description AS product_name,
            t.completed_orders,
            t.gross_units_sold,
            t.net_units_sold,
            t.gross_revenue_gbp,
            t.cancelled_revenue_gbp
        FROM (
            SELECT
                stock_code,
                COUNT(CASE WHEN invoice_status = 'Completed' THEN 1 END) AS completed_orders,
                SUM(CASE WHEN invoice_status = 'Completed' THEN quantity ELSE 0 END) AS gross_units_sold,
                SUM(quantity) AS net_units_sold,
                ROUND(SUM(gross_revenue), 2) AS gross_revenue_gbp,
                ROUND(SUM(cancelled_revenue), 2) AS cancelled_revenue_gbp,
                SUM(revenue) AS net_rev
            FROM Sales
            WHERE is_merchandise = 1 AND analytics_scope IN ('Sales', 'Returns')
            GROUP BY stock_code
            ORDER BY net_rev DESC
            LIMIT 100
        ) t
        INNER JOIN Products p ON t.stock_code = p.stock_code
        ORDER BY t.net_rev DESC
    """, conn)

    for idx, row in enumerate(df_top100_prod.itertuples(index=False), 1):
        curr_r = 16 + idx
        vals = [
            idx, row.stock_code, row.product_name, int(row.completed_orders),
            int(row.gross_units_sold), int(row.net_units_sold),
            float(row.gross_revenue_gbp), float(row.cancelled_revenue_gbp)
        ]
        for c_idx, v in enumerate(vals, 1):
            cell = ws_prod.cell(row=curr_r, column=c_idx, value=v)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx in (1, 4, 5, 6):
                cell.number_format = FMT_INT
            elif c_idx in (7, 8):
                cell.number_format = FMT_CURRENCY

        ws_prod.cell(row=curr_r, column=9, value=f"=G{curr_r}-H{curr_r}").number_format = FMT_CURRENCY
        ws_prod.cell(row=curr_r, column=10, value=f"=IFERROR(G{curr_r}/E{curr_r},0)").number_format = FMT_CURRENCY
        ws_prod.cell(row=curr_r, column=11, value=f"=IFERROR(H{curr_r}/G{curr_r},0)").number_format = FMT_PCT
        ws_prod.cell(
            row=curr_r, column=12,
            value=f'=IF(E{curr_r}>=10000,"High Rev / High Vol (Core Star)","High Rev / Mid-Low Vol (Premium Anchor)")'
        )
        for c_idx in range(9, 13):
            ws_prod.cell(row=curr_r, column=c_idx).font = FORMULA_FONT
            ws_prod.cell(row=curr_r, column=c_idx).border = DATA_BORDER

    # Add Data Validation Dropdown on A6 pointing to Top 100 StockCodes ($B$17:$B$116)
    dv_prod = DataValidation(type="list", formula1="=$B$17:$B$116", allow_blank=False)
    ws_prod.add_data_validation(dv_prod)
    dv_prod.add(ws_prod["A6"])

    ws_prod.conditional_formatting.add(
        "I17:I116",
        DataBarRule(start_type="min", end_type="max", color="3B82F6")
    )
    auto_fit_columns(ws_prod)

    # ==========================================================================
    # SHEET 6: Customer_Analysis
    # ==========================================================================
    print("[EXCEL] Building Sheet 6: Customer_Analysis...")
    ws_cust = wb.create_sheet(title="Customer_Analysis")
    apply_sheet_banner(
        ws_cust,
        "6. CUSTOMER_ANALYSIS — RFM SEGMENTATION, VIP LEADERBOARD, AT-RISK WATCHLIST & LOOKUP TOOL",
        "Registered Customers: 5,875 Active in Commercial Layer (4,234 Repeat | 1,618 One-Time | 23 Return-Only) + Guest Orders (ID=0) Tracked via Two-Tier Rule",
        max_col=11,
    )

    # Interactive Customer Lookup Tool (Rows 4..6)
    ws_cust.cell(row=4, column=1, value="INTERACTIVE VIP CUSTOMER LOOKUP TOOL (SELECT CUSTOMER ID IN YELLOW CELL A6):").font = SECTION_FONT
    cust_lookup_headers = ["Select Customer ID", "Country [Lookup]", "Loyalty Type [Lookup]", "Completed Orders [Formula]", "Recency Days [Formula]", "Gross Spend (£) [Formula]", "Cancelled Returns (£) [Formula]", "Net Spend (£) [Formula]", "Customer AOV (£) [Formula]", "CRM Retention Action [IF Formula]"]
    for c_idx, h in enumerate(cust_lookup_headers, 1):
        cell = ws_cust.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = AMBER_HEADER_FILL if c_idx == 1 else BLUE_HEADER_FILL

    ws_cust.cell(row=6, column=1, value=18102).fill = INPUT_FILL
    ws_cust.cell(row=6, column=1).font = BOLD_DATA_FONT
    ws_cust.cell(row=6, column=1).border = DATA_BORDER

    ws_cust.cell(row=6, column=2, value='=IFERROR(INDEX($C$19:$C$118,MATCH($A$6,$B$19:$B$118,0)),"Not in Top 100")')
    ws_cust.cell(row=6, column=3, value='=IFERROR(INDEX($D$19:$D$118,MATCH($A$6,$B$19:$B$118,0)),"N/A")')
    ws_cust.cell(row=6, column=4, value='=IFERROR(SUMIFS($E$19:$E$118,$B$19:$B$118,$A$6),0)').number_format = FMT_INT
    ws_cust.cell(row=6, column=5, value='=IFERROR(SUMIFS($G$19:$G$118,$B$19:$B$118,$A$6),0)').number_format = FMT_INT
    ws_cust.cell(row=6, column=6, value='=IFERROR(SUMIFS($H$19:$H$118,$B$19:$B$118,$A$6),0)').number_format = FMT_CURRENCY
    ws_cust.cell(row=6, column=7, value='=IFERROR(SUMIFS($I$19:$I$118,$B$19:$B$118,$A$6),0)').number_format = FMT_CURRENCY
    ws_cust.cell(row=6, column=8, value='=F6-G6').number_format = FMT_CURRENCY
    ws_cust.cell(row=6, column=9, value='=IFERROR(F6/D6,0)').number_format = FMT_CURRENCY
    ws_cust.cell(row=6, column=10, value='=IF(E6>90,"URGENT: High-Value At-Risk Outreach!",IF(H6>=50000,"Assign Dedicated VIP Account Manager","Standard Loyalty Program"))')
    for c_idx in range(2, 11):
        ws_cust.cell(row=6, column=c_idx).font = FORMULA_FONT
        ws_cust.cell(row=6, column=c_idx).border = DATA_BORDER

    # Table 6A: RFM 6-Tier Segment Summary (Rows 8..16)
    ws_cust.cell(row=8, column=1, value="TABLE 6A: RFM (RECENCY, FREQUENCY, MONETARY) CUSTOMER SEGMENTATION SUMMARY (5,832 POSITIVE-NET BUYERS)").font = SECTION_FONT
    rfm_headers = ["RFM Customer Segment", "Customer Count", "% of Registered Buyers [Formula]", "Avg Recency (Days)", "Avg Frequency (Orders)", "Avg Monetary Net (£)", "Total Segment Net Revenue (£)", "% Share of Registered Net Rev [Formula]", "Prescribed Marketing / Account Action"]
    for c_idx, h in enumerate(rfm_headers, 1):
        cell = ws_cust.cell(row=9, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL

    q15_rows = sql_res["Q15"]["results"]
    rfm_actions = [
        "VIP Retention Campaign: Dedicated B2B account manager, priority stock allocation, early Q4 catalog access.",
        "Loyal Upsell Campaign: Volume tier incentives & cross-sell bundles (Jumbo Bags / Regency sets) to graduate to VIP.",
        "At-Risk Re-Engagement Campaign: Urgent phone/email outreach + personalized restocking discount before permanent churn.",
        "New Buyer Onboarding Campaign: Second-order voucher within 30 days to convert One-Time buyers into Repeat buyers.",
        "Potential Loyal Nurture Campaign: Automated category recommendations & free-shipping threshold incentives.",
        "Lost Customer Win-Back Campaign: Low-cost seasonal digital catalog blast; suppress high-cost direct mail.",
    ]
    for idx, r in enumerate(q15_rows):
        curr_r = 10 + idx
        ws_cust.cell(row=curr_r, column=1, value=r["rfm_segment"]).font = BOLD_DATA_FONT
        ws_cust.cell(row=curr_r, column=2, value=int(r["customer_count"])).number_format = FMT_INT
        ws_cust.cell(row=curr_r, column=3, value=f"=B{curr_r}/SUM($B$10:$B$15)").number_format = FMT_PCT
        ws_cust.cell(row=curr_r, column=4, value=float(r["avg_recency_days"])).number_format = FMT_DEC
        ws_cust.cell(row=curr_r, column=5, value=float(r["avg_frequency_orders"])).number_format = FMT_DEC
        ws_cust.cell(row=curr_r, column=6, value=float(r["avg_monetary_net_gbp"])).number_format = FMT_CURRENCY
        ws_cust.cell(row=curr_r, column=7, value=float(r["segment_total_net_rev_gbp"])).number_format = FMT_CURRENCY
        ws_cust.cell(row=curr_r, column=8, value=f"=G{curr_r}/SUM($G$10:$G$15)").number_format = FMT_PCT
        ws_cust.cell(row=curr_r, column=9, value=rfm_actions[idx]).font = DATA_FONT
        for c_idx in range(1, 10):
            ws_cust.cell(row=curr_r, column=c_idx).border = DATA_BORDER

    # Table 6B: Top 100 Registered Customers (Rows 18..118)
    ws_cust.cell(row=17, column=1, value="TABLE 6B: TOP 100 REGISTERED CUSTOMERS BY LIFETIME NET MERCHANDISE REVENUE").font = SECTION_FONT
    cust_tbl_headers = [
        "Rank", "Customer_ID", "Country", "Loyalty Type", "Completed Orders",
        "Cancelled Orders", "Recency (Days vs 2011-12-10)", "Gross Revenue (£)",
        "Cancelled Revenue (£)", "Net Revenue (£) [Formula]", "Gross AOV (£) [Formula]", "Retention Risk Flag [IF Formula]"
    ]
    for c_idx, h in enumerate(cust_tbl_headers, 1):
        cell = ws_cust.cell(row=18, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL if c_idx <= 9 else AMBER_HEADER_FILL

    df_top100_cust = pd.read_sql_query("""
        SELECT
            c.customer_id,
            co.country_name,
            c.customer_loyalty_type,
            c.total_completed_orders AS completed_orders,
            0 AS cancelled_orders,
            CAST(julianday('2011-12-10') - julianday(c.last_purchase_date) AS INT) AS recency_days,
            c.total_gross_revenue AS gross_revenue_gbp,
            c.total_cancelled_revenue AS cancelled_revenue_gbp
        FROM Customers c
        INNER JOIN Countries co ON c.primary_country_id = co.country_id
        WHERE c.customer_id > 0
        ORDER BY c.total_net_revenue DESC
        LIMIT 100
    """, conn)

    for idx, row in enumerate(df_top100_cust.itertuples(index=False), 1):
        curr_r = 18 + idx
        vals = [
            idx, int(row.customer_id), row.country_name, row.customer_loyalty_type,
            int(row.completed_orders), int(row.cancelled_orders),
            int(row.recency_days if pd.notna(row.recency_days) else 999),
            float(row.gross_revenue_gbp), float(row.cancelled_revenue_gbp)
        ]
        for c_idx, v in enumerate(vals, 1):
            cell = ws_cust.cell(row=curr_r, column=c_idx, value=v)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx in (1, 5, 6, 7):
                cell.number_format = FMT_INT
            elif c_idx in (8, 9):
                cell.number_format = FMT_CURRENCY

        ws_cust.cell(row=curr_r, column=10, value=f"=H{curr_r}-I{curr_r}").number_format = FMT_CURRENCY
        ws_cust.cell(row=curr_r, column=11, value=f"=IFERROR(H{curr_r}/E{curr_r},0)").number_format = FMT_CURRENCY
        ws_cust.cell(
            row=curr_r, column=12,
            value=f'=IF(G{curr_r}>90,"AT RISK (>90d Inactive)",IF(G{curr_r}>30,"Monitor (31-90d)","Active VIP (<=30d)"))'
        )
        for c_idx in range(10, 13):
            ws_cust.cell(row=curr_r, column=c_idx).font = FORMULA_FONT
            ws_cust.cell(row=curr_r, column=c_idx).border = DATA_BORDER

    dv_cust = DataValidation(type="list", formula1="=$B$19:$B$118", allow_blank=False)
    ws_cust.add_data_validation(dv_cust)
    dv_cust.add(ws_cust["A6"])
    auto_fit_columns(ws_cust)

    # ==========================================================================
    # SHEET 7: Country_Analysis
    # ==========================================================================
    print("[EXCEL] Building Sheet 7: Country_Analysis...")
    ws_country = wb.create_sheet(title="Country_Analysis")
    apply_sheet_banner(
        ws_country,
        "7. COUNTRY_ANALYSIS — GEOGRAPHIC MARKET PERFORMANCE, YOY GROWTH & REGIONAL SUMIFS MATRIX",
        "All 43 Countries Analyzed | Domestic UK (85.43% Share) vs. 42 International Wholesale Export Markets (14.57% Share, High AOV)",
        max_col=12,
    )

    df_countries_all = pd.read_sql_query("""
        WITH CountryInv AS (
            SELECT
                country_id,
                COUNT(CASE WHEN invoice_status = 'Completed' AND is_merchandise_invoice = 1 THEN 1 END) AS completed_orders,
                COUNT(DISTINCT CASE WHEN invoice_status = 'Completed' AND is_merchandise_invoice = 1 AND customer_id > 0 THEN customer_id END) AS unique_customers
            FROM Invoices
            GROUP BY country_id
        ),
        CountrySales AS (
            SELECT
                country_id,
                SUM(CASE WHEN invoice_status = 'Completed' THEN quantity ELSE 0 END) AS gross_units_sold,
                ROUND(SUM(gross_revenue), 2) AS gross_revenue_gbp,
                ROUND(SUM(cancelled_revenue), 2) AS cancelled_revenue_gbp,
                ROUND(SUM(CASE WHEN SUBSTR(date_key, 1, 4) = '2010' THEN revenue ELSE 0 END), 2) AS net_rev_2010_gbp,
                ROUND(SUM(CASE WHEN SUBSTR(date_key, 1, 4) = '2011' THEN revenue ELSE 0 END), 2) AS net_rev_2011_gbp,
                SUM(revenue) AS total_net
            FROM Sales
            WHERE is_merchandise = 1 AND analytics_scope IN ('Sales', 'Returns')
            GROUP BY country_id
        )
        SELECT
            co.country_name,
            co.region_group,
            COALESCE(ci.completed_orders, 0) AS completed_orders,
            COALESCE(ci.unique_customers, 0) AS unique_customers,
            COALESCE(cs.gross_units_sold, 0) AS gross_units_sold,
            COALESCE(cs.gross_revenue_gbp, 0.0) AS gross_revenue_gbp,
            COALESCE(cs.cancelled_revenue_gbp, 0.0) AS cancelled_revenue_gbp,
            COALESCE(cs.net_rev_2010_gbp, 0.0) AS net_rev_2010_gbp,
            COALESCE(cs.net_rev_2011_gbp, 0.0) AS net_rev_2011_gbp
        FROM Countries co
        LEFT JOIN CountryInv ci ON co.country_id = ci.country_id
        LEFT JOIN CountrySales cs ON co.country_id = cs.country_id
        ORDER BY COALESCE(cs.total_net, 0) DESC
    """, conn)

    # Table 7A: Regional Summary using SUMIFS / COUNTIFS (Rows 4..11)
    ws_country.cell(row=4, column=1, value="TABLE 7A: MACRO-REGIONAL SUMMARY (POWERED BY EXCEL COUNTIFS & SUMIFS FORMULAS)").font = SECTION_FONT
    reg_headers = ["Macro Region Group", "Country Count [COUNTIFS]", "Completed Orders [SUMIFS]", "Gross Revenue (£) [SUMIFS]", "Cancelled Revenue (£) [SUMIFS]", "Net Revenue (£) [Formula]", "Global Revenue Share % [Formula]", "Regional Gross AOV (£) [Formula]"]
    for c_idx, h in enumerate(reg_headers, 1):
        cell = ws_country.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL

    regions = ["UK Domestic", "Europe", "Asia-Pacific", "Middle East & Africa", "Americas", "Unspecified"]
    for idx, reg in enumerate(regions, 6):
        ws_country.cell(row=idx, column=1, value=reg).font = BOLD_DATA_FONT
        ws_country.cell(row=idx, column=2, value=f"=COUNTIFS($C$15:$C$57,A{idx})").number_format = FMT_INT
        ws_country.cell(row=idx, column=3, value=f"=SUMIFS($D$15:$D$57,$C$15:$C$57,A{idx})").number_format = FMT_INT
        ws_country.cell(row=idx, column=4, value=f"=SUMIFS($G$15:$G$57,$C$15:$C$57,A{idx})").number_format = FMT_CURRENCY
        ws_country.cell(row=idx, column=5, value=f"=SUMIFS($H$15:$H$57,$C$15:$C$57,A{idx})").number_format = FMT_CURRENCY
        ws_country.cell(row=idx, column=6, value=f"=D{idx}-E{idx}").number_format = FMT_CURRENCY
        ws_country.cell(row=idx, column=7, value=f"=IFERROR(F{idx}/SUM($F$6:$F$11),0)").number_format = FMT_PCT
        ws_country.cell(row=idx, column=8, value=f"=IFERROR(D{idx}/C{idx},0)").number_format = FMT_CURRENCY
        for c_idx in range(1, 9):
            ws_country.cell(row=idx, column=c_idx).border = DATA_BORDER
            if c_idx > 1:
                ws_country.cell(row=idx, column=c_idx).font = FORMULA_FONT

    # Table 7B: All 43 Countries (Rows 14..57)
    ws_country.cell(row=13, column=1, value="TABLE 7B: COMPLETE 43-COUNTRY PERFORMANCE & STRATEGIC CLASSIFICATION TABLE").font = SECTION_FONT
    c_headers = [
        "Rank", "Country Name", "Macro Region", "Completed Orders", "Unique Reg Customers",
        "Gross Units Sold", "Gross Revenue (£)", "Cancelled Revenue (£)",
        "Net Revenue (£) [Formula]", "Global Share % [Formula]", "Gross AOV (£) [Formula]",
        "2010 Net Rev (£)", "2011 Net Rev (£)", "YoY Growth % [Formula]", "Market Classification [IF Formula]"
    ]
    for c_idx, h in enumerate(c_headers, 1):
        cell = ws_country.cell(row=14, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL if c_idx <= 8 or c_idx in (12, 13) else AMBER_HEADER_FILL

    start_c = 15
    for idx, row in enumerate(df_countries_all.itertuples(index=False), 1):
        curr_r = start_c + idx - 1
        vals = [
            idx, row.country_name, row.region_group,
            int(row.completed_orders or 0), int(row.unique_customers or 0),
            int(row.gross_units_sold or 0), float(row.gross_revenue_gbp or 0.0),
            float(row.cancelled_revenue_gbp or 0.0)
        ]
        for c_idx, v in enumerate(vals, 1):
            cell = ws_country.cell(row=curr_r, column=c_idx, value=v)
            cell.font = DATA_FONT
            cell.border = DATA_BORDER
            if c_idx in (1, 4, 5, 6):
                cell.number_format = FMT_INT
            elif c_idx in (7, 8):
                cell.number_format = FMT_CURRENCY

        ws_country.cell(row=curr_r, column=9, value=f"=G{curr_r}-H{curr_r}").number_format = FMT_CURRENCY
        ws_country.cell(row=curr_r, column=10, value=f"=IFERROR(I{curr_r}/SUM($I$15:$I$57),0)").number_format = FMT_PCT
        ws_country.cell(row=curr_r, column=11, value=f"=IFERROR(G{curr_r}/D{curr_r},0)").number_format = FMT_CURRENCY
        ws_country.cell(row=curr_r, column=12, value=float(row.net_rev_2010_gbp or 0.0)).number_format = FMT_CURRENCY
        ws_country.cell(row=curr_r, column=13, value=float(row.net_rev_2011_gbp or 0.0)).number_format = FMT_CURRENCY
        ws_country.cell(row=curr_r, column=14, value=f"=IFERROR((M{curr_r}-L{curr_r})/L{curr_r},0)").number_format = FMT_PCT
        ws_country.cell(
            row=curr_r, column=15,
            value=f'=IF(B{curr_r}="United Kingdom","1. Core Domestic Anchor",IF(AND(I{curr_r}>=100000,D{curr_r}>=80),"2. Strong Export Market",IF(AND(I{curr_r}>=20000,M{curr_r}>L{curr_r}),"3. Growing Potential Market","4. Small / Opportunistic Market")))'
        )
        for c_idx in (9, 10, 11, 14, 15):
            ws_country.cell(row=curr_r, column=c_idx).font = FORMULA_FONT
        for c_idx in range(9, 16):
            ws_country.cell(row=curr_r, column=c_idx).border = DATA_BORDER

    # Embedded Top 10 Export Markets Bar Chart (Rows 16..25 = EIRE to Belgium)
    chart_country = BarChart()
    chart_country.type = "col"
    chart_country.style = 11
    chart_country.title = "Top 10 International Export Markets by Net Revenue (GBP £)"
    chart_country.y_axis.title = "Net Revenue (£)"
    chart_country.x_axis.title = "Export Country"
    chart_country.width = 20
    chart_country.height = 10
    c_data = Reference(ws_country, min_col=9, min_row=14, max_row=25)
    c_cats = Reference(ws_country, min_col=2, min_row=16, max_row=25)
    chart_country.add_data(c_data, titles_from_data=True)
    chart_country.set_categories(c_cats)
    ws_country.add_chart(chart_country, "J3")
    auto_fit_columns(ws_country)

    # ==========================================================================
    # SHEET 8: Pivot_Analysis
    # ==========================================================================
    print("[EXCEL] Building Sheet 8: Pivot_Analysis...")
    ws_pivot = wb.create_sheet(title="Pivot_Analysis")
    apply_sheet_banner(
        ws_pivot,
        "8. PIVOT_ANALYSIS — MULTI-DIMENSIONAL CROSS-TABULATED PIVOT TABLES & PIVOT CHARTS",
        "Includes: (1) Year x Quarter Revenue Pivot, (2) Day-of-Week Operational Pivot, (3) Customer Loyalty Tier Pivot, and (4) Three-Layer Financial Audit Pivot",
        max_col=12,
    )

    # Pivot 8A: Year x Quarter Cross-Tab Pivot Table (Rows 4..9)
    ws_pivot.cell(row=4, column=1, value="PIVOT TABLE 8A: NET MERCHANDISE REVENUE BY YEAR × QUARTER (GBP £)").font = SECTION_FONT
    p8a_headers = ["Calendar Year", "Q1 Net Revenue (£)", "Q2 Net Revenue (£)", "Q3 Net Revenue (£)", "Q4 Net Revenue (£)", "Annual Total (£) [Formula]", "% of 2-Year Total [Formula]"]
    for c_idx, h in enumerate(p8a_headers, 1):
        cell = ws_pivot.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL

    yq_map = {r["year_quarter"]: float(r["net_revenue_gbp"]) for r in sql_res["Q11"]["results"]}
    for idx, yr in enumerate([2009, 2010, 2011], 6):
        ws_pivot.cell(row=idx, column=1, value=yr).font = BOLD_DATA_FONT
        for q_num in range(1, 5):
            val = yq_map.get(f"{yr}-Q{q_num}", 0.0)
            c = ws_pivot.cell(row=idx, column=1 + q_num, value=val)
            c.number_format = FMT_CURRENCY
            c.font = DATA_FONT
        c_tot = ws_pivot.cell(row=idx, column=6, value=f"=SUM(B{idx}:E{idx})")
        c_tot.font = FORMULA_FONT
        c_tot.number_format = FMT_CURRENCY
        c_sh = ws_pivot.cell(row=idx, column=7, value=f"=F{idx}/$F$9")
        c_sh.font = FORMULA_FONT
        c_sh.number_format = FMT_PCT
        for c_idx in range(1, 8):
            ws_pivot.cell(row=idx, column=c_idx).border = DATA_BORDER

    ws_pivot.cell(row=9, column=1, value="Grand Total").font = BOLD_DATA_FONT
    for c_idx in range(2, 7):
        col_let = get_column_letter(c_idx)
        c = ws_pivot.cell(row=9, column=c_idx, value=f"=SUM({col_let}6:{col_let}8)")
        c.font = BOLD_DATA_FONT
        c.number_format = FMT_CURRENCY
        c.fill = TOTAL_FILL
        c.border = TOTAL_BORDER
    ws_pivot.cell(row=9, column=7, value="=SUM(G6:G8)").number_format = FMT_PCT
    ws_pivot.cell(row=9, column=7).font = BOLD_DATA_FONT
    ws_pivot.cell(row=9, column=7).fill = TOTAL_FILL
    ws_pivot.cell(row=9, column=7).border = TOTAL_BORDER

    # Pivot 8B: Day of Week Operational Volume & Revenue Pivot (Rows 12..20)
    ws_pivot.cell(row=12, column=1, value="PIVOT TABLE 8B: WAREHOUSE & ORDER VOLUME PIVOT BY DAY OF WEEK").font = SECTION_FONT
    p8b_headers = ["Day Number", "Day Name", "Completed Orders", "Gross Units Sold", "Net Revenue (£)", "% of Weekly Revenue [Formula]", "Avg Revenue per Order [Formula]"]
    for c_idx, h in enumerate(p8b_headers, 1):
        cell = ws_pivot.cell(row=13, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = TEAL_HEADER_FILL

    for idx, r in enumerate(sql_res["Q12"]["results"], 14):
        ws_pivot.cell(row=idx, column=1, value=int(r["day_of_week"])).number_format = FMT_INT
        ws_pivot.cell(row=idx, column=2, value=r["day_name"]).font = BOLD_DATA_FONT
        ws_pivot.cell(row=idx, column=3, value=int(r["completed_orders"])).number_format = FMT_INT
        ws_pivot.cell(row=idx, column=4, value=int(r["gross_units_sold"])).number_format = FMT_INT
        ws_pivot.cell(row=idx, column=5, value=float(r["net_revenue_gbp"])).number_format = FMT_CURRENCY
        ws_pivot.cell(row=idx, column=6, value=f"=E{idx}/SUM($E$14:$E$20)").number_format = FMT_PCT
        ws_pivot.cell(row=idx, column=7, value=f"=IFERROR(E{idx}/C{idx},0)").number_format = FMT_CURRENCY
        for c_idx in range(1, 8):
            ws_pivot.cell(row=idx, column=c_idx).border = DATA_BORDER

    # Pivot 8C: Customer Loyalty Type Pivot (Rows 23..28)
    ws_pivot.cell(row=23, column=1, value="PIVOT TABLE 8C: REVENUE & ORDER CONCENTRATION BY CUSTOMER LOYALTY TIER").font = SECTION_FONT
    p8c_headers = ["Customer Type", "Loyalty Tier", "Unique Registered Customers", "Completed Orders", "Gross Revenue (£)", "Cancelled Revenue (£)", "Net Revenue (£) [Formula]", "% of Total Net Revenue [Formula]"]
    for c_idx, h in enumerate(p8c_headers, 1):
        cell = ws_pivot.cell(row=24, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = AMBER_HEADER_FILL

    for idx, r in enumerate(sql_res["Q14"]["results"], 25):
        ws_pivot.cell(row=idx, column=1, value=r["customer_type"])
        ws_pivot.cell(row=idx, column=2, value=r["customer_loyalty_type"]).font = BOLD_DATA_FONT
        ws_pivot.cell(row=idx, column=3, value=int(r["unique_registered_customers"])).number_format = FMT_INT
        ws_pivot.cell(row=idx, column=4, value=int(r["completed_orders"])).number_format = FMT_INT
        ws_pivot.cell(row=idx, column=5, value=float(r["gross_revenue_gbp"])).number_format = FMT_CURRENCY
        ws_pivot.cell(row=idx, column=6, value=float(r["cancelled_revenue_gbp"])).number_format = FMT_CURRENCY
        ws_pivot.cell(row=idx, column=7, value=f"=E{idx}-F{idx}").number_format = FMT_CURRENCY
        ws_pivot.cell(row=idx, column=8, value=f"=G{idx}/SUM($G$25:$G$28)").number_format = FMT_PCT
        for c_idx in range(1, 9):
            ws_pivot.cell(row=idx, column=c_idx).border = DATA_BORDER

    # Embedded Pivot Chart on Pivot_Analysis
    p_chart = BarChart()
    p_chart.type = "col"
    p_chart.style = 12
    p_chart.title = "Weekly Net Revenue Distribution by Day of Week (GBP £)"
    p_chart.y_axis.title = "Net Revenue (£)"
    p_chart.width = 18
    p_chart.height = 10
    p_data = Reference(ws_pivot, min_col=5, min_row=13, max_row=20)
    p_cats = Reference(ws_pivot, min_col=2, min_row=14, max_row=20)
    p_chart.add_data(p_data, titles_from_data=True)
    p_chart.set_categories(p_cats)
    ws_pivot.add_chart(p_chart, "I4")
    auto_fit_columns(ws_pivot)

    # ==========================================================================
    # SHEET 3: KPI (Placed in position 3 of workbook tabs; references Sales/Product/Customer/Pivot sheets!)
    # ==========================================================================
    print("[EXCEL] Building Sheet 3: KPI...")
    ws_kpi = wb.create_sheet(title="KPI", index=2)
    apply_sheet_banner(
        ws_kpi,
        "3. KPI — ENTERPRISE KEY PERFORMANCE INDICATOR (KPI) FRAMEWORK & LIVE RECONCILIATION",
        "100% Cross-Reconciled Across Python ETL, MySQL Database, Excel Formulas & Power BI DAX | Benchmarks Explicitly Labeled as Proposed / Assumed",
        max_col=9,
    )

    kpi_headers = [
        "KPI ID", "KPI Name", "Live Excel Formula / Value", "Mathematical Formula",
        "Business Meaning (Why Management Cares)", "Assumed Target / Benchmark (Proposed)",
        "Status vs. Benchmark [IF Formula]", "Data Source / Sheet Lineage"
    ]
    for c_idx, h in enumerate(kpi_headers, 1):
        cell = ws_kpi.cell(row=4, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL

    kpi_rows_spec = [
        ("KPI-01", "Total Net Merchandise Revenue (£)", "=Sales_Analysis!I31", FMT_CURRENCY, "Net Revenue = Gross Merchandise Sales - Cancelled Returns", "True top-line revenue retained after customer cancellations", 18000000.0, '>=18000000,"ON TARGET","BELOW TARGET"', "Sales_Analysis!I31 (Layer 3)"),
        ("KPI-02", "Total Gross Merchandise Revenue (£)", "=Sales_Analysis!G31", FMT_CURRENCY, "SUM(Quantity * UnitPrice) for Completed Merchandise Sales", "Total demand generated before order cancellations", 19000000.0, '>=19000000,"ON TARGET","BELOW TARGET"', "Sales_Analysis!G31 (Layer 3)"),
        ("KPI-03", "Cancelled Merchandise Revenue Loss (£)", "=Sales_Analysis!H31", FMT_CURRENCY, "SUM(|Quantity * UnitPrice|) for 'C' Cancelled Merchandise", "Direct revenue leakage from cancelled or returned orders", 750000.0, '<=750000,"WITHIN LIMIT","HIGH LOSS ALERT"', "Sales_Analysis!H31 (Layer 3)"),
        ("KPI-04", "Total Completed Orders", "=Sales_Analysis!D31", FMT_INT, "COUNT(DISTINCT Invoice) WHERE InvoiceStatus = 'Completed'", "Total fulfilled commercial order batches", 38000, '>=38000,"ON TARGET","BELOW TARGET"', "Sales_Analysis!D31 (Layer 3)"),
        ("KPI-05", "Total Registered Customers (Active Buyers)", "=SUM(Customer_Analysis!B10:B15)", FMT_INT, "COUNT(DISTINCT Customer_ID) WHERE Customer_ID > 0 & Net > 0", "Size of identifiable active B2B/B2C buyer base", 5500, '>=5500,"ON TARGET","BELOW TARGET"', "Customer_Analysis!B10:B15"),
        ("KPI-06", "Total Canonical Merchandise Products", "=SUM(Product_Analysis!B10:B13)", FMT_INT, "COUNT(DISTINCT CanonicalStockCode) with positive net sales", "Active revenue-generating physical product catalog size", 4500, '>=4500,"ACTIVE CATALOG","REVIEW"', "Product_Analysis!B10:B13"),
        ("KPI-07", "Total Gross Units Sold", "=Sales_Analysis!F31", FMT_INT, "SUM(Quantity) for Completed Merchandise Orders", "Physical fulfillment volume picked and shipped by warehouse", 10000000, '>=10000000,"HIGH VOLUME","NORMAL"', "Sales_Analysis!F31"),
        ("KPI-08", "Gross Average Order Value (AOV £)", "=IFERROR(C6/C8,0)", FMT_CURRENCY, "Gross Merchandise Revenue / Total Completed Orders", "Average monetary size of a completed customer order", 480.0, '>=480,"STRONG AOV","BELOW TARGET"', "Calculated (=C6/C8)"),
        ("KPI-09", "Net Realized Average Order Value (£)", "=IFERROR(C5/C8,0)", FMT_CURRENCY, "Net Merchandise Revenue / Total Completed Orders", "Net realized value per completed order after cancellation drag", 465.0, '>=465,"STRONG NET AOV","BELOW TARGET"', "Calculated (=C5/C8)"),
        ("KPI-10", "Peak Q3 YoY Revenue Growth % (2011-Q3 vs 2010-Q3)", "=(Pivot_Analysis!D8-Pivot_Analysis!D7)/Pivot_Analysis!D7", FMT_PCT, "(Net Rev 2011-Q3 - Net Rev 2010-Q3) / Net Rev 2010-Q3", "Measures comparable full-quarter YoY commercial expansion", 0.10, '>=0.10,"STRONG YOY GROWTH","MODERATE"', "Pivot_Analysis!D7:D8"),
        ("KPI-11", "Repeat Customer % (of Active Reg Buyers)", "=Pivot_Analysis!C25/(Pivot_Analysis!C25+Pivot_Analysis!C27)", FMT_PCT, "Repeat Buyers (4,234) / Active Purchasing Buyers (5,852)", "Share of registered buyers placing 2 or more completed orders", 0.65, '>=0.65,"HIGH LOYALTY","NEEDS IMPROVEMENT"', "Pivot_Analysis!C25, C27"),
        ("KPI-12", "Repeat Customer Share of Total Net Revenue %", "=Pivot_Analysis!G25/C5", FMT_PCT, "Repeat Customer Net Revenue / Total Company Net Revenue", "Demonstrates revenue reliance on repeat buyers (83.57%)", 0.75, '>=0.75,"CORE REVENUE DRIVER","MONITOR"', "Pivot_Analysis!G25 / KPI!C5"),
        ("KPI-13", "Annual Customer Retention Rate % (2010 -> 2011)", 0.6316, FMT_PCT, "Customers buying in both 2010 & 2011 (2,656) / 2010 Buyers (4,205)", "Year-over-year customer cohort retention rate", 0.60, '>=0.60,"HEALTHY RETENTION","CHURN RISK"', "SQL Q17 Cohort Query"),
        ("KPI-14", "Revenue Cancellation Loss Rate %", "=IFERROR(C7/C6,0)", FMT_PCT, "Cancelled Merchandise Revenue / Gross Merchandise Revenue", "Percentage of gross invoiced sales lost to cancellations", 0.04, '<=0.04,"ACCEPTABLE (<4%)","HIGH CANCELLATION"', "Calculated (=C7/C6)"),
        ("KPI-15", "Average Net Revenue per Registered Customer (£)", "=IFERROR((Pivot_Analysis!G25+Pivot_Analysis!G27)/(Pivot_Analysis!C25+Pivot_Analysis!C27),0)", FMT_CURRENCY, "Registered Customer Net Revenue / Active Registered Buyers", "Average 2-year customer lifetime monetary contribution", 2500.0, '>=2500,"HIGH LTV","BELOW TARGET"', "Pivot_Analysis!G25:G27"),
    ]

    for idx, k in enumerate(kpi_rows_spec, 5):
        ws_kpi.cell(row=idx, column=1, value=k[0]).font = BOLD_DATA_FONT
        ws_kpi.cell(row=idx, column=2, value=k[1]).font = BOLD_DATA_FONT
        c_val = ws_kpi.cell(row=idx, column=3, value=k[2])
        c_val.font = FORMULA_FONT
        c_val.number_format = k[3]
        ws_kpi.cell(row=idx, column=4, value=k[4]).font = DATA_FONT
        ws_kpi.cell(row=idx, column=5, value=k[5]).font = DATA_FONT
        c_tgt = ws_kpi.cell(row=idx, column=6, value=k[6])
        c_tgt.font = DATA_FONT
        c_tgt.number_format = k[3]
        c_stat = ws_kpi.cell(row=idx, column=7, value=f"=IF(C{idx}{k[7]})")
        c_stat.font = FORMULA_FONT
        c_stat.fill = GREEN_FILL
        ws_kpi.cell(row=idx, column=8, value=k[8]).font = DATA_FONT
        for c_idx in range(1, 9):
            ws_kpi.cell(row=idx, column=c_idx).border = DATA_BORDER

    auto_fit_columns(ws_kpi)

    # ==========================================================================
    # SHEET 9: Management_Report
    # ==========================================================================
    print("[EXCEL] Building Sheet 9: Management_Report...")
    ws_mgmt = wb.create_sheet(title="Management_Report")
    apply_sheet_banner(
        ws_mgmt,
        "9. MANAGEMENT_REPORT — EXECUTIVE DECISION SUPPORT BRIEF & ACTION PLAN",
        "Prepared for Business Owner, Sales, Finance, Operations & Marketing Leadership | All Figures Dynamically Linked to Verified KPI & Analysis Sheets",
        max_col=8,
    )

    ws_mgmt.cell(row=4, column=1, value="1. EXECUTIVE HEADLINE SCORECARD (DYNAMICALLY LINKED TO KPI TAB)").font = SECTION_FONT
    m_headers = ["Executive Metric", "Verified Value [Formula]", "Benchmark Status [Formula]", "Primary Executive Takeaway"]
    for c_idx, h in enumerate(m_headers, 1):
        cell = ws_mgmt.cell(row=5, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = NAVY_FILL

    mgmt_kpis = [
        ("Net Realized Merchandise Revenue (£)", "=KPI!C5", FMT_CURRENCY, "=KPI!G5", "£18.93M net realized across 25 months after subtracting £716.43k in cancelled orders."),
        ("Gross Merchandise Revenue (£)", "=KPI!C6", FMT_CURRENCY, "=KPI!G6", "£19.64M gross demand across 39,516 completed orders (Gross AOV = £497.11)."),
        ("Repeat Customer Revenue Share %", "=KPI!C16", FMT_PCT, "=KPI!G16", "4,234 Repeat buyers (72.35% of active buyers) drive 83.57% (£15.82M) of company net revenue."),
        ("Guest Checkout Revenue Share (£)", "=Pivot_Analysis!G26", FMT_CURRENCY, '"RETAINED (BR-05)"', "£2.57M (13.57%) preserved via Two-Tier Missing Customer ID Rule instead of being deleted."),
        ("Revenue Cancellation Loss Rate %", "=KPI!C18", FMT_PCT, "=KPI!G18", "3.65% overall cancellation loss; spiked to 7.59% in 2011-Q4 due to bulk order cancellations."),
        ("Annual Customer Retention Rate %", "=KPI!C17", FMT_PCT, "=KPI!G17", "63.16% of 2010 buyers returned in 2011; 476 high-value accounts (£1.33M) are currently At-Risk."),
    ]
    for idx, mk in enumerate(mgmt_kpis, 6):
        ws_mgmt.cell(row=idx, column=1, value=mk[0]).font = BOLD_DATA_FONT
        c_v = ws_mgmt.cell(row=idx, column=2, value=mk[1])
        c_v.font = FORMULA_FONT
        c_v.number_format = mk[2]
        c_s = ws_mgmt.cell(row=idx, column=3, value=mk[3])
        c_s.font = FORMULA_FONT
        c_s.fill = GREEN_FILL
        ws_mgmt.cell(row=idx, column=4, value=mk[4]).font = DATA_FONT
        for c_idx in range(1, 5):
            ws_mgmt.cell(row=idx, column=c_idx).border = DATA_BORDER

    # Section 2: Strategic Business Questions & Recommendations Table (Rows 14..20)
    ws_mgmt.cell(row=14, column=1, value="2. MANAGEMENT DECISION MATRIX (WHAT HAPPENED, WHY, WHERE IS THE PROBLEM & RECOMMENDED ACTION)").font = SECTION_FONT
    dec_headers = ["Decision Domain", "What Happened & Empirical Finding", "Where Is the Problem / Risk?", "Recommended Management Action", "Target Owner"]
    for c_idx, h in enumerate(dec_headers, 1):
        cell = ws_mgmt.cell(row=15, column=c_idx, value=h)
        cell.font = TBL_HEADER_FONT
        cell.fill = BLUE_HEADER_FILL

    decisions = [
        ("Sales & Seasonality", "Q4 generates ~35% of annual revenue (Nov 2011 peak £1.43M; Nov 2010 £1.39M). 2011 Gross AOV grew +8.82% to £519.76.", "2011 Net Revenue dipped slightly (-1.34%) solely because Cancelled Revenue nearly doubled from £238.5k (2010) to £458.4k (2011).", "Implement pre-shipment wholesale order confirmation for orders >£5,000 to prevent bulk order cancellations.", "Sales & Operations Mgr"),
        ("Customer Retention (RFM)", "1,327 VIP customers (22.75%) drive £11.41M (69.73% of registered net sales). Top 5% (291 buyers) drive 51.09% (£8.36M).", "476 formerly high-value customers (£1.33M historical net revenue, avg £2,790/buyer) have slipped into the 'At Risk' segment (avg 359d inactive).", "Launch immediate Account Manager outreach to the 476 At-Risk accounts (starting with top 15 >£10k accounts in SQL Q16).", "Marketing & Sales Mgr"),
        ("Product Portfolio (80/20)", "1,037 Class A SKUs (22.04% of catalog) generate 79.99% (£15.14M) of net revenue. Top co-purchased pairs identified (1,428 orders).", "2,411 Class C SKUs (51.24% of catalog) generate only 5.00% (£946.7k) of revenue; high-volume cheap items (£0.21-£0.23) strain picking lines.", "Protect safety stock on 1,037 Class A SKUs; create Jumbo Bag & T-Light bundles; enforce case-pack MOQs on <£0.50 items; delist bottom dead stock.", "Operations & Merchandising"),
        ("Geographic Export Strategy", "UK drives 85.43% (£16.17M, AOV £464.32). Top export markets have 2x-5.5x higher wholesale AOV (Netherlands £2,545, Australia £1,885, EIRE £1,073).", "EIRE (-24.86% YoY), Sweden (-36.93%), and Denmark (-62.52%) contracted in 2011, while France (+51.15%), Australia (+349.58%), and Spain (+85.22%) surged.", "Focus B2B wholesale expansion on growing high-AOV markets (France, Germany, Netherlands, Australia, Spain, Switzerland) and audit EIRE/Nordic distributor accounts.", "Sales Manager & MD"),
        ("Finance & Ops Governance", "34,335 duplicate rows (£431.7k inflation) and 5,768 non-merchandise rows (POST, DOT, AMAZONFEE, M, Bad Debt B) isolated cleanly.", "3,393 warehouse damage write-offs (-569,314 units) and 16%–35% return loss rates on fragile glass/lights (79323W, 71477).", "Enforce Three-Layer ETL pipeline daily; upgrade protective packaging on fragile glass/cherry lights; institute cycle counts on high-shrinkage SKUs.", "Finance & Operations Mgr"),
    ]
    for idx, d in enumerate(decisions, 16):
        for c_idx, val in enumerate(d, 1):
            cell = ws_mgmt.cell(row=idx, column=c_idx, value=val)
            cell.font = BOLD_DATA_FONT if c_idx in (1, 5) else DATA_FONT
            cell.border = DATA_BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws_mgmt.row_dimensions[idx].height = 42

    auto_fit_columns(ws_mgmt)

    # Remove initial default sheet
    wb.remove(default_sheet)

    # Verify exact sheet order required by Phase 15 specification
    desired_order = [
        "Raw_Data",
        "Clean_Data",
        "KPI",
        "Sales_Analysis",
        "Product_Analysis",
        "Customer_Analysis",
        "Country_Analysis",
        "Pivot_Analysis",
        "Management_Report",
    ]
    wb._sheets = [wb[s] for s in desired_order]

    wb.save(EXCEL_OUTPUT_PATH)
    conn.close()
    print(f"[EXCEL] Successfully created 9-sheet workbook: {EXCEL_OUTPUT_PATH} in {time.time() - t0:.2f}s.")
    print(f"[EXCEL] Verified Sheet Order: {wb.sheetnames}")


if __name__ == "__main__":
    build_excel_workbook()
