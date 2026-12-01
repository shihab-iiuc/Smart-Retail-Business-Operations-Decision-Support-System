"""
data_validation.py — Schema, Data Type, and Pre-Cleaning Audit Validation Module
Phase 10: Python Data Cleaning & ETL Pipeline

Core Principle:
    Detect -> Understand -> Classify -> Transform/Exclude from specific analysis -> Preserve audit trail.
    Never silently delete a record merely because it looks unusual.
"""

import pandas as pd
from config import (
    REQUIRED_COLUMNS,
    NON_MERCHANDISE_CATEGORY_MAP,
    NON_MERCHANDISE_PREFIXES,
)


def validate_schema_and_types(df: pd.DataFrame) -> dict:
    """
    Validate that all required columns exist and verify basic data types.
    Raises ValueError if mandatory columns are missing.
    """
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"[VALIDATION ERROR] Missing required columns: {missing_cols}")

    # Verify numeric & datetime parseability
    qty_nulls = int(pd.to_numeric(df["Quantity"], errors="coerce").isna().sum())
    price_nulls = int(pd.to_numeric(df["UnitPrice"], errors="coerce").isna().sum())
    date_nulls = int(pd.to_datetime(df["InvoiceDate"], errors="coerce").isna().sum())

    if qty_nulls > 0 or price_nulls > 0 or date_nulls > 0:
        raise ValueError(
            f"[VALIDATION ERROR] Unparseable core fields detected: "
            f"Quantity nulls={qty_nulls}, UnitPrice nulls={price_nulls}, InvoiceDate nulls={date_nulls}"
        )

    schema_report = {
        "schema_valid": True,
        "total_raw_rows": int(len(df)),
        "required_columns_present": REQUIRED_COLUMNS,
        "dtypes": {col: str(df[col].dtype) for col in REQUIRED_COLUMNS},
    }
    print(f"[VALIDATE] Schema & type check PASSED for {len(df):,} rows across {len(REQUIRED_COLUMNS)} core columns.")
    return schema_report


def is_non_merchandise_code(stock_code_series: pd.Series) -> pd.Series:
    """Return boolean Series indicating whether a normalized StockCode is a non-merchandise code."""
    s_upper = stock_code_series.astype(str).str.strip().str.upper()
    in_map = s_upper.isin(set(NON_MERCHANDISE_CATEGORY_MAP.keys()))
    has_prefix = s_upper.str.startswith(NON_MERCHANDISE_PREFIXES)
    return in_map | has_prefix


def run_pre_cleaning_audit(df: pd.DataFrame) -> dict:
    """
    Detect and quantify all 10 major data quality & domain anomalies prior to transformation:
        1. Exact duplicate rows (34,335)
        2. Missing Customer ID rows (243,007)
        3. Cancelled invoices ('C' prefix: 19,494 raw rows)
        4. Negative quantities (22,950 raw rows: 19,493 'C' vs 3,457 non-'C')
        5. Zero UnitPrice rows (6,202 raw rows)
        6. Negative UnitPrice rows (5 bad-debt rows)
        7. Inconsistent StockCode case variants (173 variants)
        8. Multiple descriptions per SKU (1,190 SKUs)
        9. Postage / fees / accounting codes (5,931 raw rows)
       10. Missing Description rows (4,382 raw rows)
    """
    inv_str = df["Invoice"].astype(str).str.strip()
    sku_raw = df["StockCode"].astype(str).str.strip()
    sku_upper = sku_raw.str.upper()

    is_canc = inv_str.str.upper().str.startswith("C")
    is_non_merch = is_non_merchandise_code(sku_upper)
    dup_mask = df.duplicated(subset=REQUIRED_COLUMNS, keep="first")

    # Multi-description SKU check
    valid_desc_df = df.dropna(subset=["Description"]).copy()
    valid_desc_df["SKU_Upper"] = valid_desc_df["StockCode"].astype(str).str.strip().str.upper()
    valid_desc_df["Desc_Clean"] = valid_desc_df["Description"].astype(str).str.strip().str.upper()
    multi_desc_skus = int((valid_desc_df.groupby("SKU_Upper")["Desc_Clean"].nunique() > 1).sum())

    audit_metrics = {
        "total_raw_rows": int(len(df)),
        "exact_duplicates_to_remove": int(dup_mask.sum()),
        "all_involved_duplicate_rows_keep_false": int(df.duplicated(subset=REQUIRED_COLUMNS, keep=False).sum()),
        "missing_customer_id_rows": int(df["Customer ID"].isna().sum()),
        "missing_description_rows": int(df["Description"].isna().sum()),
        "cancelled_invoice_rows_raw": int(is_canc.sum()),
        "negative_quantity_rows_total": int((df["Quantity"] < 0).sum()),
        "negative_quantity_c_cancelled": int(((df["Quantity"] < 0) & is_canc).sum()),
        "negative_quantity_non_c_inventory_adj": int(((df["Quantity"] < 0) & (~is_canc)).sum()),
        "zero_unit_price_rows": int((df["UnitPrice"] == 0).sum()),
        "negative_unit_price_rows": int((df["UnitPrice"] < 0).sum()),
        "stock_code_case_variants": int(sku_raw.nunique() - sku_upper.nunique()),
        "skus_with_multiple_descriptions": multi_desc_skus,
        "non_merchandise_fee_rows_raw": int(is_non_merch.sum()),
    }

    print("[VALIDATE] Pre-cleaning anomaly audit summary:")
    for k, v in audit_metrics.items():
        print(f"   • {k}: {v:,}")

    return audit_metrics
