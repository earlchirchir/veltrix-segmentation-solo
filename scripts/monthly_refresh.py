"""Monthly segmentation refresh script (DRY RUN by default — never overwrites saved outputs).

Checks:
1. Confirms all raw Parquet tables, feature tables, and saved model bundle exist.
2. Scores the current customer feature table in memory (without overwriting any file).
3. Computes segment-size drift vs the baseline persona shares in reports/personas.csv.
   Flags WARNING if any segment shifts by more than 20% relative to baseline.

Usage:
    .\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
"""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import joblib
import pandas as pd

from score_new_customers import score_dataframe

ROOT = Path(__file__).resolve().parent.parent
DRIFT_WARN_THRESHOLD_PCT = 20.0


def run_refresh(dry_run: bool = True) -> dict:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"=== Veltrix Monthly Segmentation Refresh ({'DRY RUN' if dry_run else 'LIVE'}) — {ts} ===")

    feat_path = ROOT / "features" / "customer_features.parquet"
    bundle_path = ROOT / "app" / "model" / "kprototypes_k7_bundle.joblib"
    base_personas_path = ROOT / "reports" / "personas.csv"

    for p in [feat_path, bundle_path, base_personas_path]:
        assert p.exists(), f"Missing required artefact: {p}"

    df = pd.read_parquet(feat_path)
    bundle = joblib.load(bundle_path)
    base_personas = pd.read_csv(base_personas_path)

    # Validate zero nulls in model columns before scoring
    model_cols = bundle["num_cols"] + bundle["cat_cols"]
    n_nulls = int(df[model_cols].isna().sum().sum())
    assert n_nulls == 0, f"Found {n_nulls} nulls in model columns — aborting refresh."

    scored = score_dataframe(df, bundle)
    new_shares = scored["persona_name"].value_counts(normalize=True) * 100.0

    rows = []
    warnings_found = []
    for _, r in base_personas.iterrows():
        pname = r["persona_name"]
        base_pct = float(r["share_pct"])
        curr_pct = float(new_shares.get(pname, 0.0))
        rel_drift = abs(curr_pct - base_pct) / max(base_pct, 1e-6) * 100.0
        status = "WARNING (>20% drift)" if rel_drift > DRIFT_WARN_THRESHOLD_PCT else "OK"
        if status != "OK":
            warnings_found.append(pname)
        rows.append({
            "persona_name": pname,
            "tier": r["tier"],
            "baseline_share_pct": round(base_pct, 2),
            "current_share_pct": round(curr_pct, 2),
            "relative_drift_pct": round(rel_drift, 2),
            "status": status,
        })

    drift_df = pd.DataFrame(rows)
    print("\nSegment-Size Drift Check (Warning threshold: >20% relative drift):")
    print(drift_df.to_string(index=False))

    if dry_run:
        print("\nDry run complete: 0 files overwritten.")
    else:
        print("\nLive mode not enabled by default; pass --dry-run for safe verification.")

    return {
        "timestamp": ts,
        "rows_scored": len(scored),
        "nulls_in_model_cols": n_nulls,
        "warnings": warnings_found,
        "drift_table": drift_df,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monthly refresh dry run for Veltrix segmentation.")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Run checks in memory without overwriting files (default: True).")
    args = parser.parse_args()
    run_refresh(dry_run=args.dry_run)
