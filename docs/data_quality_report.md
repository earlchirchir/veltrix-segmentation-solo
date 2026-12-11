# Data Quality Report — Veltrix Synthetic Dataset

**Dataset:** `data/raw/veltrix_medium/` (synthetic UK estate agency & new-homes developer; 1 January 2023 – 30 September 2026; reference date `2026-10-01`).  
**Audit notebook:** [01_data_quality.ipynb](file:///c:/Users/earlc/Amdari/Week%2011/veltrix-segmentation-solo/notebooks/01_data_quality.ipynb)

---

## 1. Table Inventory & Key Integrity
All 13 tables were audited with DuckDB. Every primary key is 100% unique (0 duplicate primary keys across 19,129,517 total rows).

| Table | Rows | Columns | Primary Key | Duplicate PKs | Key Notes |
|---|---:|---:|---|---:|---|
| `customers` | 102,000 | 19 | `customer_id` | 0 | Contains ~2% duplicate people with distinct IDs |
| `leads` | 95,804 | 11 | `lead_id` | 0 | 28 raw `lead_source` spellings; 4.57% open leads |
| `interactions` | 532,789 | 8 | `interaction_id` | 0 | `response_time_min` null on 100% of Outbound, 1.99% of Inbound |
| `web_sessions` | 2,003,460 | 8 | `session_id` | 0 | 500,865 sessions (25.00%) are anonymous (`customer_id` is null) |
| `property_views` | 15,163,137 | 5 | `view_id` | 0 | Links to customers only through `session_id -> web_sessions` |
| `properties` | 16,667 | 19 | `property_id` | 0 | 12,550 Sale listings, 4,117 Rent listings |
| `locations` | 36 | 9 | `location_id` | 0 | 11 UK regions with price/sqm and gross yield |
| `site_visits` | 233,593 | 6 | `visit_id` | 0 | Links through `lead_id` |
| `transactions` | 16,665 | 14 | `transaction_id` | 0 | Outcome table only — never used as model inputs |
| `payments` | 106,199 | 10 | `payment_id` | 0 | Outcome table only — 7,468 payments have `days_late > 0` |
| `campaigns` | 270 | 10 | `campaign_id` | 0 | `target_segment` is 100% null (expected) |
| `campaign_responses` | 808,953 | 5 | `response_id` | 0 | Links directly via `customer_id` |
| `agents` | 300 | 6 | `agent_id` | 0 | 0 nulls across all columns |

---

## 2. Missing Values Audit (Plain English)
- **`customers.age_band` (28,096 nulls = 27.55% overall):**
  - 11,156 of those nulls are **structural** — 100% of `Limited company (SPV)` (8,443) and `Corporate` (2,713) accounts have no age or gender.
  - Among the 90,844 `Individual` customers, **16,940 (18.65%)** are missing `age_band` (matching the dataset README's ~18%).
  - **Action:** Fill `'Not applicable (Org)'` for SPV/Corporate accounts and `'Unknown'` for missing Individuals so the model preserves the difference between organisations and undisclosed individuals.
- **`customers.uk_region_of_residence` (9,596 nulls = 9.41%):**
  - 100% of these 9,596 nulls correspond to `is_overseas = True`.
  - **Action:** Fill `'Overseas'`.
- **`customers.stated_budget_gbp` & `stated_rent_budget_pcm_gbp`:**
  - `primary_intent = 'Buy'` (80,810 customers): 50,014 have a buy budget and **30,796 (38.11%)** are missing one; 0 have a rent budget.
  - `primary_intent = 'Rent'` (21,190 customers): 13,061 have a rent budget and **8,129 (38.36%)** are missing one; 0 have a buy budget.
  - Because missingness itself is informative (e.g., casual browsers leave budgets blank much more often than serious buyers), we create explicit `budget_missing` and `rent_budget_missing` flags **before** imputation.
  - **Action:** Impute missing buy budgets only for Buyers (using median asking price of properties they viewed, then Buyer median) and set buy budget to `0` for Renters. Impute missing rent budgets only for Renters (using median rent of properties they viewed, then Renter median) and set rent budget to `0` for Buyers.
- **`interactions.response_time_min` (245,622 nulls = 46.10%):**
  - 100% of `Outbound` interactions (239,792) have null response time (an agent initiating contact is not replying to a customer).
  - Among `Inbound` interactions (292,997), only **5,830 (1.99%)** are null.
- **`web_sessions.customer_id` (500,865 nulls = 25.00%):**
  - Anonymous browsing sessions cannot be attributed to a customer and are excluded from customer-level aggregations. 96,368 raw customer IDs have at least one identified web session.

---

## 3. Budget Typos & Extreme Outliers
Inspection of non-null budgets against each customer's viewed property prices confirmed clear data-entry typos:
- **Buy budgets (`stated_budget_gbp`, 50,014 non-null):**
  - **66 rows `< £10,000`** (ranging £110 to £385+): clearly entered in thousands (£k). **Rule:** multiply by `1,000`.
  - **54 rows `> £2,500,000`** (up to £11,650,000; 9x–18x higher than their viewed properties): extra trailing zero. **Rule:** divide by `10`.
  - **Stray leading `1`** (between £1,000,000 and £2,500,000 where `stated_budget_gbp / median_viewed_asking_price > 2.5` and `budget - 1,000,000 >= £50,000`): **Rule:** subtract `1,000,000`.
  - After typo fixes, cap at the **99.5th percentile** of cleaned Buyer budgets.
- **Rent budgets (`stated_rent_budget_pcm_gbp`, 13,061 non-null):**
  - **53 rows `> £8,000`** (up to £53,400; 10x–16x higher than their viewed rentals): entered as annual rent rather than monthly (pcm). **Rule:** divide by `12`.
  - Values `< £600` (24 rows, £450–£550) were compared against viewed rental asking prices (£675–£1,012 pcm, ratios 1.2x–2.2x) and are plausible low monthly budgets rather than weekly typos, so they are left intact.
  - After typo fixes, cap at the **99.5th percentile** of cleaned Renter budgets.

---

## 4. Duplicate Customer Records
- Matching on exact `email_sha256` (1,103 pairs) or exact `phone_sha256` (726 pairs, with 402 overlapping pairs) identifies **1,427 deterministic duplicate customer pairs** (2,854 rows involved, i.e. **1,427 extra duplicate customer records**).
- Crucially, the later-created duplicate IDs carry **1,407 leads**, **230 transactions**, and **2,237 web sessions**. Simply deleting those rows would lose real revenue and funnel history.
- **Action:** Merge every deterministic duplicate ID into its earliest (`created_at`) original `customer_id` across `leads`, `web_sessions`, `transactions`, and `campaign_responses` before aggregating, and drop the 1,427 duplicate rows from `customers`.
- **Reconciliation:** `102,000` raw customers − `1,427` merged exact-hash duplicates = **`100,573` unique customers**.
- **Limitation:** The dataset README notes ~2% total duplicates (~2,000), meaning roughly ~573 profile-only duplicates without matching email or phone hashes remain. We intentionally do not fuzzy-merge on demographics alone to avoid falsely combining distinct people who share an age band and region.

---

## 5. Inconsistent Categorical Labels
- **`leads.lead_source`:** 28 raw strings mapped cleanly to **14 canonical sources** (e.g., `Right Move` / `RightMove` / `rightmove` -> `Rightmove`; `OTM` / `On The Market` -> `OnTheMarket`; `FB` -> `Facebook`; `Insta` -> `Instagram`; `Walk-in` -> `Branch walk-in`; `veltrix.co.uk` / `Website` -> `Veltrix website`; `zoopla` / `Zoopla.co.uk` -> `Zoopla`; `google ads` / `Google` -> `Google Ads`).
- **`customers.country_of_residence`:** 26 raw strings mapped cleanly to **13 canonical countries** (e.g., `UK` / `England` / `Great Britain` / `U.K.` -> `United Kingdom`; `HK` / `Hong Kong SAR` -> `Hong Kong`; `UAE` / `U.A.E.` -> `United Arab Emirates`; `USA` / `US` -> `United States`; `Mainland China` / `PRC` -> `China`; `SG` -> `Singapore`; `KSA` -> `Saudi Arabia`).

---

## 6. Target Leakage Review
Before building model features, every candidate field was categorised into three buckets:

1. **Strictly excluded (Outcomes only -> `features/customer_outcomes.parquet`):**
   - `leads.converted`, `leads.lead_stage`, `leads.lost_reason`, `leads.closed_date`
   - All `transactions.*` columns (`agreed_price_gbp`, `agreed_rent_pcm_gbp`, `discount_pct`, `tenancy_months`, `transaction_type`, `finance_type`, `mortgage_ltv_pct`)
   - All `payments.*` columns (`status`, `days_late`, `amount_gbp`)
   - `site_visits.outcome` (`Offer made`, `Application submitted`, etc.)
2. **Intake fields verified safe (with note):**
   - `customers.finance_type`: Cross-checking against `transactions.finance_type` shows strong alignment (e.g., `Cash` -> `Cash` 3,653; `Mortgage` -> `Mortgage` 3,501; `Buy-to-let mortgage` -> `Buy-to-let mortgage` 2,764; `Company let` -> `Company let` 883). However, `customers.finance_type` is recorded at registration for **all 102,000 customers (0 nulls)**, including non-converters, so it is a legitimate intake attribute rather than a post-conversion field.
3. **Leakage-risk funnel features (included for behavioural richness, flagged for Step 4 sensitivity check):**
   - `enquiry_count`, `main_lead_source`, `interaction_count`, `main_interaction_channel`, `site_visit_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`.
   - These come from `leads`, `interactions`, and `site_visits`, which are downstream of browsing and correlated with conversion. In Step 4 we will re-cluster **without** these 8 features and report the Adjusted Rand Index (ARI) to prove whether our winning segments are robust or driven by funnel activity.
