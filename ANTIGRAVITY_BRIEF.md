# ANTIGRAVITY_BRIEF.md — Veltrix Customer & Buyer Segmentation (Earl Chirchir, solo data-science project)

You are an AI coding agent working in Earl Chirchir's project folder. This is Earl's own solo project for the Amdari internship. Read this whole file first, then work through the steps in order, starting with Step 0.

## Ground rules (read carefully)
1. Work **one step at a time**. After each step, run the code, check the acceptance criteria, give Earl a plain-English summary, and wait for his "go ahead" before starting the next step.
2. **Inspect before assuming.** Where this brief says "inspect first", look at the real data (columns, types, nulls, counts) before writing code. Do not invent column names. The column names below were read from the actual files.
3. **Stop and ask Earl before** any git commit, push, remote or branch change; any `pip install`; any deployment or upload; and before overwriting, moving or deleting any file. Create new files instead of overwriting existing ones.
4. **Explain every number plainly.** Earl will present this work and must be able to defend every figure. After each result, say in simple words what you did, what the number means, why you chose that option, and what could be wrong. Keep a running `docs/decision_log.md` of each decision and the reason for it.
5. **Never use a persona answer key.** If any file or folder that looks like an answer key or hidden persona labels appears, do not open it or use it, and tell Earl.
6. The data is **synthetic** (a made-up UK estate agency). Never describe it as real customers. Treat the dataset as confidential: never commit data files to git. If large files need sharing, they go on Google Drive, and only with Earl's OK.
7. Windows PC, PowerShell. Once created, use the project environment `.\.venv\Scripts\python.exe`. Use forward slashes or raw strings in Python paths.
8. Memory: `property_views` has about 15.2 million rows (1.09 GB as CSV). Never load it into pandas whole; aggregate it with DuckDB.

## Project context
- Veltrix is a fictional UK estate agency and new-homes developer. The task is to segment its roughly 102,000 customers into actionable groups (target between 6 and 9 segments), name a persona for each segment, define P1–P3 routing tiers for sales follow-up, and deploy the winning model as a Streamlit app.
- What the work is judged on: model choice with reasons and evaluation (silhouette; K = 6, 7, 8), the number of segments and their persona names, P1–P3 routing tiers, a deployed Streamlit app with live inputs and outputs, and one short PowerPoint with no raw code. Show the work live rather than with screenshots, and know every number.
- Project root: `C:\Users\earlc\Amdari\Week 11\veltrix-segmentation-solo`
- Git: a fresh repository on branch `main`, with no commits and no remotes yet.

## What exists now
### Raw data (Parquet), `data/raw/veltrix_medium/`
| Table | Rows | Notes |
|---|---|---|
| customers | 102,000 | one row per customer record |
| leads | 95,804 | enquiries |
| interactions | 532,789 | agent interactions on leads |
| web_sessions | 2,003,460 | folder `web_sessions/*.parquet` |
| property_views | 15,163,137 | folder `property_views/*.parquet` |
| properties | 16,667 | |
| site_visits | 233,593 | |
| transactions | 16,665 | |
| payments | 106,199 | |
| campaign_responses | 808,953 | |
| campaigns | 270 | |
| agents | 300 | |
| locations | 36 | |

Also in that folder: `README.md` (the dataset description that came with the data) and `generation_log.json`. Read the dataset README first. It lists the built-in data-quality problems and says that about eight overlapping hidden personas generate the data.

### Earl's step 1: Parquet to CSV extraction
- `convert_to_csv.py` uses DuckDB `COPY ... TO ... (HEADER, DELIMITER ',')` to export all 13 tables.
- Output: 13 CSV files in `data/csv/`, one per table, with the same names (for example `customers.csv` 26.8 MB, `web_sessions.csv` 158 MB, `property_views.csv` 1.09 GB).
- Prefer the Parquet files for analysis (faster, typed). The CSVs are the step-1 deliverable and a readable copy.

### Column names (read from the CSV headers)
- customers: customer_id, email_sha256, phone_sha256, customer_type, gender, age_band, occupation_sector, country_of_residence, is_overseas, uk_region_of_residence, buyer_position, finance_type, primary_intent, stated_budget_gbp, stated_rent_budget_pcm_gbp, preferred_currency, first_contact_date, consent_marketing, created_at
- leads: lead_id, customer_id, agent_id, lead_source, campaign_id, intent, lead_stage, lost_reason, created_date, closed_date, converted
- interactions: interaction_id, lead_id, agent_id, channel, direction, interaction_time, response_time_min, topic
- web_sessions: session_id, customer_id, session_start, device, ip_country, traffic_source, pages_viewed, duration_sec
- property_views: view_id, session_id, property_id, event_type, event_time
- properties: property_id, location_id, development_name, property_type, bedrooms, size_sqm, listing_purpose, asking_price_gbp, rent_pcm_gbp, new_build, development_status, tenure, epc_rating, council_tax_band, service_charge_gbp_pa, furnishing, first_marketed_date, latitude, longitude
- locations: location_id, area_name, region, country, postcode_district, avg_price_per_sqm_gbp, avg_gross_yield_pct, latitude, longitude
- site_visits: visit_id, lead_id, property_id, visit_type, visit_date, outcome
- transactions: transaction_id, lead_id, customer_id, property_id, transaction_type, finance_type, agreed_price_gbp, agreed_rent_pcm_gbp, discount_pct, contract_date, completion_or_move_in_date, tenancy_months, mortgage_ltv_pct, payment_currency
- payments: payment_id, transaction_id, payment_type, due_date, paid_date, amount_gbp, payment_currency, payment_method, status, days_late
- campaigns: campaign_id, campaign_name, channel, theme, objective, planned_audience, target_segment, start_date, end_date, spend_gbp
- campaign_responses: response_id, campaign_id, customer_id, response_type, response_time
- agents: agent_id, team, branch, seniority, hire_date, propertymark_qualified

How the tables connect: leads, transactions, web_sessions and campaign_responses link to customers by customer_id. interactions and site_visits link through lead_id. property_views link to customers only through session_id to web_sessions. payments link through transaction_id. properties link to locations through location_id. About 25% of web sessions are anonymous, so check for null customer_id.

### Facts from the dataset README to keep in mind
- Data covers 1 January 2023 to 30 September 2026. Use 2026-10-01 as the reference date for recency.
- About 2% of customer records are duplicates. Each duplicate has its own ID, slightly different answers and one extra lead. About 55% share their original's email_sha256 and about 50% share its phone_sha256.
- Budgets are missing for 20–70% of customers depending on persona, and about 0.4% of budgets have typos (an extra zero, a value entered in thousands, or a stray leading 1). Some rent budgets are weekly or annual figures.
- There are 14 inconsistent lead-source spellings and mixed country labels.
- Missing values include 18% of age_band.
- On mixed data with overlapping personas, modest silhouette scores (around 0.16–0.19 with Gower distance) are normal. Do not chase an unrealistic silhouette; explain the score honestly.

## Step 0 — Setup (ask Earl's OK before each action)
0.1 Create the Python environment and Earl's own requirements file:
```powershell
py -m venv .venv          # or: python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```
Write `requirements.txt` (new file) with: duckdb, pandas, pyarrow, numpy, scipy, scikit-learn, kmodes, umap-learn, mlflow, seaborn, matplotlib, plotly, streamlit, python-pptx, jupyterlab, ipykernel. Then, with Earl's OK, run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and verify each package imports. Record the installed versions (for example with `pip freeze` saved to `requirements-lock.txt`).
0.2 Check `.gitignore`. It already ignores `data/raw/`, `data/csv/`, `*.parquet`, `*.csv`, `mlruns/`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `~$*` and `_restricted/`. Confirm with `git status --ignored` that no data file is staged.
0.3 Write a short `README.md` (new file) describing Earl's project, the folder layout and how to run it, in his words.
0.4 First commit and GitHub: only after Earl approves, commit the code and docs (never data). Creating a **private** GitHub repository under Earl's own account, adding it as `origin` and pushing also need his explicit OK. Before any push, list tracked files with `git ls-files` and check that no data or file over 50 MB is included (GitHub rejects files over 100 MB).

Acceptance: environment works and imports succeed; requirements.txt is Earl's own; no data tracked; commit and repo creation happen only with Earl's OK.

## Step 2 — Data quality, preparation and feature table (from scratch)
Create: `notebooks/01_data_quality.ipynb`, `notebooks/02_feature_engineering.ipynb`, `docs/data_quality_report.md`, `features/customer_features.parquet`, `features/customer_outcomes.parquet`, `features/feature_dictionary.md`, `features/model_columns.json`, `docs/decision_log.md`.

1. **Inventory and data-quality report.** For each table: row count, columns and types, null counts and percentages, duplicate keys, value ranges, and inconsistent labels (lead_source spellings, country labels). Write the findings in plain English in `docs/data_quality_report.md`.
2. **Checks to run on the raw data** (confirm each with counts before deciding anything):
   - `customers.age_band`: count the missing values (the README says about 18%) and decide how to handle them, for example an "Unknown" category.
   - `stated_budget_gbp` and `stated_rent_budget_pcm_gbp`: count missing values; look for typos (values under £10,000 that were probably entered in thousands, extra zeros, stray leading digits) and rent budgets entered as weekly or annual amounts. Show the distributions.
   - Missing budgets carry information (they are more common for some customer types), so add `budget_missing` and `rent_budget_missing` flags before imputing.
   - Do not fill rent budgets with one constant for everyone, especially buyers who never gave a rent budget. Use a clear rule and document it.
   - Duplicate customers (about 2%): flag likely duplicates by matching `email_sha256` or `phone_sha256`, and consider profile similarity for the rest. Decide whether to merge or drop them, and record the counts.
   - Fields close to the conversion outcome: enquiry counts, lead source, agent response time and recency come from leads and interactions, which are tied to conversion. `finance_type` on customers should be checked against `transactions.finance_type`. List each such field in the leakage review.
3. **Clean and standardise:** fix budget typos with an explicit rule, standardise lead sources and country labels with a mapping you write down, and handle outliers (for example cap at the 99.5th percentile, and say what was capped).
4. **Join and aggregate with DuckDB** to one row per customer. Build behavioural features per customer, for example: total sessions, share of night sessions (22:00–06:00), properties viewed, share of virtual-tour views, number of enquiries, days since last activity, median agent response time, preferred region and property type viewed, main lead source, device mix. Add other features only if you can justify them, and inspect the columns first.
5. **Impute** with documented rules (for example budget from the average asking price of properties the customer viewed, then the overall median).
6. **Separate outcomes table** `features/customer_outcomes.parquet`: customer_id plus conversion (from `leads.converted`), revenue (from transactions: agreed price, or agreed rent × tenancy months), late-payment rate (share of payments with `days_late` > 0) and transaction count. These are only for validation and must **never** be model inputs.
7. **Feature dictionary** `features/feature_dictionary.md`: every feature, its type, source tables, how it was built and imputed, and a leakage note. Save the lists of numeric and categorical model columns in `features/model_columns.json`.
8. Check skew and correlations. Use log transforms for heavily skewed money and count features, and flag pairs correlated above 0.8.

Acceptance: one row per customer after deduplication, with the row count reconciled in writing (starting customers minus duplicates handled); customer_id unique; no missing values in model columns; no outcome column among the features; data-quality report, feature dictionary and leakage review written in plain English; Earl sees a summary table of every feature and what it means.

## Step 3 — Clustering tracked in MLflow
Create: `notebooks/03_clustering_mlflow.ipynb`, `features/labels_<model>_k<K>.parquet` (customer_id and cluster), figures in `reports/figures/`.
1. Point MLflow at the local `mlruns/` folder, experiment "veltrix-segmentation". For every run log the parameters (model, K, gamma, features, sample size, random_state=42), the metrics (silhouette, inertia or cost, cluster sizes) and the artefacts (plots, label files). To view runs: `.\.venv\Scripts\python.exe -m mlflow ui` (ask before starting it).
2. Preprocess: log-transform and scale numeric features; one-hot encode categories for K-Means only.
3. **K-Means baseline:** K from 2 to 12, with an elbow plot and silhouette scores (compute silhouette on a random sample of about 10,000–20,000 rows and state the sample size).
4. **K-Prototypes** (mixed numeric and categorical; choose gamma deliberately and log it) and **K-Modes** (put numeric features into quantile bands first), for K = 6, 7, 8 and 9. If fitting on all rows is slow, fit on a random sample of about 20,000–30,000 rows and then assign all rows; measure the time first.
5. **Hierarchical clustering** (Ward on a sample of about 5,000–10,000 rows) as a sanity check: do its groups broadly agree with the K-Prototypes groups? Report the adjusted Rand index and a crosstab.
6. Shortlist 2–3 candidate solutions (for example K-Prototypes with K = 6, 7 and 8), each with a one-line reason.

Acceptance: every run is visible in MLflow; elbow and silhouette charts are saved; there is a comparison table (model, K, silhouette, smallest cluster share, runtime); no cluster is smaller than about 2% of customers unless explained; results reproduce with random_state=42.

## Step 4 — Validation, winning model, personas and routing tiers
Create: `notebooks/04_validation_personas.ipynb`, `reports/validation_report.md`, `reports/personas.csv`, `features/customer_segments.parquet`, figures in `reports/figures/`.
1. Internal validity for each candidate: silhouette (sampled), cluster size balance, and **bootstrap stability** (at least 30 resamples of about 80%, re-cluster, compare with the full solution using the adjusted Rand index; report mean ± standard deviation).
2. **Outcome tests:** join the outcomes table on customer_id and compare conversion rate, mean revenue per customer and late-payment rate by segment. Test the differences (chi-square for conversion; Kruskal–Wallis for revenue and late-payment rate) and report effect sizes, not only p-values. Late-payment rate only means something for customers who made payments, so state the denominators.
3. Sensitivity check: re-run the winner without the leakage-risk features from Step 2 and report how much the segments change (adjusted Rand index).
4. Choose the **winning model** with reasons (stability, separation on outcomes, interpretability, size balance), and explain why the others lost.
5. **Personas:** profile each segment (numeric medians, most common categories, differences from the overall average) and give each a business-friendly name with a 2–3 sentence description. Names must come from these profiles.
6. **P1–P3 routing tiers:** assign each segment a follow-up priority (for example P1 = highest conversion or revenue potential, fastest response; P2 = nurture; P3 = low-touch or automated), with the explicit rule and the numbers behind it.
7. Visuals: elbow plot, UMAP 2-D maps coloured by segment (fit on a sample of about 20,000–30,000 rows, fixed random_state, axes labelled as a projection), a Seaborn chart comparing candidate models (silhouette, stability, conversion), and a segment-profile heatmap.

Acceptance: the validation report has the comparison table, the winner and reasons, the persona table, the tier rules and the limitations (synthetic data, modest silhouette, unsupervised method); all figures are saved as PNG; `features/customer_segments.parquet` has customer_id, segment, persona_name and tier.

## Step 5 — Streamlit app (build locally; deploy only with Earl's OK)
Create: `app/streamlit_app.py`, `app/requirements.txt`, `app/model/` (saved fitted model, scaler and encoders; small files only), `app/sample_customers.csv` (a few hundred rows at most; keep it out of git if it is data Earl does not want shared).
1. Pages: (a) "Predict my segment", a form with live inputs matching the model columns (budget, sessions, properties viewed, region, property type, finance type, age band and so on), showing the segment, persona name, P1–P3 tier and a short explanation; (b) "Compare models", with the candidate comparison table and charts; (c) "Personas", with the profile table and UMAP image.
2. Predictions must use exactly the same preprocessing as training. Run locally with `.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py` and test at least 5 inputs, including extreme cases (for example very high budget with lots of night browsing), to confirm the persona makes sense.
3. Keep the app folder small and free of the full dataset.
4. Deployment (for example Streamlit Community Cloud) needs a push to GitHub. **Stop and ask Earl** which repository and branch, and confirm only the app files would be pushed. Give him a deployment checklist; do not push or deploy yourself.

Acceptance: the app runs locally without errors; predictions work for at least 5 test inputs; the comparison page works; a short README section explains how to run it.

## Step 6 — Short PowerPoint (no raw code)
Create: `deliverables/Veltrix_DS_Presentation.pptx` (or, if Earl prefers, `deliverables/slides_outline.md` to paste into PowerPoint or Google Slides).
Slides (about 8–10, plain English, no code): 1 Title; 2 Topic and business problem; 3 Objectives; 4 Methodology (data, features, clustering, validation, app); 5 Light data-analysis findings that Earl builds himself from the data (for example customer mix by region, lead source or intent, and conversion by channel), labelled as descriptive analysis; 6 Modelling and comparison (candidate table, why the winner won); 7 Personas and P1–P3 routing tiers; 8 Outcomes and business impact (conversion, revenue and late payments by segment); 9 Limitations and next steps; 10 Links (Streamlit app and repository). Add speaker notes explaining each number in plain language, plus a separate list (not in the deck) of the numbers Earl must be able to explain.

Acceptance: no code on the slides; every number can be traced to a notebook cell or report; speaker notes included.

## Final hand-off
When finished, or at any stop, write `docs/handoff_summary.md`: what was completed, files created, decisions made, open questions, and the exact commands to re-run each notebook. Remind Earl that commits, pushes, deployment and any Google Drive uploads are his decisions.
