"""
PHASE 9 — Data Understanding & Data Quality Profiling Script
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Purpose:
    1. Load the actual UCI Online Retail II dataset ('Year 2009-2010' and 'Year 2010-2011').
    2. Cache a combined raw CSV in data/raw/ for high-speed reproducible ETL runs.
    3. Inspect all 12 mandatory data understanding dimensions without silently dropping any row:
       - Number of rows
       - Number of columns
       - Data types
       - Missing values
       - Duplicate rows
       - Unique invoices
       - Unique products
       - Unique customers
       - Countries
       - Date range
       - Negative quantities
       - Zero/negative prices
    4. Export empirical profiling metrics to JSON/CSV for the formal Data Quality Report.
"""

import json
from pathlib import Path
import pandas as pd
import numpy as np

# Define paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_EXCEL_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"
RAW_CSV_CACHE_PATH = BASE_DIR / "data" / "raw" / "online_retail_II_combined_raw.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
QUALITY_JSON_PATH = PROCESSED_DIR / "data_quality_profile.json"
QUALITY_CSV_PATH = PROCESSED_DIR / "data_quality_summary.csv"

# Known non-merchandise / accounting / fee / test StockCodes in UCI Online Retail II
NON_MERCHANDISE_CODES = {
    "POST", "DOT", "M", "BANK CHARGES", "AMAZONFEE", "B", "D", "S",
    "CRUK", "PADS", "ADJUST", "ADJUST2", "C2", "GIFT",
    "TEST001", "TEST002"
}


def load_raw_dataset() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load both yearly sheets from the UCI Online Retail II Excel workbook."""
    print(f"[INFO] Loading raw Excel workbook from: {RAW_EXCEL_PATH}")
    sheets = pd.read_excel(
        RAW_EXCEL_PATH,
        sheet_name=["Year 2009-2010", "Year 2010-2011"],
        dtype={"Invoice": str, "StockCode": str}
    )
    df_09_10 = sheets["Year 2009-2010"].copy()
    df_10_11 = sheets["Year 2010-2011"].copy()

    df_09_10["Source_Sheet"] = "Year 2009-2010"
    df_10_11["Source_Sheet"] = "Year 2010-2011"

    # Standardize 'Price' column name to 'UnitPrice' if named 'Price' in raw Excel
    if "Price" in df_09_10.columns and "UnitPrice" not in df_09_10.columns:
        df_09_10 = df_09_10.rename(columns={"Price": "UnitPrice"})
    if "Price" in df_10_11.columns and "UnitPrice" not in df_10_11.columns:
        df_10_11 = df_10_11.rename(columns={"Price": "UnitPrice"})

    df_combined = pd.concat([df_09_10, df_10_11], ignore_index=True)

    # Cache combined raw CSV for fast inspection and Phase 10 ETL
    print(f"[INFO] Caching combined raw dataset to: {RAW_CSV_CACHE_PATH}")
    df_combined.to_csv(RAW_CSV_CACHE_PATH, index=False)

    return df_09_10, df_10_11, df_combined


def profile_dataset(df_09_10: pd.DataFrame, df_10_11: pd.DataFrame, df: pd.DataFrame) -> dict:
    """Perform comprehensive empirical data profiling on the raw dataset."""
    core_cols = [c for c in df.columns if c != "Source_Sheet"]

    # 1. Rows and Columns
    rows_sheet1 = int(len(df_09_10))
    rows_sheet2 = int(len(df_10_11))
    total_rows = int(len(df))
    num_cols = int(len(core_cols))

    # 2. Data types
    dtypes_info = {col: str(df[col].dtype) for col in core_cols}

    # 3. Missing values
    missing_counts = {col: int(df[col].isna().sum()) for col in core_cols}
    missing_pct = {col: round(float(df[col].isna().mean() * 100), 4) for col in core_cols}

    # 4. Duplicate rows (across the 8 core business columns)
    dup_sheet1 = int(df_09_10.duplicated(subset=core_cols, keep="first").sum())
    dup_sheet2 = int(df_10_11.duplicated(subset=core_cols, keep="first").sum())
    dup_combined_mask = df.duplicated(subset=core_cols, keep="first")
    dup_combined = int(dup_combined_mask.sum())
    cross_sheet_dups = int(dup_combined - (dup_sheet1 + dup_sheet2))

    # Raw line revenue calculation for audit purposes
    raw_line_rev = df["Quantity"] * df["UnitPrice"]
    dup_revenue_impact = round(float(raw_line_rev[dup_combined_mask].sum()), 2)

    # 5. Unique Invoices & Cancellation profiling
    invoice_series = df["Invoice"].astype(str).str.strip()
    is_cancelled = invoice_series.str.upper().str.startswith("C")

    unique_invoices_total = int(invoice_series.nunique())
    unique_cancelled_invoices = int(invoice_series[is_cancelled].nunique())
    unique_non_cancelled_invoices = int(invoice_series[~is_cancelled].nunique())
    cancelled_rows = int(is_cancelled.sum())

    # 6. Unique Products & Non-Merchandise Code profiling
    stock_series = df["StockCode"].astype(str).str.strip().str.upper()
    unique_stock_codes_raw = int(df["StockCode"].astype(str).str.strip().nunique())
    unique_stock_codes_upper = int(stock_series.nunique())
    unique_descriptions_raw = int(df["Description"].dropna().astype(str).str.strip().nunique())

    # Identify non-merchandise codes (exact match or starting with TEST/GIFT)
    is_non_merch = (
        stock_series.isin(NON_MERCHANDISE_CODES)
        | stock_series.str.startswith("TEST")
        | stock_series.str.startswith("GIFT_")
    )
    non_merch_rows = int(is_non_merch.sum())
    non_merch_breakdown = (
        df.loc[is_non_merch]
        .assign(StockCode_Upper=stock_series[is_non_merch], RawRev=raw_line_rev[is_non_merch])
        .groupby("StockCode_Upper")
        .agg(Row_Count=("Invoice", "count"), Net_Value=("RawRev", "sum"))
        .sort_values("Row_Count", ascending=False)
        .reset_index()
    )
    non_merch_dict = non_merch_breakdown.to_dict(orient="records")

    # StockCodes with multiple distinct Descriptions
    desc_per_sku = (
        df.dropna(subset=["Description"])
        .assign(
            SKU_Clean=stock_series,
            Desc_Clean=df["Description"].dropna().astype(str).str.strip().str.upper()
        )
        .groupby("SKU_Clean")["Desc_Clean"]
        .nunique()
    )
    skus_with_multiple_descs = int((desc_per_sku > 1).sum())

    # 7. Unique Customers & Missing Customer ID impact
    cust_not_null = df["Customer ID"].dropna()
    unique_customers = int(cust_not_null.astype(int).nunique())
    missing_cust_mask = df["Customer ID"].isna()
    missing_cust_rows = int(missing_cust_mask.sum())
    missing_cust_valid_sales_mask = (
        missing_cust_mask & (~is_cancelled) & (df["Quantity"] > 0) & (df["UnitPrice"] > 0)
    )
    missing_cust_valid_rows = int(missing_cust_valid_sales_mask.sum())
    missing_cust_valid_revenue = round(float(raw_line_rev[missing_cust_valid_sales_mask].sum()), 2)

    # 8. Countries
    country_series = df["Country"].astype(str).str.strip()
    unique_countries = int(country_series.nunique())
    country_counts = country_series.value_counts().to_dict()

    # 9. Date Range
    dates_s1 = pd.to_datetime(df_09_10["InvoiceDate"])
    dates_s2 = pd.to_datetime(df_10_11["InvoiceDate"])
    dates_all = pd.to_datetime(df["InvoiceDate"])

    date_range_info = {
        "sheet1_min": str(dates_s1.min()),
        "sheet1_max": str(dates_s1.max()),
        "sheet2_min": str(dates_s2.min()),
        "sheet2_max": str(dates_s2.max()),
        "combined_min": str(dates_all.min()),
        "combined_max": str(dates_all.max()),
        "total_calendar_days": int((dates_all.max().normalize() - dates_all.min().normalize()).days + 1)
    }

    # 10. Negative and Zero Quantities
    neg_qty_mask = df["Quantity"] < 0
    zero_qty_mask = df["Quantity"] == 0
    neg_qty_total = int(neg_qty_mask.sum())
    zero_qty_total = int(zero_qty_mask.sum())
    neg_qty_in_cancelled = int((neg_qty_mask & is_cancelled).sum())
    neg_qty_non_cancelled = int((neg_qty_mask & (~is_cancelled)).sum())
    pos_qty_in_cancelled = int(((df["Quantity"] > 0) & is_cancelled).sum())

    # 11. Zero and Negative Prices
    zero_price_mask = df["UnitPrice"] == 0
    neg_price_mask = df["UnitPrice"] < 0
    zero_price_total = int(zero_price_mask.sum())
    neg_price_total = int(neg_price_mask.sum())
    neg_price_records = df.loc[neg_price_mask, core_cols].to_dict(orient="records")

    # 12. Mutually Exclusive Row Accounting Partition (Before vs After Deduplication)
    df_dedup = df.loc[~dup_combined_mask].copy()
    dedup_inv = df_dedup["Invoice"].astype(str).str.strip()
    dedup_is_canc = dedup_inv.str.upper().str.startswith("C")
    dedup_valid_completed = (~dedup_is_canc) & (df_dedup["Quantity"] > 0) & (df_dedup["UnitPrice"] > 0)
    dedup_valid_cancelled = dedup_is_canc & (df_dedup["UnitPrice"] > 0)
    dedup_inv_adjustment = (~dedup_valid_completed) & (~dedup_valid_cancelled)

    dedup_rev = df_dedup["Quantity"] * df_dedup["UnitPrice"]
    dedup_sku = df_dedup["StockCode"].astype(str).str.strip().str.upper()
    dedup_is_non_merch = (
        dedup_sku.isin(NON_MERCHANDISE_CODES)
        | dedup_sku.str.startswith("TEST")
        | dedup_sku.str.startswith("GIFT_")
    )

    partition_info = {
        "raw_total_rows": total_rows,
        "exact_duplicate_rows_removed": dup_combined,
        "deduplicated_total_rows": int(len(df_dedup)),
        "valid_completed_sales_rows_all": int(dedup_valid_completed.sum()),
        "valid_completed_merchandise_rows": int((dedup_valid_completed & (~dedup_is_non_merch)).sum()),
        "valid_completed_non_merch_rows": int((dedup_valid_completed & dedup_is_non_merch).sum()),
        "valid_cancelled_rows_all": int(dedup_valid_cancelled.sum()),
        "valid_cancelled_merchandise_rows": int((dedup_valid_cancelled & (~dedup_is_non_merch)).sum()),
        "valid_cancelled_non_merch_rows": int((dedup_valid_cancelled & dedup_is_non_merch).sum()),
        "inventory_and_price_adjustment_rows": int(dedup_inv_adjustment.sum()),
        "gross_revenue_all_completed_gbp": round(float(dedup_rev[dedup_valid_completed].sum()), 2),
        "cancelled_revenue_all_gbp": round(float(dedup_rev[dedup_valid_cancelled].sum()), 2),
        "net_revenue_all_gbp": round(float(dedup_rev[dedup_valid_completed | dedup_valid_cancelled].sum()), 2),
        "gross_revenue_merchandise_only_gbp": round(float(dedup_rev[dedup_valid_completed & (~dedup_is_non_merch)].sum()), 2),
        "cancelled_revenue_merchandise_only_gbp": round(float(dedup_rev[dedup_valid_cancelled & (~dedup_is_non_merch)].sum()), 2),
        "net_revenue_merchandise_only_gbp": round(float(dedup_rev[(dedup_valid_completed | dedup_valid_cancelled) & (~dedup_is_non_merch)].sum()), 2),
    }

    profile = {
        "rows_and_columns": {
            "sheet1_rows_2009_2010": rows_sheet1,
            "sheet2_rows_2010_2011": rows_sheet2,
            "combined_raw_rows": total_rows,
            "column_count": num_cols,
            "columns": core_cols
        },
        "data_types": dtypes_info,
        "missing_values": {
            "counts": missing_counts,
            "percentages": missing_pct
        },
        "duplicate_rows": {
            "sheet1_internal_duplicates": dup_sheet1,
            "sheet2_internal_duplicates": dup_sheet2,
            "cross_sheet_overlap_duplicates": cross_sheet_dups,
            "combined_exact_duplicates": dup_combined,
            "duplicate_pct_of_raw": round(dup_combined / total_rows * 100, 4),
            "duplicate_revenue_distortion_gbp": dup_revenue_impact
        },
        "unique_invoices": {
            "total_unique_invoices": unique_invoices_total,
            "unique_cancelled_invoices_c_prefix": unique_cancelled_invoices,
            "unique_non_cancelled_invoices": unique_non_cancelled_invoices,
            "cancelled_line_item_rows": cancelled_rows
        },
        "unique_products": {
            "unique_stock_codes_exact": unique_stock_codes_raw,
            "unique_stock_codes_case_normalized": unique_stock_codes_upper,
            "unique_descriptions_raw": unique_descriptions_raw,
            "skus_with_multiple_descriptions": skus_with_multiple_descs,
            "non_merchandise_rows": non_merch_rows,
            "non_merchandise_breakdown": non_merch_dict
        },
        "unique_customers": {
            "unique_registered_customers": unique_customers,
            "missing_customer_id_rows": missing_cust_rows,
            "missing_customer_id_pct": missing_pct.get("Customer ID", 0.0),
            "missing_customer_valid_sales_rows": missing_cust_valid_rows,
            "missing_customer_valid_gross_revenue_gbp": missing_cust_valid_revenue
        },
        "countries": {
            "unique_country_count": unique_countries,
            "country_row_distribution": country_counts
        },
        "date_range": date_range_info,
        "negative_and_zero_quantities": {
            "negative_quantity_rows_total": neg_qty_total,
            "zero_quantity_rows_total": zero_qty_total,
            "negative_quantity_in_c_cancelled_invoices": neg_qty_in_cancelled,
            "negative_quantity_in_non_c_inventory_adjustments": neg_qty_non_cancelled,
            "positive_quantity_in_c_cancelled_invoices": pos_qty_in_cancelled
        },
        "zero_and_negative_prices": {
            "zero_price_rows_total": zero_price_total,
            "negative_price_rows_total": neg_price_total,
            "negative_price_records": [
                {k: str(v) for k, v in rec.items()} for rec in neg_price_records
            ]
        },
        "row_accounting_partition": partition_info
    }

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(QUALITY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    # Save tabular CSV summary of key metrics
    summary_rows = [
        ("Total Raw Rows (Combined)", total_rows),
        ("Sheet 1 Rows (Year 2009-2010)", rows_sheet1),
        ("Sheet 2 Rows (Year 2010-2011)", rows_sheet2),
        ("Total Core Columns", num_cols),
        ("Missing Description Rows", missing_counts.get("Description", 0)),
        ("Missing Customer ID Rows", missing_cust_rows),
        ("Missing Customer ID %", f"{missing_pct.get('Customer ID', 0):.2f}%"),
        ("Exact Duplicate Rows (Combined)", dup_combined),
        ("Unique Invoices (Total)", unique_invoices_total),
        ("Unique Cancelled Invoices ('C' prefix)", unique_cancelled_invoices),
        ("Unique StockCodes (Raw)", unique_stock_codes_raw),
        ("Unique StockCodes (Case-Normalized)", unique_stock_codes_upper),
        ("Unique Product Descriptions", unique_descriptions_raw),
        ("SKUs with Multiple Descriptions", skus_with_multiple_descs),
        ("Unique Registered Customers", unique_customers),
        ("Unique Countries", unique_countries),
        ("Date Range Start", date_range_info["combined_min"]),
        ("Date Range End", date_range_info["combined_max"]),
        ("Negative Quantity Rows (Total)", neg_qty_total),
        ("Negative Quantity Rows ('C' Cancellations)", neg_qty_in_cancelled),
        ("Negative Quantity Rows (Non-'C' Write-Offs)", neg_qty_non_cancelled),
        ("Zero UnitPrice Rows", zero_price_total),
        ("Negative UnitPrice Rows", neg_price_total),
        ("Non-Merchandise / Accounting Code Rows", non_merch_rows),
    ]
    pd.DataFrame(summary_rows, columns=["Metric", "Value"]).to_csv(QUALITY_CSV_PATH, index=False)
    print(f"[INFO] Saved Data Quality JSON profile to: {QUALITY_JSON_PATH}")
    print(f"[INFO] Saved Data Quality CSV summary to: {QUALITY_CSV_PATH}")
    return profile


if __name__ == "__main__":
    df_s1, df_s2, df_all = load_raw_dataset()
    results = profile_dataset(df_s1, df_s2, df_all)
    print("\n=== PHASE 9 DATA UNDERSTANDING PROFILE COMPLETE ===")
    print(json.dumps({k: v for k, v in results.items() if k != "countries"}, indent=2))
    print(f"Unique Countries ({results['countries']['unique_country_count']}): {list(results['countries']['country_row_distribution'].keys())}")
