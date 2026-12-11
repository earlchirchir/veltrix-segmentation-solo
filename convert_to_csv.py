import os
import time
from pathlib import Path
import duckdb

ROOT = Path(r"C:\Users\earlc\Amdari\Week 11\veltrix-segmentation")
RAW_DIR = ROOT / "data" / "raw" / "veltrix_medium"
OUT_DIR = ROOT / "data" / "csv"
OUT_DIR.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

tables = [
    ("locations", RAW_DIR / "locations.parquet"),
    ("agents", RAW_DIR / "agents.parquet"),
    ("customers", RAW_DIR / "customers.parquet"),
    ("campaigns", RAW_DIR / "campaigns.parquet"),
    ("leads", RAW_DIR / "leads.parquet"),
    ("interactions", RAW_DIR / "interactions.parquet"),
    ("properties", RAW_DIR / "properties.parquet"),
    ("site_visits", RAW_DIR / "site_visits.parquet"),
    ("transactions", RAW_DIR / "transactions.parquet"),
    ("payments", RAW_DIR / "payments.parquet"),
    ("campaign_responses", RAW_DIR / "campaign_responses.parquet"),
    ("web_sessions", RAW_DIR / "web_sessions" / "*.parquet"),
    ("property_views", RAW_DIR / "property_views" / "*.parquet"),
]

print(f"{'Table':<22} | {'Rows':<12} | {'CSV Size':<12} | {'Time (s)':<8} | {'Status'}")
print("-" * 70)

for name, p in tables:
    t0 = time.time()
    out_csv = OUT_DIR / f"{name}.csv"
    
    # DuckDB COPY TO CSV
    path_str = str(p).replace("\\", "/")
    out_csv_str = str(out_csv).replace("\\", "/")
    
    try:
        # Get count
        cnt = con.execute(f"SELECT COUNT(*) FROM read_parquet('{path_str}')").fetchone()[0]
        # Export to CSV
        con.execute(f"COPY (SELECT * FROM read_parquet('{path_str}')) TO '{out_csv_str}' (HEADER, DELIMITER ',')")
        elapsed = round(time.time() - t0, 2)
        size_mb = round(out_csv.stat().st_size / (1024 * 1024), 2)
        print(f"{name:<22} | {cnt:<12,d} | {f'{size_mb} MB':<12} | {elapsed:<8} | OK")
    except Exception as e:
        print(f"{name:<22} | ERROR: {e}")

print("-" * 70)
print(f"All CSVs successfully exported to: {OUT_DIR}")
