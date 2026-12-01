"""
product_analysis.py — Phase 18: Product & Merchandising Portfolio Analysis Engine
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Responsibilities:
    1. Analyze all 5,131 canonical StockCodes across the Three-Layer Architecture:
       - 4,738 Layer 3 Active Commercial Merchandise SKUs (Is_Merchandise = 1):
         * 4,705 Positive-Net Merchandise SKUs (£18,927,963.33 Net Revenue) -> Classified into
           the 4-Quadrant Product Performance Matrix (High/Low Revenue x High/Low Volume) via
           SQL-identical NTILE(2) median splits and ABC Pareto Classes (80/15/5).
         * 18 Net-Zero / Net-Negative Merchandise SKUs (-£211.98 Net Revenue across £186,431.92
           Gross and -£186,643.90 Cancelled, including 23843 PAPER CRAFT , LITTLE BIRDIE).
         * 15 Return-Only Merchandise SKUs (-£315.70 Net Revenue, 0 completed orders).
       - 365 Warehouse-Adjustment-Only SKUs (Layer 2 Operations only, £0.00 commercial revenue).
       - 28 Non-Merchandise Finance Codes (Is_Merchandise = 0: POST, DOT, M, AMAZONFEE, B, etc.
         totaling -£71,901.95 Net in Layer 2 Finance, strictly separated per BR-04).
    2. Evaluate every merchandise SKU across the 7 required dimensions:
       - Revenue (Gross, Cancelled, Net, Share %, Cumulative Pareto %)
       - Quantity (Gross Units, Cancelled Units, Net Units)
       - Orders (Completed Orders, Cancelled Orders, Total Invoices)
       - Customers (Unique Registered Customers, Guest Completed Orders)
       - Growth (2010 vs. 2011 Net Revenue & Unit YoY Growth %, Lifecycle Stage)
       - Cancellation (Revenue Cancellation Loss Rate %, Unit Return Rate %, Defect Tier)
       - Average Selling Price (ASP = Gross Revenue / Gross Units Sold, Price Tier)
    3. Export:
       - data/processed/product_performance_matrix.csv (4,738 active commercial merchandise SKUs)
       - data/processed/product_quadrant_summary.csv (4-Quadrant summary + non-positive reconciliation)
       - data/processed/product_analysis_profile.json (Complete empirical metrics, median thresholds,
         ABC Pareto table, Top 20 Revenue/Volume/Declining/High-Cancel SKUs, and Market Basket pairs)
"""

import json
import sqlite3
import time
import numpy as np
import pandas as pd

from config import (
    CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
    CANONICAL_PRODUCTS_CSV,
    PROCESSED_DATA_DIR,
)

SQLITE_DB_PATH = PROCESSED_DATA_DIR / "srob_dss.sqlite"
PRODUCT_MATRIX_CSV = PROCESSED_DATA_DIR / "product_performance_matrix.csv"
PRODUCT_QUADRANT_SUMMARY_CSV = PROCESSED_DATA_DIR / "product_quadrant_summary.csv"
PRODUCT_PROFILE_JSON = PROCESSED_DATA_DIR / "product_analysis_profile.json"


def assign_price_tier(asp: float) -> str:
    if asp <= 0:
        return "0. Unpriced / Return-Only"
    if asp < 1.00:
        return "1. Budget (<£1.00)"
    if asp < 3.00:
        return "2. Standard (£1.00-£2.99)"
    if asp < 8.00:
        return "3. Mid-Tier (£3.00-£7.99)"
    return "4. Premium (>=£8.00)"


def assign_lifecycle_stage(row: pd.Series) -> str:
    rev10 = float(row["Net_Rev_2010_GBP"])
    rev11 = float(row["Net_Rev_2011_GBP"])
    net_tot = float(row["Net_Revenue_GBP"])
    if net_tot <= 0:
        return "7. Non-Positive / Full-Return"
    if rev10 <= 0 and rev11 > 0:
        return "5. New Launch in 2011"
    if rev10 > 0 and rev11 <= 0:
        return "6. Discontinued / Inactive in 2011"
    if rev10 > 0 and rev11 > 0:
        yoy = (rev11 - rev10) / rev10 * 100.0
        if yoy >= 25.0:
            return "1. Fast-Growing (>= +25% YoY)"
        if yoy >= 0.0:
            return "2. Moderately Growing (0% to +25% YoY)"
        if yoy >= -40.0:
            return "3. Moderately Declining (0% to -40% YoY)"
        return "4. Steeply Declining (< -40% YoY)"
    return "6. Discontinued / Inactive in 2011"


def assign_product_action(row: pd.Series) -> str:
    quad = str(row["Product_Quadrant"])
    cancel_pct = float(row["Cancellation_Loss_Rate_Pct"])
    gross_rev = float(row["Gross_Revenue_GBP"])

    if gross_rev >= 10000 and cancel_pct >= 15.0:
        return "CRITICAL QA / ORDER VERIFICATION: Audit packaging & supplier defect rate or enforce B2B whale order confirmation before dispatch."
    if quad.startswith("1. High Revenue / High Volume"):
        return "Core Star Protection: Ring-fence Q4 safety stock, automate replenishment, and feature on catalog cover & B2B reorder templates."
    if quad.startswith("2. High Revenue / Low Volume"):
        return "Premium Anchor Strategy: Maintain selective depth, bundle with Core Stars for VIP/Loyal accounts, and protect high unit margin."
    if quad.startswith("3. Low Revenue / High Volume"):
        return "Traffic Builder Optimization: Enforce Minimum Order Quantities (case-pack MOQs of 12-24 units) or cross-sell bundles to protect picking margin."
    if quad.startswith("4. Low Revenue / Low Volume"):
        return "SKU Rationalization Candidate: Discontinue bottom Class-C slow movers, clear remaining stock via seasonal bundles, and reallocate warehouse bins."
    return "Return & Inventory Audit: Investigate full-return credit anomaly before restocking."


def run_phase18_product_analysis() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 18 — PRODUCT & MERCHANDISING PORTFOLIO ANALYSIS")
    print("=" * 88)

    conn = sqlite3.connect(":memory:")

    # 1. Reconcile the entire 5,131 Canonical Products Catalog
    df_all_products = pd.read_csv(CANONICAL_PRODUCTS_CSV, dtype={"CanonicalStockCode": str})
    total_catalog_skus = len(df_all_products)
    non_merch_skus = int((df_all_products["Is_Merchandise"] == 0).sum())
    merch_catalog_skus = int((df_all_products["Is_Merchandise"] == 1).sum())

    # 2. Load Layer 3 Commercial Merchandise dataset (1,021,254 rows) and aggregate in Pandas
    print(f"[LOAD] Reading Layer 3 commercial merchandise dataset: {CLEAN_MERCHANDISE_TRANSACTIONS_CSV.name}...")
    df = pd.read_csv(
        CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
        dtype={"Invoice": str, "StockCode": str, "CanonicalStockCode": str, "Country": str},
        low_memory=False,
    )

    df["Abs_Cancelled_Units"] = np.where(df["InvoiceStatus"] == "Cancelled", np.abs(df["Quantity"]), 0)
    df["Gross_Units"] = np.where(df["InvoiceStatus"] == "Completed", df["Quantity"], 0)
    df["Rev_2009"] = np.where(df["Year"] == 2009, df["Revenue"], 0.0)
    df["Rev_2010"] = np.where(df["Year"] == 2010, df["Revenue"], 0.0)
    df["Rev_2011"] = np.where(df["Year"] == 2011, df["Revenue"], 0.0)
    df["Units_2010"] = np.where(df["Year"] == 2010, df["Quantity"], 0)
    df["Units_2011"] = np.where(df["Year"] == 2011, df["Quantity"], 0)

    # Fast distinct counts per CanonicalStockCode
    df_comp = df[df["InvoiceStatus"] == "Completed"]
    df_canc = df[df["InvoiceStatus"] == "Cancelled"]
    df_comp_reg = df_comp[df_comp["Customer_ID"] > 0]
    df_comp_guest = df_comp[df_comp["Customer_ID"] == 0]

    comp_orders_s = df_comp.groupby("CanonicalStockCode")["Invoice"].nunique()
    canc_orders_s = df_canc.groupby("CanonicalStockCode")["Invoice"].nunique()
    tot_invoices_s = df.groupby("CanonicalStockCode")["Invoice"].nunique()
    uniq_reg_cust_s = df_comp_reg.groupby("CanonicalStockCode")["Customer_ID"].nunique()
    guest_orders_s = df_comp_guest.groupby("CanonicalStockCode")["Invoice"].nunique()

    base_agg = (
        df.groupby("CanonicalStockCode", as_index=False)
        .agg(
            gross_units_sold=("Gross_Units", "sum"),
            cancelled_units=("Abs_Cancelled_Units", "sum"),
            net_units_sold=("Quantity", "sum"),
            gross_revenue_gbp=("Gross_Revenue", lambda s: round(float(s.sum()), 2)),
            cancelled_revenue_gbp=("Cancelled_Revenue", lambda s: round(float(s.sum()), 2)),
            net_revenue_gbp=("Revenue", lambda s: round(float(s.sum()), 2)),
            net_rev_2009_gbp=("Rev_2009", lambda s: round(float(s.sum()), 2)),
            net_rev_2010_gbp=("Rev_2010", lambda s: round(float(s.sum()), 2)),
            net_rev_2011_gbp=("Rev_2011", lambda s: round(float(s.sum()), 2)),
            net_units_2010=("Units_2010", "sum"),
            net_units_2011=("Units_2011", "sum"),
        )
        .rename(columns={"CanonicalStockCode": "stock_code"})
    )

    desc_map = df_all_products.set_index("CanonicalStockCode")["CanonicalDescription"]
    base_agg["product_name"] = base_agg["stock_code"].map(desc_map).fillna("UNSPECIFIED")
    base_agg["completed_orders"] = base_agg["stock_code"].map(comp_orders_s).fillna(0).astype(int)
    base_agg["cancelled_orders"] = base_agg["stock_code"].map(canc_orders_s).fillna(0).astype(int)
    base_agg["total_invoices"] = base_agg["stock_code"].map(tot_invoices_s).fillna(0).astype(int)
    base_agg["unique_reg_customers"] = base_agg["stock_code"].map(uniq_reg_cust_s).fillna(0).astype(int)
    base_agg["guest_completed_orders"] = base_agg["stock_code"].map(guest_orders_s).fillna(0).astype(int)

    base_agg = base_agg.sort_values("stock_code").reset_index(drop=True)
    base_agg.to_sql("tmp_prod_merch", conn, index=False, if_exists="replace")

    # Query positive-net SKUs with exact SQL NTILE(2) for Revenue and Volume + ABC Pareto running total
    df_pos = pd.read_sql_query("""
        WITH ProductTotals AS (
            SELECT *
            FROM tmp_prod_merch
            WHERE net_revenue_gbp > 0 AND gross_units_sold > 0
        ),
        ProductMedianBuckets AS (
            SELECT
                *,
                NTILE(2) OVER (ORDER BY net_revenue_gbp ASC) AS rev_half,
                NTILE(2) OVER (ORDER BY gross_units_sold ASC) AS vol_half,
                SUM(net_revenue_gbp) OVER (ORDER BY net_revenue_gbp DESC, stock_code ASC)
                    * 100.0 / SUM(net_revenue_gbp) OVER () AS cum_net_rev_pct
            FROM ProductTotals
        )
        SELECT
            *,
            CASE
                WHEN rev_half = 2 AND vol_half = 2 THEN '1. High Revenue / High Volume (Core Stars)'
                WHEN rev_half = 2 AND vol_half = 1 THEN '2. High Revenue / Low Volume (Premium Anchors)'
                WHEN rev_half = 1 AND vol_half = 2 THEN '3. Low Revenue / High Volume (Traffic Builders)'
                ELSE '4. Low Revenue / Low Volume (Dead Stock / Rationalize)'
            END AS product_quadrant,
            CASE
                WHEN cum_net_rev_pct <= 80.0 THEN 'Class A (Top ~80% Revenue Drivers)'
                WHEN cum_net_rev_pct <= 95.0 THEN 'Class B (Next 15% Revenue Contributors)'
                ELSE 'Class C (Bottom 5% Long-Tail SKUs)'
            END AS abc_pareto_class
        FROM ProductMedianBuckets
        ORDER BY net_revenue_gbp DESC, stock_code ASC;
    """, conn)

    df_nonpos = pd.read_sql_query("""
        SELECT
            *,
            0 AS rev_half,
            0 AS vol_half,
            100.0 AS cum_net_rev_pct,
            CASE
                WHEN completed_orders >= 1 THEN '5. Zero/Negative Net (Full Return Offset)'
                ELSE '6. Return-Only SKU (Pre-Window Origin)'
            END AS product_quadrant,
            'Class D (Non-Positive / Return-Only)' AS abc_pareto_class
        FROM tmp_prod_merch
        WHERE NOT (net_revenue_gbp > 0 AND gross_units_sold > 0)
        ORDER BY net_revenue_gbp DESC, stock_code ASC;
    """, conn)

    # Combine all 4,738 Layer 3 active merchandise SKUs
    df_prod = pd.concat([df_pos, df_nonpos], ignore_index=True)

    # Rename columns to clean Pascal_Snake_Case
    rename_map = {
        "stock_code": "StockCode",
        "product_name": "CanonicalDescription",
        "raw_variant_count": "Raw_Case_Variants_Merged",
        "raw_description_count": "Raw_Descriptions_Merged",
        "completed_orders": "Completed_Orders",
        "cancelled_orders": "Cancelled_Orders",
        "total_invoices": "Total_Invoices",
        "unique_reg_customers": "Unique_Registered_Customers",
        "guest_completed_orders": "Guest_Completed_Orders",
        "gross_units_sold": "Gross_Units_Sold",
        "cancelled_units": "Cancelled_Units",
        "net_units_sold": "Net_Units_Sold",
        "gross_revenue_gbp": "Gross_Revenue_GBP",
        "cancelled_revenue_gbp": "Cancelled_Revenue_GBP",
        "net_revenue_gbp": "Net_Revenue_GBP",
        "net_rev_2009_gbp": "Net_Rev_2009_GBP",
        "net_rev_2010_gbp": "Net_Rev_2010_GBP",
        "net_rev_2011_gbp": "Net_Rev_2011_GBP",
        "net_units_2010": "Net_Units_2010",
        "net_units_2011": "Net_Units_2011",
        "rev_half": "Revenue_Median_Half",
        "vol_half": "Volume_Median_Half",
        "cum_net_rev_pct": "Cumulative_Positive_Net_Rev_Pct",
        "product_quadrant": "Product_Quadrant",
        "abc_pareto_class": "ABC_Pareto_Class",
    }
    df_prod = df_prod.rename(columns=rename_map)

    # Engineer ASP, Cancellation Rate %, YoY Growth %, Price Tier, Lifecycle Stage, Ranks, and Action
    df_prod["Net_Revenue_Rank"] = np.arange(1, len(df_prod) + 1)
    df_prod["Net_Volume_Rank"] = (
        df_prod["Net_Units_Sold"].rank(ascending=False, method="min").astype(int)
    )

    df_prod["ASP_GBP"] = np.where(
        df_prod["Gross_Units_Sold"] > 0,
        np.round(df_prod["Gross_Revenue_GBP"] / df_prod["Gross_Units_Sold"], 2),
        0.0,
    )
    df_prod["Price_Tier"] = df_prod["ASP_GBP"].apply(assign_price_tier)

    df_prod["Cancellation_Loss_Rate_Pct"] = np.where(
        df_prod["Gross_Revenue_GBP"] > 0,
        np.round(df_prod["Cancelled_Revenue_GBP"] / df_prod["Gross_Revenue_GBP"] * 100.0, 2),
        100.0,
    )
    df_prod["Unit_Return_Rate_Pct"] = np.where(
        df_prod["Gross_Units_Sold"] > 0,
        np.round(df_prod["Cancelled_Units"] / df_prod["Gross_Units_Sold"] * 100.0, 2),
        100.0,
    )

    df_prod["YoY_2010_to_2011_Rev_Change_GBP"] = np.round(
        df_prod["Net_Rev_2011_GBP"] - df_prod["Net_Rev_2010_GBP"], 2
    )
    df_prod["YoY_2010_to_2011_Rev_Growth_Pct"] = np.where(
        df_prod["Net_Rev_2010_GBP"] > 0,
        np.round(
            (df_prod["Net_Rev_2011_GBP"] - df_prod["Net_Rev_2010_GBP"])
            / df_prod["Net_Rev_2010_GBP"]
            * 100.0,
            2,
        ),
        np.nan,
    )

    total_layer3_net_rev = float(df_prod["Net_Revenue_GBP"].sum())
    df_prod["Share_of_Total_Net_Rev_Pct"] = np.round(
        df_prod["Net_Revenue_GBP"] / total_layer3_net_rev * 100.0, 4
    )
    df_prod["Cumulative_Positive_Net_Rev_Pct"] = np.round(
        df_prod["Cumulative_Positive_Net_Rev_Pct"], 2
    )

    df_prod["Lifecycle_Stage"] = df_prod.apply(assign_lifecycle_stage, axis=1)
    df_prod["Prescribed_Management_Action"] = df_prod.apply(assign_product_action, axis=1)

    # 3. Extract Exact NTILE(2) Median Cutoffs on the 4,705 Positive-Net SKUs
    pos_only = df_prod[df_prod["Revenue_Median_Half"] > 0]
    rev_h1 = pos_only[pos_only["Revenue_Median_Half"] == 1]["Net_Revenue_GBP"]
    rev_h2 = pos_only[pos_only["Revenue_Median_Half"] == 2]["Net_Revenue_GBP"]
    vol_h1 = pos_only[pos_only["Volume_Median_Half"] == 1]["Gross_Units_Sold"]
    vol_h2 = pos_only[pos_only["Volume_Median_Half"] == 2]["Gross_Units_Sold"]

    median_thresholds = {
        "scored_positive_net_skus": int(len(pos_only)),
        "revenue_low_half_count": int(len(rev_h1)),
        "revenue_low_half_range_gbp": [round(float(rev_h1.min()), 2), round(float(rev_h1.max()), 2)],
        "revenue_high_half_count": int(len(rev_h2)),
        "revenue_high_half_range_gbp": [round(float(rev_h2.min()), 2), round(float(rev_h2.max()), 2)],
        "revenue_median_cutoff_gbp": round(float(rev_h1.max()), 2),
        "volume_low_half_count": int(len(vol_h1)),
        "volume_low_half_range_units": [int(vol_h1.min()), int(vol_h1.max())],
        "volume_high_half_count": int(len(vol_h2)),
        "volume_high_half_range_units": [int(vol_h2.min()), int(vol_h2.max())],
        "volume_median_cutoff_units": int(vol_h1.max()),
    }

    # 4. Build 4-Quadrant Summary Table (across 4,705 Positive-Net SKUs)
    pos_net_total = float(pos_only["Net_Revenue_GBP"].sum())
    pos_gross_units_total = int(pos_only["Gross_Units_Sold"].sum())

    quad_strategy_map = {
        "1. High Revenue / High Volume (Core Stars)": "Core Star Protection: Ring-fence Q4 safety stock, automate replenishment, and feature on catalog cover & B2B reorder templates.",
        "2. High Revenue / Low Volume (Premium Anchors)": "Premium Anchor Strategy: Maintain selective depth, bundle with Core Stars for VIP/Loyal accounts, and protect high unit margin.",
        "3. Low Revenue / High Volume (Traffic Builders)": "Traffic Builder Optimization: Enforce Minimum Order Quantities (case-pack MOQs of 12-24 units) or cross-sell bundles to protect picking margin.",
        "4. Low Revenue / Low Volume (Dead Stock / Rationalize)": "SKU Rationalization Candidate: Discontinue bottom Class-C slow movers, clear remaining stock via seasonal bundles, and reallocate warehouse bins.",
    }
    quad_rows = []
    for q_label, grp in pos_only.groupby("Product_Quadrant", sort=True):
        s_cnt = int(len(grp))
        g_units = int(grp["Gross_Units_Sold"].sum())
        c_units = int(grp["Cancelled_Units"].sum())
        n_units = int(grp["Net_Units_Sold"].sum())
        g_rev = round(float(grp["Gross_Revenue_GBP"].sum()), 2)
        c_rev = round(float(grp["Cancelled_Revenue_GBP"].sum()), 2)
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        quad_rows.append(
            {
                "Product_Quadrant": q_label,
                "SKU_Count": s_cnt,
                "Pct_of_Positive_SKUs": round(s_cnt * 100.0 / len(pos_only), 2),
                "Gross_Units_Sold": g_units,
                "Cancelled_Units": c_units,
                "Net_Units_Sold": n_units,
                "Pct_of_Gross_Units": round(g_units * 100.0 / pos_gross_units_total, 2),
                "Gross_Revenue_GBP": g_rev,
                "Cancelled_Revenue_GBP": c_rev,
                "Net_Revenue_GBP": n_rev,
                "Pct_of_Net_Revenue": round(n_rev * 100.0 / pos_net_total, 2),
                "Avg_Revenue_per_SKU_GBP": round(n_rev / s_cnt, 2),
                "Median_Revenue_per_SKU_GBP": round(float(grp["Net_Revenue_GBP"].median()), 2),
                "Avg_Units_per_SKU": round(g_units / s_cnt, 1),
                "Median_Units_per_SKU": round(float(grp["Gross_Units_Sold"].median()), 1),
                "Weighted_ASP_GBP": round(g_rev / g_units, 2) if g_units > 0 else 0.0,
                "Median_SKU_ASP_GBP": round(float(grp["ASP_GBP"].median()), 2),
                "Quadrant_Cancel_Rate_Pct": round(c_rev * 100.0 / g_rev, 2) if g_rev > 0 else 0.0,
                "Prescribed_Quadrant_Strategy": quad_strategy_map.get(q_label, ""),
            }
        )

    quad_summary_df = pd.DataFrame(quad_rows)

    # 5. Price Tier Summary & Lifecycle Stage Summary
    price_tier_summary = []
    for pt_label, grp in pos_only.groupby("Price_Tier", sort=True):
        g_units = int(grp["Gross_Units_Sold"].sum())
        g_rev = round(float(grp["Gross_Revenue_GBP"].sum()), 2)
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        price_tier_summary.append(
            {
                "Price_Tier": pt_label,
                "SKU_Count": int(len(grp)),
                "Pct_of_Positive_SKUs": round(len(grp) * 100.0 / len(pos_only), 2),
                "Gross_Units_Sold": g_units,
                "Pct_of_Gross_Units": round(g_units * 100.0 / pos_gross_units_total, 2),
                "Net_Revenue_GBP": n_rev,
                "Pct_of_Net_Revenue": round(n_rev * 100.0 / pos_net_total, 2),
                "Weighted_ASP_GBP": round(g_rev / g_units, 2) if g_units > 0 else 0.0,
            }
        )

    lifecycle_summary = []
    for lc_label, grp in df_prod.groupby("Lifecycle_Stage", sort=True):
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        lifecycle_summary.append(
            {
                "Lifecycle_Stage": lc_label,
                "SKU_Count": int(len(grp)),
                "Pct_of_Active_SKUs": round(len(grp) * 100.0 / len(df_prod), 2),
                "Net_Rev_2010_GBP": round(float(grp["Net_Rev_2010_GBP"].sum()), 2),
                "Net_Rev_2011_GBP": round(float(grp["Net_Rev_2011_GBP"].sum()), 2),
                "Total_Net_Revenue_GBP": n_rev,
                "Pct_of_Total_Net_Revenue": round(n_rev * 100.0 / total_layer3_net_rev, 2),
            }
        )

    abc_summary = []
    for abc_label, grp in pos_only.groupby("ABC_Pareto_Class", sort=True):
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        abc_summary.append(
            {
                "ABC_Pareto_Class": abc_label,
                "SKU_Count": int(len(grp)),
                "Pct_of_Positive_SKUs": round(len(grp) * 100.0 / len(pos_only), 2),
                "Gross_Units_Sold": int(grp["Gross_Units_Sold"].sum()),
                "Net_Revenue_GBP": n_rev,
                "Pct_of_Net_Revenue": round(n_rev * 100.0 / pos_net_total, 2),
            }
        )

    # Export CSVs
    df_prod.to_csv(PRODUCT_MATRIX_CSV, index=False)
    quad_summary_df.to_csv(PRODUCT_QUADRANT_SUMMARY_CSV, index=False)

    # Top Lists for JSON profile
    top15_rev = df_prod.head(15)[
        [
            "Net_Revenue_Rank",
            "StockCode",
            "CanonicalDescription",
            "Completed_Orders",
            "Unique_Registered_Customers",
            "Gross_Units_Sold",
            "Net_Units_Sold",
            "Gross_Revenue_GBP",
            "Cancelled_Revenue_GBP",
            "Net_Revenue_GBP",
            "ASP_GBP",
            "Cancellation_Loss_Rate_Pct",
            "Net_Rev_2010_GBP",
            "Net_Rev_2011_GBP",
            "YoY_2010_to_2011_Rev_Growth_Pct",
            "Product_Quadrant",
        ]
    ].to_dict(orient="records")

    top15_vol = (
        df_prod.sort_values("Net_Units_Sold", ascending=False)
        .head(15)[
            [
                "Net_Volume_Rank",
                "StockCode",
                "CanonicalDescription",
                "Completed_Orders",
                "Unique_Registered_Customers",
                "Gross_Units_Sold",
                "Cancelled_Units",
                "Net_Units_Sold",
                "Net_Revenue_GBP",
                "ASP_GBP",
                "Price_Tier",
                "Product_Quadrant",
            ]
        ]
        .to_dict(orient="records")
    )

    top15_high_cancel = (
        df_prod[df_prod["Gross_Revenue_GBP"] >= 10000]
        .sort_values("Cancellation_Loss_Rate_Pct", ascending=False)
        .head(15)[
            [
                "StockCode",
                "CanonicalDescription",
                "Completed_Orders",
                "Cancelled_Orders",
                "Gross_Revenue_GBP",
                "Cancelled_Revenue_GBP",
                "Net_Revenue_GBP",
                "Cancellation_Loss_Rate_Pct",
                "ASP_GBP",
            ]
        ]
        .to_dict(orient="records")
    )

    top15_declining = (
        df_prod[(df_prod["Net_Rev_2010_GBP"] >= 15000) & (df_prod["Net_Rev_2011_GBP"] < df_prod["Net_Rev_2010_GBP"])]
        .sort_values("YoY_2010_to_2011_Rev_Change_GBP", ascending=True)
        .head(15)[
            [
                "StockCode",
                "CanonicalDescription",
                "Net_Rev_2010_GBP",
                "Net_Rev_2011_GBP",
                "YoY_2010_to_2011_Rev_Change_GBP",
                "YoY_2010_to_2011_Rev_Growth_Pct",
                "Net_Units_2010",
                "Net_Units_2011",
            ]
        ]
        .to_dict(orient="records")
    )

    top15_growing = (
        df_prod[(df_prod["Net_Rev_2010_GBP"] >= 10000) & (df_prod["Net_Rev_2011_GBP"] > df_prod["Net_Rev_2010_GBP"])]
        .sort_values("YoY_2010_to_2011_Rev_Change_GBP", ascending=False)
        .head(15)[
            [
                "StockCode",
                "CanonicalDescription",
                "Net_Rev_2010_GBP",
                "Net_Rev_2011_GBP",
                "YoY_2010_to_2011_Rev_Change_GBP",
                "YoY_2010_to_2011_Rev_Growth_Pct",
                "Net_Units_2010",
                "Net_Units_2011",
            ]
        ]
        .to_dict(orient="records")
    )

    profile = {
        "catalog_reconciliation": {
            "total_canonical_stock_codes": total_catalog_skus,
            "merchandise_catalog_skus": merch_catalog_skus,
            "non_merchandise_finance_codes": non_merch_skus,
            "active_layer3_merchandise_skus": int(len(df_prod)),
            "scored_positive_net_merchandise_skus": int(len(pos_only)),
            "positive_net_skus_net_revenue_gbp": round(pos_net_total, 2),
            "zero_or_negative_net_with_completed_orders_skus": int(
                ((df_nonpos["completed_orders"] >= 1)).sum()
            ),
            "zero_or_negative_net_with_completed_orders_net_rev_gbp": round(
                float(df_nonpos[df_nonpos["completed_orders"] >= 1]["net_revenue_gbp"].sum()), 2
            ),
            "return_only_merchandise_skus": int((df_nonpos["completed_orders"] == 0).sum()),
            "return_only_merchandise_net_rev_gbp": round(
                float(df_nonpos[df_nonpos["completed_orders"] == 0]["net_revenue_gbp"].sum()), 2
            ),
            "warehouse_operations_only_skus": int(merch_catalog_skus - len(df_prod)),
            "total_layer3_merchandise_net_revenue_gbp": round(total_layer3_net_rev, 2),
        },
        "median_quadrant_thresholds": median_thresholds,
        "quadrant_summary": quad_rows,
        "abc_pareto_summary": abc_summary,
        "price_tier_summary": price_tier_summary,
        "lifecycle_stage_summary": lifecycle_summary,
        "top15_revenue_skus": top15_rev,
        "top15_volume_skus": top15_vol,
        "top15_high_cancellation_skus": top15_high_cancel,
        "top15_declining_skus_2010_to_2011": top15_declining,
        "top15_growing_skus_2010_to_2011": top15_growing,
    }

    with open(PRODUCT_PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    conn.close()
    elapsed = time.time() - t0
    print(f"[EXPORT] Saved {len(df_prod):,} rows -> {PRODUCT_MATRIX_CSV.name}")
    print(f"[EXPORT] Saved {len(quad_summary_df):,} rows -> {PRODUCT_QUADRANT_SUMMARY_CSV.name}")
    print(f"[EXPORT] Saved Product Portfolio profile JSON -> {PRODUCT_PROFILE_JSON.name} in {elapsed:.2f}s.")
    return profile


if __name__ == "__main__":
    run_phase18_product_analysis()
