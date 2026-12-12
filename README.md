# Veltrix Customer and Buyer Segmentation

## 1. Overview
Veltrix is a synthetic UK estate agency and new-homes developer dataset containing 102,000 raw customer records (100,573 unique customers after deduplication) and 19,079,873 rows across 13 Parquet tables from 1 January 2023 to 30 September 2026.

Treating every enquiry in the same way spends agent time on passive browsers (0.56% conversion) while delaying replies to high-value buyers (replies within 1 hour convert at 29.7%, compared with 0.6% after 24 hours).

K-Prototypes with K = 7 and gamma = 0.5 was trained on 29 prepared, leakage-free customer features to form 7 customer personas and P1 to P3 routing tiers. The model achieved 0.8055 bootstrap stability across 30 resamples and an Adjusted Rand Index (ARI) of 0.6361 against the restricted hidden-persona key (target 0.50 or higher). Routing the top 19.0% of customers (Tier P1) targets 36.3% of total revenue.

## 2. Data
The synthetic Veltrix dataset (13 raw Parquet tables, CSV exports, and engineered Parquet feature tables) is kept locally and is not stored in this repository. Only code, notebooks, documentation, reports, three small summary CSVs in `reports/`, figures, and the lightweight Streamlit app bundle are tracked in Git.

## 3. Repository Structure
```text
veltrix-segmentation-solo/
├── app/                         # Streamlit app and saved 19.8 KB K=7 model bundle
├── data/                        # Local only (ignored by Git): raw Parquet tables and CSV copies
├── deliverables/                # PowerPoint presentation deck and presenter numbers sheet
├── docs/                        # Data quality report, EDA summary, decision log, and runbook
├── features/                    # Local Parquet feature, outcome, and segment tables (ignored) and feature dictionary
├── mlruns/                      # Local MLflow experiment store (ignored by Git; 20 tracked runs)
├── notebooks/                   # 8 sequential notebooks and technical appendix
├── reports/                     # Validation, demand, and segment reports, 7 persona cards, summary CSVs, PNG figures
├── scripts/                     # Standalone batch scoring and dry-run monthly refresh scripts
├── LICENSE                      # MIT License
├── requirements.txt             # Project Python dependencies (Python 3.11)
└── README.md                    # Project overview and setup guide
```

## 4. Workflow and Notebooks

| Notebook | Focus | Primary Outputs |
| --- | --- | --- |
| [01_data_extraction.ipynb](notebooks/01_data_extraction.ipynb) | Connect DuckDB to all 13 Parquet tables, inventory rows and keys, check CSV copies | Table inventory, `data/csv/*.csv` |
| [02_data_cleaning.ipynb](notebooks/02_data_cleaning.ipynb) | Audit missing values, budget typos, labels, duplicates, and active-lead match rate | `docs/data_quality_log.csv` |
| [03_eda.ipynb](notebooks/03_eda.ipynb) | Build 10 charts covering seasonality, stamp duty spike, response speed, and 12-month baselines | `reports/figures/eda_*.png`, `docs/eda_summary.md` |
| [04_feature_engineering.ipynb](notebooks/04_feature_engineering.ipynb) | Aggregate 15.2M views and 2.0M sessions in DuckDB into 29 features plus a separate outcomes table | `features/customer_features.parquet`, `features/customer_outcomes.parquet`, `features/model_columns.json` |
| [05_clustering.ipynb](notebooks/05_clustering.ipynb) | Compare K-Means (K = 2 to 12), K-Prototypes (K = 6 to 9, gamma = 0.5), and Ward clustering | `reports/clustering_comparison.csv`, `features/labels_*.parquet` |
| [06_validation.ipynb](notebooks/06_validation.ipynb) | Evaluate bootstrap stability, outcome tests, leakage check, and post-lock answer-key audit | `reports/validation_report.md`, `reports/validation_candidates.csv` |
| [07_personas_and_tiers.ipynb](notebooks/07_personas_and_tiers.ipynb) | Profile 7 personas, apply P1 to P3 routing rule, and generate persona cards and demand report | `features/customer_segments.parquet`, `reports/persona_cards/*.md`, `reports/demand_report.md` |
| [08_deployment_and_refresh.ipynb](notebooks/08_deployment_and_refresh.ipynb) | Inspect Streamlit app bundle, test 6 live profiles, and run batch scoring and dry-run refresh | `scripts/score_new_customers.py`, `scripts/monthly_refresh.py`, `docs/runbook.md` |
| [appendix_model_experiments.ipynb](notebooks/appendix_model_experiments.ipynb) | Document K-Modes (K = 6 to 9), full K-Means K = 2 to 12 table, Gower distance, and MLflow logs | Full technical appendix |

## 5. Reports, Documentation and Presentation
- Reports: [Validation report](reports/validation_report.md), [Demand report](reports/demand_report.md), [Segment profile report](reports/segment_profile_report.md), and the 7 one-page [Persona cards](reports/persona_cards/).
- Documentation: [Data quality report](docs/data_quality_report.md), [EDA summary](docs/eda_summary.md), [Decision log](docs/decision_log.md), [Feature dictionary](features/feature_dictionary.md), and [Monthly refresh runbook](docs/runbook.md).
- Presentation: [Executive slide deck](deliverables/Veltrix_DS_Presentation.pptx) and [Key numbers reference](deliverables/numbers_to_know.md).

## 6. Key Findings
1. Response speed and agent seniority strongly separate conversion. Leads answered within 1 hour convert at 29.7%, compared with 14.2% at 1 to 4 hours, 5.0% at 4 to 24 hours, and 0.6% after 24 hours. Senior agents convert 25.7% of leads, compared with 12.0% for Junior agents (a 114.7% lift). March 2025 showed a 41.8% lead surge and an 88.8% completion spike ahead of the stamp duty change.
2. K-Prototypes with K = 7 produced 7 stable, leakage-free segments with a 29.5 percentage-point conversion spread (0.56% to 30.06%) and a 44x mean revenue ratio (£2,098 to £92,226). Bootstrap stability reached 0.8055, leakage-sensitivity ARI reached 0.8878 after removing all 6 sales-funnel features, and the post-lock answer-key ARI reached 0.6361 (with 100.00% duplicate-merge precision).
3. The P1 to P3 routing rule focuses agent capacity on high-value segments. Tier P1 covers 19.0% of customers yet accounts for 33.5% of conversions and 36.3% of total revenue (£1.47B). Tier P3 covers 12.4% of customers (Passive Window Shoppers, 0.56% conversion) and only 0.5% of conversions, allowing automated email follow-up.

## 7. Model Results

| Model | K | Gower Silhouette (n = 8,000) | Bootstrap Stability (30 x 80% ARI) | Smallest Cluster | Conversion Spread | Status |
| --- | --- | --- | --- | --- | --- | --- |
| K-Prototypes (gamma = 0.5) | 6 | 0.1446 | 0.7357 (SD 0.1810) | 7.02% | 19.7 pp | Rejected (merges distinct groups) |
| K-Prototypes (gamma = 0.5) | 7 | 0.1663 | 0.8055 (SD 0.1169) | 6.70% | 29.5 pp | Selected (answer-key ARI 0.6361) |
| K-Prototypes (gamma = 0.5) | 8 | 0.1412 | 0.8315 (SD 0.1073) | 6.37% | 29.6 pp | Rejected (lower Gower silhouette) |
| K-Prototypes (gamma = 0.5) | 9 | 0.1758 | 0.7300 (SD 0.1211) | 3.70% | 30.0 pp | Rejected (stability below 0.80) |
| K-Means (one-hot, 105 dims) | 8 | 0.1539 | 0.9545 (SD 0.0625) | 5.47% | 29.6 pp | Baseline (lower mixed-data silhouette) |
| K-Modes (quartile-binned) | 6 to 9 | 0.0703 to 0.0889 | Not run | 6.71% to 10.32% | Not run | Eliminated (loses numeric detail) |

## 8. Personas and Routing Tiers

Routing rule: Tier P1 (under 1 hour senior SLA) requires conversion of at least 19% and mean revenue of at least £45,000. Tier P2 (same-day specialist) requires conversion of at least 10% (excluding P1). Tier P3 (automated email only) applies where conversion is below 5%.

| Tier | Seg | Persona Name | Customers (%) | Conv % | Mean Rev / Cust | Late-Pay % (n Payers) | Recommended Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | 2 | Portfolio BTL Investors | 12,348 (12.3%) | 30.06% | £92,226 | 3.00% (3,712) | Senior investment desk (under 1 hour SLA); yield sheets and SPV terms |
| P1 | 4 | Offline Chain-Free Downsizers | 6,734 (6.7%) | 19.26% | £49,068 | 3.74% (1,297) | Immediate phone or branch callback (under 1 hour SLA); chain-free speed |
| P2 | 0 | Family Home Movers | 21,174 (21.1%) | 13.00% | £56,366 | 3.01% (2,752) | Same-day residential specialist; chain and school-catchment support |
| P2 | 5 | Overseas New-Build Investors | 7,040 (7.0%) | 11.29% | £56,013 | 7.37% (795) | International desk; 3D virtual tours and asynchronous off-hours messaging |
| P2 | 3 | Active First-Time Buyers | 21,925 (21.8%) | 12.60% | £39,673 | 3.53% (2,762) | Mobile-friendly follow-up; Lifetime ISA, shared-ownership, and mortgage guides |
| P2 | 6 | Urban & Corporate Renters | 18,897 (18.8%) | 18.79% | £5,062 | 8.74% (3,550) | Fast WhatsApp lettings desk with strict upfront referencing |
| P3 | 1 | Passive Window Shoppers | 12,455 (12.4%) | 0.56% | £2,098 | 1.19% (70) | Automated email alerts only; promote to P2 automatically on enquiry |

## 9. Setup and Local Demo Commands

1. Create the Python 3.11 virtual environment and install dependencies (Windows PowerShell):
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name veltrix-venv --display-name "Python 3.11 (Veltrix .venv)"
   ```
2. Run the notebooks in order (`01` to `08`, plus the optional appendix) using JupyterLab or `nbconvert`:
   - `notebooks/01_data_extraction.ipynb`
   - `notebooks/02_data_cleaning.ipynb`
   - `notebooks/03_eda.ipynb`
   - `notebooks/04_feature_engineering.ipynb`
   - `notebooks/05_clustering.ipynb`
   - `notebooks/06_validation.ipynb`
   - `notebooks/07_personas_and_tiers.ipynb`
   - `notebooks/08_deployment_and_refresh.ipynb`
   ```powershell
   .\.venv\Scripts\python.exe -m jupyter lab
   ```
3. Local demo and operations commands (Windows PowerShell):
   ```powershell
   # Launch the Streamlit app locally
   .\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py

   # Launch the local MLflow UI (20 tracked runs)
   $env:MLFLOW_ALLOW_FILE_STORE='true'
   .\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns

   # Run standalone batch scoring verification (100.00% parity check)
   .\.venv\Scripts\python.exe scripts/score_new_customers.py --input features/customer_features.parquet --verify features/customer_segments.parquet

   # Run safe monthly refresh dry run (zero files overwritten)
   .\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
   ```
