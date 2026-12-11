# Decision Log: Veltrix Customer and Buyer Segmentation

Running record of every technical and modelling decision made in this project, with justification and trade-offs.

## Project Setup

### D0.1: Python 3.11.15 Virtual Environment
- Decision: `.venv` was created with Python 3.11.15 instead of free-threaded Python 3.14t.
- Reason: Libraries with native extensions (`numba`, `umap-learn`, `pyarrow`, `mlflow`, `scipy`) ship prebuilt Windows wheels for Python 3.11 and install without compilation errors.
- Verification: All 16 packages in `requirements.txt` installed and imported without error, with exact versions pinned in `requirements-lock.txt`.

### D0.2: Private Repository with Zero Data Files Tracked
- Decision: Only code, notebooks, reports, documentation, and the small app bundle are tracked in Git; `data/`, `*.parquet`, `*.csv`, `mlruns/`, `.venv/`, and `_restricted/` are ignored via `.gitignore`.
- Reason: Raw data is treated as confidential and `property_views.csv` is 1.09 GB, exceeding GitHub's 100 MB file limit.

## Data Preparation and Feature Engineering

### D2.1: Merge Deterministic Exact-Hash Duplicates Instead of Deleting
- Decision: The 1,427 exact `email_sha256` and `phone_sha256` duplicate pairs were mapped onto their earliest `created_at` original `customer_id` across `leads` (1,407 leads), `transactions` (230 transactions), `web_sessions` (2,237 sessions), and `campaign_responses`, reducing 102,000 rows to 100,573 unique customers.
- Reason: Deleting duplicate rows would discard 230 real transactions and 1,407 leads. The remaining ~573 profile-only duplicates without matching hashes were left unmerged to avoid false merges between distinct people.

### D2.2: Separate `age_band` Nulls for Organisations and Individuals
- Decision: Null `age_band` values were filled as Not applicable (Org) for Limited company (SPV) and Corporate accounts (11,156 rows) and as Unknown for Individual customers (16,940 rows, 18.65% of individuals).
- Reason: Organisations do not have a biological age, so combining them with undisclosed individuals would blur a real structural difference.

### D2.3: Rule-Based Budget Typo Repair and 99.5th Percentile Capping
- Decision: Buy budgets under £10,000 were multiplied by 1,000 (65 rows after deduplication), buy budgets above £2,500,000 were divided by 10 (54 rows), stray leading 1 buy budgets exceeding 2.5x median viewed asking price had £1,000,000 subtracted (101 rows), and rent budgets above £8,000 were divided by 12 (53 rows). Remaining budgets and right-skewed activity counts were capped at the 99.5th percentile.
- Reason: Every rule was verified against viewed property prices. Rent budgets below £600 were left intact because they were plausible low monthly figures (1.2x to 2.2x below viewed rentals).

### D2.4: Separate Buy and Rent Imputation with Missingness Flags
- Decision: `budget_missing` and `rent_budget_missing` flags were added before imputation. Missing buy budgets were imputed only for Buyers (median viewed asking price, then Buyer median £305,000) and set to 0 for Renters. Missing rent budgets were imputed only for Renters (median viewed rent, then Renter median £1,500 pcm) and set to 0 for Buyers.
- Reason: Assigning a £1,500 pcm rent budget to Buyers would fabricate rental demand, while missingness flags retain the strong signal of casual browsers leaving budgets blank.

### D2.5: Exclude 5 Redundant Correlated Features (|r| > 0.80)
- Decision: `avg_viewed_price_gbp` (r = 0.96 with `clean_buy_budget_gbp`), `properties_viewed` (r = 0.95 with `total_sessions`), `unique_properties_viewed` (r = 0.98 with `properties_viewed`), `interaction_count` (r = 0.88 with `enquiry_count`), and `site_visit_count` (r = 0.83 with `enquiry_count`) were removed from `features/model_columns.json` and retained only for profiling.
- Reason: Distance-based clustering double-weights duplicated signals when near-identical columns remain. Pruning left 18 numeric and 11 categorical model inputs (29 total).

### D2.6: Outcomes Separation and Leakage-Risk Tagging
- Decision: All conversion, transaction, revenue, and payment metrics were isolated in `features/customer_outcomes.parquet`. Six funnel features (`enquiry_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`, `main_lead_source`, and `main_interaction_channel`) were tagged in `features/model_columns.json` for a sensitivity test.
- Reason: Prevents target leakage while allowing direct measurement of how much downstream funnel features affect the segments.

## Clustering Tracked in MLflow

### D3.1: Local MLflow File Store (`mlruns/`)
- Decision: `MLFLOW_ALLOW_FILE_STORE=true` was set so MLflow 3.18.1 logged all 20 runs (11 K-Means, 4 K-Prototypes, 4 K-Modes, and 1 Ward sanity check) to `mlruns/` under experiment `veltrix-segmentation`.
- Reason: Keeps all experiment tracking self-contained locally without requiring an external server.

### D3.2: Sampled Prototype Fitting (25,000 Rows, random_state = 42)
- Decision: K-Prototypes (`gamma = 0.5`, `init='Huang'`, `n_init=3`) and K-Modes were fitted on a fixed 25,000-customer sample and used to assign all 100,573 customers.
- Reason: Keeps runtime practical (55 to 115 seconds per K for K-Prototypes) while staying reproducible and statistically representative.

### D3.3: Categorical Weight gamma = 0.5 in K-Prototypes
- Decision: `gamma = 0.5` was selected using Huang's guideline (0.5 times the average standard deviation of the standardised numeric columns, where std = 1.0).
- Reason: Balances numeric Euclidean distance against categorical Hamming mismatch.

### D3.4: Dual Silhouette Evaluation (Gower and Euclidean)
- Decision: Every model was scored on identical fixed samples using mixed-data Gower distance (n = 8,000) and scaled numeric plus one-hot Euclidean distance (n = 15,000).
- Reason: Gower distance evaluates mixed numeric and categorical data fairly across all four model families.

### D3.5: Shortlist for Validation
- Decision: K-Modes was dropped (Gower silhouette 0.0703 to 0.0889 due to quantile-binning loss). K-Prototypes (K = 6, 7, 8, 9) and K-Means (K = 8) were shortlisted.
- Reason: K-Prototypes natively handles mixed data, keeps every cluster above 3.70%, and agreed strongly with Hierarchical Ward clustering (ARI = 0.5786).

## Validation, Personas and Routing Tiers

### D4.1: Selection of K-Prototypes (K = 7, gamma = 0.5)
- Decision: K-Prototypes with K = 7 was selected over K = 6, K = 8, K = 9, and K-Means (K = 8).
- Reason: Best combination of mixed-data Gower silhouette (0.1663), bootstrap stability (0.8055, SD 0.1169 across 30 x 80% resamples), balanced sizes (6.70% to 21.80%), and commercial separation (29.5 pp conversion spread, Cramer's V 0.2189, 44x revenue ratio) with zero redundant cluster splits. K = 9 split Family Home Movers on missing budget and dropped stability to 0.7300.

### D4.2: Leakage-Risk Sensitivity Check Passed (ARI = 0.8878)
- Decision: The 29-feature K-Prototypes (K = 7) solution was retained after removing all 6 sales-funnel features yielded an ARI of 0.8878 against the full-feature solution.
- Reason: Confirms the segments reflect customer intent, budget, and browsing behaviour rather than funnel leakage.

### D4.3: Explicit P1 to P3 Routing Rule
- Decision: Tier P1 (under 1 hour senior SLA) was defined as conversion of at least 19% and mean revenue of at least £45,000 (19.0% of customers, 36.3% of revenue). Tier P2 (same-day specialist) was defined as conversion of at least 10% excluding P1 (68.6% of customers, 63.1% of revenue). Tier P3 (automated email nurture only) was defined as conversion below 5% (12.4% of customers, 0.5% of conversions).
- Reason: Concentrates senior-agent speed on the highest-return leads while removing 12,455 passive browsers from manual queues.

## App Packaging, Restructuring and Post-Lock Audit

### D5.1: Self-Contained App Bundle (~1.0 MB)
- Decision: The fitted K-Prototypes (K = 7) model, `StandardScaler`, and column manifest were exported to `app/model/kprototypes_k7_bundle.joblib` (19.8 KB) and verified at 100.0000% match against Step 5 labels across all 100,573 customers. Summary tables were exported as JSON in `app/assets/` so the app requires no CSV files in Git.
- Reason: Guarantees identical training-to-inference preprocessing and keeps the app lightweight for deployment.

### D7.1: Modular 8-Notebook Structure with Archived Backup
- Decision: The initial 4 dense notebooks were moved to `notebooks/_archive_v1/` (zero deletions) and replaced by 8 sequential notebooks (`01_data_extraction.ipynb` to `08_deployment_and_refresh.ipynb`) plus `appendix_model_experiments.ipynb`, keeping all K-Prototypes (K = 7) results unchanged.
- Reason: Shorter single-purpose cells make every analytical step easier to inspect and present live.

### D7.2: Post-Lock Answer-Key Audit (ARI = 0.6361, 100.00% Duplicate Precision)
- Decision: Strictly after locking K-Prototypes (K = 7) in D4.1, the segments were evaluated against `data/raw/veltrix_medium/_restricted/_answer_key_customer_persona.parquet` in `notebooks/06_validation.ipynb`.
- Result: Hidden-persona ARI reached 0.6361 (exceeding the 0.50 target). Exact-hash duplicate merging reached 100.00% precision (1,427 of 1,427 exact matches, 0 false merges) and 71.35% recall (1,427 of 2,000 total duplicates). The answer key was never used as a feature, for tuning, or for choosing K.
