# Validation Report — Veltrix Customer & Buyer Segmentation

**Dataset:** Synthetic UK estate agency (`100,573` deduplicated customers; reference date `2026-10-01`).  
**Winning Model:** **K-Prototypes (`K = 7`, `gamma = 0.5`)** — logged in [decision_log.md](file:///c:/Users/earlc/Amdari/Week%2011/veltrix-segmentation-solo/docs/decision_log.md).  
**Notebook:** [06_validation.ipynb](file:///c:/Users/earlc/Amdari/Week%2011/veltrix-segmentation-solo/notebooks/06_validation.ipynb)

---

## 1. Candidate Model Comparison

Every shortlisted candidate was evaluated on identical fixed samples: **mixed-data Gower silhouette** (`n = 8,000`), **30-resample 80% bootstrap stability** (Adjusted Rand Index, `mean ± SD`), and **external business outcome separation** across all `100,573` customers (`14,938` paying customers for late-payment rate).

| Model | K | Gower Silhouette | Bootstrap ARI (30×80%) | Smallest Cluster | Conversion Cramér's V (Spread) | Revenue $\varepsilon^2$ | Late-Pay $\varepsilon^2$ (`n=14,938`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| K-Prototypes (`γ=0.5`) | 6 | 0.1446 | 0.7357 ± 0.1810 | 7.02% | 0.1891 (19.7 pp) | 0.0341 | 0.2700 |
| **K-Prototypes (`γ=0.5`) — WINNER** | **7** | **0.1663** | **0.8055 ± 0.1169** | **6.70%** | **0.2189 (29.5 pp)** | **0.0467** | **0.2713** |
| K-Prototypes (`γ=0.5`) | 8 | 0.1412 | 0.8315 ± 0.1073 | 6.37% | 0.2199 (29.6 pp) | 0.0468 | 0.2755 |
| K-Prototypes (`γ=0.5`) | 9 | 0.1758 | 0.7300 ± 0.1211 | 3.70% | 0.2260 (30.0 pp) | 0.0490 | 0.3357 |
| K-Means (one-hot) | 8 | 0.1539 | 0.9545 ± 0.0625 | 5.47% | 0.2188 (29.6 pp) | 0.0462 | 0.2783 |

*Note: All outcome p-values are $p < 10^{-100}$ given `n = 100,573`; we therefore judge separation by effect sizes (Cramér's V and Kruskal–Wallis $\varepsilon^2$).*

---

## 2. Why K-Prototypes (`K = 7`) Won
1. **Meets all stability and quality targets:** Gower silhouette **`0.1663`** (normal for overlapping mixed customer personas), **bootstrap stability `0.8055`** (meeting the `>= 80%` target), and balanced segment sizes (**6.7% to 21.8%**).
2. **Strong commercial separation:** Conversion spans **0.56% to 30.06%** (29.5 pp spread), mean revenue spans **£2,098 to £92,226** (44× ratio), and late-payment rate spans **1.19% to 8.74%** (`n = 14,938` payers).
3. **Zero leakage reliance:** Removing all 6 sales-funnel features (`enquiry_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`, `main_lead_source`, `main_interaction_channel`) yielded **`ARI = 0.8878`**, proving the 7 segments reflect genuine intent, budget, and browsing behaviour.
4. **Why the others lost:** `K = 6` lumps distinct groups into a 30.4% catch-all (losing 10 pp conversion spread); `K = 8` splits renters into overlapping groups and dips on Gower silhouette (`0.1412`); `K = 9` splits Family Home Movers purely on missing budget (stability falls to `0.7300`); K-Means forces 11 categoricals into 87 binary Euclidean columns; K-Modes scored only `0.070–0.089` Gower silhouette.

---

## 3. Post-Lock Answer-Key Audit (Evaluated Strictly After Choosing `K = 7`)
After locking `K-Prototypes K = 7` in `docs/decision_log.md`, we evaluated against `_restricted/_answer_key_customer_persona.parquet` (never used for features, tuning, or choosing K):
- **Hidden-persona ARI:** **`0.6361`** across all `100,573` customers (**Target >= 0.50 -> MET**).
- **Duplicate-match accuracy:** **100.00% precision** (`1,427 / 1,427` exact-hash merged pairs are true duplicates with exact direction, 0 false merges) and **71.35% recall** (`1,427 / 2,000` total duplicates; the remaining 573 have distinct email and phone hashes).

---

## 4. Key Limitations
- Synthetic dataset (must re-fit prototypes and tier cutoffs on real agency CRM data before live production rollout).
- Modest geometric silhouette (`0.1663`) is expected when mixed-type human segments overlap; external outcomes and `0.6361` hidden-persona ARI confirm strong real-world separation.
- Corporate Tenants (~3.7%) sit inside *Urban & Corporate Renters* at `K = 7` (they separate at `K = 9` at the cost of lower overall stability).
- Late-payment rates apply only to the `14,938` customers with payment records (`n = 70` payers for Passive Window Shoppers).
