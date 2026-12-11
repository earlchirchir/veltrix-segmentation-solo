"""Score new or existing customers with the saved Veltrix K-Prototypes (K = 7) bundle.

Usage (from project root):
    .\.venv\Scripts\python.exe scripts/score_new_customers.py --input features/customer_features.parquet --output features/scored_check.parquet --verify features/customer_segments.parquet
"""

import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BUNDLE = ROOT / "app" / "model" / "kprototypes_k7_bundle.joblib"


def score_dataframe(df: pd.DataFrame, bundle: dict) -> pd.DataFrame:
    """Apply exact training preprocessing and predict segment, persona_name, and tier."""
    num_cols = bundle["num_cols"]
    cat_cols = bundle["cat_cols"]
    log_cols = set(bundle["log_cols"])
    scaler = bundle["scaler"]
    model = bundle["model"]
    cat_idx = bundle["cat_idx"]
    lookup = bundle["persona_lookup"]

    X_num = df[num_cols].copy().astype(np.float64)
    for col in log_cols:
        X_num[col] = np.log1p(np.clip(X_num[col], a_min=0.0, a_max=None))

    X_num_s = scaler.transform(X_num)
    X_cat_s = df[cat_cols].astype(str).to_numpy(dtype=object)
    X_mix = np.hstack([X_num_s.astype(object), X_cat_s])

    preds = model.predict(X_mix, categorical=cat_idx).astype(int)
    out = pd.DataFrame({"customer_id": df["customer_id"].values, "segment": preds})
    out["persona_name"] = out["segment"].map(lambda s: lookup[int(s)]["persona_name"])
    out["tier"] = out["segment"].map(lambda s: lookup[int(s)]["tier"])
    return out


def main():
    parser = argparse.ArgumentParser(description="Score customers using saved K-Prototypes K=7 model.")
    parser.add_argument("--input", default=str(ROOT / "features" / "customer_features.parquet"), help="Input Parquet or CSV file.")
    parser.add_argument("--bundle", default=str(DEFAULT_BUNDLE), help="Saved joblib model bundle.")
    parser.add_argument("--output", default=None, help="Optional output Parquet/CSV path.")
    parser.add_argument("--verify", default=None, help="Optional saved customer_segments.parquet to check exact match.")
    args = parser.parse_args()

    in_path = Path(args.input)
    df = pd.read_parquet(in_path) if in_path.suffix == ".parquet" else pd.read_csv(in_path)
    bundle = joblib.load(args.bundle)
    scored = score_dataframe(df, bundle)

    print(f"Scored {len(scored):,} customers across {scored['segment'].nunique()} segments.")
    print(scored["tier"].value_counts().reindex(["P1", "P2", "P3"]).to_string())

    if args.verify:
        ref = pd.read_parquet(args.verify)
        merged = ref.merge(scored, on="customer_id", suffixes=("_saved", "_new"))
        match_pct = (merged["segment_saved"] == merged["segment_new"]).mean() * 100
        print(f"Verification vs {args.verify}: {match_pct:.4f}% exact match ({len(merged):,} rows)")
        assert match_pct == 100.0, f"Mismatch found: {match_pct:.4f}%"

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.suffix == ".parquet":
            scored.to_parquet(out_path, index=False)
        else:
            scored.to_csv(out_path, index=False)
        print(f"Saved scored output to {out_path}")


if __name__ == "__main__":
    main()
