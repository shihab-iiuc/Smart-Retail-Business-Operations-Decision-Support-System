"""
build_powerbi_star_schema.py — Phase 20: Power BI Star Schema Builder & Referential Integrity Verifier
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)

Responsibilities:
    1. Build the 5 production-ready Star Schema tables for Power BI Desktop (VertiPaq engine optimized):
       - DimDate.csv      (739 continuous calendar days: 2009-12-01 to 2011-12-09, with integer DateKeySort)
       - DimCountry.csv   (43 countries enriched with Phase 19 Market Tiers, AOV, YoY Growth & Top Buyer Share)
       - DimCustomer.csv  (5,944 rows: 5,942 Registered IDs + ID=0 Guest + ID=-1 Internal Surrogate,
                           enriched with Phase 17 RFM Scores, 6 RFM Segments & CRM Actions)
       - DimProduct.csv   (5,131 canonical StockCodes enriched with Phase 18 4-Quadrant Matrix,
                           ABC Pareto Class, Price Tier, ASP, YoY Lifecycle Stage & QA Actions)
       - FactSales.csv    (1,033,036 deduplicated transaction lines containing 1,021,254 Layer 3
                           Commercial Merchandise rows + 6,014 Layer 2 Operations rows + 5,768 Layer 2
                           Finance rows, with slim surrogate/foreign keys for maximum VertiPaq compression)
    2. Verify 100% Referential Integrity (0 orphan foreign keys across all 4 dimension joins:
       FactSales[DateKey]    -> DimDate[DateKey]
       FactSales[CustomerID] -> DimCustomer[CustomerID]
       FactSales[StockCode]  -> DimProduct[StockCode]
       FactSales[CountryID]  -> DimCountry[CountryID])
    3. Export Power BI Model Metadata & Schema Audit Profile to data/processed/powerbi_star_schema_profile.json.
"""

import json
import sqlite3
import time
import numpy as np
import pandas as pd

from config import BASE_DIR, PROCESSED_DATA_DIR

SQLITE_DB_PATH = PROCESSED_DATA_DIR / "srob_dss.sqlite"
PBI_DIR = BASE_DIR / "powerbi"
STAR_SCHEMA_DIR = PBI_DIR / "star_schema"
STAR_SCHEMA_DIR.mkdir(parents=True, exist_ok=True)

PROFILE_JSON = PROCESSED_DATA_DIR / "powerbi_star_schema_profile.json"


def build_powerbi_star_schema() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 20 — POWER BI STAR SCHEMA DATA MODEL BUILDER & VERIFIER")
    print("=" * 88)

    conn = sqlite3.connect(SQLITE_DB_PATH)

    # ==========================================================================
    # 1. BUILD DimDate (739 Rows: 2009-12-01 to 2011-12-09)
    # ==========================================================================
    print("[STAR-SCHEMA] Building DimDate...")
    dim_date = pd.read_sql_query("SELECT * FROM Date ORDER BY date_key ASC", conn)
    dim_date = dim_date.rename(
        columns={
            "date_key": "DateKey",
            "year": "Year",
            "quarter": "Quarter",
            "quarter_label": "QuarterLabel",
            "year_quarter": "YearQuarter",
            "month": "MonthNumber",
            "month_name": "MonthShort",
            "year_month": "YearMonth",
            "week_of_year": "WeekOfYear",
            "day_of_month": "DayOfMonth",
            "day_of_week": "DayOfWeekNumber",
            "day_name": "DayName",
            "is_weekend": "IsWeekend",
        }
    )
    dt_series = pd.to_datetime(dim_date["DateKey"])
    dim_date["Date"] = dim_date["DateKey"]
    dim_date["DateKeyInt"] = dt_series.dt.strftime("%Y%m%d").astype(int)
    dim_date["MonthNameFull"] = dt_series.dt.strftime("%B")
    dim_date["YearMonthSort"] = (dim_date["Year"] * 100 + dim_date["MonthNumber"]).astype(int)
    dim_date["YearQuarterSort"] = (dim_date["Year"] * 10 + dim_date["Quarter"]).astype(int)
    dim_date["DayNameShort"] = dt_series.dt.strftime("%a")
    dim_date["IsHolidaySeasonQ4"] = np.where(dim_date["Quarter"] == 4, 1, 0)

    # ==========================================================================
    # 2. BUILD DimCountry (43 Rows Enriched with Phase 19 Intelligence)
    # ==========================================================================
    print("[STAR-SCHEMA] Building DimCountry...")
    dim_country_base = pd.read_sql_query("SELECT * FROM Countries ORDER BY country_id ASC", conn)
    country_phase19 = pd.read_csv(PROCESSED_DATA_DIR / "country_market_analysis.csv")

    dim_country = dim_country_base.merge(
        country_phase19[
            [
                "country_id",
                "Global_Net_Rev_Rank",
                "Completed_Orders",
                "Cancelled_Orders",
                "Unique_Registered_Customers",
                "Repeat_Registered_Customers",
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
                "Top_Customer_Share_of_Country_Net_Pct",
                "Excel_Market_Classification",
                "Granular_Market_Tier",
                "Prescribed_Market_Strategy",
            ]
        ],
        on="country_id",
        how="left",
    ).rename(
        columns={
            "country_id": "CountryID",
            "country_name": "CountryName",
            "region_group": "MacroRegion",
            "is_domestic_uk": "IsDomesticUK",
        }
    )

    # ==========================================================================
    # 3. BUILD DimCustomer (5,944 Rows Enriched with Phase 17 RFM Intelligence)
    # ==========================================================================
    print("[STAR-SCHEMA] Building DimCustomer...")
    dim_cust_base = pd.read_sql_query("SELECT * FROM Customers ORDER BY customer_id ASC", conn)
    cust_phase17 = pd.read_csv(PROCESSED_DATA_DIR / "customer_rfm_segments.csv")

    dim_customer = dim_cust_base.merge(
        cust_phase17[
            [
                "Customer_ID",
                "Recency_Days",
                "Frequency_Orders",
                "Cancelled_Orders",
                "Monetary_Gross_GBP",
                "Monetary_Cancelled_GBP",
                "Monetary_Net_GBP",
                "Customer_Gross_AOV_GBP",
                "Customer_Cancel_Rate_Pct",
                "Distinct_SKUs_Bought",
                "Tenure_Days",
                "Avg_Interpurchase_Days",
                "R_Score",
                "F_Score",
                "M_Score",
                "RFM_Cell_Code",
                "RFM_Total_Score",
                "RFM_Segment",
                "RFM_Segment_Clean",
                "RFM_Eligibility_Status",
                "Prescribed_Business_Action",
                "Net_Revenue_Rank",
            ]
        ],
        left_on="customer_id",
        right_on="Customer_ID",
        how="left",
    ).drop(columns=["Customer_ID"])

    dim_customer = dim_customer.rename(
        columns={
            "customer_id": "CustomerID",
            "customer_type": "CustomerType",
            "customer_loyalty_type": "CustomerLoyaltyType",
            "primary_country_id": "PrimaryCountryID",
            "first_purchase_date": "FirstOrderDate",
            "last_purchase_date": "LastOrderDate",
            "total_completed_orders": "TotalCompletedOrders",
            "total_gross_revenue": "TotalGrossRevenueGBP",
            "total_cancelled_revenue": "TotalCancelledRevenueGBP",
            "total_net_revenue": "TotalNetRevenueGBP",
        }
    )

    # Fill surrogate/non-commercial customer defaults cleanly
    dim_customer["RFM_Segment"] = np.where(
        dim_customer["CustomerID"] == 0,
        "0. Guest Checkout Pool (BR-05)",
        np.where(
            dim_customer["CustomerID"] == -1,
            "9. Internal Operations / Finance Adjustment",
            dim_customer["RFM_Segment"].fillna("9. Non-Merchandise Only Account"),
        ),
    )
    dim_customer["RFM_Segment_Clean"] = np.where(
        dim_customer["CustomerID"] == 0,
        "Guest Pool",
        np.where(
            dim_customer["CustomerID"] == -1,
            "Internal Adjustment",
            dim_customer["RFM_Segment_Clean"].fillna("Non-Merchandise Only"),
        ),
    )
    dim_customer["R_Score"] = dim_customer["R_Score"].fillna(0).astype(int)
    dim_customer["F_Score"] = dim_customer["F_Score"].fillna(0).astype(int)
    dim_customer["M_Score"] = dim_customer["M_Score"].fillna(0).astype(int)
    dim_customer["RFM_Total_Score"] = dim_customer["RFM_Total_Score"].fillna(0).astype(int)
    dim_customer["Recency_Days"] = dim_customer["Recency_Days"].fillna(-1).astype(int)
    dim_customer["Frequency_Orders"] = dim_customer["Frequency_Orders"].fillna(0).astype(int)

    # ==========================================================================
    # 4. BUILD DimProduct (5,131 Rows Enriched with Phase 18 Matrix Intelligence)
    # ==========================================================================
    print("[STAR-SCHEMA] Building DimProduct...")
    dim_prod_base = pd.read_sql_query("SELECT * FROM Products ORDER BY stock_code ASC", conn)
    prod_phase18 = pd.read_csv(
        PROCESSED_DATA_DIR / "product_performance_matrix.csv", dtype={"StockCode": str}
    )

    dim_product = dim_prod_base.merge(
        prod_phase18[
            [
                "StockCode",
                "Net_Revenue_Rank",
                "Net_Volume_Rank",
                "Completed_Orders",
                "Cancelled_Orders",
                "Unique_Registered_Customers",
                "Gross_Units_Sold",
                "Cancelled_Units",
                "Net_Units_Sold",
                "Gross_Revenue_GBP",
                "Cancelled_Revenue_GBP",
                "Net_Revenue_GBP",
                "ASP_GBP",
                "Price_Tier",
                "Cancellation_Loss_Rate_Pct",
                "Unit_Return_Rate_Pct",
                "Net_Rev_2010_GBP",
                "Net_Rev_2011_GBP",
                "YoY_2010_to_2011_Rev_Growth_Pct",
                "Lifecycle_Stage",
                "Product_Quadrant",
                "ABC_Pareto_Class",
                "Prescribed_Management_Action",
            ]
        ],
        left_on="stock_code",
        right_on="StockCode",
        how="left",
    ).drop(columns=["StockCode"])

    dim_product = dim_product.rename(
        columns={
            "stock_code": "StockCode",
            "canonical_description": "CanonicalDescription",
            "stock_code_category": "StockCodeCategory",
            "is_merchandise": "IsMerchandise",
            "min_unit_price": "MinUnitPriceGBP",
            "max_unit_price": "MaxUnitPriceGBP",
        }
    )

    dim_product["Product_Quadrant"] = np.where(
        dim_product["IsMerchandise"] == 0,
        "8. Non-Merchandise Finance / Postage Code (BR-04)",
        dim_product["Product_Quadrant"].fillna("7. Warehouse Operations Write-Off Only"),
    )
    dim_product["ABC_Pareto_Class"] = np.where(
        dim_product["IsMerchandise"] == 0,
        "Non-Merchandise (Layer 2 Finance)",
        dim_product["ABC_Pareto_Class"].fillna("Operations Only (Layer 2)"),
    )
    dim_product["Price_Tier"] = dim_product["Price_Tier"].fillna("0. Unpriced / Non-Commercial")
    dim_product["Lifecycle_Stage"] = dim_product["Lifecycle_Stage"].fillna("8. Non-Commercial / Ops Only")

    # ==========================================================================
    # 5. BUILD FactSales (1,033,036 Rows with Slim Foreign Keys for VertiPaq)
    # ==========================================================================
    print("[STAR-SCHEMA] Building FactSales (1,033,036 deduplicated lines)...")
    fact_sales = pd.read_sql_query(
        """
        SELECT
            s.sale_id AS SaleID,
            s.invoice_no AS InvoiceNo,
            s.date_key AS DateKey,
            s.stock_code AS StockCode,
            s.customer_id AS CustomerID,
            s.country_id AS CountryID,
            i.invoice_hour AS InvoiceHour,
            i.time_of_day_slot AS TimeOfDaySlot,
            s.invoice_status AS InvoiceStatus,
            s.transaction_type AS TransactionType,
            s.analytics_scope AS AnalyticsScope,
            s.is_merchandise AS IsMerchandise,
            s.quantity AS Quantity,
            s.unit_price AS UnitPrice,
            s.gross_revenue AS GrossRevenue,
            s.cancelled_revenue AS CancelledRevenue,
            s.revenue AS NetRevenue
        FROM Sales s
        INNER JOIN Invoices i ON s.invoice_no = i.invoice_no
        ORDER BY s.sale_id ASC
        """,
        conn,
    )

    # ==========================================================================
    # 6. VERIFY 100% REFERENTIAL INTEGRITY ACROSS ALL 4 STAR SCHEMA JOINS
    # ==========================================================================
    print("[STAR-SCHEMA] Verifying 100% Referential Integrity across all 4 Star Schema relationships...")
    orphan_dates = int((~fact_sales["DateKey"].isin(set(dim_date["DateKey"]))).sum())
    orphan_customers = int((~fact_sales["CustomerID"].isin(set(dim_customer["CustomerID"]))).sum())
    orphan_products = int((~fact_sales["StockCode"].isin(set(dim_product["StockCode"]))).sum())
    orphan_countries = int((~fact_sales["CountryID"].isin(set(dim_country["CountryID"]))).sum())

    assert orphan_dates == 0, f"Orphan DateKeys found: {orphan_dates}"
    assert orphan_customers == 0, f"Orphan CustomerIDs found: {orphan_customers}"
    assert orphan_products == 0, f"Orphan StockCodes found: {orphan_products}"
    assert orphan_countries == 0, f"Orphan CountryIDs found: {orphan_countries}"

    # Verify uniqueness of Dimension Primary Keys (1-side of 1:* relationships)
    assert dim_date["DateKey"].is_unique, "DimDate[DateKey] is not unique!"
    assert dim_customer["CustomerID"].is_unique, "DimCustomer[CustomerID] is not unique!"
    assert dim_product["StockCode"].is_unique, "DimProduct[StockCode] is not unique!"
    assert dim_country["CountryID"].is_unique, "DimCountry[CountryID] is not unique!"

    # Export Star Schema CSVs
    dim_date.to_csv(STAR_SCHEMA_DIR / "DimDate.csv", index=False)
    dim_country.to_csv(STAR_SCHEMA_DIR / "DimCountry.csv", index=False)
    dim_customer.to_csv(STAR_SCHEMA_DIR / "DimCustomer.csv", index=False)
    dim_product.to_csv(STAR_SCHEMA_DIR / "DimProduct.csv", index=False)
    fact_sales.to_csv(STAR_SCHEMA_DIR / "FactSales.csv", index=False)

    merch_fact = fact_sales[
        (fact_sales["IsMerchandise"] == 1) & (fact_sales["AnalyticsScope"].isin(["Sales", "Returns"]))
    ]

    profile = {
        "star_schema_directory": str(STAR_SCHEMA_DIR),
        "tables": {
            "FactSales": {
                "row_count": int(len(fact_sales)),
                "column_count": int(len(fact_sales.columns)),
                "columns": list(fact_sales.columns),
                "primary_key": "SaleID",
                "foreign_keys": ["DateKey", "CustomerID", "StockCode", "CountryID"],
                "layer3_commercial_merch_rows": int(len(merch_fact)),
                "layer3_gross_revenue_gbp": round(float(merch_fact["GrossRevenue"].sum()), 2),
                "layer3_cancelled_revenue_gbp": round(float(merch_fact["CancelledRevenue"].sum()), 2),
                "layer3_net_revenue_gbp": round(float(merch_fact["NetRevenue"].sum()), 2),
                "full_ledger_net_revenue_gbp": round(float(fact_sales["NetRevenue"].sum()), 2),
            },
            "DimDate": {
                "row_count": int(len(dim_date)),
                "column_count": int(len(dim_date.columns)),
                "columns": list(dim_date.columns),
                "primary_key": "DateKey",
                "min_date": str(dim_date["DateKey"].min()),
                "max_date": str(dim_date["DateKey"].max()),
            },
            "DimCustomer": {
                "row_count": int(len(dim_customer)),
                "column_count": int(len(dim_customer.columns)),
                "columns": list(dim_customer.columns),
                "primary_key": "CustomerID",
                "registered_customers": int((dim_customer["CustomerID"] > 0).sum()),
                "scored_rfm_customers": int((dim_customer["R_Score"] > 0).sum()),
            },
            "DimProduct": {
                "row_count": int(len(dim_product)),
                "column_count": int(len(dim_product.columns)),
                "columns": list(dim_product.columns),
                "primary_key": "StockCode",
                "merchandise_skus": int((dim_product["IsMerchandise"] == 1).sum()),
                "non_merchandise_codes": int((dim_product["IsMerchandise"] == 0).sum()),
            },
            "DimCountry": {
                "row_count": int(len(dim_country)),
                "column_count": int(len(dim_country.columns)),
                "columns": list(dim_country.columns),
                "primary_key": "CountryID",
            },
        },
        "relationships": [
            {
                "from_table": "DimDate",
                "from_column": "DateKey",
                "to_table": "FactSales",
                "to_column": "DateKey",
                "cardinality": "1:* (One-to-Many)",
                "cross_filter_direction": "Single (DimDate -> FactSales)",
                "is_active": True,
                "orphan_fk_count": orphan_dates,
            },
            {
                "from_table": "DimCustomer",
                "from_column": "CustomerID",
                "to_table": "FactSales",
                "to_column": "CustomerID",
                "cardinality": "1:* (One-to-Many)",
                "cross_filter_direction": "Single (DimCustomer -> FactSales)",
                "is_active": True,
                "orphan_fk_count": orphan_customers,
            },
            {
                "from_table": "DimProduct",
                "from_column": "StockCode",
                "to_table": "FactSales",
                "to_column": "StockCode",
                "cardinality": "1:* (One-to-Many)",
                "cross_filter_direction": "Single (DimProduct -> FactSales)",
                "is_active": True,
                "orphan_fk_count": orphan_products,
            },
            {
                "from_table": "DimCountry",
                "from_column": "CountryID",
                "to_table": "FactSales",
                "to_column": "CountryID",
                "cardinality": "1:* (One-to-Many)",
                "cross_filter_direction": "Single (DimCountry -> FactSales)",
                "is_active": True,
                "orphan_fk_count": orphan_countries,
            },
        ],
    }

    with open(PROFILE_JSON, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    conn.close()
    elapsed = time.time() - t0
    print(f"[EXPORT] Saved all 5 Star Schema CSVs to: {STAR_SCHEMA_DIR}")
    print(f"[EXPORT] Saved Star Schema verification profile -> {PROFILE_JSON.name} in {elapsed:.2f}s.")
    return profile


if __name__ == "__main__":
    build_powerbi_star_schema()
