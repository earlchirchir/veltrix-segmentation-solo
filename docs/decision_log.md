
---

## Step 4 — Validation, Winning Model, Personas & Routing Tiers

### D4.1 — Select K-Prototypes (`K = 7`, `gamma = 0.5`) as the winning model
- **Decision:** Chose **K-Prototypes `K = 7`** over `K = 6`, `K = 8`, `K = 9`, and `K-Means K = 8`.
- **Reason:** Best balance of mixed-data cohesion (`Gower silhouette = 0.1663`), high bootstrap stability (`ARI = 0.8055 ± 0.1169` across 30 × 80% resamples), strong outcome separation (`29.5 pp` conversion spread, Cramér's V = `0.2189`, 44× revenue ratio), and zero redundant splits (every cluster is `6.7%–21.8%` and represents a distinct business persona). `K = 9` had slightly higher Gower silhouette (`0.1758`) but split Family Home Movers solely on `budget_missing`, dropping stability to `0.7300`.

### D4.2 — Leakage-risk sensitivity check passed (`ARI = 0.8878`)
- **Decision:** Retained the full 29-feature K-Prototypes `K = 7` model after verifying that removing all 6 funnel features (`enquiry_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`, `main_lead_source`, `main_interaction_channel`) produces nearly identical clusters (`ARI = 0.8878`).
- **Reason:** Confirms the segments are fundamentally anchored in customer intent, budget, and web behaviour rather than downstream sales funnel leakage.

### D4.3 — Explicit P1–P3 routing tier rule
- **Decision:** Defined **P1** (`Conversion >= 19%` AND `Mean Revenue >= £45,000`: 19.0% of customers, 36.3% of revenue), **P2** (`Conversion >= 10%`, not P1: 68.6% of customers, 63.1% of revenue), and **P3** (`Conversion < 5%`: 12.4% of customers, 0.6% of revenue).
- **Reason:** Focuses scarce senior-agent <1-hour SLA capacity on the top ~19% highest-value leads while automating follow-up for the 12.4% Passive Window Shoppers (0.56% conversion).


---

## Step 5 — Streamlit App (Local Build)

### D5.1 — Self-contained lightweight `app/` bundle (`1.03 MB` total)
- **Decision:** Exported the exact winning `KPrototypes(K=7, gamma=0.5)` model + `StandardScaler` + column manifest into `app/model/kprototypes_k7_bundle.joblib` (19.8 KB) and verified **100.0000%** bit-for-bit agreement against Step 3 labels across all 100,573 customers. Copied only small summary CSVs and PNG figures into `app/assets/` (no raw or Parquet data).
- **Reason:** Ensures exact training-to-inference preprocessing parity (`log1p` -> `StandardScaler` -> `KPrototypes.predict`) and keeps `app/` lightweight and ready for Streamlit Community Cloud whenever Earl approves pushing and deploying.

---

## Step 6 — Presentation & Final Hand-Off

### D6.1 — 10-slide non-technical PowerPoint + separate presenter cheat sheet
- **Decision:** Built `deliverables/Veltrix_DS_Presentation.pptx` (10 slides, zero raw code, embedded charts from `reports/figures/`, speaker notes on every slide) plus `deliverables/numbers_to_know.md` and `docs/handoff_summary.md`.
- **Reason:** Keeps slides clean and executive-ready for a live walkthrough while ensuring every single figure is traced to an executed notebook and backed by a plain-English explanation.

---

## Restructuring & Post-Lock Audit (8-Notebook Structure)

### D7.1 — Archive dense v1 notebooks and split into 8 simple notebooks + appendix
- **Decision:** Archived the original 4 dense notebooks to `notebooks/_archive_v1/` (zero deletions) and rebuilt the workflow into 8 sequential, short-cell notebooks (`01_data_extraction.ipynb` through `08_deployment_and_refresh.ipynb`) plus `appendix_model_experiments.ipynb`, keeping all `K-Prototypes (K = 7)` results 100.00% identical.
- **Reason:** Makes every notebook readable and easy to present live (each code cell focuses on one idea, with plain-English definitions and bulleted findings after each result).

### D7.2 — Post-lock restricted answer-key audit (`ARI = 0.6361`, `100.00%` duplicate precision)
- **Decision:** Strictly after locking `K-Prototypes (K = 7)` above (`D4.1`), evaluated the locked segments against `data/raw/veltrix_medium/_restricted/_answer_key_customer_persona.parquet` in `06_validation.ipynb`.
- **Result:** Hidden-persona `ARI = 0.6361` (exceeding the `>= 0.50` requirement); exact-hash duplicate merge accuracy = `100.00%` precision (`1,427 / 1,427`, zero false merges) and `71.35%` recall (`1,427 / 2,000`). The answer key was never used as a feature, for tuning, or for choosing `K`.
