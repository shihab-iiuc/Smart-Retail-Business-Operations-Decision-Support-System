"""
load_data.py — Layer 1 Raw Data Ingestion Module for SROB-DSS
Phase 10: Python Data Cleaning & ETL Pipeline

Responsibilities:
    1. Load the actual UCI Online Retail II dataset ('Year 2009-2010' and 'Year 2010-2011').
    2. Standardize column header 'Price' -> 'UnitPrice' while preserving 100% of raw records.
    3. Support fast loading from the raw combined CSV cache when available, or directly from Excel.
"""

import time
import pandas as pd
from config import (
    RAW_EXCEL_FILE,
    RAW_CSV_CACHE_FILE,
    RAW_SHEETS,
)


def load_raw_data(use_cache: bool = True) -> pd.DataFrame:
    """
    Load the combined UCI Online Retail II raw dataset (Layer 1 — Immutable Raw Layer).

    Parameters
    ----------
    use_cache : bool, default True
        If True and RAW_CSV_CACHE_FILE exists, loads from the cached combined raw CSV
        for high-speed execution. Otherwise reads both sheets from RAW_EXCEL_FILE
        and creates the cache.

    Returns
    -------
    pd.DataFrame
        Combined raw DataFrame containing all 1,067,371 rows and 8 core business columns
        plus 'Source_Sheet' lineage column.
    """
    start_time = time.time()

    if use_cache and RAW_CSV_CACHE_FILE.exists():
        print(f"[LOAD] Reading cached combined raw dataset from: {RAW_CSV_CACHE_FILE}")
        df_raw = pd.read_csv(
            RAW_CSV_CACHE_FILE,
            dtype={"Invoice": str, "StockCode": str, "Country": str},
            low_memory=False,
        )
        df_raw["InvoiceDate"] = pd.to_datetime(df_raw["InvoiceDate"])
    else:
        if not RAW_EXCEL_FILE.exists():
            raise FileNotFoundError(
                f"Raw UCI Online Retail II Excel file not found at: {RAW_EXCEL_FILE}. "
                "Please place 'online_retail_II.xlsx' in data/raw/."
            )

        print(f"[LOAD] Reading raw Excel sheets {RAW_SHEETS} from: {RAW_EXCEL_FILE}")
        sheets = pd.read_excel(
            RAW_EXCEL_FILE,
            sheet_name=RAW_SHEETS,
            dtype={"Invoice": str, "StockCode": str},
        )

        frames = []
        for sheet_name in RAW_SHEETS:
            df_sheet = sheets[sheet_name].copy()
            if "Price" in df_sheet.columns and "UnitPrice" not in df_sheet.columns:
                df_sheet = df_sheet.rename(columns={"Price": "UnitPrice"})
            df_sheet["Source_Sheet"] = sheet_name
            frames.append(df_sheet)

        df_raw = pd.concat(frames, ignore_index=True)
        df_raw["InvoiceDate"] = pd.to_datetime(df_raw["InvoiceDate"])

        print(f"[LOAD] Saving raw combined CSV cache to: {RAW_CSV_CACHE_FILE}")
        df_raw.to_csv(RAW_CSV_CACHE_FILE, index=False)

    elapsed = time.time() - start_time
    print(f"[LOAD] Successfully loaded {len(df_raw):,} raw rows in {elapsed:.2f}s.")
    return df_raw


if __name__ == "__main__":
    df = load_raw_data(use_cache=True)
    print(df.info())
