# Presenter Reference: Key Project Numbers

Every figure below traces directly to an executed notebook (`notebooks/01_data_extraction.ipynb` to `notebooks/08_deployment_and_refresh.ipynb`) or saved report.

## 1. Data Scale, Deduplication and Match Rate

| Figure | Meaning | Explanation |
| --- | --- | --- |
| 19,129,517 rows across 13 tables | Raw synthetic dataset (`property_views` holds 15,163,137 rows, or 1.09 GB as CSV) | Aggregations were run directly on Parquet files in DuckDB instead of loading 15.2M rows into pandas. |
| 102,000 to 100,573 customers | 1,427 exact `email_sha256` or `phone_sha256` duplicates merged | Duplicate activity was merged onto the earliest `created_at` record so 1,407 leads, 230 transactions, and 2,237 sessions were preserved (100.00% precision and 71.35% recall against the answer key). |
| 100.00% active-lead match rate | 4,380 of 4,380 active leads (95,804 of 95,804 total leads) link to one deduplicated `customer_id` | Exceeds the 95% target with 0 orphan leads. |
| 18.65% missing `age_band` (Individuals) | 28,096 total nulls equal 11,156 structural (100% of SPV and Corporate) plus 16,940 Individuals | Organisations were labelled Not applicable (Org) and missing Individuals were labelled Unknown to keep companies separate from undisclosed people. |
| 273 budget typos fixed | 65 buy under £10k (x1,000), 54 buy over £2.5M (/10), 101 stray leading 1 (-£1M), 53 annual rent over £8k (/12) | Every rule was verified against viewed property prices. `budget_missing` and `rent_budget_missing` flags were created before imputation. |
| 29 model features (18 numeric, 11 categorical) | Final clustering inputs (0 nulls, 0 outcome columns; target 21 or more) | Five redundant columns correlated above 0.80 were excluded from model inputs to avoid double-weighting distances. |

## 2. Exploratory Data Analysis Findings (`notebooks/03_eda.ipynb`)

| Figure | Meaning | Explanation |
| --- | --- | --- |
| +41.8% leads and +88.8% completions in March 2025 | Stamp duty deadline spike (2,336 to 3,313 leads; 384 to 725 completions), followed by an April drop | Shows sharp demand sensitivity to tax deadlines alongside recurring August and December dips. |
| 29.7% conversion under 1 hour vs 0.6% over 24 hours | Conversion falls steeply with slower replies (14.2% at 1 to 4 hours, 5.0% at 4 to 24 hours) | Provides the operational case for the under 1 hour Tier P1 response target. |
| 25.7% Senior vs 16.7% Mid vs 12.0% Junior | Lead conversion by agent seniority (+114.7% lift for Senior over Junior) | Supports routing Tier P1 buyers directly to Senior agents. |
| Trailing 12-month baselines (28,999 leads, Oct 2025 to Sep 2026) | Closed-lead conversion 17.38% (all-lead 14.76%), median first response 100 minutes, median days to close 34 days, CPL £21.32 overall (£64.59 campaign leads) | Establishes pre-rollout operational benchmarks for measuring pilot lift. |

## 3. Clustering, Validation and Post-Lock Answer-Key Audit

| Figure | Meaning | Explanation |
| --- | --- | --- |
| Gower silhouette 0.1663 (K-Prototypes K = 7, n = 8,000) | Mixed-data group separation (higher is tighter) | Values around 0.16 to 0.19 are expected when mixed customer groups overlap. It outperforms K = 6 (0.1446), K = 8 (0.1412), K-Means K = 8 (0.1539), and K-Modes (0.0703 to 0.0889). |
| Bootstrap stability 0.8055 (SD 0.1169) | Mean ARI across 30 random 80% resamples (target 80% or higher) | Meets the 80% stability target and exceeds K = 6 (0.7357) and K = 9 (0.7300). |
| Ward sanity check ARI 0.5786 | Agreement with independent Hierarchical Ward clustering (K = 8, n = 8,000) | Confirms that the clusters reflect underlying structure rather than an artefact of one algorithm. |
| Leakage sensitivity ARI 0.8878 | Agreement after removing all 6 sales-funnel features | Confirms the 7 segments come from customer intent, budget, and browsing rather than funnel leakage. |
| Post-lock hidden-persona ARI 0.6361 | Agreement of locked K = 7 segments with hidden personas (n = 100,573; target 0.50 or higher) | Evaluated strictly after locking K = 7 in `docs/decision_log.md`; never used in training or tuning. |

## 4. Outcomes, Routing Tiers and Deployment

| Figure | Meaning | Explanation |
| --- | --- | --- |
| 29.5 pp conversion spread (0.56% to 30.06%) | Conversion Cramer's V is 0.2189 (p < 1e-100) | Portfolio BTL Investors convert more than 50x higher than Passive Window Shoppers. |
| 44x mean revenue ratio (£2,098 to £92,226) | Kruskal-Wallis epsilon-squared is 0.0467 (p < 1e-100) | Shows strong commercial separation across segments. |
| 4.75% overall late-payment rate (14,938 payers) | Ranges from 1.19% (Window Shoppers, n = 70) to 8.74% (Renters, n = 3,550); epsilon-squared is 0.2713 | Late-payment rate applies only to the 14,938 customers with payment records. |
| Tier P1: 19.0% of customers, 33.5% of conversions, 36.3% of revenue | Rule: conversion at least 19% and mean revenue at least £45,000 (Portfolio BTL and Offline Downsizers) | Focusing senior under 1 hour follow-up on 19.0% of leads targets £1.47B (36.3%) of total revenue. |
| Tier P3: 12.4% of customers, 0.5% of conversions | Rule: conversion below 5% (Passive Window Shoppers: 30 sessions, 0 enquiries, 72.9% missing budget) | Automating follow-up for 12,455 passive browsers frees agent capacity while affecting only 70 conversions. |
| 100.00% scoring parity (19.8 KB model bundle) | `scripts/score_new_customers.py` and `app/streamlit_app.py` vs `features/customer_segments.parquet` | Verified exact reproduction across all 100,573 rows, 6 of 6 live profiles, and 0.00% drift on the dry-run refresh. |
