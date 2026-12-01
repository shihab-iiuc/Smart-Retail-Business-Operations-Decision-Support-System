"""
unpack_github_archives.py — Phase 31: One-Command Restorer for Compressed GitHub Archives
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Author: Md. Shihab Uddin Chy. (https://github.com/shihab-iiuc)

Purpose:
    Restores the 6 large >85 MB datasets from their lossless .github_archive.zip (or .partXX)
    archives after cloning the GitHub repository, so users have all 100% of raw and processed
    tables ready immediately without waiting to re-run the ETL pipeline.
"""

import tempfile
import zipfile
from pathlib import Path

from config import BASE_DIR

TARGETS = [
    BASE_DIR / "data" / "raw" / "online_retail_II_combined_raw.csv",
    BASE_DIR / "data" / "processed" / "clean_retail_transactions.csv",
    BASE_DIR / "data" / "processed" / "audit_classified_transactions.csv",
    BASE_DIR / "data" / "processed" / "srob_dss.sqlite",
    BASE_DIR / "data" / "processed" / "sql_tables" / "Sales.csv",
    BASE_DIR / "powerbi" / "star_schema" / "FactSales.csv",
]


def unpack_all() -> None:
    for dst in TARGETS:
        if dst.exists():
            print(f"[SKIP] Already present: {dst.relative_to(BASE_DIR).as_posix()}")
            continue

        single_zip = dst.parent / f"{dst.name}.github_archive.zip"
        parts = sorted(dst.parent.glob(f"{dst.name}.github_archive.zip.part*"))

        if single_zip.exists():
            with zipfile.ZipFile(single_zip, "r") as zf:
                zf.extractall(dst.parent)
            print(f"[UNPACKED] Restored {dst.relative_to(BASE_DIR).as_posix()} from {single_zip.name}")
        elif parts:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
                tmp_path = Path(tmp.name)
                for p in parts:
                    tmp.write(p.read_bytes())
            with zipfile.ZipFile(tmp_path, "r") as zf:
                zf.extractall(dst.parent)
            tmp_path.unlink()
            print(f"[UNPACKED] Restored {dst.relative_to(BASE_DIR).as_posix()} from {len(parts)} parts")
        else:
            print(f"[MISSING] No archive found for {dst.name}; run 'python python/pipeline.py' to rebuild.")


if __name__ == "__main__":
    unpack_all()
