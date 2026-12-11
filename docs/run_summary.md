# Run Summary: Veltrix Customer and Buyer Segmentation

Date: 2026-12-11
Repository: `https://github.com/earlchirchir/veltrix-segmentation-solo` (branch `main`, private)
Environment: `.\.venv\Scripts\python.exe` (Python 3.11.15; Jupyter kernel `veltrix-venv`)

## 1. Completed Steps

1. Archived initial notebooks: `01_data_quality.ipynb`, `02_feature_engineering.ipynb`, `03_clustering_mlflow.ipynb`, and `04_validation_personas.ipynb` were moved to `notebooks/_archive_v1/` with zero deletions.
2. Built and executed 8 sequential notebooks plus an appendix: every notebook ran from top to bottom with zero errors while keeping all K-Prototypes (K = 7) assignments and numbers identical.
3. Completed post-lock answer-key evaluation: strictly after verifying that K-Prototypes (K = 7) was recorded in `docs/decision_log.md`, the locked segments were scored against `_restricted/_answer_key_customer_persona.parquet`, reaching an ARI of 0.6361 (target 0.50 or higher) and 100.00% duplicate-merge precision (71.35% recall).
4. Generated reports, persona cards, and operational scripts: `docs/data_quality_log.csv`, `docs/eda_summary.md`, `docs/runbook.md`, `reports/validation_report.md`, `reports/demand_report.md`, `reports/segment_profile_report.md`, 7 persona cards in `reports/persona_cards/`, `scripts/score_new_customers.py` (100.0000% parity verified), and `scripts/monthly_refresh.py` (dry-run verified with 0.00% drift and 0 files overwritten).
5. Packaged JSON app assets (`app/assets/*.json`) so `app/streamlit_app.py` works without tracking any CSV files in Git; verified 6 of 6 live profiles and all 3 pages via Streamlit `AppTest`.
6. Rewrote `README.md`, updated `deliverables/Veltrix_DS_Presentation.pptx` (11 slides, zero code, EDA findings, post-lock ARI, CV impact statement slide, and speaker notes), and updated `deliverables/numbers_to_know.md`.
7. Verified that no data files were staged, committed in logical groups, and pushed to `origin main`.

## 2. Notebook Summaries

- `notebooks/01_data_extraction.ipynb`: Connects DuckDB to all 13 raw Parquet tables (19,129,517 rows), inventories row counts and primary keys (0 duplicates), documents table linkages, and checks that all 13 CSV copies exist in `data/csv/`.
- `notebooks/02_data_cleaning.ipynb`: Audits missing values (`age_band`, `response_time_min`, budgets), budget typos (273 fixed), spelling variants, and exact-hash duplicates (1,427 merged, leaving 100,573 unique customers); confirms a 100.00% active-lead match rate (4,380 of 4,380) and saves `docs/data_quality_log.csv`.
- `notebooks/03_eda.ipynb`: Produces 10 charts (`reports/figures/eda_*.png`) covering the March 2025 stamp duty spike (+41.8% leads, +88.8% completions), August and December dips, conversion by channel and agent seniority (25.7% Senior vs 12.0% Junior), speed-to-lead (29.7% under 1 hour vs 0.6% over 24 hours), overseas digital signals, and trailing 12-month baselines; saves `docs/eda_summary.md`.
- `notebooks/04_feature_engineering.ipynb`: Aggregates 15.2M property views and 2.0M web sessions in DuckDB into 29 model features (18 numeric, 11 categorical, 0 nulls; 5 redundant columns above 0.80 correlation excluded) and isolates outcomes in `features/customer_outcomes.parquet`.
- `notebooks/05_clustering.ipynb`: Compares K-Means (K = 2 to 12), K-Prototypes (K = 6 to 9, gamma = 0.5), and an independent Hierarchical Ward sanity check (K = 8, n = 8,000, ARI = 0.5786).
- `notebooks/06_validation.ipynb`: Evaluates candidate models on Gower silhouette, 30-resample bootstrap stability, external outcome tests, and leakage sensitivity (ARI = 0.8878), confirms K-Prototypes (K = 7) in `docs/decision_log.md`, and performs the post-lock answer-key audit (ARI = 0.6361, 100.00% duplicate precision).
- `notebooks/07_personas_and_tiers.ipynb`: Profiles the 7 personas, applies the P1 to P3 routing rule, displays the heatmap, outcomes chart, and 2-D UMAP projection, and writes 7 persona cards (`reports/persona_cards/`), `reports/demand_report.md`, and `reports/segment_profile_report.md`.
- `notebooks/08_deployment_and_refresh.ipynb`: Inspects the 19.8 KB model bundle, tests 6 live customer profiles (6 of 6 accurate), verifies `scripts/score_new_customers.py` (100.0000% parity), and runs `scripts/monthly_refresh.py --dry-run` (0.00% drift, 0 files overwritten).
- `notebooks/appendix_model_experiments.ipynb`: Documents K-Modes (K = 6 to 9, Gower silhouette 0.0703 to 0.0889), the full K-Means K = 2 to 12 table, mixed-data Gower distance, and queries all 20 runs logged in `mlruns/`.

## 3. Requirements Checklist

| Requirement | Target | Achieved | Status |
| --- | --- | --- | --- |
| Active leads matched to one customer ID | 95% or higher | 100.00% (4,380 of 4,380 active; 95,804 of 95,804 total) | Met |
| Number of segments | 6 to 8 | 7 segments (K-Prototypes K = 7) | Met |
| Bootstrap stability | 80% or higher | 80.55% (0.8055, SD 0.1169 across 30 x 80% resamples) | Met |
| Post-lock ARI against hidden personas | 0.50 or higher | 0.6361 (n = 100,573) | Met |
| Engineered model features | 21 or more | 29 features (18 numeric, 11 categorical, 0 nulls) | Met |
| EDA charts and 12-month baselines | About 10 charts | 10 charts (`eda_01` to `eda_10`) plus `docs/eda_summary.md` | Met |

## 4. Key Numbers

- Customers: 102,000 raw records reduced to 100,573 unique customers after merging 1,427 exact-hash duplicates (100.00% precision, 71.35% recall vs answer key; 100.00% active-lead match rate).
- Selected model: K-Prototypes (K = 7, gamma = 0.5) on 29 model features.
- Validity metrics: Gower silhouette 0.1663 (n = 8,000), Euclidean silhouette 0.1151 (n = 15,000), 30-resample bootstrap stability 0.8055 (SD 0.1169), Ward sanity check ARI 0.5786, leakage sensitivity ARI 0.8878, post-lock hidden-persona ARI 0.6361.
- Business outcomes: overall conversion 14.85%, mean revenue £40,256, late-payment rate 4.75% (n = 14,938 payers). Conversion spread is 29.5 percentage points (0.56% to 30.06%, Cramer's V 0.2189) and mean revenue ratio is 44x (£2,098 to £92,226, epsilon-squared 0.0467).
- Routing tiers: Tier P1 (19.0% of customers: Portfolio BTL Investors and Offline Chain-Free Downsizers) captures 33.5% of conversions and 36.3% of total revenue (£1.47B). Tier P2 (68.6% of customers: Family Home Movers, Overseas New-Build Investors, Active First-Time Buyers, and Urban & Corporate Renters) captures 66.0% of conversions and 63.1% of revenue. Tier P3 (12.4% of customers: Passive Window Shoppers, 0.56% conversion) accounts for 0.5% of conversions.

## 5. Git Commits and Push Status

Before every commit, `git diff --cached --name-only` and `git ls-files` confirmed zero tracked `data/`, `*.parquet`, `*.csv`, `_restricted`, `mlruns/`, or `.venv/` files.

- `e7a41d7`: Initial setup (environment requirements, README, CSV export script)
- `c86ccfd`: 8 modular notebooks, appendix, archived v1 notebooks, and scoring and refresh scripts
- `ae9ba5a`: Validation, demand, and segment reports, 7 persona cards, figures, runbook, and Streamlit app
- `d1d25b5`: Rewritten README and updated 11-slide presentation deck with CV impact and ARI
- `51df061`: Run summary and updated hand-off summary
- Push to `origin main`: succeeded. (A subsequent wording, tense, and formatting commit follows.)

## 6. Outstanding Items and Re-Run Commands

- Nothing failed and all requirements were met. Public Streamlit Cloud deployment remains optional per Section 7 of `README.md`.
- Re-run all 9 notebooks in PowerShell:
  ```powershell
  foreach ($nb in @(
      '01_data_extraction.ipynb','02_data_cleaning.ipynb','03_eda.ipynb',
      '04_feature_engineering.ipynb','05_clustering.ipynb','06_validation.ipynb',
      '07_personas_and_tiers.ipynb','08_deployment_and_refresh.ipynb',
      'appendix_model_experiments.ipynb'
  )) {
      .\.venv\Scripts\jupyter-nbconvert.exe --to notebook --execute --ExecutePreprocessor.kernel_name=veltrix-venv --ExecutePreprocessor.timeout=300 --inplace "notebooks/$nb"
  }
  ```
- Launch Streamlit app locally: `.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py`
- Launch MLflow UI locally: `$env:MLFLOW_ALLOW_FILE_STORE='true'; .\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns`
- Run monthly refresh dry run: `.\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run`
