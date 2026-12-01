"""
prepare_github_repository.py — Phase 31: GitHub Repository Packaging & File-Size Gate
Project: Smart Retail Business Operations & Decision Support System (SROB-DSS)
Author: Md. Shihab Uddin Chy. (https://github.com/shihab-iiuc)

Purpose:
    1. Packages the 6 workspace tables that exceed GitHub's 50 MB / 100 MB single-file push limit
       into lossless ZIP archives (splitting into <= 45 MB chunks if any compressed archive exceeds
       45 MB) so 100% of project files and datasets are included directly in the GitHub repository
       without requiring Git LFS quota.
    2. Audits the entire repository folder tree (documentation/, data/raw/, data/processed/,
       python/, sql/, excel/, powerbi/, screenshots/, root files) and verifies that ZERO tracked
       files exceed GitHub's 50 MB warning / 100 MB hard limit.
    3. Exports data/processed/github_repo_manifest.json.
"""

import json
import time
import zipfile
from pathlib import Path

from config import BASE_DIR, PROCESSED_DATA_DIR

MAX_CHUNK_BYTES = 45 * 1024 * 1024  # 45 MB per chunk (well below GitHub's 50 MB warning & 100 MB hard limit)

LARGE_FILES_TO_PACKAGE = [
    BASE_DIR / "data" / "raw" / "online_retail_II_combined_raw.csv",
    BASE_DIR / "data" / "processed" / "clean_retail_transactions.csv",
    BASE_DIR / "data" / "processed" / "audit_classified_transactions.csv",
    BASE_DIR / "data" / "processed" / "srob_dss.sqlite",
    BASE_DIR / "data" / "processed" / "sql_tables" / "Sales.csv",
    BASE_DIR / "powerbi" / "star_schema" / "FactSales.csv",
]

IGNORED_REL_PATHS = {
    "data/raw/online_retail_II_combined_raw.csv",
    "data/raw/online_retail_ii.zip",
    "data/processed/clean_retail_transactions.csv",
    "data/processed/audit_classified_transactions.csv",
    "data/processed/srob_dss.sqlite",
    "data/processed/sql_tables/Sales.csv",
    "powerbi/star_schema/FactSales.csv",
}


def compress_and_chunk_if_needed(src_path: Path) -> list[dict]:
    """Compress src_path into .github_archive.zip (and split into <=45MB parts if needed)."""
    if not src_path.exists():
        raise FileNotFoundError(f"Missing expected file: {src_path}")

    # Clean up any old archive/chunks first
    for old in src_path.parent.glob(f"{src_path.name}.github_archive.zip*"):
        old.unlink()

    zip_path = src_path.parent / f"{src_path.name}.github_archive.zip"
    t0 = time.time()
    with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.write(src_path, arcname=src_path.name)

    zip_size = zip_path.stat().st_size
    orig_size = src_path.stat().st_size
    elapsed = time.time() - t0

    created = []
    if zip_size <= MAX_CHUNK_BYTES:
        created.append(
            {
                "archive_file": zip_path.relative_to(BASE_DIR).as_posix(),
                "size_mb": round(zip_size / (1024 * 1024), 2),
            }
        )
        print(
            f"[PACK] {src_path.name} ({orig_size/1048576:.2f} MB) -> {zip_path.name} "
            f"({zip_size/1048576:.2f} MB) in {elapsed:.1f}s"
        )
    else:
        # Split binary zip into <= 45 MB parts and remove monolithic >45MB zip
        data = zip_path.read_bytes()
        zip_path.unlink()
        part_num = 1
        for offset in range(0, len(data), MAX_CHUNK_BYTES):
            chunk = data[offset : offset + MAX_CHUNK_BYTES]
            part_path = src_path.parent / f"{src_path.name}.github_archive.zip.part{part_num:02d}"
            part_path.write_bytes(chunk)
            created.append(
                {
                    "archive_file": part_path.relative_to(BASE_DIR).as_posix(),
                    "size_mb": round(len(chunk) / (1024 * 1024), 2),
                }
            )
            part_num += 1
        print(
            f"[PACK-SPLIT] {src_path.name} ({orig_size/1048576:.2f} MB) -> {len(created)} parts "
            f"(total {zip_size/1048576:.2f} MB) in {elapsed:.1f}s"
        )
    return created


def run_phase31_packaging() -> dict:
    t0 = time.time()
    print("=" * 88)
    print("STARTING PHASE 31 — GITHUB REPOSITORY PACKAGING & FILE-SIZE VERIFICATION")
    print("=" * 88)

    packaged_archives = {}
    for target in LARGE_FILES_TO_PACKAGE:
        rel = target.relative_to(BASE_DIR).as_posix()
        packaged_archives[rel] = compress_and_chunk_if_needed(target)

    # Audit all tracked files across workspace
    tracked_files = []
    folder_counts = {}
    oversized_files = []

    for p in sorted(BASE_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(BASE_DIR).as_posix()
        if (
            rel.startswith(".venv/")
            or rel.startswith(".git/")
            or "/__pycache__/" in f"/{rel}"
            or rel.endswith(".pyc")
            or rel in IGNORED_REL_PATHS
        ):
            continue

        mb = round(p.stat().st_size / (1024 * 1024), 3)
        top_dir = rel.split("/")[0] if "/" in rel else "(root)"
        folder_counts[top_dir] = folder_counts.get(top_dir, 0) + 1
        tracked_files.append({"path": rel, "size_mb": mb})
        if mb > 50.0:
            oversized_files.append({"path": rel, "size_mb": mb})

    total_mb = round(sum(f["size_mb"] for f in tracked_files), 2)
    manifest = {
        "github_owner": "shihab-iiuc",
        "github_profile_url": "https://github.com/shihab-iiuc",
        "author_name": "Md. Shihab Uddin Chy.",
        "recommended_repo_name": "Smart-Retail-Business-Operations-Decision-Support-System",
        "total_tracked_files": len(tracked_files),
        "total_tracked_size_mb": total_mb,
        "files_over_50mb_count": len(oversized_files),
        "files_over_100mb_count": sum(1 for f in oversized_files if f["size_mb"] > 100.0),
        "folder_file_counts": folder_counts,
        "packaged_large_datasets": packaged_archives,
    }

    manifest_path = PROCESSED_DATA_DIR / "github_repo_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    elapsed = time.time() - t0
    print(
        f"[REPO-AUDIT] Completed in {elapsed:.1f}s | Tracked Files: {len(tracked_files)} | "
        f"Total Repo Size: {total_mb:.2f} MB | Files > 50 MB: {len(oversized_files)}"
    )
    print(f"[REPO-AUDIT] Folder Breakdown: {folder_counts}")
    return manifest


if __name__ == "__main__":
    run_phase31_packaging()
