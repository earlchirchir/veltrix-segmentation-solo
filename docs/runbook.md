# Monthly Segmentation Refresh Runbook — Veltrix

This runbook explains how to run the monthly customer-scoring refresh, what automated health checks to review, and when to retrain the K-Prototypes (`K = 7`) model.

---

## 1. Schedule & Cadence
- **Monthly refresh (1st business day of each month):** Re-extract fresh CRM/web tables, rebuild `features/customer_features.parquet`, score all customers with the saved `K-Prototypes (K = 7)` model bundle, and run the drift checks.
- **Full model retrain (every 6 months, or immediately after a drift alert):** Re-run `notebooks/04_feature_engineering.ipynb`, `notebooks/05_clustering.ipynb`, and `notebooks/06_validation.ipynb` to verify stability (`>= 80%`) and outcome separation before replacing `app/model/kprototypes_k7_bundle.joblib`.

---

## 2. How to Run the Monthly Refresh (Windows PowerShell)

1. **Dry run first (safe — overwrites zero files):**
   ```powershell
   .\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
   ```
2. **Score a new customer batch (writes only to the explicit `--output` path):**
   ```powershell
   .\.venv\Scripts\python.exe scripts/score_new_customers.py --input features/customer_features.parquet --output features/scored_monthly.parquet
   ```
3. **Verify exact parity against baseline segments:**
   ```powershell
   .\.venv\Scripts\python.exe scripts/score_new_customers.py --verify features/customer_segments.parquet
   ```

---

## 3. Automated Quality & Drift Checks

| Check | Green (Proceed) | Warning / Action Required |
|---|---|---|
| **Nulls in 29 model columns** | `0` nulls | Any null aborts scoring; inspect `02_data_cleaning.ipynb` mappings for new unseen labels or broken upstream feeds. |
| **Active-lead match rate** | `>= 95%` (baseline: `100.0%`) | Below 95% indicates broken `customer_id` joins or unmerged duplicate spikes; fix before pushing scores to CRM. |
| **Segment-size relative drift** | `<= 20%` change vs baseline share for every persona | **> 20% relative drift** triggers `WARNING`: investigate seasonal shocks (e.g., stamp duty changes) or new product launches; if drift persists for 2 consecutive months, schedule an early retrain. |
| **Tier P1 conversion rate** | Within ±3 pp of `26.25%` baseline | Sustained drop means routing SLA or buyer behaviour shifted; review `06_validation.ipynb` and retrain. |

---

## 4. Escalation & Retraining Protocol
- **Retrain cadence:** Every **6 months** (scheduled) or after **2 consecutive months** of `> 20%` segment-size drift.
- **Before promoting a retrained model:**
  1. Confirm bootstrap stability `>= 0.80` across 30 resamples.
  2. Confirm smallest cluster `>= 2%` of customers.
  3. Confirm Tier P1 still captures a disproportionate share of conversions and revenue.
  4. Re-export `app/model/kprototypes_k7_bundle.joblib` and verify 6 live test cases in `notebooks/08_deployment_and_refresh.ipynb`.
