# Hand-Off Summary: Veltrix Customer and Buyer Segmentation

Project root: `C:\Users\earlc\Amdari\Week 11\veltrix-segmentation-solo`
Repository: `https://github.com/earlchirchir/veltrix-segmentation-solo` (branch `main`, private, synced)

For the full run log, requirement checklist, and commit hashes, see `docs/run_summary.md`.

## 1. Current Status

- Notebooks: 8 sequential notebooks (`notebooks/01_data_extraction.ipynb` to `notebooks/08_deployment_and_refresh.ipynb`) plus `notebooks/appendix_model_experiments.ipynb`. The initial 4 v1 notebooks are archived in `notebooks/_archive_v1/`. All 9 active notebooks executed from top to bottom with zero errors.
- Selected model: K-Prototypes (K = 7, gamma = 0.5) on 29 features across 100,573 deduplicated customers. Gower silhouette is 0.1663, 30-resample bootstrap stability is 0.8055 (SD 0.1169), leakage sensitivity ARI is 0.8878, post-lock hidden-persona ARI is 0.6361 (target 0.50 or higher), and active-lead match rate is 100.00% (target 95% or higher).
- Reports and scripts: `reports/validation_report.md`, `reports/demand_report.md`, `reports/segment_profile_report.md`, 7 one-page persona cards in `reports/persona_cards/`, 14 PNG figures in `reports/figures/`, `docs/eda_summary.md`, `docs/data_quality_log.csv`, `docs/decision_log.md`, `docs/runbook.md`, `scripts/score_new_customers.py`, and `scripts/monthly_refresh.py`.
- Presentation and app: 11-slide PowerPoint deck (`deliverables/Veltrix_DS_Presentation.pptx`), presenter numbers reference (`deliverables/numbers_to_know.md`), and a 3-page Streamlit app (`app/streamlit_app.py`, 19.8 KB model bundle, 100.00% batch parity).

## 2. Commands for Local Demo and Operations (Windows PowerShell)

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

## 3. Public Deployment Option

The Streamlit app has not been deployed publicly. To publish on Streamlit Community Cloud, connect the GitHub repository (`main` branch), set the main file path to `app/streamlit_app.py`, set the requirements file to `app/requirements.txt`, and select Python 3.11. All app assets use JSON, PNG, and joblib formats, so no CSV files need to be tracked in Git.
