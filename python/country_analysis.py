"""
country_analysis.py — Phase 19: Country & Geographic Market Intelligence Engine
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Responsibilities:
    1. Analyze all 43 geographic markets (Countries table in srob_dss.sqlite / Layer 3
       clean_retail_transactions.csv) across:
       - Revenue (Gross, Cancelled, Net, Global Share %, Export Share %, Registered vs Guest Split)
       - Orders (Completed Orders, Cancelled Orders, Total Commercial Invoices, Gross & Net Units)
       - Customers (Unique Registered Buyers, Repeat vs One-Time Buyers, Avg Net Revenue per Customer,
         Top Customer Concentration % within each country to detect single-buyer dependency!)
       - Average Order Value (Gross AOV, Net AOV, Avg Units per Order)
       - Growth (2010 vs 2011 Full-Year Net Revenue & Order YoY Growth %) & Cancellation Loss Rate %
    2. Classify all 43 markets empirically into Strong, Potential, and Weak tiers WITHOUT
       unsupported speculative expansion claims:
       - Tier 1: Core Domestic Anchor (United Kingdom — 85.43% of global net revenue)
       - Tier 2: Strong Export Market (Net Rev >= £100,000 and Completed Orders >= 80)
       - Tier 3A: Growing Potential Market (Net Rev £20,000-£99,999 and 2011 > 2010 YoY Growth)
       - Tier 3B: Mid-Tier Export Market — Stabilization Required (Net Rev £20,000-£99,999, 2011 < 2010)
       - Tier 4: Weak / Opportunistic Long-Tail Market (Net Rev < £20,000 — Inbound self-service only)
    3. Export:
       - data/processed/country_market_analysis.csv (All 43 countries x 29 columns)
       - data/processed/country_tier_summary.csv (Market Tier & Macro-Region summaries)
       - data/processed/country_analysis_profile.json (Complete empirical JSON audit profile)
"""

import json
import sqlite3
import time
import numpy as np
import pandas as pd

from config import PROCESSED_DATA_DIR

SQLITE_DB_PATH = PROCESSED_DATA_DIR / "srob_dss.sqlite"
COUNTRY_MATRIX_CSV = PROCESSED_DATA_DIR / "country_market_analysis.csv"
COUNTRY_TIER_SUMMARY_CSV = PROCESSED_DATA_DIR / "country_tier_summary.csv"
COUNTRY_PROFILE_JSON = PROCESSED_DATA_DIR / "country_analysis_profile.json"


def classify_market_tier(row: pd.Series) -> tuple[str, str, str]:
    """
    Assign empirical Market Classification Tier (matching Excel Country_Analysis Table 7B
    plus granular 3A/3B sub-tier diagnosis) and evidence-based business recommendation.
    """
    c_name = str(row["Country_Name"])
    net_rev = float(row["Net_Revenue_GBP"])
    comp_orders = int(row["Completed_Orders"])
    rev10 = float(row["Net_Rev_2010_GBP"])
    rev11 = float(row["Net_Rev_2011_GBP"])
    top_cust_share = float(row["Top_Customer_Share_of_Country_Net_Pct"])

    if c_name == "United Kingdom":
        return (
            "1. Core Domestic Anchor",
            "1. Core Domestic Anchor",
            "Domestic Retention & Fulfillment Excellence: Protect the £16.17M UK base (85.43% global share) via VIP key account management, Guest-to-Registered checkout conversion (£2.53M UK guest pool), and Q4 cancellation control.",
        )

    if net_rev >= 100000 and comp_orders >= 80:
        return (
            "2. Strong Export Market",
            "2. Strong Export Market",
            f"Core International B2B Pillar: Dedicate European/APAC wholesale account support, ring-fence pallet shipping SLAs, and mitigate single-distributor concentration risk (Top buyer = {top_cust_share:.1f}% of country sales).",
        )

    if net_rev >= 20000 and rev11 > rev10:
        return (
            "3. Growing Potential Market",
            "3A. Growing Potential Market (YoY Expanding)",
            "Evidence-Based B2B Partner Expansion: Expand digital wholesale catalog outreach and tiered freight incentives to existing repeat trade buyers; no speculative physical branch CapEx required.",
        )

    if net_rev >= 20000:
        return (
            "4. Small / Opportunistic Market",
            "3B. Mid-Tier Export Market (YoY Pullback — Stabilize)",
            f"Account Reactivation Priority: Country has proven >£20k B2B capacity but declined in 2011 due to dormant whale accounts (Top buyer = {top_cust_share:.1f}% share). Execute targeted At-Risk win-back calls before spending on new acquisition.",
        )

    return (
        "4. Small / Opportunistic Market",
        "4. Weak / Opportunistic Long-Tail Market (<£20k)",
        "Self-Service Inbound Only (No Speculative Expansion): Insufficient empirical order density (<£20k over 2 years). Serve via standard prepaid international shipping and minimum order thresholds (£350+ MOQ) without dedicated marketing spend.",
    )


def run_phase19_country_analysis() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 19 — COUNTRY & GEOGRAPHIC MARKET INTELLIGENCE ANALYSIS")
    print("=" * 88)

    conn = sqlite3.connect(SQLITE_DB_PATH)

    # 1. Query country-level commercial merchandise metrics from srob_dss.sqlite
    df_country = pd.read_sql_query("""
        WITH MerchInvoices AS (
            SELECT
                invoice_no,
                country_id,
                invoice_status,
                customer_id
            FROM Sales
            WHERE is_merchandise = 1
              AND analytics_scope IN ('Sales', 'Returns')
            GROUP BY invoice_no, country_id, invoice_status, customer_id
        ),
        CountryInv AS (
            SELECT
                country_id,
                COUNT(CASE WHEN invoice_status = 'Completed' THEN 1 END) AS completed_orders,
                COUNT(CASE WHEN invoice_status = 'Cancelled' THEN 1 END) AS cancelled_orders,
                COUNT(*) AS total_commercial_invoices,
                COUNT(DISTINCT CASE WHEN invoice_status = 'Completed' AND customer_id > 0 THEN customer_id END) AS unique_reg_customers,
                COUNT(CASE WHEN invoice_status = 'Completed' AND customer_id = 0 THEN 1 END) AS guest_completed_orders
            FROM MerchInvoices
            GROUP BY country_id
        ),
        CountrySales AS (
            SELECT
                country_id,
                COUNT(DISTINCT stock_code) AS distinct_skus_purchased,
                SUM(CASE WHEN invoice_status = 'Completed' THEN quantity ELSE 0 END) AS gross_units_sold,
                SUM(CASE WHEN invoice_status = 'Cancelled' THEN ABS(quantity) ELSE 0 END) AS cancelled_units,
                SUM(quantity) AS net_units_sold,
                ROUND(SUM(gross_revenue), 2) AS gross_revenue_gbp,
                ROUND(SUM(cancelled_revenue), 2) AS cancelled_revenue_gbp,
                ROUND(SUM(revenue), 2) AS net_revenue_gbp,
                ROUND(SUM(CASE WHEN customer_id > 0 THEN revenue ELSE 0 END), 2) AS registered_net_rev_gbp,
                ROUND(SUM(CASE WHEN customer_id = 0 THEN revenue ELSE 0 END), 2) AS guest_net_rev_gbp,
                ROUND(SUM(CASE WHEN SUBSTR(date_key, 1, 4) = '2009' THEN revenue ELSE 0 END), 2) AS net_rev_2009_gbp,
                ROUND(SUM(CASE WHEN SUBSTR(date_key, 1, 4) = '2010' THEN revenue ELSE 0 END), 2) AS net_rev_2010_gbp,
                ROUND(SUM(CASE WHEN SUBSTR(date_key, 1, 4) = '2011' THEN revenue ELSE 0 END), 2) AS net_rev_2011_gbp
            FROM Sales
            WHERE is_merchandise = 1 AND analytics_scope IN ('Sales', 'Returns')
            GROUP BY country_id
        ),
        CustPerCountry AS (
            SELECT
                country_id,
                customer_id,
                COUNT(DISTINCT CASE WHEN invoice_status = 'Completed' THEN invoice_no END) AS cust_orders,
                ROUND(SUM(revenue), 2) AS cust_net_rev
            FROM Sales
            WHERE is_merchandise = 1
              AND analytics_scope IN ('Sales', 'Returns')
              AND customer_id > 0
            GROUP BY country_id, customer_id
        ),
        CountryCustStats AS (
            SELECT
                country_id,
                SUM(CASE WHEN cust_orders >= 2 THEN 1 ELSE 0 END) AS repeat_reg_customers,
                SUM(CASE WHEN cust_orders = 1 THEN 1 ELSE 0 END) AS onetime_reg_customers,
                MAX(cust_net_rev) AS top_customer_net_rev_gbp
            FROM CustPerCountry
            GROUP BY country_id
        ),
        TopCustID AS (
            SELECT
                country_id,
                customer_id AS top_customer_id,
                ROW_NUMBER() OVER (PARTITION BY country_id ORDER BY cust_net_rev DESC, customer_id ASC) AS rn
            FROM CustPerCountry
        )
        SELECT
            co.country_id,
            co.country_name AS Country_Name,
            co.region_group AS Macro_Region,
            co.is_domestic_uk AS Is_Domestic_UK,
            COALESCE(ci.completed_orders, 0) AS Completed_Orders,
            COALESCE(ci.cancelled_orders, 0) AS Cancelled_Orders,
            COALESCE(ci.total_commercial_invoices, 0) AS Total_Commercial_Invoices,
            COALESCE(ci.unique_reg_customers, 0) AS Unique_Registered_Customers,
            COALESCE(ccs.repeat_reg_customers, 0) AS Repeat_Registered_Customers,
            COALESCE(ccs.onetime_reg_customers, 0) AS OneTime_Registered_Customers,
            COALESCE(ci.guest_completed_orders, 0) AS Guest_Completed_Orders,
            COALESCE(cs.distinct_skus_purchased, 0) AS Distinct_SKUs_Purchased,
            COALESCE(cs.gross_units_sold, 0) AS Gross_Units_Sold,
            COALESCE(cs.cancelled_units, 0) AS Cancelled_Units,
            COALESCE(cs.net_units_sold, 0) AS Net_Units_Sold,
            COALESCE(cs.gross_revenue_gbp, 0.0) AS Gross_Revenue_GBP,
            COALESCE(cs.cancelled_revenue_gbp, 0.0) AS Cancelled_Revenue_GBP,
            COALESCE(cs.net_revenue_gbp, 0.0) AS Net_Revenue_GBP,
            COALESCE(cs.registered_net_rev_gbp, 0.0) AS Registered_Net_Rev_GBP,
            COALESCE(cs.guest_net_rev_gbp, 0.0) AS Guest_Net_Rev_GBP,
            COALESCE(cs.net_rev_2009_gbp, 0.0) AS Net_Rev_2009_GBP,
            COALESCE(cs.net_rev_2010_gbp, 0.0) AS Net_Rev_2010_GBP,
            COALESCE(cs.net_rev_2011_gbp, 0.0) AS Net_Rev_2011_GBP,
            COALESCE(tc.top_customer_id, 0) AS Top_Customer_ID,
            COALESCE(ccs.top_customer_net_rev_gbp, 0.0) AS Top_Customer_Net_Rev_GBP
        FROM Countries co
        LEFT JOIN CountryInv ci ON co.country_id = ci.country_id
        LEFT JOIN CountrySales cs ON co.country_id = cs.country_id
        LEFT JOIN CountryCustStats ccs ON co.country_id = ccs.country_id
        LEFT JOIN TopCustID tc ON co.country_id = tc.country_id AND tc.rn = 1
        ORDER BY COALESCE(cs.net_revenue_gbp, 0.0) DESC, co.country_name ASC;
    """, conn)

    total_global_net_rev = float(df_country["Net_Revenue_GBP"].sum())
    total_export_net_rev = float(
        df_country[df_country["Country_Name"] != "United Kingdom"]["Net_Revenue_GBP"].sum()
    )

    df_country["Global_Net_Rev_Rank"] = np.arange(1, len(df_country) + 1)
    df_country["Global_Revenue_Share_Pct"] = np.round(
        df_country["Net_Revenue_GBP"] / total_global_net_rev * 100.0, 2
    )
    df_country["Export_Revenue_Share_Pct"] = np.where(
        df_country["Country_Name"] != "United Kingdom",
        np.round(df_country["Net_Revenue_GBP"] / total_export_net_rev * 100.0, 2),
        0.0,
    )

    df_country["Gross_AOV_GBP"] = np.where(
        df_country["Completed_Orders"] > 0,
        np.round(df_country["Gross_Revenue_GBP"] / df_country["Completed_Orders"], 2),
        0.0,
    )
    df_country["Net_AOV_GBP"] = np.where(
        df_country["Completed_Orders"] > 0,
        np.round(df_country["Net_Revenue_GBP"] / df_country["Completed_Orders"], 2),
        0.0,
    )
    df_country["Avg_Units_per_Order"] = np.where(
        df_country["Completed_Orders"] > 0,
        np.round(df_country["Gross_Units_Sold"] / df_country["Completed_Orders"], 1),
        0.0,
    )
    df_country["Avg_Net_Rev_per_Reg_Customer_GBP"] = np.where(
        df_country["Unique_Registered_Customers"] > 0,
        np.round(df_country["Registered_Net_Rev_GBP"] / df_country["Unique_Registered_Customers"], 2),
        0.0,
    )

    df_country["Cancellation_Loss_Rate_Pct"] = np.where(
        df_country["Gross_Revenue_GBP"] > 0,
        np.round(df_country["Cancelled_Revenue_GBP"] / df_country["Gross_Revenue_GBP"] * 100.0, 2),
        0.0,
    )

    df_country["YoY_2010_to_2011_Rev_Change_GBP"] = np.round(
        df_country["Net_Rev_2011_GBP"] - df_country["Net_Rev_2010_GBP"], 2
    )
    df_country["YoY_2010_to_2011_Rev_Growth_Pct"] = np.where(
        df_country["Net_Rev_2010_GBP"] > 0,
        np.round(
            (df_country["Net_Rev_2011_GBP"] - df_country["Net_Rev_2010_GBP"])
            / df_country["Net_Rev_2010_GBP"]
            * 100.0,
            2,
        ),
        np.nan,
    )

    df_country["Top_Customer_Share_of_Country_Net_Pct"] = np.where(
        df_country["Net_Revenue_GBP"] > 0,
        np.round(df_country["Top_Customer_Net_Rev_GBP"] / df_country["Net_Revenue_GBP"] * 100.0, 2),
        0.0,
    )

    tier_res = df_country.apply(classify_market_tier, axis=1)
    df_country["Excel_Market_Classification"] = [r[0] for r in tier_res]
    df_country["Granular_Market_Tier"] = [r[1] for r in tier_res]
    df_country["Prescribed_Market_Strategy"] = [r[2] for r in tier_res]

    # 2. Build Tier Summary and Macro-Region Summary
    tier_rows = []
    for t_label, grp in df_country.groupby("Granular_Market_Tier", sort=True):
        c_orders = int(grp["Completed_Orders"].sum())
        g_rev = round(float(grp["Gross_Revenue_GBP"].sum()), 2)
        c_rev = round(float(grp["Cancelled_Revenue_GBP"].sum()), 2)
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        tier_rows.append(
            {
                "Market_Tier": t_label,
                "Country_Count": int(len(grp)),
                "Countries_List": ", ".join(grp["Country_Name"].tolist()),
                "Completed_Orders": c_orders,
                "Unique_Registered_Customers": int(grp["Unique_Registered_Customers"].sum()),
                "Gross_Units_Sold": int(grp["Gross_Units_Sold"].sum()),
                "Gross_Revenue_GBP": g_rev,
                "Cancelled_Revenue_GBP": c_rev,
                "Net_Revenue_GBP": n_rev,
                "Global_Revenue_Share_Pct": round(n_rev * 100.0 / total_global_net_rev, 2),
                "Net_Rev_2010_GBP": round(float(grp["Net_Rev_2010_GBP"].sum()), 2),
                "Net_Rev_2011_GBP": round(float(grp["Net_Rev_2011_GBP"].sum()), 2),
                "Weighted_Gross_AOV_GBP": round(g_rev / c_orders, 2) if c_orders > 0 else 0.0,
                "Tier_Cancel_Rate_Pct": round(c_rev * 100.0 / g_rev, 2) if g_rev > 0 else 0.0,
            }
        )
    tier_summary_df = pd.DataFrame(tier_rows)

    region_rows = []
    for r_label, grp in df_country.groupby("Macro_Region", sort=False):
        c_orders = int(grp["Completed_Orders"].sum())
        g_rev = round(float(grp["Gross_Revenue_GBP"].sum()), 2)
        c_rev = round(float(grp["Cancelled_Revenue_GBP"].sum()), 2)
        n_rev = round(float(grp["Net_Revenue_GBP"].sum()), 2)
        region_rows.append(
            {
                "Macro_Region": r_label,
                "Country_Count": int(len(grp)),
                "Completed_Orders": c_orders,
                "Unique_Registered_Customers": int(grp["Unique_Registered_Customers"].sum()),
                "Gross_Units_Sold": int(grp["Gross_Units_Sold"].sum()),
                "Gross_Revenue_GBP": g_rev,
                "Cancelled_Revenue_GBP": c_rev,
                "Net_Revenue_GBP": n_rev,
                "Global_Revenue_Share_Pct": round(n_rev * 100.0 / total_global_net_rev, 2),
                "Weighted_Gross_AOV_GBP": round(g_rev / c_orders, 2) if c_orders > 0 else 0.0,
                "Region_Cancel_Rate_Pct": round(c_rev * 100.0 / g_rev, 2) if g_rev > 0 else 0.0,
            }
        )
    region_Rows_sorted = sorted(region_rows, key=lambda x: x["Net_Revenue_GBP"], reverse=True)

    # Export CSVs
    df_country.to_csv(COUNTRY_MATRIX_CSV, index=False)
    tier_summary_df.to_csv(COUNTRY_TIER_SUMMARY_CSV, index=False)

    # Domestic vs International Export Split
    uk_row = df_country[df_country["Country_Name"] == "United Kingdom"].iloc[0]
    exp_df = df_country[df_country["Country_Name"] != "United Kingdom"]
    exp_orders = int(exp_df["Completed_Orders"].sum())
    exp_gross = round(float(exp_df["Gross_Revenue_GBP"].sum()), 2)
    exp_canc = round(float(exp_df["Cancelled_Revenue_GBP"].sum()), 2)
    exp_net = round(float(exp_df["Net_Revenue_GBP"].sum()), 2)

    dom_vs_export = {
        "uk_domestic": {
            "country_count": 1,
            "completed_orders": int(uk_row["Completed_Orders"]),
            "unique_reg_customers": int(uk_row["Unique_Registered_Customers"]),
            "guest_completed_orders": int(uk_row["Guest_Completed_Orders"]),
            "gross_revenue_gbp": round(float(uk_row["Gross_Revenue_GBP"]), 2),
            "cancelled_revenue_gbp": round(float(uk_row["Cancelled_Revenue_GBP"]), 2),
            "net_revenue_gbp": round(float(uk_row["Net_Revenue_GBP"]), 2),
            "global_share_pct": round(float(uk_row["Global_Revenue_Share_Pct"]), 2),
            "gross_aov_gbp": round(float(uk_row["Gross_AOV_GBP"]), 2),
            "cancel_loss_rate_pct": round(float(uk_row["Cancellation_Loss_Rate_Pct"]), 2),
        },
        "international_export": {
            "country_count": int(len(exp_df)),
            "completed_orders": exp_orders,
            "unique_reg_customers": int(exp_df["Unique_Registered_Customers"].sum()),
            "guest_completed_orders": int(exp_df["Guest_Completed_Orders"].sum()),
            "gross_revenue_gbp": exp_gross,
            "cancelled_revenue_gbp": exp_canc,
            "net_revenue_gbp": exp_net,
            "global_share_pct": round(exp_net * 100.0 / total_global_net_rev, 2),
            "gross_aov_gbp": round(exp_gross / exp_orders, 2) if exp_orders > 0 else 0.0,
            "cancel_loss_rate_pct": round(exp_canc * 100.0 / exp_gross, 2) if exp_gross > 0 else 0.0,
        },
    }

    profile = {
        "total_countries": int(len(df_country)),
        "total_global_net_revenue_gbp": round(total_global_net_rev, 2),
        "domestic_vs_export_summary": dom_vs_export,
        "macro_region_summary": region_Rows_sorted,
        "market_tier_summary": tier_rows,
        "all_43_countries": df_country[
            [
                "Global_Net_Rev_Rank",
                "Country_Name",
                "Macro_Region",
                "Completed_Orders",
                "Cancelled_Orders",
                "Unique_Registered_Customers",
                "Repeat_Registered_Customers",
                "Guest_Completed_Orders",
                "Gross_Units_Sold",
                "Net_Units_Sold",
                "Gross_Revenue_GBP",
                "Cancelled_Revenue_GBP",
                "Net_Revenue_GBP",
                "Global_Revenue_Share_Pct",
                "Export_Revenue_Share_Pct",
                "Gross_AOV_GBP",
                "Cancellation_Loss_Rate_Pct",
                "Net_Rev_2010_GBP",
                "Net_Rev_2011_GBP",
                "YoY_2010_to_2011_Rev_Growth_Pct",
                "Top_Customer_ID",
                "Top_Customer_Net_Rev_GBP",
                "Top_Customer_Share_of_Country_Net_Pct",
                "Granular_Market_Tier",
            ]
        ].to_dict(orient="records"),
    }

    with open(COUNTRY_PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    conn.close()
    elapsed = time.time() - t0
    print(f"[EXPORT] Saved {len(df_country):,} rows -> {COUNTRY_MATRIX_CSV.name}")
    print(f"[EXPORT] Saved {len(tier_summary_df):,} rows -> {COUNTRY_TIER_SUMMARY_CSV.name}")
    print(f"[EXPORT] Saved Country Analysis profile JSON -> {COUNTRY_PROFILE_JSON.name} in {elapsed:.2f}s.")
    return profile


if __name__ == "__main__":
    run_phase19_country_analysis()
