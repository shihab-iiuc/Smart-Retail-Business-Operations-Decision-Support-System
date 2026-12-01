"""
customer_segmentation.py — Phase 17: Customer RFM (Recency, Frequency, Monetary) Analysis & Segmentation
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Responsibilities:
    1. Load Layer 3 Commercial Merchandise dataset (clean_retail_transactions.csv) and SQLite database
       (srob_dss.sqlite) to perform an end-to-end Customer & RFM Segmentation Analysis.
    2. Enforce Business Rule BR-05 (Two-Tier Guest Strategy):
       - Strictly exclude Guest orders (Customer_ID = 0) from individual customer RFM scoring so that
         2,922 guest orders (£2,568,806.36 Net Revenue) do not merge into a single fake "Super-VIP".
    3. Reconcile all 5,875 Layer 3 Registered Customers:
       - 5,832 Active Positive-Net Registered Buyers (Completed_Orders >= 1 and Monetary_Net_GBP > 0)
         -> Scored 1..5 via deterministic SQL-equivalent NTILE(5) quantiles and segmented into:
            1. VIP
            2. Loyal
            3. At Risk
            4. New
            5. Potential Loyal
            6. Lost
       - 20 Net-Zero/Negative Buyers (Completed_Orders >= 1 and Monetary_Net_GBP <= 0 due to returns)
       - 23 Return-Only Accounts (Completed_Orders == 0, Cancelled_Orders >= 1 from pre-Dec-2009 sales)
    4. Export:
       - data/processed/customer_rfm_segments.csv (Full 5,875 customer-level RFM master table)
       - data/processed/rfm_segment_summary.csv (Segment-level KPI & action matrix)
       - data/processed/rfm_analysis_profile.json (Complete empirical metrics, quintile boundaries,
         top VIPs, at-risk watchlist, and cohort retention verification)
"""

import json
import time
import numpy as np
import pandas as pd

from config import (
    CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
    PROCESSED_DATA_DIR,
    GUEST_CUSTOMER_ID,
)

CUSTOMER_RFM_CSV = PROCESSED_DATA_DIR / "customer_rfm_segments.csv"
RFM_SUMMARY_CSV = PROCESSED_DATA_DIR / "rfm_segment_summary.csv"
RFM_PROFILE_JSON = PROCESSED_DATA_DIR / "rfm_analysis_profile.json"

REFERENCE_DATE = pd.Timestamp("2011-12-10")


def sql_ntile(n_rows: int, k: int = 5) -> np.ndarray:
    """
    Replicate standard SQL NTILE(k) bucket assignment deterministically.
    In standard SQL (MySQL / PostgreSQL / SQLite / SQL Server):
      - If n_rows is not evenly divisible by k, the first (n_rows % k) buckets
        receive (n_rows // k + 1) rows, and the remaining buckets receive (n_rows // k) rows.
    """
    base_size = n_rows // k
    remainder = n_rows % k
    buckets = []
    for bucket_idx in range(1, k + 1):
        size = base_size + (1 if bucket_idx <= remainder else 0)
        buckets.append(np.full(size, bucket_idx, dtype=int))
    return np.concatenate(buckets)


def assign_rfm_segment(row: pd.Series) -> tuple[str, str, str]:
    """
    Assign 6-tier RFM Segment label, sort key, and prescribed CRM action based on R, F, M quintile scores.
    Evaluated in strict hierarchical order matching sql/customer_analysis.sql (Q15):
      1. VIP:             R >= 4 AND F >= 4 AND M >= 4
      2. Loyal:           R >= 3 AND F >= 3 AND M >= 3 (and not VIP)
      3. At Risk:         R <= 2 AND (F >= 4 OR M >= 4)
      4. New:             R >= 4 AND F == 1
      5. Potential Loyal: R >= 3 AND (F >= 2 OR M >= 2)
      6. Lost:            All remaining scored customers (low recency & low-to-mid frequency/monetary)
    """
    r = int(row["R_Score"])
    f = int(row["F_Score"])
    m = int(row["M_Score"])

    if r >= 4 and f >= 4 and m >= 4:
        return (
            "1. VIP",
            "VIP",
            "VIP Retention Campaign: Dedicated B2B account manager, priority Q4 stock allocation, early catalog preview & net-30 credit terms.",
        )
    if r >= 3 and f >= 3 and m >= 3:
        return (
            "2. Loyal",
            "Loyal",
            "Loyal Upsell & Cross-Sell Campaign: Tiered volume rebate thresholds & complementary SKU bundles (Regency / Jumbo Bag / Heart T-Light sets) to graduate to VIP.",
        )
    if r <= 2 and (f >= 4 or m >= 4):
        return (
            "3. At Risk",
            "At Risk",
            "Urgent At-Risk Re-Engagement Campaign: Direct account manager call + personalized restocking voucher within 14 days to prevent permanent churn.",
        )
    if r >= 4 and f == 1:
        return (
            "4. New",
            "New",
            "New Buyer Onboarding Campaign: Automated 30-day 2nd-order incentive voucher & top-seller starter catalog to cross the 2-order loyalty threshold.",
        )
    if r >= 3 and (f >= 2 or m >= 2):
        return (
            "5. Potential Loyal",
            "Potential Loyal",
            "Potential Loyal Frequency Nurture: Reorder reminders at 45-day cycle + free-shipping basket threshold incentive to build habitual ordering.",
        )
    return (
        "6. Lost",
        "Lost",
        "Low-Cost Digital Win-Back Campaign: Automated seasonal email catalog blast only; suppress expensive print catalogs and manual sales calls.",
    )


def run_phase17_customer_rfm_analysis() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 17 — CUSTOMER RFM (RECENCY, FREQUENCY, MONETARY) ANALYSIS")
    print("=" * 88)

    # 1. Load Layer 3 Commercial Merchandise dataset
    df = pd.read_csv(
        CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
        dtype={"Invoice": str, "StockCode": str, "CanonicalStockCode": str, "Country": str},
        low_memory=False,
    )
    print(f"[LOAD] Loaded {len(df):,} Layer 3 commercial merchandise rows.")

    # Ensure date key string YYYY-MM-DD exists
    if "InvoiceDateKey" not in df.columns:
        df["InvoiceDateKey"] = pd.to_datetime(df["InvoiceDate"]).dt.strftime("%Y-%m-%d")

    # Separate Guest vs Registered transactions
    df_guest = df[df["Customer_ID"] == GUEST_CUSTOMER_ID]
    df_reg = df[df["Customer_ID"] > GUEST_CUSTOMER_ID].copy()

    guest_summary = {
        "customer_id": 0,
        "customer_type": "Guest",
        "total_rows": int(len(df_guest)),
        "completed_orders": int(df_guest[df_guest["InvoiceStatus"] == "Completed"]["Invoice"].nunique()),
        "cancelled_orders": int(df_guest[df_guest["InvoiceStatus"] == "Cancelled"]["Invoice"].nunique()),
        "gross_revenue_gbp": round(float(df_guest["Gross_Revenue"].sum()), 2),
        "cancelled_revenue_gbp": round(float(df_guest["Cancelled_Revenue"].sum()), 2),
        "net_revenue_gbp": round(float(df_guest["Revenue"].sum()), 2),
        "share_of_total_company_net_rev_pct": round(
            float(df_guest["Revenue"].sum() / df["Revenue"].sum() * 100.0), 2
        ),
    }

    # 2. Aggregate customer-level metrics across all 5,875 Registered Customers in Layer 3
    # First aggregate to invoice level per customer to match SQL mv_invoice_merch precision
    inv_reg = (
        df_reg.groupby(["Customer_ID", "Invoice", "InvoiceStatus", "InvoiceDateKey", "Country"], as_index=False)
        .agg(
            inv_lines=("StockCode", "count"),
            inv_unique_skus=("CanonicalStockCode", "nunique"),
            inv_quantity=("Quantity", "sum"),
            inv_gross_rev=("Gross_Revenue", "sum"),
            inv_canc_rev=("Cancelled_Revenue", "sum"),
            inv_net_rev=("Revenue", "sum"),
        )
    )
    inv_reg["inv_gross_rev"] = inv_reg["inv_gross_rev"].round(2)
    inv_reg["inv_canc_rev"] = inv_reg["inv_canc_rev"].round(2)
    inv_reg["inv_net_rev"] = inv_reg["inv_net_rev"].round(2)

    # Primary country per customer (most frequent transaction country)
    cust_country = (
        df_reg.groupby(["Customer_ID", "Country"])["Invoice"]
        .count()
        .reset_index()
        .sort_values(["Customer_ID", "Invoice", "Country"], ascending=[True, False, True])
        .drop_duplicates("Customer_ID")
        .set_index("Customer_ID")["Country"]
    )

    # Distinct SKUs purchased across lifetime per customer
    cust_skus = (
        df_reg[df_reg["InvoiceStatus"] == "Completed"]
        .groupby("Customer_ID")["CanonicalStockCode"]
        .nunique()
    )

    # Aggregate invoice metrics by Customer_ID
    comp_inv = inv_reg[inv_reg["InvoiceStatus"] == "Completed"]
    canc_inv = inv_reg[inv_reg["InvoiceStatus"] == "Cancelled"]

    comp_agg = comp_inv.groupby("Customer_ID").agg(
        Completed_Orders=("Invoice", "count"),
        First_Order_Date=("InvoiceDateKey", "min"),
        Last_Order_Date=("InvoiceDateKey", "max"),
        Gross_Units_Purchased=("inv_quantity", "sum"),
    )

    canc_agg = canc_inv.groupby("Customer_ID").agg(
        Cancelled_Orders=("Invoice", "count"),
        Cancelled_Units=("inv_quantity", lambda s: int(np.abs(s).sum())),
    )

    tot_agg = inv_reg.groupby("Customer_ID").agg(
        Total_Invoices=("Invoice", "count"),
        Total_Line_Items=("inv_lines", "sum"),
        Net_Units=("inv_quantity", "sum"),
        Monetary_Gross_GBP=("inv_gross_rev", lambda s: round(float(s.sum()), 2)),
        Monetary_Cancelled_GBP=("inv_canc_rev", lambda s: round(float(s.sum()), 2)),
        Monetary_Net_GBP=("inv_net_rev", lambda s: round(float(s.sum()), 2)),
    )

    cust_df = tot_agg.join(comp_agg, how="left").join(canc_agg, how="left").reset_index()
    cust_df["Country"] = cust_df["Customer_ID"].map(cust_country)
    cust_df["Distinct_SKUs_Bought"] = cust_df["Customer_ID"].map(cust_skus).fillna(0).astype(int)

    cust_df["Completed_Orders"] = cust_df["Completed_Orders"].fillna(0).astype(int)
    cust_df["Cancelled_Orders"] = cust_df["Cancelled_Orders"].fillna(0).astype(int)
    cust_df["Gross_Units_Purchased"] = cust_df["Gross_Units_Purchased"].fillna(0).astype(int)
    cust_df["Cancelled_Units"] = cust_df["Cancelled_Units"].fillna(0).astype(int)

    # Frequency = Completed_Orders
    cust_df["Frequency_Orders"] = cust_df["Completed_Orders"]

    # Recency_Days relative to 2011-12-10
    cust_df["Recency_Days"] = np.where(
        cust_df["Last_Order_Date"].notna(),
        (REFERENCE_DATE - pd.to_datetime(cust_df["Last_Order_Date"])).dt.days,
        np.nan,
    )

    # Customer Tenure (Days from First_Order_Date to 2011-12-10) and Active Lifespan (First to Last order)
    cust_df["Tenure_Days"] = np.where(
        cust_df["First_Order_Date"].notna(),
        (REFERENCE_DATE - pd.to_datetime(cust_df["First_Order_Date"])).dt.days,
        np.nan,
    )
    cust_df["Active_Span_Days"] = np.where(
        cust_df["First_Order_Date"].notna() & cust_df["Last_Order_Date"].notna(),
        (pd.to_datetime(cust_df["Last_Order_Date"]) - pd.to_datetime(cust_df["First_Order_Date"])).dt.days,
        0,
    )
    cust_df["Avg_Interpurchase_Days"] = np.where(
        cust_df["Frequency_Orders"] > 1,
        np.round(cust_df["Active_Span_Days"] / (cust_df["Frequency_Orders"] - 1), 1),
        np.nan,
    )

    # Customer AOV (Gross and Net) and Cancellation Rate %
    cust_df["Customer_Gross_AOV_GBP"] = np.where(
        cust_df["Frequency_Orders"] > 0,
        np.round(cust_df["Monetary_Gross_GBP"] / cust_df["Frequency_Orders"], 2),
        0.0,
    )
    cust_df["Customer_Net_AOV_GBP"] = np.where(
        cust_df["Frequency_Orders"] > 0,
        np.round(cust_df["Monetary_Net_GBP"] / cust_df["Frequency_Orders"], 2),
        0.0,
    )
    cust_df["Customer_Cancel_Rate_Pct"] = np.where(
        cust_df["Monetary_Gross_GBP"] > 0,
        np.round(cust_df["Monetary_Cancelled_GBP"] / cust_df["Monetary_Gross_GBP"] * 100.0, 2),
        100.0,
    )

    # CustomerLoyaltyType (Repeat vs One-Time vs Return-Only)
    cust_df["CustomerLoyaltyType"] = np.select(
        [
            cust_df["Frequency_Orders"] >= 2,
            cust_df["Frequency_Orders"] == 1,
        ],
        [
            "Repeat",
            "One-Time",
        ],
        default="Return-Only",
    )

    # 3. Separate the 5,832 Active Positive-Net Buyers for NTILE(5) RFM Scoring
    mask_positive = (cust_df["Frequency_Orders"] >= 1) & (cust_df["Monetary_Net_GBP"] > 0)
    scored_df = cust_df[mask_positive].copy()
    unscored_df = cust_df[~mask_positive].copy()

    n_scored = len(scored_df)
    print(f"[RFM] Scoring {n_scored:,} active positive-net registered buyers via SQL-equivalent NTILE(5)...")
    print(f"[RFM] Unscored non-positive/return-only registered accounts tracked separately: {len(unscored_df):,}")

    # R_Score: NTILE(5) OVER (ORDER BY recency_days DESC, customer_id ASC)
    scored_df = scored_df.sort_values(
        by=["Recency_Days", "Customer_ID"], ascending=[False, True]
    ).reset_index(drop=True)
    scored_df["R_Score"] = sql_ntile(n_scored, 5)

    # F_Score: NTILE(5) OVER (ORDER BY frequency_orders ASC, monetary_net_gbp ASC, customer_id ASC)
    scored_df = scored_df.sort_values(
        by=["Frequency_Orders", "Monetary_Net_GBP", "Customer_ID"], ascending=[True, True, True]
    ).reset_index(drop=True)
    scored_df["F_Score"] = sql_ntile(n_scored, 5)

    # M_Score: NTILE(5) OVER (ORDER BY monetary_net_gbp ASC, frequency_orders ASC, customer_id ASC)
    scored_df = scored_df.sort_values(
        by=["Monetary_Net_GBP", "Frequency_Orders", "Customer_ID"], ascending=[True, True, True]
    ).reset_index(drop=True)
    scored_df["M_Score"] = sql_ntile(n_scored, 5)

    scored_df["RFM_Cell_Code"] = (
        scored_df["R_Score"].astype(str)
        + scored_df["F_Score"].astype(str)
        + scored_df["M_Score"].astype(str)
    )
    scored_df["RFM_Total_Score"] = scored_df["R_Score"] + scored_df["F_Score"] + scored_df["M_Score"]

    seg_results = scored_df.apply(assign_rfm_segment, axis=1)
    scored_df["RFM_Segment"] = [r[0] for r in seg_results]
    scored_df["RFM_Segment_Clean"] = [r[1] for r in seg_results]
    scored_df["Prescribed_Business_Action"] = [r[2] for r in seg_results]
    scored_df["RFM_Eligibility_Status"] = "Scored_Positive_Net_Buyer"

    # Handle unscored 43 accounts (20 Net-Zero/Negative after returns + 23 Return-Only)
    unscored_df["R_Score"] = 0
    unscored_df["F_Score"] = 0
    unscored_df["M_Score"] = 0
    unscored_df["RFM_Cell_Code"] = "000"
    unscored_df["RFM_Total_Score"] = 0
    unscored_df["RFM_Segment"] = np.where(
        unscored_df["Frequency_Orders"] == 0,
        "7. Return-Only (Pre-Window Origin)",
        "8. Net-Negative / Full-Return Buyer",
    )
    unscored_df["RFM_Segment_Clean"] = np.where(
        unscored_df["Frequency_Orders"] == 0,
        "Return-Only",
        "Net-Negative / Full-Return",
    )
    unscored_df["Prescribed_Business_Action"] = (
        "Audit Return Reason & Quality Dispute: Exclude from promotional marketing until credit balance is resolved."
    )
    unscored_df["RFM_Eligibility_Status"] = np.where(
        unscored_df["Frequency_Orders"] == 0,
        "Excluded_Return_Only_No_Completed_Order",
        "Excluded_Net_Spend_Zero_Or_Negative",
    )

    # Combine back all 5,875 registered customers sorted by Monetary_Net_GBP DESC
    full_cust_df = (
        pd.concat([scored_df, unscored_df], ignore_index=True)
        .sort_values(by=["Monetary_Net_GBP", "Customer_ID"], ascending=[False, True])
        .reset_index(drop=True)
    )
    full_cust_df["Net_Revenue_Rank"] = np.arange(1, len(full_cust_df) + 1)
    full_cust_df["Recency_Days"] = full_cust_df["Recency_Days"].fillna(-1).astype(int)
    full_cust_df["Tenure_Days"] = full_cust_df["Tenure_Days"].fillna(-1).astype(int)

    # 4. Extract Quintile Boundaries (1..5) for R, F, and M to document exact empirical thresholds
    quintile_boundaries = {"Recency_Days": [], "Frequency_Orders": [], "Monetary_Net_GBP": []}
    for score_val in range(1, 6):
        sub_r = scored_df[scored_df["R_Score"] == score_val]["Recency_Days"]
        quintile_boundaries["Recency_Days"].append(
            {
                "score": score_val,
                "customer_count": int(len(sub_r)),
                "min_days": int(sub_r.min()),
                "max_days": int(sub_r.max()),
                "mean_days": round(float(sub_r.mean()), 1),
                "median_days": round(float(sub_r.median()), 1),
            }
        )
        sub_f = scored_df[scored_df["F_Score"] == score_val]["Frequency_Orders"]
        quintile_boundaries["Frequency_Orders"].append(
            {
                "score": score_val,
                "customer_count": int(len(sub_f)),
                "min_orders": int(sub_f.min()),
                "max_orders": int(sub_f.max()),
                "mean_orders": round(float(sub_f.mean()), 2),
                "median_orders": round(float(sub_f.median()), 1),
            }
        )
        sub_m = scored_df[scored_df["M_Score"] == score_val]["Monetary_Net_GBP"]
        quintile_boundaries["Monetary_Net_GBP"].append(
            {
                "score": score_val,
                "customer_count": int(len(sub_m)),
                "min_gbp": round(float(sub_m.min()), 2),
                "max_gbp": round(float(sub_m.max()), 2),
                "mean_gbp": round(float(sub_m.mean()), 2),
                "median_gbp": round(float(sub_m.median()), 2),
            }
        )

    # 5. Build Segment Summary Table for the 6 Core RFM Segments (5,832 scored customers)
    total_scored_net_rev = float(scored_df["Monetary_Net_GBP"].sum())
    total_scored_gross_rev = float(scored_df["Monetary_Gross_GBP"].sum())
    total_scored_orders = int(scored_df["Frequency_Orders"].sum())

    seg_summary_rows = []
    for seg_label, grp in scored_df.groupby("RFM_Segment", sort=True):
        c_cnt = int(len(grp))
        g_orders = int(grp["Frequency_Orders"].sum())
        g_gross = round(float(grp["Monetary_Gross_GBP"].sum()), 2)
        g_canc = round(float(grp["Monetary_Cancelled_GBP"].sum()), 2)
        g_net = round(float(grp["Monetary_Net_GBP"].sum()), 2)
        seg_summary_rows.append(
            {
                "RFM_Segment": seg_label,
                "RFM_Segment_Name": grp["RFM_Segment_Clean"].iloc[0],
                "Customer_Count": c_cnt,
                "Pct_of_Scored_Customers": round(c_cnt * 100.0 / n_scored, 2),
                "Completed_Orders": g_orders,
                "Pct_of_Scored_Orders": round(g_orders * 100.0 / total_scored_orders, 2),
                "Avg_Recency_Days": round(float(grp["Recency_Days"].mean()), 1),
                "Median_Recency_Days": round(float(grp["Recency_Days"].median()), 1),
                "Avg_Frequency_Orders": round(float(grp["Frequency_Orders"].mean()), 2),
                "Median_Frequency_Orders": round(float(grp["Frequency_Orders"].median()), 1),
                "Avg_Monetary_Net_GBP": round(float(grp["Monetary_Net_GBP"].mean()), 2),
                "Median_Monetary_Net_GBP": round(float(grp["Monetary_Net_GBP"].median()), 2),
                "Segment_Gross_Revenue_GBP": g_gross,
                "Segment_Cancelled_Revenue_GBP": g_canc,
                "Segment_Net_Revenue_GBP": g_net,
                "Pct_of_Scored_Net_Revenue": round(g_net * 100.0 / total_scored_net_rev, 2),
                "Pct_of_Total_Company_Net_Revenue": round(
                    g_net * 100.0 / float(df["Revenue"].sum()), 2
                ),
                "Segment_Gross_AOV_GBP": round(g_gross / g_orders, 2) if g_orders > 0 else 0.0,
                "Segment_Cancel_Rate_Pct": round(g_canc * 100.0 / g_gross, 2) if g_gross > 0 else 0.0,
                "Avg_R_Score": round(float(grp["R_Score"].mean()), 2),
                "Avg_F_Score": round(float(grp["F_Score"].mean()), 2),
                "Avg_M_Score": round(float(grp["M_Score"].mean()), 2),
                "Avg_RFM_Total_Score": round(float(grp["RFM_Total_Score"].mean()), 2),
                "Prescribed_Business_Action": grp["Prescribed_Business_Action"].iloc[0],
            }
        )

    seg_summary_df = pd.DataFrame(seg_summary_rows)

    # Export CSVs
    full_cust_df.to_csv(CUSTOMER_RFM_CSV, index=False)
    seg_summary_df.to_csv(RFM_SUMMARY_CSV, index=False)

    # 6. Top 20 VIPs and High-Value At-Risk Watchlist
    top20_vips = (
        scored_df[scored_df["RFM_Segment_Clean"] == "VIP"]
        .sort_values("Monetary_Net_GBP", ascending=False)
        .head(20)[
            [
                "Customer_ID",
                "Country",
                "Frequency_Orders",
                "Cancelled_Orders",
                "First_Order_Date",
                "Last_Order_Date",
                "Recency_Days",
                "Monetary_Gross_GBP",
                "Monetary_Cancelled_GBP",
                "Monetary_Net_GBP",
                "Customer_Gross_AOV_GBP",
                "R_Score",
                "F_Score",
                "M_Score",
                "RFM_Cell_Code",
                "RFM_Total_Score",
            ]
        ]
        .to_dict(orient="records")
    )

    at_risk_watchlist = (
        scored_df[
            (scored_df["RFM_Segment_Clean"] == "At Risk")
            & (scored_df["Frequency_Orders"] >= 5)
            & (scored_df["Monetary_Net_GBP"] >= 10000)
        ]
        .sort_values("Monetary_Net_GBP", ascending=False)
        .head(20)[
            [
                "Customer_ID",
                "Country",
                "Frequency_Orders",
                "First_Order_Date",
                "Last_Order_Date",
                "Recency_Days",
                "Monetary_Gross_GBP",
                "Monetary_Cancelled_GBP",
                "Monetary_Net_GBP",
                "Customer_Gross_AOV_GBP",
                "R_Score",
                "F_Score",
                "M_Score",
                "RFM_Cell_Code",
            ]
        ]
        .to_dict(orient="records")
    )

    # Pareto / Concentration metrics among 5,832 positive-net buyers
    sorted_net = scored_df.sort_values("Monetary_Net_GBP", ascending=False)
    top_1pct_n = max(1, int(round(n_scored * 0.01)))
    top_5pct_n = max(1, int(round(n_scored * 0.05)))
    top_10pct_n = max(1, int(round(n_scored * 0.10)))
    top_20pct_n = max(1, int(round(n_scored * 0.20)))

    pareto_metrics = {
        "top_1pct_customers": top_1pct_n,
        "top_1pct_net_rev_gbp": round(float(sorted_net.head(top_1pct_n)["Monetary_Net_GBP"].sum()), 2),
        "top_1pct_share_of_reg_net_pct": round(
            float(sorted_net.head(top_1pct_n)["Monetary_Net_GBP"].sum() * 100.0 / total_scored_net_rev), 2
        ),
        "top_5pct_customers": top_5pct_n,
        "top_5pct_net_rev_gbp": round(float(sorted_net.head(top_5pct_n)["Monetary_Net_GBP"].sum()), 2),
        "top_5pct_share_of_reg_net_pct": round(
            float(sorted_net.head(top_5pct_n)["Monetary_Net_GBP"].sum() * 100.0 / total_scored_net_rev), 2
        ),
        "top_10pct_customers": top_10pct_n,
        "top_10pct_net_rev_gbp": round(float(sorted_net.head(top_10pct_n)["Monetary_Net_GBP"].sum()), 2),
        "top_10pct_share_of_reg_net_pct": round(
            float(sorted_net.head(top_10pct_n)["Monetary_Net_GBP"].sum() * 100.0 / total_scored_net_rev), 2
        ),
        "top_20pct_customers": top_20pct_n,
        "top_20pct_net_rev_gbp": round(float(sorted_net.head(top_20pct_n)["Monetary_Net_GBP"].sum()), 2),
        "top_20pct_share_of_reg_net_pct": round(
            float(sorted_net.head(top_20pct_n)["Monetary_Net_GBP"].sum() * 100.0 / total_scored_net_rev), 2
        ),
    }

    profile = {
        "reference_date": "2011-12-10",
        "total_layer3_registered_customers": int(len(full_cust_df)),
        "scored_positive_net_customers": n_scored,
        "excluded_net_zero_or_negative_buyers": int((unscored_df["Frequency_Orders"] >= 1).sum()),
        "excluded_net_zero_or_negative_net_rev_gbp": round(
            float(unscored_df[unscored_df["Frequency_Orders"] >= 1]["Monetary_Net_GBP"].sum()), 2
        ),
        "excluded_return_only_customers": int((unscored_df["Frequency_Orders"] == 0).sum()),
        "excluded_return_only_net_rev_gbp": round(
            float(unscored_df[unscored_df["Frequency_Orders"] == 0]["Monetary_Net_GBP"].sum()), 2
        ),
        "total_scored_net_revenue_gbp": round(total_scored_net_rev, 2),
        "total_registered_net_revenue_gbp": round(float(full_cust_df["Monetary_Net_GBP"].sum()), 2),
        "guest_pool_summary": guest_summary,
        "quintile_boundaries": quintile_boundaries,
        "rfm_segment_summary": seg_summary_rows,
        "pareto_concentration": pareto_metrics,
        "top20_vip_customers": top20_vips,
        "high_value_at_risk_watchlist": at_risk_watchlist,
    }

    with open(RFM_PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    elapsed = time.time() - t0
    print(f"[EXPORT] Saved {len(full_cust_df):,} rows -> {CUSTOMER_RFM_CSV.name}")
    print(f"[EXPORT] Saved {len(seg_summary_df):,} rows -> {RFM_SUMMARY_CSV.name}")
    print(f"[EXPORT] Saved RFM profile JSON -> {RFM_PROFILE_JSON.name} in {elapsed:.2f}s.")
    return profile


if __name__ == "__main__":
    run_phase17_customer_rfm_analysis()
