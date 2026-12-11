# Veltrix Customer & Buyer Segmentation

## 1. Overview
Veltrix is a **synthetic** UK estate agency and new-homes developer dataset (`102,000` raw customer records -> `100,573` unique customers; `19.13M` rows across 13 Parquet tables; Jan 2023 – Sep 2026).  
Treating every lead identically wastes agent time on passive browsers (`0.6%` conversion) while delaying responses to high-value buyers (replies under 1 hour convert at `29.7%` vs `0.6%` after 24 hours).  
Using **K-Prototypes (`K = 7`, `gamma = 0.5`)** on 29 clean, leakage-free customer features, we segmented Veltrix's base into **7 actionable personas** and **P1–P3 routing tiers** — achieving **`0.8055`** bootstrap stability, **`0.6361`** Adjusted Rand Index against the restricted hidden-persona key (target `>= 0.50`), and routing the top **19.0%** of customers (`P1`) to target **36.3% of total revenue**.

---

## 2. Repository Structure
```text
veltrix-segmentation-solo/
├── app/                         # Lightweight Streamlit app (~1.0 MB) & saved 20 KB K=7 model bundle
├── data/                        # Local only (ignored by Git): raw Parquet tables & CSV copies
├── deliverables/                # Non-technical PowerPoint deck & presenter numbers cheat sheet
├── docs/                        # Data quality log/report, EDA summary, decision log, runbook, run summary
├── features/                    # Local Parquet feature/outcome/segment tables (ignored) & feature dictionary
├── mlruns/                      # Local MLflow experiment store (ignored by Git; 20 tracked runs)
├── notebooks/                   # 8 sequential step-by-step notebooks + appendix (+ _archive_v1 backup)
├── reports/                     # Validation, demand, and segment reports, 7 persona cards, PNG figures
├── scripts/                     # Standalone batch scoring & dry-run monthly refresh scripts
├── convert_to_csv.py            # DuckDB Parquet-to-CSV export script
├── requirements.txt             # Project Python dependencies (Python 3.11)
└── README.md                    # Project overview & setup guide
```

---

## 3. Workflow and Notebooks

| Notebook | Focus | Primary Outputs |
|---|---|---|
| [01_data_extraction.ipynb](notebooks/01_data_extraction.ipynb) | Connect DuckDB to all 13 Parquet tables, inventory rows/keys, verify CSV copies | Table inventory, `data/csv/*.csv` |
| [02_data_cleaning.ipynb](notebooks/02_data_cleaning.ipynb) | Audit missing values, budget typos, labels, duplicates & 100.0% active-lead match rate | `docs/data_quality_log.csv` |
| [03_eda.ipynb](notebooks/03_eda.ipynb) | 10 plain-English business charts (seasonality, stamp duty spike, response speed, baselines) | `reports/figures/eda_*.png`, `docs/eda_summary.md` |
| [04_feature_engineering.ipynb](notebooks/04_feature_engineering.ipynb) | Aggregate 15.2M views & 2M sessions in DuckDB into 29 clean features + separate outcomes | `features/customer_features.parquet`, `customer_outcomes.parquet`, `model_columns.json` |
| [05_clustering.ipynb](notebooks/05_clustering.ipynb) | Compare K-Means (`K=2–12`), K-Prototypes (`K=6–9`, `γ=0.5`), and Ward sanity check (`ARI=0.58`) | `reports/clustering_comparison.csv`, `features/labels_*.parquet` |
| [06_validation.ipynb](notebooks/06_validation.ipynb) | Bootstrap stability, outcome tests, leakage check (`ARI=0.89`), post-lock answer-key audit (`ARI=0.64`) | `reports/validation_report.md`, `reports/validation_candidates.csv` |
| [07_personas_and_tiers.ipynb](notebooks/07_personas_and_tiers.ipynb) | Name 7 personas, apply P1–P3 rule, generate heatmap/UMAP, persona cards & demand report | `features/customer_segments.parquet`, `reports/persona_cards/*.md`, `reports/demand_report.md` |
| [08_deployment_and_refresh.ipynb](notebooks/08_deployment_and_refresh.ipynb) | Walk through Streamlit app, test 6 live profiles, run batch scoring & dry-run refresh | `scripts/score_new_customers.py`, `scripts/monthly_refresh.py`, `docs/runbook.md` |
| [appendix_model_experiments.ipynb](notebooks/appendix_model_experiments.ipynb) | K-Modes (`K=6–9`), full K-Means (`K=2–12`) table, Gower distance notes, MLflow 20-run query | Full technical appendix |

---

## 4. Key Findings
1. **Speed-to-lead and agent seniority drive massive conversion lift:** Leads answered in **under 1 hour convert at 29.7%** (vs **14.2%** at 1–4 hrs, **5.0%** at 4–24 hrs, and **0.6%** over 24 hrs), while Senior agents convert at **25.7%** vs **12.0%** for Juniors (+114.7% lift). March 2025 saw a **+41.8% lead surge** and **+88.8% completion spike** ahead of the stamp duty change.
2. **Seven stable, leakage-free customer personas explain a 29.5 pp conversion gap and 44× revenue ratio:** `K-Prototypes (K = 7)` achieved **`0.8055`** bootstrap stability, **`0.8878`** leakage-sensitivity ARI (dropping all 6 funnel features), and **`0.6361`** ARI against the restricted hidden-persona answer key (`100.0%` duplicate-merge precision).
3. **P1–P3 routing unlocks immediate operational focus:** Routing just **19.0% of customers (`Tier P1`)** to a <1 hour senior-agent SLA targets **33.5% of conversions** and **36.3% of total revenue** (£1.47B), while moving **12.4% (`Tier P3`: Passive Window Shoppers, 0.6% conversion)** to automated email nurture frees agent capacity immediately.

---

## 5. Model Results

| Model | K | Gower Silhouette (`n=8,000`) | Bootstrap Stability (30×80% ARI) | Smallest Cluster | Conversion Spread | Status |
|---|---:|---:|---:|---:|---:|---|
| K-Prototypes (`γ = 0.5`) | 6 | 0.1446 | 0.7357 ± 0.1810 | 7.02% | 19.7 pp | Rejected (lumps groups) |
| **K-Prototypes (`γ = 0.5`)** | **7** | **0.1663** | **0.8055 ± 0.1169** | **6.70%** | **29.5 pp** | **Chosen Winner** (`Answer-key ARI = 0.6361`) |
| K-Prototypes (`γ = 0.5`) | 8 | 0.1412 | 0.8315 ± 0.1073 | 6.37% | 29.6 pp | Rejected (lower Gower sil) |
| K-Prototypes (`γ = 0.5`) | 9 | 0.1758 | 0.7300 ± 0.1211 | 3.70% | 30.0 pp | Rejected (stability < 0.80) |
| K-Means (one-hot, 105 dims) | 8 | 0.1539 | 0.9545 ± 0.0625 | 5.47% | 29.6 pp | Baseline (lower mixed-data sil) |
| K-Modes (quantile-binned) | 6–9 | 0.0703–0.0889 | — | 6.71–10.32% | — | Eliminated (loses numeric detail) |

---

## 6. Personas and Routing Tiers

**Routing Rule:** `P1` (<1 hr senior SLA): Conv `>= 19%` & Mean Rev `>= £45k` | `P2` (Same-day specialist): Conv `>= 10%` | `P3` (Automated email only): Conv `< 5%`.

| Tier | Seg | Persona Name | Customers (%) | Conv % | Mean Rev / Cust | Late-Pay % (`n` Payers) | Recommended Action |
|---|---:|---|---:|---:|---:|---:|---|
| **P1** | 2 | **Portfolio BTL Investors** | 12,348 (12.3%) | **30.1%** | **£92,226** | 3.0% (`3,712`) | Senior investment desk (<1 hr SLA); yield sheets & SPV terms |
| **P1** | 4 | **Offline Chain-Free Downsizers** | 6,734 (6.7%) | **19.3%** | **£49,068** | 3.7% (`1,297`) | Immediate phone/branch callback (<1 hr SLA); chain-free speed |
| **P2** | 0 | **Family Home Movers** | 21,174 (21.1%) | 13.0% | £56,366 | 3.0% (`2,752`) | Same-day residential specialist; chain & school-catchment support |
| **P2** | 5 | **Overseas New-Build Investors** | 7,040 (7.0%) | 11.3% | £56,013 | 7.4% (`795`) | International desk; 3D virtual tours & async off-hours messaging |
| **P2** | 3 | **Active First-Time Buyers** | 21,925 (21.8%) | 12.6% | £39,673 | 3.5% (`2,762`) | Mobile-friendly nurture; LISA/shared-ownership & mortgage guides |
| **P2** | 6 | **Urban & Corporate Renters** | 18,897 (18.8%) | 18.8% | £5,062 | **8.7%** (`3,550`) | Fast WhatsApp lettings desk + strict upfront referencing |
| **P3** | 1 | **Passive Window Shoppers** | 12,455 (12.4%) | **0.6%** | **£2,098** | 1.2% (`70`) | Automated email alerts only; auto-promote to P2 on enquiry |

---

## 7. Setup

1. **Create the Python 3.11 virtual environment and install dependencies (Windows PowerShell):**
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name veltrix-venv --display-name "Python 3.11 (Veltrix .venv)"
   ```
2. **Run notebooks, MLflow UI, or monthly refresh dry run locally:**
   ```powershell
   .\.venv\Scripts\python.exe -m jupyter lab
   $env:MLFLOW_ALLOW_FILE_STORE='true'; .\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns
   .\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run
   ```
3. **Run the Streamlit app locally (or deploy publicly via Streamlit Community Cloud):**
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
   ```
   *To deploy publicly on Streamlit Community Cloud:* connect `earlchirchir/veltrix-segmentation-solo` (`main`), set **Main file path** to `app/streamlit_app.py`, **Requirements file** to `app/requirements.txt`, and **Python version** to `3.11` (the `app/` folder is ~1.0 MB and contains zero raw data).
