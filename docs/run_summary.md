# Run Summary — Veltrix Customer & Buyer Segmentation (Restructured 8-Notebook Workflow)

**Completed:** 2026-12-11  
**Repository:** `https://github.com/earlchirchir/veltrix-segmentation-solo` (branch `main`, private)  
**Environment:** `.\.venv\Scripts\python.exe` (Python 3.11.15; Jupyter kernel `veltrix-venv`)

---

## 1. Work Completed (In Order)
1. **Backed up original notebooks:** Created `notebooks/_archive_v1/` and moved `01_data_quality.ipynb`, `02_feature_engineering.ipynb`, `03_clustering_mlflow.ipynb`, and `04_validation_personas.ipynb` safely inside (zero files deleted).
2. **Built & executed 8 modular notebooks + appendix:** Every notebook was written in Earl's clean Nexora/Guest-Experience style (short cells, one idea per cell, numbered headings, plain-English explanations of technical terms, bulleted findings with exact numbers, relative paths, Summary & Next Step) and executed top-to-bottom (`Restart & Run All`) with **zero errors**.
3. **Preserved locked K-Prototypes (`K = 7`) results:** All segment assignments (`100,573` rows), metrics, and personas stayed 100.00% identical to the locked solution.
4. **Completed post-lock answer-key audit:** Strictly after verifying `K-Prototypes (K = 7)` was logged in `docs/decision_log.md`, scored our locked segments against `_restricted/_answer_key_customer_persona.parquet`, achieving **`ARI = 0.6361`** (target `>= 0.50`) and **`100.00%` duplicate-merge precision** (`71.35%` recall).
5. **Created all missing reports, persona cards & operational scripts:**
   - `docs/data_quality_log.csv`, `docs/eda_summary.md`, `docs/runbook.md`
   - `reports/validation_report.md`, `reports/demand_report.md`, `reports/segment_profile_report.md`
   - 7 one-page persona cards in `reports/persona_cards/`
   - `scripts/score_new_customers.py` (verified 100.0000% match vs `customer_segments.parquet`) and `scripts/monthly_refresh.py` (dry-run verified, 0% drift, 0 files overwritten)
   - Added tiny JSON table copies in `app/assets/*.json` so the Streamlit app works cleanly on Streamlit Cloud without ever committing a `.csv` file; re-verified 6/6 live predictions and all 3 pages via Streamlit `AppTest`.
6. **Rewrote `README.md` (Nexora style) & updated PowerPoint deck:** Updated `deliverables/Veltrix_DS_Presentation.pptx` to 11 slides (zero raw code, embedded charts, speaker notes on every slide, EDA operational findings, post-lock `ARI = 0.6361`, and a dedicated **CV Impact Statement** slide) and updated `deliverables/numbers_to_know.md`.
7. **Verified Git safety, committed in logical groups, and pushed to `origin main`.**

---

## 2. Notebook-by-Notebook Summary (All 9 Executed with Zero Errors)

- **`notebooks/01_data_extraction.ipynb`** *(15 cells, max 19 code lines)*: Registers all 13 raw Parquet tables (`19.13M` rows) in DuckDB, inventories row/column counts and primary keys (0 duplicate PKs), documents join paths, and verifies all 13 CSVs exist in `data/csv/` (skipping unnecessary re-exports).
- **`notebooks/02_data_cleaning.ipynb`** *(18 cells, max 21 code lines)*: Audits structural vs individual missing `age_band` (`18.65%` of individuals), budget typos (`273` fixed), noisy lead-source/country spellings, and exact-hash duplicates (`1,427` merged -> `100,573` unique customers); confirms **100.00% active-lead match rate** (`4,380 / 4,380`) and saves `docs/data_quality_log.csv`.
- **`notebooks/03_eda.ipynb`** *(28 cells, max 26 code lines)*: Produces **10 plain-English business charts** (`reports/figures/eda_*.png`) showing the March 2025 stamp duty spike (`+41.8%` leads, `+88.8%` completions), August/December dips, conversion by channel and agent seniority (`25.7%` Senior vs `12.0%` Junior), speed-to-lead (`29.7%` under 1 hr vs `0.6%` over 24 hrs), overseas/night/virtual-tour signals, and trailing 12-month baselines; writes `docs/eda_summary.md`.
- **`notebooks/04_feature_engineering.ipynb`** *(21 cells, max 30 code lines)*: Aggregates `15.2M` property views and `2.0M` web sessions step-by-step in DuckDB into **29 clean model features** (`18` numeric + `11` categorical, 0 nulls, 5 redundant `|r|>0.80` columns pruned) and isolates outcomes strictly in `features/customer_outcomes.parquet`.
- **`notebooks/05_clustering.ipynb`** *(14 cells, max 21 code lines)*: Explains K-Prototypes, silhouette, and ARI in plain English; plots the K-Means (`K=2–12`) elbow & silhouette curves; compares K-Prototypes (`K=6–9`, `γ=0.5`); and verifies independent Hierarchical Ward (`K=8`, `n=8,000`) agreement (`ARI = 0.5786`).
- **`notebooks/06_validation.ipynb`** *(16 cells, max 24 code lines)*: Compares candidate models on Gower silhouette, 30-resample bootstrap stability, and external outcomes (Chi-square/Cramér's V & Kruskal–Wallis $\varepsilon^2$); confirms leakage robustness (`ARI = 0.8878`) and logged `K = 7` decision; then performs the post-lock answer-key audit (**`ARI = 0.6361`**, **100.0% duplicate precision**).
- **`notebooks/07_personas_and_tiers.ipynb`** *(13 cells, max 38 code lines)*: Profiles the 7 winning personas, applies the explicit P1–P3 routing rule, displays the heatmap, outcomes chart, and 2-D UMAP map, and writes **7 one-page persona cards** (`reports/persona_cards/`), `reports/demand_report.md`, and `reports/segment_profile_report.md`.
- **`notebooks/08_deployment_and_refresh.ipynb`** *(11 cells, max 13 code lines)*: Walks through the lightweight (`~1.0 MB`) Streamlit app and `19.8 KB` model bundle, tests 6 live customer profiles (6/6 accurate), runs `scripts/score_new_customers.py` (`100.0000%` batch parity), and runs `scripts/monthly_refresh.py --dry-run` (0% drift, 0 files overwritten).
- **`notebooks/appendix_model_experiments.ipynb`** *(12 cells, max 11 code lines)*: Documents K-Modes (`K=6–9`, eliminated at `0.070–0.089` Gower silhouette), the full K-Means (`K=2–12`) table, plain-English Gower distance mechanics, and queries all **20 runs** logged in local MLflow (`mlruns/`).

---

## 3. Official Amdari Requirements Checklist

| Requirement | Target | Achieved | Status |
|---|---|---|---|
| Active leads matched to one customer ID | `>= 95%` | **100.00%** (`4,380 / 4,380` active; `95,804 / 95,804` total) | **MET** |
| Number of segments | `6–8` | **7 segments** (`K-Prototypes K = 7`) | **MET** |
| Bootstrap stability | `>= 80%` | **80.55%** (`0.8055 ± 0.1169`, 30×80% resamples) | **MET** |
| ARI against hidden personas (post-lock) | `>= 0.50` | **0.6361** (`n = 100,573`) | **MET** |
| Engineered model features | `>= 21` | **29 features** (`18` numeric + `11` categorical, 0 nulls) | **MET** |
| ~10 EDA charts + baselines | ~10 charts | **10 charts** (`eda_01`–`eda_10`) + `docs/eda_summary.md` | **MET** |

---

## 4. Key Numbers (Consistent Across Notebooks, Reports, README & Deck)

- **Customers:** `102,000` raw -> **`100,573`** unique after merging `1,427` exact-hash duplicates (`100.00%` duplicate precision, `71.35%` recall vs answer key; `100.00%` active-lead match rate).
- **Model & Features:** **K-Prototypes (`K = 7`, `gamma = 0.5`)** on **29 features** (`18` numeric + `11` categorical).
- **Internal & External Validity:**
  - Mixed-data Gower silhouette (`n = 8,000`): **`0.1663`** (Euclidean `n = 15,000`: `0.1151`).
  - Bootstrap stability (30 × 80% resamples): **`0.8055 ± 0.1169`**.
  - Hierarchical Ward sanity check (`K = 8`, `n = 8,000`): **`ARI = 0.5786`**.
  - Leakage sensitivity check (dropping all 6 funnel features): **`ARI = 0.8878`**.
  - Post-lock hidden-persona answer-key check (`n = 100,573`): **`ARI = 0.6361`**.
- **Outcomes & Routing Tiers:**
  - Overall conversion: **14.85%** | Mean revenue: **£40,256** | Late-payment rate: **4.75%** (`n = 14,938` payers).
  - Conversion spread: **29.5 pp** (`0.56%` to `30.06%`, Cramér's V = `0.2189`) | Revenue ratio: **44×** (`£2,098` to `£92,226`, $\varepsilon^2 = 0.0467$).
  - **Tier P1 (19.0% of customers):** Portfolio BTL Investors (`12.3%`, `30.1%` conv, `£92.2k`) + Offline Chain-Free Downsizers (`6.7%`, `19.3%` conv, `£49.1k`) -> captures **33.5% of conversions** and **36.3% of total revenue** (£1.47B).
  - **Tier P2 (68.6% of customers):** Family Home Movers (`21.1%`), Overseas New-Build Investors (`7.0%`), Active First-Time Buyers (`21.8%`), Urban & Corporate Renters (`18.8%`, `8.7%` late pay) -> captures **66.0% of conversions** and **63.1% of revenue**.
  - **Tier P3 (12.4% of customers):** Passive Window Shoppers (`12.4%`, `0.6%` conv, `£2.1k`, median 30 sessions, 0 enquiries) -> **0.5% of conversions**; automated email nurture only.

---

## 5. Git Commits & Push Status

Before every commit, `git diff --cached --name-only` and `git ls-files` verified **0** `data/`, `*.parquet`, `*.csv`, `_restricted`, `mlruns/`, or `.venv/` files were staged (largest tracked file: `850 KB`).

- `e7a41d7` — *Initial setup: environment requirements, README, and CSV export script* (prior session)
- `c86ccfd` — *Add 8 modular notebooks, appendix, archived v1 notebooks, and scoring/refresh scripts*
- `ae9ba5a` — *Add validation/demand/segment reports, 7 persona cards, figures, runbook, and Streamlit app*
- `d1d25b5` — *Rewrite Nexora-style README and update 11-slide presentation deck with CV impact and ARI*
- **Push to `origin main` (`https://github.com/earlchirchir/veltrix-segmentation-solo.git`):** **SUCCEEDED** (followed by a final commit pushing this `docs/run_summary.md` and updated `docs/handoff_summary.md`).

---

## 6. Anything Failed / Missing & How to Re-Run Each Notebook

- **Failed / missing:** Nothing failed and all requirements are met. Public Streamlit Cloud deployment was intentionally left to Earl per Ground Rule 5 (deployment steps are in `README.md` Section 7).
- **Exact PowerShell commands to re-run all 9 notebooks in order:**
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
- **Run Streamlit app locally:** `.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py`
- **Run MLflow UI locally:** `$env:MLFLOW_ALLOW_FILE_STORE='true'; .\.venv\Scripts\python.exe -m mlflow ui --backend-store-uri ./mlruns`
- **Run monthly refresh dry run:** `.\.venv\Scripts\python.exe scripts/monthly_refresh.py --dry-run`
