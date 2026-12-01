"""
data_cleaning.py — Three-Layer Business-Driven Data Cleaning & Classification Engine
Phase 10: Python Data Cleaning & ETL Pipeline

Central Business Analyst Principle:
    "Never delete a record merely because it looks unusual. First determine what the
     record represents from a business perspective."
    Workflow: Detect -> Understand -> Classify -> Transform/Exclude from specific analysis -> Preserve audit trail

Three-Layer Data Architecture:
    - Layer 1 (Raw): Immutable online_retail_II.xlsx / combined raw CSV (1,067,371 rows)
    - Layer 2 (Audit/Classified):
        * duplicate_records_audit.csv (all duplicate occurrences archived before deduplication)
        * audit_classified_transactions.csv (all 1,033,036 deduplicated rows classified with business flags)
        * audit_operations_inventory_adjustments.csv (6,013 zero-price warehouse write-offs / free items)
        * audit_finance_non_merchandise_fees.csv (5,769 Postage, Amazon fees, Manual adjustments, Bad debt 'B')
    - Layer 3 (Business-Ready Commercial Dataset):
        * clean_retail_transactions.csv (1,021,254 valid commercial merchandise rows: Sales + Returns)
        * canonical_products_master.csv (5,131 unique normalized StockCodes with canonical descriptions)
"""

import time
import numpy as np
import pandas as pd

from config import (
    REQUIRED_COLUMNS,
    DUPLICATE_AUDIT_CSV,
    AUDIT_FULL_CLASSIFIED_CSV,
    AUDIT_OPERATIONS_ADJUSTMENTS_CSV,
    AUDIT_FINANCE_NON_MERCH_CSV,
    CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
    CANONICAL_PRODUCTS_CSV,
    CLEANING_RECONCILIATION_CSV,
    GUEST_CUSTOMER_ID,
    GUEST_CUSTOMER_LABEL,
    REGISTERED_CUSTOMER_LABEL,
    NA_CUSTOMER_LABEL,
    NON_MERCHANDISE_CATEGORY_MAP,
    NON_MERCHANDISE_PREFIXES,
    WAREHOUSE_NOTE_KEYWORDS,
)
from load_data import load_raw_data
from data_validation import validate_schema_and_types, run_pre_cleaning_audit


def archive_and_remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Step 1: Archive all involved duplicate records to duplicate_records_audit.csv,
    then remove exact duplicate rows (keep='first') across the 8 core business columns.
    """
    # Archive all rows involved in duplication (keep=False shows both original and duplicate copy)
    dup_all_mask = df.duplicated(subset=REQUIRED_COLUMNS, keep=False)
    dup_to_drop_mask = df.duplicated(subset=REQUIRED_COLUMNS, keep="first")

    duplicates_audit_df = df.loc[dup_all_mask].copy()
    duplicates_audit_df["Is_Dropped_Copy"] = dup_to_drop_mask.loc[dup_all_mask].astype(int)
    duplicates_audit_df.to_csv(DUPLICATE_AUDIT_CSV, index=False)

    removed_count = int(dup_to_drop_mask.sum())
    df_dedup = df.loc[~dup_to_drop_mask].copy().reset_index(drop=True)

    print(
        f"[CLEAN] Archived {len(duplicates_audit_df):,} involved duplicate rows to {DUPLICATE_AUDIT_CSV.name} "
        f"and removed {removed_count:,} redundant duplicate copies -> {len(df_dedup):,} unique rows remaining."
    )
    return df_dedup, removed_count


def normalize_stock_codes_and_classify_merchandise(df: pd.DataFrame) -> pd.DataFrame:
    """
    Step 2: Preserve Raw_StockCode, normalize StockCode to stripped uppercase (CanonicalStockCode),
    and classify Is_Merchandise (1 vs 0) and StockCode_Category.
    """
    df["Raw_StockCode"] = df["StockCode"]
    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
    df["CanonicalStockCode"] = df["StockCode"]

    # Map StockCode_Category
    def _classify_sku_category(sku: str) -> str:
        if sku in NON_MERCHANDISE_CATEGORY_MAP:
            return NON_MERCHANDISE_CATEGORY_MAP[sku]
        if sku.startswith("TEST"):
            return "Test_Record"
        if sku.startswith("GIFT_"):
            return "Gift_Voucher"
        return "Product"

    unique_skus = df["CanonicalStockCode"].unique()
    sku_cat_lookup = {sku: _classify_sku_category(sku) for sku in unique_skus}

    df["StockCode_Category"] = df["CanonicalStockCode"].map(sku_cat_lookup)
    df["Is_Merchandise"] = np.where(df["StockCode_Category"] == "Product", 1, 0)

    print(
        f"[CLEAN] Normalized StockCodes to {len(unique_skus):,} canonical SKUs "
        f"(Merchandise rows: {(df['Is_Merchandise'] == 1).sum():,}, "
        f"Non-Merchandise rows: {(df['Is_Merchandise'] == 0).sum():,})."
    )
    return df


def build_canonical_descriptions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Step 3: Resolve 1,190 multi-description SKUs and 4,382 missing descriptions.
    - Preserves original Raw_Description (including nulls) and flags Was_Description_Missing.
    - Prefers the most frequent valid commercial description (UnitPrice > 0) for each CanonicalStockCode.
    - Falls back to non-warehouse-note descriptions, or controlled label 'Unspecified / Inventory Adjustment'
      when a record has no commercial product description.
    """
    df["Raw_Description"] = df["Description"]
    df["Was_Description_Missing"] = df["Description"].isna().astype(int)

    # Clean non-null descriptions: strip whitespace, collapse internal multiple spaces, uppercase
    clean_desc_series = (
        df["Description"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.upper()
    )

    temp = pd.DataFrame({
        "CanonicalStockCode": df.loc[clean_desc_series.index, "CanonicalStockCode"],
        "CleanDesc": clean_desc_series,
        "UnitPrice": df.loc[clean_desc_series.index, "UnitPrice"],
        "Quantity": df.loc[clean_desc_series.index, "Quantity"],
    })
    temp = temp[temp["CleanDesc"] != ""]

    # Tier 1: Most frequent description among valid priced commercial rows (UnitPrice > 0, Quantity > 0)
    valid_commercial = temp[
        (temp["UnitPrice"] > 0)
        & (temp["Quantity"] > 0)
        & (~temp["CleanDesc"].isin(WAREHOUSE_NOTE_KEYWORDS))
    ]
    tier1_counts = (
        valid_commercial.groupby(["CanonicalStockCode", "CleanDesc"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["CanonicalStockCode", "cnt", "CleanDesc"], ascending=[True, False, True])
        .drop_duplicates(subset=["CanonicalStockCode"], keep="first")
    )
    canonical_map = dict(zip(tier1_counts["CanonicalStockCode"], tier1_counts["CleanDesc"]))

    # Tier 2: Any priced row (UnitPrice != 0) for SKUs not in Tier 1 (e.g., Bad Debt 'B' or Discount 'D')
    remaining_temp = temp[~temp["CanonicalStockCode"].isin(canonical_map)]
    if not remaining_temp.empty:
        tier2_counts = (
            remaining_temp.groupby(["CanonicalStockCode", "CleanDesc"])
            .size()
            .reset_index(name="cnt")
            .sort_values(["CanonicalStockCode", "cnt", "CleanDesc"], ascending=[True, False, True])
            .drop_duplicates(subset=["CanonicalStockCode"], keep="first")
        )
        for sku, desc in zip(tier2_counts["CanonicalStockCode"], tier2_counts["CleanDesc"]):
            if desc not in WAREHOUSE_NOTE_KEYWORDS:
                canonical_map[sku] = desc

    # Map CanonicalDescription
    df["CanonicalDescription"] = df["CanonicalStockCode"].map(canonical_map)

    # For rows whose SKU still has no canonical commercial name (purely unpriced adjustment SKUs)
    fallback_mask = df["CanonicalDescription"].isna()
    df.loc[fallback_mask, "CanonicalDescription"] = np.where(
        df.loc[fallback_mask, "Is_Merchandise"] == 1,
        "UNSPECIFIED / INVENTORY ADJUSTMENT",
        "NON-MERCHANDISE / ACCOUNTING ADJUSTMENT",
    )

    # Update main Description column in clean layer to CanonicalDescription
    df["Description"] = df["CanonicalDescription"]

    # Create Canonical Products Master DataFrame
    products_master = (
        df.groupby(["CanonicalStockCode", "CanonicalDescription", "StockCode_Category", "Is_Merchandise"])
        .agg(
            Total_Deduplicated_Rows=("Invoice", "count"),
            Min_UnitPrice=("UnitPrice", "min"),
            Max_UnitPrice=("UnitPrice", "max"),
        )
        .reset_index()
        .sort_values("CanonicalStockCode")
    )
    products_master.to_csv(CANONICAL_PRODUCTS_CSV, index=False)

    print(
        f"[CLEAN] Built canonical product master ({len(products_master):,} unique SKUs) "
        f"and resolved all multi-description and missing-description rows."
    )
    return df, products_master


def classify_transactions_and_customers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Step 4: Apply the multi-dimensional Business Classification Rules:
        - InvoiceStatus:
            * 'Cancelled'             : Invoice starts with 'C' and UnitPrice > 0
            * 'Accounting_Adjustment' : Invoice starts with 'A' or UnitPrice < 0 (Bad debt 'B')
            * 'Inventory_Adjustment'  : UnitPrice == 0 or (Non-'C' negative quantity)
            * 'Completed'             : Normal commercial invoice (Quantity > 0, UnitPrice > 0)
        - TransactionType:
            * 'Normal_Sale'               : Completed + Registered + Merchandise
            * 'Guest_Sale'                : Completed + Guest + Merchandise
            * 'Customer_Return'           : Cancelled + Registered + Merchandise
            * 'Guest_Return'              : Cancelled + Guest + Merchandise
            * 'Non_Merchandise_Sale'      : Completed + Non-Merchandise (e.g., Postage, Carriage)
            * 'Non_Merchandise_Credit'    : Cancelled + Non-Merchandise (e.g., Amazon Fee, Manual Credit)
            * 'Warehouse_Stock_WriteOff'  : Inventory_Adjustment with Quantity < 0 (damages/lost)
            * 'Zero_Price_Promo_Or_Adj'   : Inventory_Adjustment with Quantity > 0 and UnitPrice == 0
            * 'Bad_Debt_Accounting_Adj'   : Accounting_Adjustment (UnitPrice < 0 / 'A' invoice)
        - Customer_ID & CustomerType:
            * Registered customer (>0)    : actual int ID, CustomerType = 'Registered'
            * Missing ID on commercial/fee: Customer_ID = 0, CustomerType = 'Guest'
            * Missing ID on warehouse/bad-debt adjustment: Customer_ID = 0, CustomerType = 'N/A'
        - Analytics_Scope:
            * 'Sales'      : Valid completed retail merchandise sales (1,003,340 rows)
            * 'Returns'    : Valid cancelled retail merchandise returns (17,914 rows)
            * 'Operations' : Warehouse inventory write-offs & zero-price adjustments (6,013 rows)
            * 'Finance'    : Postage, Amazon/Bank fees, Manual adjustments & Bad debt (5,769 rows)
    """
    df["Invoice"] = df["Invoice"].astype(str).str.strip()
    inv_upper = df["Invoice"].str.upper()

    is_c_invoice = inv_upper.str.startswith("C")
    is_a_invoice = inv_upper.str.startswith("A")
    qty = df["Quantity"]
    price = df["UnitPrice"]
    is_merch = df["Is_Merchandise"] == 1

    # 1. InvoiceStatus classification
    # Note: 1 anomalous 'C' invoice row (C512770, StockCode 'D' Discount, Qty=+1, Price=27.50)
    # is a non-merchandise discount adjustment; for merchandise, all 17,914 'C' rows have Qty < 0 and Price > 0.
    cond_accounting = is_a_invoice | (price < 0)
    cond_inventory_adj = (~cond_accounting) & ((price == 0) | ((~is_c_invoice) & (qty <= 0)))
    cond_cancelled = (~cond_accounting) & (~cond_inventory_adj) & is_c_invoice
    cond_completed = (~cond_accounting) & (~cond_inventory_adj) & (~is_c_invoice) & (qty > 0) & (price > 0)

    df["InvoiceStatus"] = np.select(
        [cond_completed, cond_cancelled, cond_inventory_adj, cond_accounting],
        ["Completed", "Cancelled", "Inventory_Adjustment", "Accounting_Adjustment"],
        default="Inventory_Adjustment",
    )

    # 2. Customer ID & CustomerType two-tier classification (BR-05)
    has_cust_id = df["Customer ID"].notna()
    df["Customer_ID"] = np.where(has_cust_id, df["Customer ID"].fillna(0).astype(int), GUEST_CUSTOMER_ID)

    is_internal_adj = df["InvoiceStatus"].isin(["Inventory_Adjustment", "Accounting_Adjustment"])
    df["CustomerType"] = np.select(
        [
            has_cust_id,
            (~has_cust_id) & (~is_internal_adj),
            (~has_cust_id) & is_internal_adj,
        ],
        [
            REGISTERED_CUSTOMER_LABEL,
            GUEST_CUSTOMER_LABEL,
            NA_CUSTOMER_LABEL,
        ],
        default=NA_CUSTOMER_LABEL,
    )

    # 3. Analytics_Scope classification (Section 13 table)
    df["Analytics_Scope"] = np.select(
        [
            (df["InvoiceStatus"] == "Completed") & is_merch,
            (df["InvoiceStatus"] == "Cancelled") & is_merch,
            df["InvoiceStatus"] == "Inventory_Adjustment",
            (df["InvoiceStatus"] == "Accounting_Adjustment") | (~is_merch),
        ],
        [
            "Sales",
            "Returns",
            "Operations",
            "Finance",
        ],
        default="Operations",
    )

    # 4. Granular TransactionType classification
    is_reg = df["CustomerType"] == REGISTERED_CUSTOMER_LABEL
    df["TransactionType"] = np.select(
        [
            (df["Analytics_Scope"] == "Sales") & is_reg,
            (df["Analytics_Scope"] == "Sales") & (~is_reg),
            (df["Analytics_Scope"] == "Returns") & is_reg,
            (df["Analytics_Scope"] == "Returns") & (~is_reg),
            (df["InvoiceStatus"] == "Accounting_Adjustment"),
            (df["Analytics_Scope"] == "Finance") & (df["InvoiceStatus"] == "Completed"),
            (df["Analytics_Scope"] == "Finance") & (df["InvoiceStatus"] == "Cancelled"),
            (df["Analytics_Scope"] == "Operations") & (qty < 0),
            (df["Analytics_Scope"] == "Operations") & (qty >= 0),
        ],
        [
            "Normal_Sale",
            "Guest_Sale",
            "Customer_Return",
            "Guest_Return",
            "Bad_Debt_Accounting_Adj",
            "Non_Merchandise_Charge",
            "Non_Merchandise_Credit",
            "Warehouse_Damage_WriteOff",
            "Zero_Price_Promo_Or_Adjustment",
        ],
        default="Other_Adjustment",
    )

    # 5. Calculate Line-Item Revenue (GBP £)
    df["Revenue"] = np.round(df["Quantity"] * df["UnitPrice"], 4)
    df["Country"] = df["Country"].astype(str).str.strip()

    print("[CLEAN] Completed multi-dimensional business classification (InvoiceStatus, CustomerType, Analytics_Scope, TransactionType).")
    return df


def save_three_layer_outputs(df_classified: pd.DataFrame, raw_row_count: int, dup_removed_count: int) -> pd.DataFrame:
    """
    Step 5: Export Layer 2 (Audit datasets) and Layer 3 (Business-Ready Commercial Dataset),
    and generate a 100% row & revenue reconciliation table.
    """
    # Layer 2A: Full classified dataset (all 1,033,036 deduplicated rows)
    print(f"[EXPORT] Saving Layer 2 Full Classified Audit dataset ({len(df_classified):,} rows) -> {AUDIT_FULL_CLASSIFIED_CSV.name}")
    df_classified.to_csv(AUDIT_FULL_CLASSIFIED_CSV, index=False)

    # Layer 2B: Operations Inventory Adjustments (Warehouse damage write-offs & zero-price rows)
    df_ops_adj = df_classified[df_classified["Analytics_Scope"] == "Operations"].copy()
    print(f"[EXPORT] Saving Layer 2 Operations Inventory Adjustments ({len(df_ops_adj):,} rows) -> {AUDIT_OPERATIONS_ADJUSTMENTS_CSV.name}")
    df_ops_adj.to_csv(AUDIT_OPERATIONS_ADJUSTMENTS_CSV, index=False)

    # Layer 2C: Finance Non-Merchandise Fees & Bad Debt Adjustments
    df_fin_fees = df_classified[df_classified["Analytics_Scope"] == "Finance"].copy()
    print(f"[EXPORT] Saving Layer 2 Finance Non-Merchandise & Bad Debt ({len(df_fin_fees):,} rows) -> {AUDIT_FINANCE_NON_MERCH_CSV.name}")
    df_fin_fees.to_csv(AUDIT_FINANCE_NON_MERCH_CSV, index=False)

    # Layer 3: Business-Ready Commercial Merchandise Dataset (Sales + Returns = 1,021,254 rows)
    df_commercial = df_classified[df_classified["Analytics_Scope"].isin(["Sales", "Returns"])].copy()
    print(f"[EXPORT] Saving Layer 3 Business-Ready Commercial Dataset ({len(df_commercial):,} rows) -> {CLEAN_MERCHANDISE_TRANSACTIONS_CSV.name}")
    df_commercial.to_csv(CLEAN_MERCHANDISE_TRANSACTIONS_CSV, index=False)

    # Build Reconciliation Summary Table
    reconcil_summary = (
        df_classified.groupby(["Analytics_Scope", "TransactionType", "InvoiceStatus", "CustomerType", "Is_Merchandise"])
        .agg(
            Row_Count=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Total_Units=("Quantity", "sum"),
            Total_Revenue_GBP=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .sort_values(["Analytics_Scope", "Row_Count"], ascending=[True, False])
    )
    reconcil_summary.to_csv(CLEANING_RECONCILIATION_CSV, index=False)
    print(f"[EXPORT] Saved cleaning reconciliation report -> {CLEANING_RECONCILIATION_CSV.name}")

    # Verify 100% Row Accounting Invariant (NFR-008)
    total_accounted = dup_removed_count + len(df_commercial) + len(df_ops_adj) + len(df_fin_fees)
    assert total_accounted == raw_row_count, (
        f"Row accounting mismatch! Expected {raw_row_count}, got {total_accounted}"
    )
    print(
        f"[VERIFY] 100% Row Accounting Verified: "
        f"{raw_row_count:,} Raw = {dup_removed_count:,} Duplicates + "
        f"{len(df_commercial):,} Commercial (Sales+Returns) + "
        f"{len(df_fin_fees):,} Finance Fees/BadDebt + "
        f"{len(df_ops_adj):,} Operations Inventory Adjustments."
    )

    return reconcil_summary


def run_phase10_cleaning_pipeline(use_cache: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute the complete Phase 10 Data Validation & Business-Driven Cleaning Pipeline."""
    t0 = time.time()
    print("=" * 80)
    print("STARTING PHASE 10 — PYTHON DATA VALIDATION & THREE-LAYER CLEANING PIPELINE")
    print("=" * 80)

    # 1. Load Raw Data (Layer 1)
    df_raw = load_raw_data(use_cache=use_cache)
    raw_row_count = len(df_raw)

    # 2. Validate Schema & Run Pre-Cleaning Anomaly Audit
    validate_schema_and_types(df_raw)
    run_pre_cleaning_audit(df_raw)

    # 3. Archive & Remove Exact Duplicates (BR-01)
    df_dedup, dup_removed_count = archive_and_remove_duplicates(df_raw)

    # 4. Normalize StockCode & Classify Merchandise vs Non-Merchandise (BR-06)
    df_norm = normalize_stock_codes_and_classify_merchandise(df_dedup)

    # 5. Build Canonical Product Descriptions & Resolve Missing Descriptions (BR-07)
    df_desc, _ = build_canonical_descriptions(df_norm)

    # 6. Classify Invoices, Quantities, Prices, Customers & Analytics Scope (BR-02..BR-08)
    df_classified = classify_transactions_and_customers(df_desc)

    # 7. Save Layer 2 (Audit) and Layer 3 (Business-Ready) datasets & verify 100% row accounting
    reconcil_summary = save_three_layer_outputs(df_classified, raw_row_count, dup_removed_count)

    elapsed = time.time() - t0
    print("=" * 80)
    print(f"PHASE 10 PIPELINE COMPLETED SUCCESSFULLY IN {elapsed:.2f} SECONDS")
    print("=" * 80)
    print("\n--- LAYER 2 & LAYER 3 CLASSIFICATION RECONCILIATION TABLE ---")
    print(reconcil_summary.to_string(index=False))

    return df_classified, reconcil_summary


if __name__ == "__main__":
    run_phase10_cleaning_pipeline(use_cache=True)
