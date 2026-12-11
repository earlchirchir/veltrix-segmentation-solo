# ANTIGRAVITY_BRIEF.md — Veltrix Customer & Buyer Segmentation: simpler structure

You are an AI coding agent in Earl Chirchir's project folder:
`C:\Users\earlc\Amdari\Week 11\veltrix-segmentation-solo`

Read this whole file first. Then follow the steps in order.

## 1. Goal
Earl has to **present** this project. The work is done, but the notebooks are too dense: 4 notebooks, each 150–500 lines of code, and one cell is 222 lines long. Terms like "Gower silhouette" and "Cramér's V" are not explained.

Your job is to **restructure** the project in Earl's simple style, the same style as his earlier projects:
- https://github.com/earlchirchir/Guest-Experience-Analytics
- https://github.com/earlchirchir/nexora_care_flow_forecast

Rules for the work:
- **Reuse** the existing code and results. Do not redo the modelling unless something is broken.
- Keep the **K-Prototypes K = 7** results exactly the same, so the numbers in the deck stay valid.
- Keep the official Amdari requirements (listed in section 6).
- Do not mention anyone else's work. This is Earl's own project.

## 2. Ground rules
1. **Work on your own, end to end.** Earl wants you to do everything yourself. Go through all the steps without pausing for his OK. Earl has already approved the actions listed below.
2. **Earl pre-approves these actions:**
   - moving the old notebooks into `notebooks/_archive_v1/` (never delete anything);
   - installing Python packages into `.venv`;
   - using the answer key **only after** the K choice is logged in `docs/decision_log.md`;
   - overwriting outputs that you generated yourself;
   - committing and pushing to this repo's own `origin` (https://github.com/earlchirchir/veltrix-segmentation-solo) in logical commits.
3. **Git rules:**
   - Before every commit, run `git status` and `git ls-files` and check that no data files are staged: `data/`, `*.parquet`, `*.csv` over a few MB, `_restricted`, `mlruns/`, `.venv/`.
   - Never push anywhere except this repo's own `origin`.
   - Never force-push or rewrite history.
   - Never delete files. Move them to an archive folder instead.
4. Never commit data files (`data/`, `*.parquet`, `*.csv`, `mlruns/`, `.venv/`).
5. Never deploy the Streamlit app publicly. Leave the deployment steps in the README for Earl.
6. Use the project environment: `.\.venv\Scripts\python.exe`.
7. The data is synthetic. Never call it real.
8. Explain every number in plain words so Earl can defend it. If something truly blocks you (for example a push fails), write down what happened in `docs/run_summary.md` and carry on with the rest.

## 3. Style rules (copy Earl's style)
Each notebook should look like his Nexora and Guest Experience notebooks.

- **Title and intro.** Start with a title and a 2–3 line intro.
  - Example: `# Montra Hospitality Intel: Data Extraction & Exploratory Data Analysis (EDA)`
- **Link back.** Open by saying what the last notebook did.
  - Example: "In **Step 2 (EDA)**, 4 key operational patterns in our clinic demand data were discovered:"
- **Numbered steps.** Use numbered markdown headings, one step per cell.
  - Examples: `#### 1. Import Libraries`, `#### 2. Load Raw Appointment Dataset`, `#### 3. Inspect First 5 Rows`
  - Guest Experience uses `### 1. Load Source Tables` with a one-line description underneath.
- **One idea per cell.** Keep code cells short: aim for 15–20 lines. Split long cells.
- **Short comment labels** in code.
  - Examples: `# Load Raw Dataset`, `# Inspect First 5 Rows`, `# Load bookings data`
- **Plain findings after each result.** Add a short bullet block with real numbers.
  - Example: "Tuesday is the busiest weekday, averaging 64.3 appointments per clinic" and "Surge Percentage: Tuesday is +17.7% busier than Friday (64.3 - 54.7) / 54.7 = +17.7%"
- **Close each notebook** with a short **Summary** and a **Next step**.
- **Plain English.** The first time a technical term appears, explain it in one simple sentence, or avoid it.
  - Silhouette: how well separated the groups are (higher is better).
  - Bootstrap stability: how similar the groups stay when the model is re-run on random samples of the data.
  - ARI (Adjusted Rand Index): a score for how much two groupings agree. 1 means identical, 0 means random.
  - K-Prototypes: a grouping method that works with both numbers and categories.
- **No large raw tables.** Show `df.head()` or a small summary instead.
- Relative paths from `notebooks/` (for example `../data/...`), as in his repos.

## 4. Back up first
2. Create `notebooks/_archive_v1/` and move these there: `01_data_quality.ipynb`, `02_feature_engineering.ipynb`, `03_clustering_mlflow.ipynb`, `04_validation_personas.ipynb`.
3. Confirm the 4 files arrived, then continue.

## 5. The 8 new notebooks
Put them all in `notebooks/`. Each must run top to bottom without errors (Restart & Run All) and be saved with its outputs.

| New notebook | Built from | What to add |
|---|---|---|
| `01_data_extraction.ipynb` | `convert_to_csv.py` and the table inventory in old `01_data_quality` | Load the 13 Parquet tables with DuckDB, show row counts and columns, show how the tables link, export the CSVs to `data/csv/` (skip the export if the CSVs already exist) |
| `02_data_cleaning.ipynb` | Old `01_data_quality` and the cleaning half of old `02_feature_engineering` | Missing values, budget typos, duplicate customers, lead-source and country labels. **Report the match rate**: share of active leads linked to exactly one customer ID (target 95%+). Save a short data quality log to `docs/data_quality_log.csv` if missing |
| `03_eda.ipynb` | `reports/figures/descriptive_analysis.png` plus new charts | About 10 simple charts (list in section 6). Write `docs/eda_summary.md` with one or two plain sentences per chart |
| `04_feature_engineering.ipynb` | The aggregation half of old `02_feature_engineering` | Build the features in small steps (sessions, views, enquiries, budgets). Keep the 29 features and 100,573 customers. Keep the separate outcomes table |
| `05_clustering.ipynb` | Old `03_clustering_mlflow` | K-Means elbow and silhouette, then K-Prototypes for K = 6–9, with a short Ward check. Move side experiments to the appendix |
| `06_validation.ipynb` | Old `04_validation_personas` sections 1–2 | Bootstrap stability, outcome tests, leakage check, choice of K = 7. **Then** the answer-key score (see below) |
| `07_personas_and_tiers.ipynb` | Old `04_validation_personas` sections 3–5 | Persona table, P1–P3 rule, heatmap, UMAP. Add persona cards and the demand report |
| `08_deployment_and_refresh.ipynb` | `app/` | Short walkthrough of the Streamlit app, plus the scoring and refresh scripts |

**Appendix:** create `notebooks/appendix_model_experiments.ipynb` for K-Modes, the full K-Means K = 2–12 table, Gower details and MLflow internals. Same simple style.

**Answer-key rule for notebook 06:**
1. First write the model choice (K-Prototypes K = 7) into `docs/decision_log.md`, with the reasons. It is already recorded there; check it.
2. Only then load `data/raw/veltrix_medium/_restricted/_answer_key_customer_persona.parquet` (inspect its columns first) and compute:
   - ARI against the hidden personas (target 0.5 or higher);
   - duplicate-match accuracy.
3. Never use the answer key as a feature, for tuning, or for choosing K. Report the result honestly, even if it is below target.

**Notebook 07 extras:**
- One-page persona card per segment in `reports/persona_cards/`: size, value, behaviour, channels, recommended approach.
- `reports/demand_report.md`: demand by region, property type, price band and payment method.
- `reports/segment_profile_report.md`: short profile of each segment.

**Notebook 08 extras:**
- `scripts/score_new_customers.py`: score new customers with the saved model. Check that it reproduces the saved segments.
- `scripts/monthly_refresh.py`: end-to-end **dry run**. Do not overwrite existing outputs.
- `docs/runbook.md`: how to run the monthly refresh, the checks (segment-size drift above 20% is a warning; retrain every 6 months), and what to do.
- Keep the app as it is unless something is broken. Do not deploy it publicly; leave the deployment steps in the README.

**Missing report:** write `reports/validation_report.md` (short). The hand-off notes mention it, but it does not exist.

## 6. Official requirements still to cover
Check each one and report it as met or missing:
- 95%+ of active leads matched to one customer ID.
- 6–8 segments (currently 7).
- Bootstrap stability of at least 80% (currently 0.8055).
- ARI of at least 0.5 against the hidden personas (not yet scored).
- 21 or more features (currently 29).

EDA charts to include (about 10):
- monthly leads and completions, showing the August dip, the December slump and the March 2025 stamp duty spike;
- conversion by lead channel and by agent seniority;
- conversion against first response time;
- overseas share, night-time browsing, device mix, virtual-tour use;
- 12-month baselines: conversion, first response time, days to close, cost per lead.

## 7. README rewrite
Rewrite `README.md` in the Nexora style, with these sections:
1. **Overview**: the problem, the data and the result, in a few short lines.
2. **Repository Structure**: a tree with `# comments`.
3. **Workflow and Notebooks**: a table with columns Notebook / Focus / Primary Outputs.
4. **Key Findings**: 3 numbered findings.
5. **Model Results**: a table of candidates with silhouette and stability, and the chosen model.
6. **Personas and Routing Tiers**: a table.
7. **Setup**: numbered 1–3.

## 8. Deck
`deliverables/Veltrix_DS_Presentation.pptx` has 10 slides with speaker notes.
- If any number changes, update it on the slides and in `deliverables/numbers_to_know.md`.
- Add a **CV impact statement** slide: what Earl achieved, with the key numbers.
- Add the EDA findings and the ARI result if they are missing.
- Keep the wording simple and keep the deck free of code.

## 9. Order of work
1. Back up the current notebooks to `notebooks/_archive_v1/`.
2. Notebooks 01 to 08, then the appendix, one after another without pausing. Commit at logical points (for example after the notebooks, after the reports, after the README and deck), following the git rules above.
3. Missing reports and docs.
4. README.
5. Deck.
6. Final check: every notebook runs top to bottom without errors and is saved with outputs; numbers match across notebooks, README and deck.
7. Commit and push the finished work to `origin` `main` (after the data-file check).

Finish by writing `docs/run_summary.md` with:
- what you did, in order;
- every notebook with a 2–3 line summary;
- the official requirements checklist (met / missing);
- the key numbers (customers, features, chosen model and K, silhouette, bootstrap stability, ARI against the answer key, match rate, segments and tiers);
- the commits you made and whether the push succeeded;
- anything that failed or is still missing, and how to re-run each notebook.

You may also update `docs/handoff_summary.md`.
