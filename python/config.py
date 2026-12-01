"""
config.py — Centralized Configuration for Smart Retail Business Operations & Decision Support System (SROB-DSS)
Phase 10: Python Data Cleaning & ETL Pipeline
"""

from pathlib import Path

# ==============================================================================
# 1. PROJECT DIRECTORY STRUCTURE
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DOC_DIR = BASE_DIR / "documentation"
EXCEL_DIR = BASE_DIR / "excel"
SQL_DIR = BASE_DIR / "sql"

# Ensure output directories exist
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
DOC_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# 2. LAYER 1 — RAW DATA PATHS (IMMUTABLE)
# ==============================================================================
RAW_EXCEL_FILE = RAW_DATA_DIR / "online_retail_II.xlsx"
RAW_CSV_CACHE_FILE = RAW_DATA_DIR / "online_retail_II_combined_raw.csv"
RAW_SHEETS = ["Year 2009-2010", "Year 2010-2011"]

REQUIRED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "Customer ID",
    "Country",
]

# ==============================================================================
# 3. LAYER 2 — AUDIT & RECONCILIATION OUTPUT PATHS
# ==============================================================================
DUPLICATE_AUDIT_CSV = PROCESSED_DATA_DIR / "duplicate_records_audit.csv"
AUDIT_FULL_CLASSIFIED_CSV = PROCESSED_DATA_DIR / "audit_classified_transactions.csv"
AUDIT_OPERATIONS_ADJUSTMENTS_CSV = PROCESSED_DATA_DIR / "audit_operations_inventory_adjustments.csv"
AUDIT_FINANCE_NON_MERCH_CSV = PROCESSED_DATA_DIR / "audit_finance_non_merchandise_fees.csv"
DATA_QUALITY_PROFILE_JSON = PROCESSED_DATA_DIR / "data_quality_profile.json"
DATA_QUALITY_SUMMARY_CSV = PROCESSED_DATA_DIR / "data_quality_summary.csv"
CLEANING_RECONCILIATION_CSV = PROCESSED_DATA_DIR / "cleaning_reconciliation_report.csv"
PHASE10_REPORT_MD = DOC_DIR / "10_Python_Data_Cleaning_Report.md"

# ==============================================================================
# 4. LAYER 3 — BUSINESS-READY ANALYTICS OUTPUT PATHS
# ==============================================================================
CLEAN_MERCHANDISE_TRANSACTIONS_CSV = PROCESSED_DATA_DIR / "clean_retail_transactions.csv"
CANONICAL_PRODUCTS_CSV = PROCESSED_DATA_DIR / "canonical_products_master.csv"

# ==============================================================================
# 5. BUSINESS RULES & DOMAIN CLASSIFICATION CONSTANTS (BR-01 TO BR-10)
# ==============================================================================
GUEST_CUSTOMER_ID = 0
GUEST_CUSTOMER_LABEL = "Guest"
REGISTERED_CUSTOMER_LABEL = "Registered"
NA_CUSTOMER_LABEL = "N/A"

# Deterministic RFM Reference Date (max(InvoiceDate) + 1 day -> 2011-12-10)
RFM_REFERENCE_DATE_STR = "2011-12-10 00:00:00"

# Non-Merchandise StockCode Mapping -> Specific Business Category
NON_MERCHANDISE_CATEGORY_MAP = {
    "POST": "Postage",
    "DOT": "Postage",
    "C2": "Postage",
    "M": "Manual_Adjustment",
    "ADJUST": "Accounting_Adjustment",
    "ADJUST2": "Accounting_Adjustment",
    "B": "Bad_Debt",
    "BANK CHARGES": "Bank_Fee",
    "AMAZONFEE": "Marketplace_Fee",
    "CRUK": "Charity_Commission",
    "D": "Discount",
    "S": "Sample",
    "PADS": "Fractional_Pad_Fee",
    "GIFT": "Gift_Voucher",
    "TEST001": "Test_Record",
    "TEST002": "Test_Record",
}

# Prefixes that indicate non-merchandise test or gift voucher codes
NON_MERCHANDISE_PREFIXES = ("TEST", "GIFT_")

# Warehouse damage / inventory write-off notes that should not be chosen as canonical product names
WAREHOUSE_NOTE_KEYWORDS = {
    "?", "??", "???", "CHECK", "DAMAGES", "DAMAGED", "LOST", "MISSING",
    "FOUND", "ADJUSTMENT", "THROWN AWAY", "WET", "WET/RUSTY", "SMASHED",
    "BROKEN", "SHORT", "FAULTY", "DOTCOM", "WRONG", "SOLD AS SET",
    "UNSPECIFIED / ADJUSTMENT"
}
