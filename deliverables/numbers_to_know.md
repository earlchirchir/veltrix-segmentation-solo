# Numbers You Must Be Able to Explain (Presenter Cheat Sheet)

*Keep this sheet separate from the PowerPoint deck. Every number below traces directly to an executed notebook (`01`–`08`) or saved report.*

---

## 1. Data Scale, Cleaning & Match Rate (`01_data_extraction.ipynb`, `02_data_cleaning.ipynb`, `04_feature_engineering.ipynb`)

| Number | What It Means | Plain-English Defence |
|---|---|---|
| **19.13M rows** across **13 tables** | Raw synthetic dataset (`property_views` = **15.16M rows** / 1.09 GB CSV) | Aggregated directly in **DuckDB** on Parquet files instead of loading 15.2M rows into pandas. |
| **102,000 -> 100,573 customers** | `1,427` exact `email_sha256` / `phone_sha256` duplicate records merged | Merged duplicate activity onto each earliest `created_at` original ID so we preserved **1,407 leads**, **230 transactions**, and **2,237 sessions** (**100.00% duplicate precision**, **71.35% recall** vs answer key). |
| **100.00% active-lead match rate** | `4,380 / 4,380` active leads (`95,804 / 95,804` all leads) link to 1 deduplicated `customer_id` | Exceeds the official **95%+ target** with 0 orphan leads. |
| **18.65%** missing `age_band` (Individuals) | 28,096 total nulls = 11,156 structural (100% of SPV/Corporate) + 16,940 Individuals | Filled as `'Not applicable (Org)'` vs `'Unknown'` to keep companies distinct from undisclosed individuals. |
| **273 budget typos fixed** | 65 buy `<£10k` (`×1k`), 54 buy `>£2.5M` (`÷10`), 101 stray leading `1` (`−£1M`), 53 annual rent `>£8k` (`÷12`) | Verified every rule against viewed property prices; kept `budget_missing` / `rent_budget_missing` flags before imputing. |
| **29 model features** (18 num + 11 cat) | Final clustering inputs (0 nulls, 0 outcome columns; target `>= 21`) | Pruned **5 redundant features** correlated above `|r| > 0.80` so distance calculations aren't double-weighted. |

---

## 2. EDA Operational Insights (`03_eda.ipynb`, `docs/eda_summary.md`)

| Number | What It Means | Plain-English Defence |
|---|---|---|
| **+41.8% leads / +88.8% completions** (Mar 2025) | Stamp duty deadline spike (`2,336 -> 3,313` leads; `384 -> 725` completions), followed by April drop | Shows buyers react strongly to tax deadlines, alongside recurring **August** and **December** seasonal dips. |
| **29.7% conv under 1 hr** vs **0.6% over 24 hrs** | Conversion drops sharply with slower first response (`1–4 hrs: 14.2%`, `4–24 hrs: 5.0%`) | Direct business case for our **< 1 hour Tier P1 SLA**. |
| **25.7% Senior** vs **16.7% Mid** vs **12.0% Junior** | Conversion rate by agent seniority (+114.7% Senior lift vs Junior) | Supports routing top-tier P1 buyers specifically to Senior agents. |
| **12-Month Baselines** (`28,999` leads, Oct 2025–Sep 2026) | Closed-lead conv **17.38%** (all-lead **14.76%**), median first response **100 min**, median days to close **34 days**, CPL **£21.32** all (**£64.59** campaign leads) | Gives Veltrix concrete pre-launch benchmarks to measure post-rollout lift. |

---

## 3. Clustering, Validation & Answer-Key Audit (`05_clustering.ipynb`, `06_validation.ipynb`)

| Number | What It Means | Plain-English Defence |
|---|---|---|
| **Gower Silhouette = `0.1663`** (`K-Prototypes K=7`, `n=8,000`) | Mixed-data group separation (higher is tighter) | `0.16–0.19` is normal and honest on mixed overlapping customer data; beats `K=6` (`0.1446`), `K=8` (`0.1412`), `K-Means K=8` (`0.1539`), and `K-Modes` (`0.070–0.089`). |
| **Bootstrap Stability = `0.8055 ± 0.1169`** | Mean ARI across **30 random 80% resamples** (target `>= 80%`) | Meets the 80%+ requirement; far more stable than `K=6` (`0.736`) and `K=9` (`0.730`). |
| **Ward Sanity Check ARI = `0.5786`** | Agreement with independent Hierarchical Ward (`K=8`, `n=8,000`) | Confirms clusters are genuine structure in the data, not an artefact of one algorithm. |
| **Leakage Sensitivity ARI = `0.8878`** | Agreement when dropping all 6 sales-funnel features | Proves personas come from true customer intent, budget, and browsing, not funnel leakage. |
| **Post-Lock Answer-Key ARI = `0.6361`** | Agreement of locked `K = 7` segments with hidden personas (`n = 100,573`, target `>= 0.50`) | **Target met!** Evaluated strictly *after* locking `K = 7` in `docs/decision_log.md`; never used in training or tuning. |

---

## 4. Outcomes, P1–P3 Tiers & Deployment (`07_personas_and_tiers.ipynb`, `08_deployment_and_refresh.ipynb`)

| Number | What It Means | Plain-English Defence |
|---|---|---|
| **29.5 pp conversion spread** (`0.56%` to `30.06%`) | Conversion Cramér's V = **`0.2189`** ($p < 10^{-100}$) | Portfolio BTL Investors convert **54× higher** than Passive Window Shoppers. |
| **44× mean revenue ratio** (`£2,098` to `£92,226`) | Kruskal–Wallis $\varepsilon^2$ = **`0.0467`** ($p < 10^{-100}$) | Strong commercial value separation across segments. |
| **4.75%** overall late-payment rate (**`n = 14,938` payers**) | Ranges from **1.19%** (Window Shoppers, `n=70`) to **8.74%** (Renters, `n=3,550`); $\varepsilon^2 = 0.2713$ | Always state the denominator (`14,938` customers who have payments). |
| **Tier P1 = 19.0% of customers -> 33.5% conversions & 36.3% revenue** | Rule: `Conv >= 19%` & `Mean Rev >= £45k` (Portfolio BTL + Offline Downsizers) | Focusing senior <1 hr SLA on 19% of leads targets over a third of agency revenue (£1.47B). |
| **Tier P3 = 12.4% of customers -> 0.5% conversions** | Rule: `Conv < 5%` (Passive Window Shoppers: 30 sessions, 0 enquiries, 73% missing budget) | Automating 12,455 passive browsers frees agent capacity while risking only 70 conversions. |
| **100.00% scoring parity** (`19.8 KB` model bundle) | `scripts/score_new_customers.py` + Streamlit app vs `customer_segments.parquet` | Verified exact bit-for-bit match across all 100,573 rows, 6/6 live test cases, and 0% drift on dry-run refresh. |
