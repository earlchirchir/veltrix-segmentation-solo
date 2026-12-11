# Hand-Off Summary — Veltrix Customer & Buyer Segmentation

**Author:** Earl Chirchir (solo data-science project, Amdari internship)  
**Project Root:** `C:\Users\earlc\Amdari\Week 11\veltrix-segmentation-solo`  
**Private GitHub Repo:** `https://github.com/earlchirchir/veltrix-segmentation-solo` (branch `main`, pushed & synced)

For the full run log, checklist, and commit hashes from the 8-notebook restructuring, see [docs/run_summary.md](run_summary.md).

---

## 1. Quick Status Snapshot
- **Workflow:** 8 clean, short-cell notebooks (`01_data_extraction.ipynb` through `08_deployment_and_refresh.ipynb`) + `appendix_model_experiments.ipynb` (old v1 notebooks safely backed up in `notebooks/_archive_v1/`). All 9 executed top-to-bottom with zero errors.
- **Winning Model (unchanged):** **K-Prototypes (`K = 7`, `gamma = 0.5`)** on 29 features (`100,573` deduplicated customers) — Gower silhouette `0.1663`, bootstrap stability `0.8055 ± 0.1169`, leakage sensitivity `ARI = 0.8878`, post-lock hidden-persona **`ARI = 0.6361`** (target `>= 0.50`), and **`100.0%` active-lead match rate** (target `>= 95%`).
- **Reports & Assets:** `reports/validation_report.md`, `reports/demand_report.md`, `reports/segment_profile_report.md`, 7 one-page persona cards (`reports/persona_cards/`), 14 PNG figures, `docs/eda_summary.md`, `docs/data_quality_log.csv`, `docs/decision_log.md`, `docs/runbook.md`, `scripts/score_new_customers.py`, `scripts/monthly_refresh.py`.
- **Presentation & App:** 11-slide non-technical PowerPoint (`deliverables/Veltrix_DS_Presentation.pptx`, including CV Impact Statement, EDA findings, and ARI) + `deliverables/numbers_to_know.md` + lightweight 3-page Streamlit app (`app/streamlit_app.py`, `19.8 KB` model bundle, 100.00% batch parity).

---

## 2. Exact Commands for Live Demo & Operations (Windows PowerShell)

```powershell
# Launch the Streamlit app locally
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py

# Launch MLflow UI locally (20 logged runs)
$env:MLFLOW_ALLOW_FILE_STORE='true'
.\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns

# Run standalone batch scoring verification (100.00% match check)
.\.venv\Scripts\python.exe scripts/score_new_customers.py --input features/customer_features.parquet --verify features/customer_segments.parquet

# Run safe monthly refresh dry run (0 files overwritten)
.\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
```

---

## 3. Remaining Optional Action (Yours to Decide)
- **Public Streamlit Community Cloud deployment:** Never deployed automatically per ground rules. Whenever you wish to publish the app, connect `earlchirchir/veltrix-segmentation-solo` (`main`) on Streamlit Community Cloud with main file `app/streamlit_app.py`, requirements `app/requirements.txt`, and Python `3.11` (all app assets use JSON/PNG/joblib so zero CSV files are required in Git).
