"""
business_alerts.py — Phase 23: Automated Rule-Based Business Alert System
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Responsibilities:
    1. Scan the cleaned and aggregated analytical datasets:
       - kpi_monthly_series.csv (25 monthly KPI snapshots)
       - country_market_analysis.csv (43 geographic markets)
       - product_performance_matrix.csv (4,738 active commercial merchandise SKUs)
       - customer_rfm_segments.csv (5,875 Layer 3 registered customers)
    2. Evaluate 8 deterministic, rule-based business alert detectors across 4 domains:
       - Sales_Alert        (Monthly MoM Revenue Drops > 15% & Strong Export Market YoY Drops > 20%)
       - Product_Alert      (Major SKU YoY Revenue Drops >= £15,000 & Dead-Stock Catalog Bloat)
       - Customer_Alert     (High-Value VIP/Loyal Dormancy > 90 Days & Single-Buyer Country Risk > 85%)
       - Cancellation_Alert (Monthly Return Spikes > 5%, Whale Order Cancellations >= £50k,
                             & Chronic Defect SKUs >= 16% Cancel Rate across >= 10 Cancelled Orders)
    3. Export:
       - data/processed/business_alerts.csv with exact required columns:
         [Alert_ID, Alert_Type, Date, Entity, Metric, Current_Value, Previous_Value,
          Change_Percentage, Severity, Recommended_Action]
       - data/processed/business_alerts_summary.json (Audit summary by Alert_Type and Severity)
"""

import json
import time
import numpy as np
import pandas as pd

from config import PROCESSED_DATA_DIR

MONTHLY_KPI_CSV = PROCESSED_DATA_DIR / "kpi_monthly_series.csv"
COUNTRY_CSV = PROCESSED_DATA_DIR / "country_market_analysis.csv"
PRODUCT_CSV = PROCESSED_DATA_DIR / "product_performance_matrix.csv"
CUSTOMER_CSV = PROCESSED_DATA_DIR / "customer_rfm_segments.csv"

ALERTS_CSV = PROCESSED_DATA_DIR / "business_alerts.csv"
ALERTS_JSON = PROCESSED_DATA_DIR / "business_alerts_summary.json"

REQUIRED_ALERT_COLUMNS = [
    "Alert_ID",
    "Alert_Type",
    "Date",
    "Entity",
    "Metric",
    "Current_Value",
    "Previous_Value",
    "Change_Percentage",
    "Severity",
    "Recommended_Action",
]


def generate_business_alerts() -> tuple[pd.DataFrame, dict]:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 23 — AUTOMATED RULE-BASED BUSINESS ALERT SYSTEM")
    print("=" * 88)

    df_month = pd.read_csv(MONTHLY_KPI_CSV)
    df_country = pd.read_csv(COUNTRY_CSV)
    df_prod = pd.read_csv(PRODUCT_CSV, dtype={"StockCode": str})
    df_cust = pd.read_csv(CUSTOMER_CSV)

    alerts = []

    # ==========================================================================
    # 1. SALES ALERTS (Monthly Full-Month MoM Drops > 15% & Export Market YoY Drops > 20%)
    # ==========================================================================
    sal_idx = 1
    # Rule SAL-R1: Full operating months (excluding partial 9-day 2011-12) with MoM Net Rev drop <= -15.0%
    df_month_full = df_month[df_month["year_month"] != "2011-12"].copy()
    for row in df_month_full.itertuples(index=False):
        mom_pct = float(row.mom_net_growth_pct) if pd.notna(row.mom_net_growth_pct) else 0.0
        prev_val = float(row.prev_month_net_rev_gbp) if pd.notna(row.prev_month_net_rev_gbp) else 0.0
        curr_val = float(row.net_revenue_gbp)
        if prev_val > 0 and mom_pct <= -15.0:
            sev = "High" if mom_pct <= -25.0 else "Medium"
            alerts.append(
                {
                    "Alert_ID": f"ALT-SAL-{sal_idx:03d}",
                    "Alert_Type": "Sales_Alert",
                    "Date": f"{row.year_month}-28",
                    "Entity": f"Company Monthly Sales ({row.year_month})",
                    "Metric": "MoM_Net_Revenue_GBP",
                    "Current_Value": round(curr_val, 2),
                    "Previous_Value": round(prev_val, 2),
                    "Change_Percentage": round(mom_pct, 2),
                    "Severity": sev,
                    "Recommended_Action": (
                        f"Deploy B2B off-peak restocking promotion & volume rebate campaign to cushion {row.year_month} seasonal contraction ({mom_pct:.2f}% MoM)."
                    ),
                }
            )
            sal_idx += 1

    # Rule SAL-R2: Established Export Markets (2010 Net Rev >= £20,000) with YoY Revenue Drop <= -20.0%
    exp_drops = df_country[
        (df_country["Country_Name"] != "United Kingdom")
        & (df_country["Net_Rev_2010_GBP"] >= 20000)
        & (df_country["YoY_2010_to_2011_Rev_Growth_Pct"] <= -20.0)
    ].sort_values("YoY_2010_to_2011_Rev_Growth_Pct", ascending=True)

    for row in exp_drops.itertuples(index=False):
        yoy_pct = float(row.YoY_2010_to_2011_Rev_Growth_Pct)
        sev = "Critical" if yoy_pct <= -50.0 else "High"
        alerts.append(
            {
                "Alert_ID": f"ALT-SAL-{sal_idx:03d}",
                "Alert_Type": "Sales_Alert",
                "Date": "2011-12-10",
                "Entity": f"Country: {row.Country_Name} (Top Buyer #{int(row.Top_Customer_ID)})",
                "Metric": "YoY_Country_Net_Revenue_GBP",
                "Current_Value": round(float(row.Net_Rev_2011_GBP), 2),
                "Previous_Value": round(float(row.Net_Rev_2010_GBP), 2),
                "Change_Percentage": round(yoy_pct, 2),
                "Severity": sev,
                "Recommended_Action": (
                    f"Urgent Export Account Review in {row.Country_Name}: Top buyer #{int(row.Top_Customer_ID)} represents {row.Top_Customer_Share_of_Country_Net_Pct:.1f}% of country sales. Execute B2B distributor win-back call."
                ),
            }
        )
        sal_idx += 1

    # ==========================================================================
    # 2. PRODUCT ALERTS (Major Flagship SKU YoY Drop >= £15,000 & Dead Stock Bloat)
    # ==========================================================================
    prd_idx = 1
    # Rule PRD-R1: Major SKUs (2010 Net Rev >= £15,000) with YoY drop <= -£15,000
    prod_drops = df_prod[
        (df_prod["Net_Rev_2010_GBP"] >= 15000)
        & (df_prod["YoY_2010_to_2011_Rev_Change_GBP"] <= -15000)
    ].sort_values("YoY_2010_to_2011_Rev_Change_GBP", ascending=True)

    for row in prod_drops.itertuples(index=False):
        drop_gbp = float(row.YoY_2010_to_2011_Rev_Change_GBP)
        yoy_pct = float(row.YoY_2010_to_2011_Rev_Growth_Pct)
        if abs(drop_gbp) >= 35000:
            sev = "Critical"
        elif abs(drop_gbp) >= 20000:
            sev = "High"
        else:
            sev = "Medium"

        alerts.append(
            {
                "Alert_ID": f"ALT-PRD-{prd_idx:03d}",
                "Alert_Type": "Product_Alert",
                "Date": "2011-12-10",
                "Entity": f"SKU {row.StockCode}: {row.CanonicalDescription}",
                "Metric": "YoY_SKU_Net_Revenue_GBP",
                "Current_Value": round(float(row.Net_Rev_2011_GBP), 2),
                "Previous_Value": round(float(row.Net_Rev_2010_GBP), 2),
                "Change_Percentage": round(yoy_pct, 2),
                "Severity": sev,
                "Recommended_Action": (
                    "Purge discontinued SKU from active ERP catalog & liquidate remaining inventory."
                    if float(row.Net_Rev_2011_GBP) <= 0
                    else f"Bundle {row.StockCode} with surging 2011 co-purchase companions (Q23 Market Basket) or cut safety stock by 40%."
                ),
            }
        )
        prd_idx += 1

    # Rule PRD-R2: Catalog Dead-Stock Concentration Alert (Q4 Dead Stock = 1,954 SKUs)
    q4_skus = df_prod[
        df_prod["Product_Quadrant"] == "4. Low Revenue / Low Volume (Dead Stock / Rationalize)"
    ]
    pos_skus = df_prod[df_prod["Revenue_Median_Half"] > 0]
    q4_rev_share = round(float(q4_skus["Net_Revenue_GBP"].sum() / pos_skus["Net_Revenue_GBP"].sum() * 100.0), 2)
    q4_sku_share = round(len(q4_skus) * 100.0 / len(pos_skus), 2)

    alerts.append(
        {
            "Alert_ID": f"ALT-PRD-{prd_idx:03d}",
            "Alert_Type": "Product_Alert",
            "Date": "2011-12-10",
            "Entity": f"Catalog Quadrant 4: Dead Stock Pool ({len(q4_skus):,} SKUs)",
            "Metric": "Quadrant_Revenue_Share_vs_Catalog_Footprint_Pct",
            "Current_Value": q4_rev_share,
            "Previous_Value": q4_sku_share,
            "Change_Percentage": round(q4_rev_share - q4_sku_share, 2),
            "Severity": "High",
            "Recommended_Action": (
                f"Freeze reorders on bottom 1,500 Class-C Dead Stock SKUs ({q4_sku_share}% of SKUs generating only {q4_rev_share}% of revenue) and reallocate warehouse bins to Q1 Core Stars."
            ),
        }
    )

    # ==========================================================================
    # 3. CUSTOMER ALERTS (High-Value Dormancy > 90 Days & Single-Buyer Country Risk)
    # ==========================================================================
    cus_idx = 1
    # Rule CUS-R1: High-Value Registered Buyers (Net Spend >= £15,000, Orders >= 5, Recency > 90d)
    dormant_vips = df_cust[
        (df_cust["Monetary_Net_GBP"] >= 15000)
        & (df_cust["Frequency_Orders"] >= 5)
        & (df_cust["Recency_Days"] > 90)
    ].sort_values("Monetary_Net_GBP", ascending=False)

    sla_recency_threshold = 90.0
    for row in dormant_vips.itertuples(index=False):
        rec_days = float(row.Recency_Days)
        net_spend = float(row.Monetary_Net_GBP)
        over_sla_pct = round((rec_days - sla_recency_threshold) * 100.0 / sla_recency_threshold, 2)
        sev = "Critical" if net_spend >= 30000 else "High"
        alerts.append(
            {
                "Alert_ID": f"ALT-CUS-{cus_idx:03d}",
                "Alert_Type": "Customer_Alert",
                "Date": "2011-12-10",
                "Entity": f"Customer #{int(row.Customer_ID)} ({row.Country}, £{net_spend:,.2f} Net, {int(row.Frequency_Orders)} Orders)",
                "Metric": "Customer_Inactive_Recency_Days_vs_90d_SLA",
                "Current_Value": rec_days,
                "Previous_Value": sla_recency_threshold,
                "Change_Percentage": over_sla_pct,
                "Severity": sev,
                "Recommended_Action": (
                    f"Urgent Key Account Win-Back Call to Customer #{int(row.Customer_ID)} (inactive {int(rec_days)}d, last order {row.Last_Order_Date}): audit return history (£{row.Monetary_Cancelled_GBP:,.2f} cancelled) and offer 10% restocking credit."
                ),
            }
        )
        cus_idx += 1

    # Rule CUS-R2: Single-Buyer Country Concentration Risk (> 85% in Strong Export Markets >= £100k)
    conc_markets = df_country[
        (df_country["Net_Revenue_GBP"] >= 100000)
        & (df_country["Top_Customer_Share_of_Country_Net_Pct"] >= 85.0)
    ].sort_values("Top_Customer_Share_of_Country_Net_Pct", ascending=False)

    max_safe_concentration = 25.0
    for row in conc_markets.itertuples(index=False):
        share_pct = float(row.Top_Customer_Share_of_Country_Net_Pct)
        dev_pct = round((share_pct - max_safe_concentration) * 100.0 / max_safe_concentration, 2)
        sev = "High" if share_pct >= 90.0 else "Medium"
        alerts.append(
            {
                "Alert_ID": f"ALT-CUS-{cus_idx:03d}",
                "Alert_Type": "Customer_Alert",
                "Date": "2011-12-10",
                "Entity": f"Export Distributor Concentration: {row.Country_Name} (Customer #{int(row.Top_Customer_ID)})",
                "Metric": "Top_Customer_Share_of_Country_Net_Rev_Pct",
                "Current_Value": share_pct,
                "Previous_Value": max_safe_concentration,
                "Change_Percentage": dev_pct,
                "Severity": sev,
                "Recommended_Action": (
                    f"Mitigate single-distributor dependency in {row.Country_Name} (Customer #{int(row.Top_Customer_ID)} drives {share_pct:.2f}% of country revenue): lock in multi-year B2B supply contract and onboard 5+ secondary trade accounts."
                ),
            }
        )
        cus_idx += 1

    # ==========================================================================
    # 4. CANCELLATION ALERTS (Monthly Spikes > 5%, Whale Orders >= £50k, Defect SKUs >= 16%)
    # ==========================================================================
    can_idx = 1
    baseline_cancel_rate = 3.65

    # Rule CAN-R1: Monthly Revenue Cancellation Rate Spike > 5.00%
    month_canc_spikes = df_month[df_month["revenue_cancellation_rate_pct"] > 5.00].sort_values(
        "revenue_cancellation_rate_pct", ascending=False
    )
    for row in month_canc_spikes.itertuples(index=False):
        c_rate = float(row.revenue_cancellation_rate_pct)
        dev_pct = round((c_rate - baseline_cancel_rate) * 100.0 / baseline_cancel_rate, 2)
        sev = "Critical" if c_rate >= 10.0 else "Medium"
        alerts.append(
            {
                "Alert_ID": f"ALT-CAN-{can_idx:03d}",
                "Alert_Type": "Cancellation_Alert",
                "Date": f"{row.year_month}-28" if row.year_month != "2011-12" else "2011-12-09",
                "Entity": f"Monthly Cancellation Spike ({row.year_month}: £{row.cancelled_revenue_gbp:,.2f} Cancelled)",
                "Metric": "Monthly_Revenue_Cancellation_Rate_Pct",
                "Current_Value": c_rate,
                "Previous_Value": baseline_cancel_rate,
                "Change_Percentage": dev_pct,
                "Severity": sev,
                "Recommended_Action": (
                    f"Investigate {row.year_month} return spike ({c_rate:.2f}% vs 3.65% baseline, £{row.cancelled_revenue_gbp:,.2f} lost across {int(row.cancelled_orders)} credit invoices) and enforce pre-dispatch verification on orders > £5,000."
                ),
            }
        )
        can_idx += 1

    # Rule CAN-R2: B2B Whale Single-Order Cancellation Anomalies (Cancelled Revenue >= £50,000)
    whale_skus = df_prod[df_prod["Cancelled_Revenue_GBP"] >= 50000].sort_values(
        "Cancelled_Revenue_GBP", ascending=False
    )
    for row in whale_skus.itertuples(index=False):
        c_pct = float(row.Cancellation_Loss_Rate_Pct)
        dev_pct = round((c_pct - baseline_cancel_rate) * 100.0 / baseline_cancel_rate, 2)
        alerts.append(
            {
                "Alert_ID": f"ALT-CAN-{can_idx:03d}",
                "Alert_Type": "Cancellation_Alert",
                "Date": "2011-12-10",
                "Entity": f"Whale Order Cancel SKU {row.StockCode}: {row.CanonicalDescription} (£{row.Cancelled_Revenue_GBP:,.2f})",
                "Metric": "SKU_Cancellation_Loss_Rate_Pct",
                "Current_Value": c_pct,
                "Previous_Value": baseline_cancel_rate,
                "Change_Percentage": dev_pct,
                "Severity": "Critical",
                "Recommended_Action": (
                    f"Implement mandatory 24h ERP B2B order verification hold before invoicing single lines > £5,000 (SKU {row.StockCode} lost £{row.Cancelled_Revenue_GBP:,.2f} / {c_pct:.2f}% to whale cancellation)."
                ),
            }
        )
        can_idx += 1

    # Rule CAN-R3: Chronic Multi-Order Product Defect / Breakage SKUs
    # (Gross Revenue >= £10,000, Cancelled Orders >= 10, Cancellation Rate >= 16.0%, excluding whale SKUs above)
    defect_skus = df_prod[
        (df_prod["Gross_Revenue_GBP"] >= 10000)
        & (df_prod["Cancelled_Orders"] >= 10)
        & (df_prod["Cancellation_Loss_Rate_Pct"] >= 16.0)
        & (df_prod["Cancelled_Revenue_GBP"] < 50000)
    ].sort_values("Cancellation_Loss_Rate_Pct", ascending=False)

    for row in defect_skus.itertuples(index=False):
        c_pct = float(row.Cancellation_Loss_Rate_Pct)
        dev_pct = round((c_pct - baseline_cancel_rate) * 100.0 / baseline_cancel_rate, 2)
        if c_pct >= 28.0:
            sev = "Critical"
        elif c_pct >= 20.0 or int(row.Cancelled_Orders) >= 50:
            sev = "High"
        elif c_pct >= 16.5:
            sev = "Medium"
        else:
            sev = "Low"

        alerts.append(
            {
                "Alert_ID": f"ALT-CAN-{can_idx:03d}",
                "Alert_Type": "Cancellation_Alert",
                "Date": "2011-12-10",
                "Entity": f"Chronic Defect SKU {row.StockCode}: {row.CanonicalDescription} ({int(row.Cancelled_Orders)} Cancels)",
                "Metric": "SKU_Cancellation_Loss_Rate_Pct",
                "Current_Value": c_pct,
                "Previous_Value": baseline_cancel_rate,
                "Change_Percentage": dev_pct,
                "Severity": sev,
                "Recommended_Action": (
                    f"Quarantine SKU {row.StockCode} ({c_pct:.2f}% return rate across {int(row.Cancelled_Orders)} cancelled orders, £{row.Cancelled_Revenue_GBP:,.2f} lost): run supplier QA defect audit and upgrade fragile transit packaging."
                ),
            }
        )
        can_idx += 1

    df_alerts = pd.DataFrame(alerts)[REQUIRED_ALERT_COLUMNS]
    df_alerts.to_csv(ALERTS_CSV, index=False)

    by_type = df_alerts.groupby("Alert_Type")["Alert_ID"].count().to_dict()
    by_sev = df_alerts.groupby("Severity")["Alert_ID"].count().to_dict()

    summary = {
        "total_alerts_generated": int(len(df_alerts)),
        "schema_columns": REQUIRED_ALERT_COLUMNS,
        "by_alert_type": by_type,
        "by_severity": by_sev,
        "alerts": alerts,
    }

    with open(ALERTS_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    elapsed = time.time() - t0
    print(f"[ALERTS] Generated {len(df_alerts):,} empirical business alerts in {elapsed:.2f}s.")
    print(f"[ALERTS] Breakdown by Type: {by_type}")
    print(f"[ALERTS] Breakdown by Severity: {by_sev}")
    print(f"[EXPORT] Saved -> {ALERTS_CSV.name}")
    print(f"[EXPORT] Saved -> {ALERTS_JSON.name}")
    return df_alerts, summary


if __name__ == "__main__":
    generate_business_alerts()
