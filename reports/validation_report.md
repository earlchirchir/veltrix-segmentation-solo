# Validation Report: Veltrix Customer and Buyer Segmentation

Dataset: synthetic UK estate agency dataset (100,573 deduplicated customers; reference date 2026-10-01).
Selected model: K-Prototypes (K = 7, gamma = 0.5), recorded in `docs/decision_log.md`.
Source notebook: `notebooks/06_validation.ipynb`.

## 1. Candidate Model Comparison

All five shortlisted candidates were evaluated on identical fixed samples: mixed-data Gower silhouette (n = 8,000), 30-resample 80% bootstrap stability (Adjusted Rand Index mean and standard deviation), and external business outcome separation across all 100,573 customers (14,938 paying customers for late-payment rate).

| Model | K | Gower Silhouette | Bootstrap ARI (30 x 80%) | Smallest Cluster | Conversion Cramer's V (Spread) | Revenue Epsilon-Squared | Late-Pay Epsilon-Squared (n = 14,938) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| K-Prototypes (gamma = 0.5) | 6 | 0.1446 | 0.7357 (SD 0.1810) | 7.02% | 0.1891 (19.7 pp) | 0.0341 | 0.2700 |
| K-Prototypes (gamma = 0.5, Winner) | 7 | 0.1663 | 0.8055 (SD 0.1169) | 6.70% | 0.2189 (29.5 pp) | 0.0467 | 0.2713 |
| K-Prototypes (gamma = 0.5) | 8 | 0.1412 | 0.8315 (SD 0.1073) | 6.37% | 0.2199 (29.6 pp) | 0.0468 | 0.2755 |
| K-Prototypes (gamma = 0.5) | 9 | 0.1758 | 0.7300 (SD 0.1211) | 3.70% | 0.2260 (30.0 pp) | 0.0490 | 0.3357 |
| K-Means (one-hot) | 8 | 0.1539 | 0.9545 (SD 0.0625) | 5.47% | 0.2188 (29.6 pp) | 0.0462 | 0.2783 |

All outcome p-values are below 1e-100 because of the large sample size (n = 100,573), so practical separation was assessed using effect sizes (Cramer's V and Kruskal-Wallis epsilon-squared).

## 2. Reasons K-Prototypes (K = 7) Was Chosen

1. Stability and cohesion targets were met. The model reached a Gower silhouette of 0.1663 (typical for overlapping mixed customer groups), bootstrap stability of 0.8055 (meeting the 80% target), and balanced segment sizes from 6.70% to 21.80%.
2. Commercial outcomes separated clearly. Conversion ranges from 0.56% to 30.06% (29.5 percentage-point spread), mean revenue ranges from £2,098 to £92,226 (44x ratio), and late-payment rate ranges from 1.19% to 8.74% across the 14,938 paying customers.
3. Leakage sensitivity passed. Removing all 6 sales-funnel features (`enquiry_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`, `main_lead_source`, and `main_interaction_channel`) yielded an ARI of 0.8878, confirming that the 7 segments reflect customer intent, budget, and browsing behaviour rather than funnel leakage.
4. Competing models showed clear trade-offs. K = 6 merged distinct groups into a 30.36% segment and cut the conversion spread by nearly 10 percentage points (19.7 pp compared with 29.5 pp). K = 8 split renters into overlapping groups and dipped to 0.1412 on Gower silhouette. K = 9 split Family Home Movers on missing budget and dropped stability to 0.7300. K-Means converted 11 categorical columns into 87 binary Euclidean axes and scored 0.1539 on mixed-data Gower silhouette. K-Modes scored 0.0703 to 0.0889 on Gower silhouette and was eliminated.

## 3. Post-Lock Answer-Key Audit

Strictly after K-Prototypes (K = 7) was recorded in `docs/decision_log.md`, the locked segment labels were evaluated against `_restricted/_answer_key_customer_persona.parquet`. The answer key was never used as a feature, for tuning, or for choosing K.

- Hidden-persona ARI: 0.6361 across all 100,573 customers (exceeding the 0.50 target).
- Duplicate-match accuracy: 100.00% precision (1,427 of 1,427 exact-hash merged pairs matched the true `duplicate_of` record with 0 false merges) and 71.35% recall (1,427 of 2,000 total duplicates; the remaining 573 share neither email nor phone hashes).

## 4. Limitations

- The dataset is synthetic, so prototypes and routing thresholds must be re-fitted on live CRM data before production rollout.
- A Gower silhouette of 0.1663 reflects natural overlap between mixed customer groups; validation therefore relied on bootstrap stability (0.8055), external outcomes, and the post-lock hidden-persona ARI (0.6361).
- Corporate Tenants (about 3.7% of customers) sit inside Urban & Corporate Renters at K = 7; separating them at K = 9 lowered overall stability below 0.80.
- Late-payment rates apply only to the 14,938 customers with payment records (including 70 payers in Passive Window Shoppers, which carries wider sampling variance).
