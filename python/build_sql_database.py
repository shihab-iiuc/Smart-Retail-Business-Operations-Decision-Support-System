"""
build_sql_database.py — Relational Table Builder & SQL Verification Engine for SROB-DSS
Phase 13: SQL Implementation

Responsibilities:
    1. Transform the deduplicated classified dataset (audit_classified_transactions.csv)
       and canonical_products_master.csv into the 6 normalized relational tables:
       - Countries.csv  (43 rows)
       - Customers.csv  (5,944 rows: 5,942 Registered + ID 0 Guest + ID -1 N/A Adjustment)
       - Products.csv   (5,131 rows)
       - Date.csv       (739 operating calendar dates)
       - Invoices.csv   (53,628 unique invoices)
       - Sales.csv      (1,033,036 deduplicated line items)
    2. Save these 6 CSVs to data/processed/sql_tables/ for MySQL LOAD DATA LOCAL INFILE (sql/insert_data.sql).
    3. Load all 6 tables into a local relational SQLite database (data/processed/srob_dss.sqlite)
       with indexes and views so all 26+ SQL business queries can be executed and verified locally.
"""

import sqlite3
import time
from pathlib import Path
import numpy as np
import pandas as pd

from config import (
    AUDIT_FULL_CLASSIFIED_CSV,
    CANONICAL_PRODUCTS_CSV,
    PROCESSED_DATA_DIR,
    GUEST_CUSTOMER_ID,
)

SQL_TABLES_DIR = PROCESSED_DATA_DIR / "sql_tables"
SQLITE_DB_PATH = PROCESSED_DATA_DIR / "srob_dss.sqlite"

# Macro region mapping for the 43 countries in UCI Online Retail II
REGION_MAP = {
    "United Kingdom": "UK Domestic",
    "EIRE": "Europe", "Germany": "Europe", "France": "Europe", "Netherlands": "Europe",
    "Spain": "Europe", "Switzerland": "Europe", "Belgium": "Europe", "Portugal": "Europe",
    "Channel Islands": "Europe", "Italy": "Europe", "Norway": "Europe", "Sweden": "Europe",
    "Cyprus": "Europe", "Finland": "Europe", "Austria": "Europe", "Denmark": "Europe",
    "Greece": "Europe", "Poland": "Europe", "Malta": "Europe", "Iceland": "Europe",
    "Lithuania": "Europe", "European Community": "Europe", "Czech Republic": "Europe",
    "Australia": "Asia-Pacific", "Japan": "Asia-Pacific", "Hong Kong": "Asia-Pacific",
    "Singapore": "Asia-Pacific", "Thailand": "Asia-Pacific", "Korea": "Asia-Pacific",
    "USA": "Americas", "Canada": "Americas", "Brazil": "Americas",
    "West Indies": "Americas", "Bermuda": "Americas",
    "United Arab Emirates": "Middle East & Africa", "Israel": "Middle East & Africa",
    "RSA": "Middle East & Africa", "Bahrain": "Middle East & Africa",
    "Lebanon": "Middle East & Africa", "Nigeria": "Middle East & Africa",
    "Saudi Arabia": "Middle East & Africa",
    "Unspecified": "Unspecified",
}


def build_normalized_tables() -> dict[str, pd.DataFrame]:
    """Build the 6 normalized relational tables from Layer 2 & Layer 3 cleaned datasets."""
    t0 = time.time()
    SQL_TABLES_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[SQL-BUILD] Reading classified transactions from: {AUDIT_FULL_CLASSIFIED_CSV}")
    df = pd.read_csv(
        AUDIT_FULL_CLASSIFIED_CSV,
        dtype={"Invoice": str, "StockCode": str, "CanonicalStockCode": str, "Country": str},
        low_memory=False,
    )
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    dt = df["InvoiceDate"].dt

    # Engineer Gross_Revenue, Cancelled_Revenue, and date keys on full 1,033,036 rows
    df["Revenue"] = np.round(df["Quantity"] * df["UnitPrice"], 4)
    df["Gross_Revenue"] = np.where(df["InvoiceStatus"] == "Completed", df["Revenue"], 0.0)
    df["Cancelled_Revenue"] = np.where(df["InvoiceStatus"] == "Cancelled", np.abs(df["Revenue"]), 0.0)
    df["date_key"] = dt.strftime("%Y-%m-%d")
    df["invoice_hour"] = dt.hour.astype(int)
    df["time_of_day_slot"] = np.select(
        [df["invoice_hour"] < 12, df["invoice_hour"].between(12, 16), df["invoice_hour"] >= 17],
        ["Morning (06:00-11:59)", "Afternoon (12:00-16:59)", "Evening (17:00-21:00)"],
        default="Off-Hours",
    )

    # Distinguish Customer_ID = 0 (Guest) vs Customer_ID = -1 (Internal N/A adjustment)
    df["sql_customer_id"] = np.where(
        df["Customer_ID"] > 0,
        df["Customer_ID"],
        np.where(df["CustomerType"] == "Guest", 0, -1),
    )

    # --------------------------------------------------------------------------
    # 1. COUNTRIES TABLE (43 rows)
    # --------------------------------------------------------------------------
    unique_countries = sorted(df["Country"].unique())
    # Put United Kingdom as country_id = 1
    if "United Kingdom" in unique_countries:
        unique_countries.remove("United Kingdom")
        unique_countries = ["United Kingdom"] + unique_countries

    countries_df = pd.DataFrame({
        "country_id": range(1, len(unique_countries) + 1),
        "country_name": unique_countries,
    })
    countries_df["is_domestic_uk"] = np.where(countries_df["country_name"] == "United Kingdom", 1, 0)
    countries_df["region_group"] = countries_df["country_name"].map(lambda c: REGION_MAP.get(c, "Other"))
    country_id_map = dict(zip(countries_df["country_name"], countries_df["country_id"]))
    df["country_id"] = df["Country"].map(country_id_map)

    # --------------------------------------------------------------------------
    # 2. PRODUCTS TABLE (5,131 Canonical SKUs)
    # --------------------------------------------------------------------------
    prod_master = pd.read_csv(CANONICAL_PRODUCTS_CSV, dtype={"CanonicalStockCode": str})
    products_df = pd.DataFrame({
        "stock_code": prod_master["CanonicalStockCode"],
        "canonical_description": prod_master["CanonicalDescription"],
        "stock_code_category": prod_master["StockCode_Category"],
        "is_merchandise": prod_master["Is_Merchandise"].astype(int),
        "min_unit_price": np.round(prod_master["Min_UnitPrice"], 4),
        "max_unit_price": np.round(prod_master["Max_UnitPrice"], 4),
    })

    # --------------------------------------------------------------------------
    # 3. DATE TABLE (739 Continuous Calendar Dates: 2009-12-01 to 2011-12-09)
    # --------------------------------------------------------------------------
    unique_dates = pd.date_range(df["date_key"].min(), df["date_key"].max(), freq="D")
    date_df = pd.DataFrame({"date_obj": unique_dates})
    d_dt = date_df["date_obj"].dt
    date_df["date_key"] = d_dt.strftime("%Y-%m-%d")
    date_df["year"] = d_dt.year.astype(int)
    date_df["quarter"] = d_dt.quarter.astype(int)
    date_df["quarter_label"] = "Q" + date_df["quarter"].astype(str)
    date_df["year_quarter"] = date_df["year"].astype(str) + "-Q" + date_df["quarter"].astype(str)
    date_df["month"] = d_dt.month.astype(int)
    date_df["month_name"] = d_dt.strftime("%b")
    date_df["year_month"] = d_dt.strftime("%Y-%m")
    date_df["week_of_year"] = d_dt.isocalendar().week.astype(int)
    date_df["day_of_month"] = d_dt.day.astype(int)
    date_df["day_of_week"] = (d_dt.day_of_week + 1).astype(int)
    date_df["day_name"] = d_dt.strftime("%A")
    date_df["is_weekend"] = np.where(date_df["day_of_week"].isin([6, 7]), 1, 0)
    date_df = date_df.drop(columns=["date_obj"])

    # --------------------------------------------------------------------------
    # 4. CUSTOMERS TABLE (5,942 Registered + ID 0 Guest + ID -1 N/A Adjustment)
    # --------------------------------------------------------------------------
    # Primary country per customer (most frequent country)
    cust_country = (
        df.groupby(["sql_customer_id", "country_id"])
        .size()
        .reset_index(name="cnt")
        .sort_values(["sql_customer_id", "cnt"], ascending=[True, False])
        .drop_duplicates(subset=["sql_customer_id"], keep="first")
    )
    cust_country_map = dict(zip(cust_country["sql_customer_id"], cust_country["country_id"]))

    # Commercial merchandise metrics per customer
    merch_df = df[df["Is_Merchandise"] == 1]
    comp_merch = merch_df[merch_df["InvoiceStatus"] == "Completed"]

    first_last_orders = comp_merch.groupby("sql_customer_id").agg(
        first_purchase_date=("date_key", "min"),
        last_purchase_date=("date_key", "max"),
        total_completed_orders=("Invoice", "nunique"),
    )
    rev_by_cust = merch_df[merch_df["Analytics_Scope"].isin(["Sales", "Returns"])].groupby("sql_customer_id").agg(
        total_gross_revenue=("Gross_Revenue", lambda s: round(float(s.sum()), 2)),
        total_cancelled_revenue=("Cancelled_Revenue", lambda s: round(float(s.sum()), 2)),
        total_net_revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
    )

    all_cust_ids = sorted(df["sql_customer_id"].unique())
    customers_df = pd.DataFrame({"customer_id": all_cust_ids})
    customers_df["primary_country_id"] = customers_df["customer_id"].map(cust_country_map).fillna(1).astype(int)
    customers_df = customers_df.merge(first_last_orders, left_on="customer_id", right_index=True, how="left")
    customers_df = customers_df.merge(rev_by_cust, left_on="customer_id", right_index=True, how="left")

    customers_df["first_purchase_date"] = customers_df["first_purchase_date"].fillna("")
    customers_df["last_purchase_date"] = customers_df["last_purchase_date"].fillna("")
    customers_df["total_completed_orders"] = customers_df["total_completed_orders"].fillna(0).astype(int)
    customers_df["total_gross_revenue"] = customers_df["total_gross_revenue"].fillna(0.0).round(2)
    customers_df["total_cancelled_revenue"] = customers_df["total_cancelled_revenue"].fillna(0.0).round(2)
    customers_df["total_net_revenue"] = customers_df["total_net_revenue"].fillna(0.0).round(2)

    customers_df["customer_type"] = np.select(
        [customers_df["customer_id"] > 0, customers_df["customer_id"] == 0],
        ["Registered", "Guest"],
        default="N/A",
    )
    customers_df["customer_loyalty_type"] = np.select(
        [
            customers_df["customer_id"] == -1,
            customers_df["customer_id"] == 0,
            customers_df["total_completed_orders"] >= 2,
            customers_df["total_completed_orders"] == 1,
        ],
        ["N/A", "Guest", "Repeat", "One-Time"],
        default="Return-Only",
    )

    cust_cols = [
        "customer_id", "primary_country_id", "customer_type", "customer_loyalty_type",
        "first_purchase_date", "last_purchase_date", "total_completed_orders",
        "total_gross_revenue", "total_cancelled_revenue", "total_net_revenue",
    ]
    customers_df = customers_df[cust_cols]

    # --------------------------------------------------------------------------
    # 5. INVOICES TABLE (53,628 Unique Invoices)
    # --------------------------------------------------------------------------
    invoices_df = (
        df.groupby("Invoice", as_index=False)
        .agg(
            customer_id=("sql_customer_id", "first"),
            country_id=("country_id", "first"),
            invoice_date_key=("date_key", "first"),
            invoice_datetime=("InvoiceDate", lambda s: s.min().strftime("%Y-%m-%d %H:%M:%S")),
            invoice_hour=("invoice_hour", "first"),
            time_of_day_slot=("time_of_day_slot", "first"),
            invoice_status=("InvoiceStatus", "first"),
            is_merchandise_invoice=("Is_Merchandise", "max"),
            total_line_items=("CanonicalStockCode", "count"),
            invoice_total_quantity=("Quantity", "sum"),
            invoice_total_revenue=("Revenue", lambda s: round(float(s.sum()), 2)),
        )
        .rename(columns={"Invoice": "invoice_no"})
    )

    # --------------------------------------------------------------------------
    # 6. SALES CENTRAL FACT TABLE (1,033,036 Deduplicated Line Items)
    # --------------------------------------------------------------------------
    sales_df = pd.DataFrame({
        "sale_id": range(1, len(df) + 1),
        "invoice_no": df["Invoice"],
        "stock_code": df["CanonicalStockCode"],
        "customer_id": df["sql_customer_id"],
        "country_id": df["country_id"],
        "date_key": df["date_key"],
        "quantity": df["Quantity"].astype(int),
        "unit_price": np.round(df["UnitPrice"], 4),
        "revenue": np.round(df["Revenue"], 4),
        "gross_revenue": np.round(df["Gross_Revenue"], 4),
        "cancelled_revenue": np.round(df["Cancelled_Revenue"], 4),
        "invoice_status": df["InvoiceStatus"],
        "transaction_type": df["TransactionType"],
        "analytics_scope": df["Analytics_Scope"],
        "is_merchandise": df["Is_Merchandise"].astype(int),
    })

    tables = {
        "Countries": countries_df,
        "Customers": customers_df,
        "Products": products_df,
        "Date": date_df,
        "Invoices": invoices_df,
        "Sales": sales_df,
    }

    for name, t_df in tables.items():
        csv_path = SQL_TABLES_DIR / f"{name}.csv"
        t_df.to_csv(csv_path, index=False, lineterminator="\n")
        print(f"[SQL-BUILD] Exported {name}.csv -> {len(t_df):,} rows.")

    print(f"[SQL-BUILD] Built and exported all 6 normalized tables in {time.time() - t0:.2f}s.")
    return tables


def populate_sqlite_verification_db(tables: dict[str, pd.DataFrame]) -> None:
    """Load the 6 normalized tables into a local SQLite relational database for SQL execution & verification."""
    t0 = time.time()
    if SQLITE_DB_PATH.exists():
        SQLITE_DB_PATH.unlink()

    conn = sqlite3.connect(SQLITE_DB_PATH)
    for name, t_df in tables.items():
        t_df.to_sql(name, conn, if_exists="replace", index=False)

    # Create performance indexes
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE INDEX idx_sales_merch_scope ON Sales(is_merchandise, analytics_scope, invoice_status);
        CREATE INDEX idx_sales_date ON Sales(date_key);
        CREATE INDEX idx_sales_cust ON Sales(customer_id);
        CREATE INDEX idx_sales_prod ON Sales(stock_code);
        CREATE INDEX idx_sales_country ON Sales(country_id);
        CREATE INDEX idx_sales_inv ON Sales(invoice_no);
        CREATE INDEX idx_date_ym ON Date(year_month, year, quarter);
    """)
    conn.commit()

    # Verify table counts and financial reconciliation via SQL
    print("\n[SQL-VERIFY] Verifying relational database table counts and financial reconciliation:")
    for name in ["Countries", "Customers", "Products", "Date", "Invoices", "Sales"]:
        cnt = cursor.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"   • Table {name:<10}: {cnt:>10,} rows")

    recon_rows = cursor.execute("""
        SELECT
            analytics_scope,
            invoice_status,
            COUNT(*) AS line_items,
            COUNT(DISTINCT invoice_no) AS unique_invoices,
            ROUND(SUM(gross_revenue), 2) AS gross_rev,
            ROUND(SUM(cancelled_revenue), 2) AS canc_rev,
            ROUND(SUM(revenue), 2) AS net_rev
        FROM Sales
        GROUP BY analytics_scope, invoice_status
        ORDER BY analytics_scope
    """).fetchall()

    print("\n[SQL-VERIFY] SQL Database Financial Reconciliation Query Output:")
    for r in recon_rows:
        print(f"   • Scope={r[0]:<10} | Status={r[1]:<21} | Rows={r[2]:>9,} | Invoices={r[3]:>6,} | Gross=£{r[4]:>13,.2f} | Canc=£{r[5]:>10,.2f} | Net=£{r[6]:>13,.2f}")

    conn.close()
    print(f"\n[SQL-VERIFY] Relational SQL database created & verified at {SQLITE_DB_PATH.name} in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    norm_tables = build_normalized_tables()
    populate_sqlite_verification_db(norm_tables)
