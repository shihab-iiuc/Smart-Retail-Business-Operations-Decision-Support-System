"""
feature_engineering.py — Business & Time-Series Feature Engineering Module for SROB-DSS
Phase 11: Feature Engineering

Responsibilities:
    1. Enrich the Layer 3 Business-Ready Commercial Dataset (clean_retail_transactions.csv)
       with all mandatory and high-value analytical features:
       - Revenue (Quantity * UnitPrice, plus Gross_Revenue and Cancelled_Revenue components)
       - Year (2009, 2010, 2011)
       - Month (1..12) + MonthName ('Jan'..'Dec') + YearMonth ('YYYY-MM')
       - Quarter (1..4) + QuarterLabel ('Q1'..'Q4') + YearQuarter ('YYYY-Q#')
       - Week (ISO Week of Year 1..52)
       - Day (Day of month 1..31) + InvoiceDateKey ('YYYY-MM-DD')
       - DayOfWeek (1=Monday .. 7=Sunday) + DayName ('Monday'..'Sunday') + IsWeekend
       - Hour (0..23) + TimeOfDaySlot ('Morning', 'Afternoon', 'Evening')
       - InvoiceStatus ('Completed', 'Cancelled', 'Inventory_Adjustment', 'Accounting_Adjustment')
       - CustomerType ('Registered', 'Guest', 'N/A') & CustomerLoyaltyType ('Repeat', 'One-Time', 'Guest')
    2. Save the enriched dataset and export empirical feature distributions for verification.
"""

import json
import time
import numpy as np
import pandas as pd

from config import (
    CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
    PROCESSED_DATA_DIR,
    GUEST_CUSTOMER_ID,
    GUEST_CUSTOMER_LABEL,
)

FEATURE_SUMMARY_JSON = PROCESSED_DATA_DIR / "feature_engineering_profile.json"


def engineer_business_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create all mandatory Phase 11 business and calendar features on the cleaned DataFrame.
    """
    t0 = time.time()
    df = df.copy()

    # Ensure InvoiceDate is datetime64
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    dt = df["InvoiceDate"].dt

    # 1. Revenue features (BR-08: Revenue = Quantity * UnitPrice)
    df["Revenue"] = np.round(df["Quantity"] * df["UnitPrice"], 4)
    df["Gross_Revenue"] = np.where(df["InvoiceStatus"] == "Completed", df["Revenue"], 0.0)
    df["Cancelled_Revenue"] = np.where(df["InvoiceStatus"] == "Cancelled", np.abs(df["Revenue"]), 0.0)

    # 2. Calendar Date Key (for joining with SQL / Power BI DimDate)
    df["InvoiceDateKey"] = dt.strftime("%Y-%m-%d")

    # 3. Year, Quarter, Month, Week, Day
    df["Year"] = dt.year.astype(int)
    df["Quarter"] = dt.quarter.astype(int)
    df["QuarterLabel"] = "Q" + df["Quarter"].astype(str)
    df["YearQuarter"] = df["Year"].astype(str) + "-Q" + df["Quarter"].astype(str)

    df["Month"] = dt.month.astype(int)
    df["MonthName"] = dt.strftime("%b")
    df["YearMonth"] = dt.strftime("%Y-%m")

    df["Week"] = dt.isocalendar().week.astype(int)
    df["Day"] = dt.day.astype(int)

    # 4. DayOfWeek (1 = Monday .. 7 = Sunday) & DayName
    df["DayOfWeek"] = (dt.day_of_week + 1).astype(int)
    df["DayName"] = dt.strftime("%A")
    df["IsWeekend"] = np.where(df["DayOfWeek"].isin([6, 7]), 1, 0)

    # 5. Hour (0..23) & Operational Time-of-Day Slot
    df["Hour"] = dt.hour.astype(int)
    df["TimeOfDaySlot"] = np.select(
        [
            df["Hour"] < 12,
            df["Hour"].between(12, 16),
            df["Hour"] >= 17,
        ],
        [
            "Morning (06:00-11:59)",
            "Afternoon (12:00-16:59)",
            "Evening (17:00-21:00)",
        ],
        default="Off-Hours",
    )

    # 6. InvoiceStatus (already created in Phase 10; ensure presence)
    if "InvoiceStatus" not in df.columns:
        inv_upper = df["Invoice"].astype(str).str.strip().str.upper()
        df["InvoiceStatus"] = np.where(inv_upper.str.startswith("C"), "Cancelled", "Completed")

    # 7. CustomerType & CustomerLoyaltyType (BR-09: Repeat vs One-Time vs Guest)
    # Compute distinct completed order count per registered customer (Customer_ID > 0)
    completed_reg = df[(df["InvoiceStatus"] == "Completed") & (df["Customer_ID"] > GUEST_CUSTOMER_ID)]
    cust_order_counts = completed_reg.groupby("Customer_ID")["Invoice"].nunique()
    repeat_customer_ids = set(cust_order_counts[cust_order_counts >= 2].index)
    onetime_customer_ids = set(cust_order_counts[cust_order_counts == 1].index)

    df["CustomerLoyaltyType"] = np.select(
        [
            df["Customer_ID"] == GUEST_CUSTOMER_ID,
            df["Customer_ID"].isin(repeat_customer_ids),
            df["Customer_ID"].isin(onetime_customer_ids),
        ],
        [
            GUEST_CUSTOMER_LABEL,
            "Repeat",
            "One-Time",
        ],
        default="Return-Only",
    )

    elapsed = time.time() - t0
    print(f"[FEATURES] Engineered 18 business & temporal features for {len(df):,} rows in {elapsed:.2f}s.")
    return df


def summarize_engineered_features(df: pd.DataFrame) -> dict:
    """Compute empirical distributions of all engineered features for verification and documentation."""
    by_year = (
        df.groupby("Year")
        .agg(
            Rows=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Gross_Revenue=("Gross_Revenue", lambda s: round(float(s.sum()), 2)),
            Cancelled_Revenue=("Cancelled_Revenue", lambda s: round(float(s.sum()), 2)),
            Net_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    by_quarter = (
        df.groupby("YearQuarter")
        .agg(
            Rows=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Net_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    by_dow = (
        df.groupby(["DayOfWeek", "DayName"])
        .agg(
            Rows=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Net_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .sort_values("DayOfWeek")
        .to_dict(orient="records")
    )

    by_hour = (
        df.groupby(["Hour", "TimeOfDaySlot"])
        .agg(
            Rows=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Net_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .sort_values("Hour")
        .to_dict(orient="records")
    )

    by_status = (
        df.groupby("InvoiceStatus")
        .agg(
            Rows=("Invoice", "count"),
            Unique_Invoices=("Invoice", "nunique"),
            Total_Units=("Quantity", "sum"),
            Total_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    by_cust_type = (
        df.groupby(["CustomerType", "CustomerLoyaltyType"])
        .agg(
            Rows=("Invoice", "count"),
            Unique_Customers=("Customer_ID", lambda s: int(s[s > 0].nunique())),
            Unique_Invoices=("Invoice", "nunique"),
            Gross_Revenue=("Gross_Revenue", lambda s: round(float(s.sum()), 2)),
            Cancelled_Revenue=("Cancelled_Revenue", lambda s: round(float(s.sum()), 2)),
            Net_Revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .reset_index()
        .to_dict(orient="records")
    )

    profile = {
        "total_commercial_rows": int(len(df)),
        "total_columns_after_engineering": int(len(df.columns)),
        "engineered_columns": list(df.columns),
        "by_year": by_year,
        "by_quarter": by_quarter,
        "by_day_of_week": by_dow,
        "by_hour": by_hour,
        "by_invoice_status": by_status,
        "by_customer_type": by_cust_type,
    }

    with open(FEATURE_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    print(f"[FEATURES] Saved feature distribution summary -> {FEATURE_SUMMARY_JSON.name}")
    return profile


def run_phase11_feature_engineering() -> tuple[pd.DataFrame, dict]:
    """Load Layer 3 clean retail transactions, engineer features, save back, and summarize."""
    print("=" * 80)
    print("STARTING PHASE 11 — BUSINESS & TEMPORAL FEATURE ENGINEERING")
    print("=" * 80)

    print(f"[LOAD] Reading Layer 3 commercial dataset: {CLEAN_MERCHANDISE_TRANSACTIONS_CSV}")
    df_clean = pd.read_csv(
        CLEAN_MERCHANDISE_TRANSACTIONS_CSV,
        dtype={"Invoice": str, "StockCode": str, "CanonicalStockCode": str, "Country": str},
        low_memory=False,
    )

    df_featured = engineer_business_features(df_clean)

    print(f"[EXPORT] Updating {CLEAN_MERCHANDISE_TRANSACTIONS_CSV.name} with engineered features...")
    df_featured.to_csv(CLEAN_MERCHANDISE_TRANSACTIONS_CSV, index=False)

    profile = summarize_engineered_features(df_featured)
    print("\n=== PHASE 11 FEATURE ENGINEERING SUMMARY ===")
    print(json.dumps(profile, indent=2))
    return df_featured, profile


if __name__ == "__main__":
    run_phase11_feature_engineering()
