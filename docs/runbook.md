# Monthly Segmentation Refresh Runbook: Veltrix

This runbook describes how to run the monthly customer-scoring refresh, which automated checks to inspect, and when to retrain the K-Prototypes (K = 7) model.

## 1. Schedule and Cadence

- Monthly refresh (first business day of each month): extract fresh CRM and web tables, rebuild `features/customer_features.parquet`, score all customers with the saved K-Prototypes (K = 7) model bundle, and inspect the drift checks.
- Scheduled retrain (every 6 months, or earlier after a sustained drift alert): re-run `notebooks/04_feature_engineering.ipynb`, `notebooks/05_clustering.ipynb`, and `notebooks/06_validation.ipynb` to confirm bootstrap stability of at least 0.80 and commercial separation before replacing `app/model/kprototypes_k7_bundle.joblib`.

## 2. Commands (Windows PowerShell)

1. Run the dry-run refresh first (overwrites zero files):
   ```powershell
   .\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
   ```
2. Score a new customer batch to an explicit output path:
   ```powershell
   .\.venv\Scripts\python.exe scripts/score_new_customers.py --input features/customer_features.parquet --output features/scored_monthly.parquet
   ```
3. Verify exact parity against baseline segments:
   ```powershell
   .\.venv\Scripts\python.exe scripts/score_new_customers.py --verify features/customer_segments.parquet
   ```

## 3. Automated Quality and Drift Checks

| Check | Green (Proceed) | Warning or Action Required |
| --- | --- | --- |
| Nulls in the 29 model columns | 0 nulls | Any null aborts scoring; inspect `notebooks/02_data_cleaning.ipynb` mappings for unseen labels or broken upstream feeds. |
| Active-lead match rate | 95% or higher (baseline 100.00%) | Below 95% signals broken `customer_id` joins or an unmerged duplicate spike; fix before pushing scores to CRM. |
| Relative segment-size drift | 20% or less vs baseline share for every persona | Relative drift above 20% triggers a WARNING; inspect seasonal shocks (such as stamp duty deadlines) and schedule an early retrain if drift persists for two consecutive months. |
| Tier P1 conversion rate | Within 3 percentage points of the 26.25% baseline | A sustained drop signals shifted buyer behaviour or SLA slippage; review `notebooks/06_validation.ipynb` and retrain. |

## 4. Retraining Checklist

Before promoting a retrained model bundle:
1. Confirm 30-resample bootstrap stability is at least 0.80.
2. Confirm the smallest segment holds at least 2% of customers.
3. Confirm Tier P1 continues to capture a high share of conversions and revenue.
4. Re-export `app/model/kprototypes_k7_bundle.joblib` and verify 6 sample customer profiles in `notebooks/08_deployment_and_refresh.ipynb`.
