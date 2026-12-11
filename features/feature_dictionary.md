# Feature Dictionary — Veltrix Customer Segmentation

**Table:** `features/customer_features.parquet` (**100,573 rows**, 1 row per deduplicated customer; unique `customer_id`; reference date `2026-10-01`).  
**Model manifest:** [model_columns.json](file:///c:/Users/earlc/Amdari/Week%2011/veltrix-segmentation-solo/features/model_columns.json) (**18 numeric + 11 categorical = 29 model inputs**; 0 nulls).  
**Outcomes table (strictly separate, never used as model inputs):** `features/customer_outcomes.parquet`.

---

## 1. Numeric Model Features (18)

| Feature | Type | Source Table(s) | How Built & Imputed | Model Transform | Leakage Note |
|---|---|---|---|---|---|
| `is_overseas` | Binary (0/1) | `customers` | Cast `is_overseas` boolean to 0/1. 0 nulls. | Standardise | Safe (intake) |
| `budget_missing` | Binary (0/1) | `customers` | `1` if `primary_intent == 'Buy'` and raw `stated_budget_gbp` is null, else `0`. | Standardise | Safe (intake signal) |
| `rent_budget_missing` | Binary (0/1) | `customers` | `1` if `primary_intent == 'Rent'` and raw `stated_rent_budget_pcm_gbp` is null, else `0`. | Standardise | Safe (intake signal) |
| `clean_buy_budget_gbp` | Float | `customers`, `property_views`, `properties` | Typos fixed (`<10k × 1,000`, `>2.5M ÷ 10`, stray leading `1 − 1M`); capped at 99.5th pct (£1,280,000). For Buyers only: imputed from median viewed asking price -> Buyer median (£305,000). Set to `0.0` for Renters. | Standardise | Safe (intake + browsing) |
| `clean_rent_budget_pcm_gbp` | Float | `customers`, `property_views`, `properties` | Annual typos (`>£8,000 ÷ 12`) fixed; capped at 99.5th pct (£5,781.25). For Renters only: imputed from median viewed rent -> Renter median (£1,500). Set to `0.0` for Buyers. | `log1p` + Standardise | Safe (intake + browsing) |
| `total_sessions` | Int/Float | `web_sessions` | Count of identified sessions per customer (excludes anonymous sessions); capped at 99.5th pct (112). `0` if no sessions. | `log1p` + Standardise | Safe (browsing) |
| `night_session_share` | Float (0–1) | `web_sessions` | Share of customer's sessions starting between 22:00 and 06:00 UK time. `0.0` if no sessions. | Standardise | Safe (browsing) |
| `mobile_session_share` | Float (0–1) | `web_sessions` | Share of customer's sessions on `Mobile`. `0.0` if no sessions. | Standardise | Safe (browsing) |
| `avg_session_duration_sec` | Float | `web_sessions` | Mean session duration in seconds; capped at 99.5th pct (1,983s). `0.0` if no sessions. | Standardise | Safe (browsing) |
| `virtual_tour_share` | Float (0–1) | `property_views`, `web_sessions` | Share of customer's property view events with `event_type == 'Virtual tour'`. `0.0` if no views. | Standardise | Safe (browsing) |
| `save_share` | Float (0–1) | `property_views`, `web_sessions` | Share of customer's property view events with `event_type == 'Save'`. `0.0` if no views. | Standardise | Safe (browsing) |
| `new_build_view_share` | Float (0–1) | `property_views`, `web_sessions`, `properties` | Share of viewed properties where `new_build == True`. `0.0` if no views. | Standardise | Safe (browsing) |
| `avg_viewed_yield_pct` | Float | `property_views`, `web_sessions`, `properties`, `locations` | Mean `avg_gross_yield_pct` across viewed properties. Imputed with overall median (5.61%) if no views. | Standardise | Safe (browsing) |
| `enquiry_count` | Int | `leads` | Count of leads per deduplicated customer. `0` if none. | `log1p` + Standardise | **Leakage-risk** (funnel activity; tested in Step 4 sensitivity check) |
| `virtual_visit_share` | Float (0–1) | `site_visits`, `leads` | Share of site visits with `visit_type` in `('Virtual', 'Proxy (family or solicitor)')`. `0.0` if no visits. | Standardise | **Leakage-risk** (funnel activity; tested in Step 4) |
| `median_response_time_min` | Float | `interactions`, `leads` | Median inbound agent `response_time_min`; capped at 99.5th pct (2,289 min). Imputed with overall median (207.0 min) if none. | `log1p` + Standardise | **Leakage-risk** (agent speed affects conversion; tested in Step 4) |
| `days_since_last_activity` | Int | `customers`, `web_sessions`, `leads`, `interactions` | Days between most recent activity date and `2026-10-01` (clipped at `>= 0`). | Standardise | **Leakage-risk** (uses lead/interaction dates; tested in Step 4) |
| `campaign_response_count` | Int | `campaign_responses` | Count of campaign responses per customer. `0` if none. | `log1p` + Standardise | Safe (marketing engagement) |

---

## 2. Categorical Model Features (11)

| Feature | Source Table(s) | Levels / Handling | Leakage Note |
|---|---|---|---|
| `customer_type` | `customers` | `Individual`, `Limited company (SPV)`, `Corporate` (0 nulls). | Safe (intake) |
| `age_band` | `customers` | `18-24`, `25-34`, `35-44`, `45-54`, `55-64`, `65+`, `Unknown` (missing Individuals), `Not applicable (Org)` (SPV/Corporate). | Safe (intake) |
| `uk_region_clean` | `customers` | 11 UK regions + `Overseas` (replaces all 9,596 nulls where `is_overseas=True`). | Safe (intake) |
| `buyer_position` | `customers` | 8 levels (`First-time buyer`, `Home mover (in chain)`, `Renter`, `Portfolio landlord`, `Downsizer (chain-free)`, `Overseas investor`, `Corporate tenant`, `Not stated`). | Safe (intake) |
| `finance_type` | `customers` | 9 levels (`Mortgage`, `Cash`, `Renting`, `Buy-to-let mortgage`, `Mortgage + Lifetime ISA`, `Shared ownership`, `Overseas mortgage`, `Company let`, `Equity release`). | Safe (intake; 0 nulls across all 102k customers; checked against `transactions.finance_type`) |
| `primary_intent` | `customers` | `Buy`, `Rent` (0 nulls). | Safe (intake) |
| `primary_device` | `web_sessions` | Most frequent session device (`Mobile`, `Desktop`, `Tablet`, or `No sessions`). | Safe (browsing) |
| `preferred_property_type` | `property_views`, `properties` | Most-viewed property type (`Flat`, `Semi-detached`, `Terraced`, `Maisonette`, `Detached`, `Bungalow`, or `No views`). | Safe (browsing) |
| `preferred_region_viewed` | `property_views`, `properties`, `locations` | Most-viewed UK region (11 regions, or `No views`). | Safe (browsing) |
| `main_lead_source` | `leads` | Most frequent standardised lead source (14 canonical sources, or `No enquiry`). | **Leakage-risk** (only populated for enquirers; tested in Step 4) |
| `main_interaction_channel` | `interactions`, `leads` | Most frequent agent channel (`Phone`, `Email`, `WhatsApp`, `Live chat`, `Video call`, `Branch visit`, or `No interaction`). | **Leakage-risk** (funnel activity; tested in Step 4) |

---

## 3. Profiling-Only Columns (Kept in `customer_features.parquet`, Excluded from Clustering)
These 5 columns had Pearson `|r| > 0.80` with a primary model feature and were excluded from `model_columns.json` to avoid double-weighting in distance calculations, while remaining available for persona profiling:
- `avg_viewed_price_gbp` (`r = 0.96` with `clean_buy_budget_gbp`)
- `properties_viewed` (`r = 0.95` with `total_sessions`)
- `unique_properties_viewed` (`r = 0.98` with `properties_viewed`, `r = 0.92` with `total_sessions`)
- `interaction_count` (`r = 0.88` with `enquiry_count`)
- `site_visit_count` (`r = 0.83` with `enquiry_count`, `r = 0.84` with `interaction_count`)
- Plus descriptive attributes `country_clean` (13 canonical countries) and `consent_marketing` (0/1).

---

## 4. Separate Outcomes Table (`features/customer_outcomes.parquet`)
**Never used as model inputs.** Used exclusively in Step 4 for external validation and business impact analysis:
- `customer_id`: Unique deduplicated customer ID (100,573 rows, exact 1:1 match with `customer_features.parquet`).
- `converted`: `1` if the customer had at least one lead with `leads.converted == True`, else `0` (overall: 14.85%).
- `transaction_count`: Total transactions for the customer (0 if none).
- `total_revenue_gbp`: Sum of `agreed_price_gbp` (sales) plus `agreed_rent_pcm_gbp × tenancy_months` (rentals); `0.0` if no transactions (overall mean: £40,256).
- `payment_count`: Number of payment records linked to the customer's transactions (14,938 customers have `payment_count > 0`).
- `late_payment_count`: Number of payments with `days_late > 0`.
- `late_payment_rate`: `late_payment_count / payment_count` (`NaN` when `payment_count == 0`, overall mean among payers: 4.75%).
