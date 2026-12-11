# Data Quality Report: Veltrix Synthetic Dataset

Dataset: `data/raw/veltrix_medium/` (synthetic UK estate agency and new-homes developer; 1 January 2023 to 30 September 2026; reference date 2026-10-01).
Source notebooks: `notebooks/01_data_extraction.ipynb` and `notebooks/02_data_cleaning.ipynb`.

## 1. Table Inventory and Key Integrity

All 13 tables were audited with DuckDB. Every primary key is unique (0 duplicate primary keys across 19,129,517 total rows).

| Table | Rows | Columns | Primary Key | Duplicate PKs | Notes |
| --- | --- | --- | --- | --- | --- |
| `customers` | 102,000 | 19 | `customer_id` | 0 | Contains about 2% duplicate people with separate IDs |
| `leads` | 95,804 | 11 | `lead_id` | 0 | 28 raw `lead_source` spellings; 4.57% open leads |
| `interactions` | 532,789 | 8 | `interaction_id` | 0 | `response_time_min` null on 100% of Outbound, 1.99% of Inbound |
| `web_sessions` | 2,003,460 | 8 | `session_id` | 0 | 500,865 sessions (25.00%) are anonymous (`customer_id` is null) |
| `property_views` | 15,163,137 | 5 | `view_id` | 0 | Links to customers only through `session_id` to `web_sessions` |
| `properties` | 16,667 | 19 | `property_id` | 0 | 12,550 Sale listings, 4,117 Rent listings |
| `locations` | 36 | 9 | `location_id` | 0 | 11 UK regions with price per sqm and gross yield |
| `site_visits` | 233,593 | 6 | `visit_id` | 0 | Links through `lead_id` |
| `transactions` | 16,665 | 14 | `transaction_id` | 0 | Outcome table only; never used as a model input |
| `payments` | 106,199 | 10 | `payment_id` | 0 | Outcome table only; 7,468 payments have `days_late > 0` |
| `campaigns` | 270 | 10 | `campaign_id` | 0 | `target_segment` is 100% null |
| `campaign_responses` | 808,953 | 5 | `response_id` | 0 | Links directly via `customer_id` |
| `agents` | 300 | 6 | `agent_id` | 0 | 0 nulls across all columns |

## 2. Missing Values Audit

- `customers.age_band` (28,096 nulls, 27.55% overall): 11,156 nulls are structural because 100% of Limited company (SPV) (8,443) and Corporate (2,713) accounts have no age or gender. Among the 90,844 Individual customers, 16,940 (18.65%) are missing `age_band`. Organisations were filled as Not applicable (Org) and missing Individuals as Unknown.
- `customers.uk_region_of_residence` (9,596 nulls, 9.41%): 100% of these rows correspond to `is_overseas = True`. Null values were filled as Overseas.
- `customers.stated_budget_gbp` and `stated_rent_budget_pcm_gbp`: Among Buy customers (80,810), 30,796 (38.11%) are missing a buy budget and 0 have a rent budget. Among Rent customers (21,190), 8,129 (38.36%) are missing a rent budget and 0 have a buy budget. `budget_missing` and `rent_budget_missing` flags were added before imputation. Buy budgets were imputed only for Buyers (median viewed asking price, then Buyer median £305,000) and set to 0 for Renters. Rent budgets were imputed only for Renters (median viewed rent, then Renter median £1,500 pcm) and set to 0 for Buyers.
- `interactions.response_time_min` (245,622 nulls, 46.10%): 100% of Outbound interactions (239,792) have null response time because outbound outreach is not a reply. Among Inbound interactions (292,997), only 5,830 (1.99%) are null.
- `web_sessions.customer_id` (500,865 nulls, 25.00%): Anonymous sessions cannot be attributed to a customer and were excluded from customer aggregations.

## 3. Budget Typos and Outlier Caps

Comparison of stated budgets with each customer's viewed property prices identified clear data-entry typos:

- Buy budgets (`stated_budget_gbp`, 50,014 non-null): 66 raw rows (65 after deduplication) below £10,000 were entered in thousands and multiplied by 1,000; 54 rows above £2,500,000 carried an extra trailing zero and were divided by 10; 101 rows between £1,000,000 and £2,500,000 exceeding 2.5x the median viewed asking price carried a stray leading 1 and had £1,000,000 subtracted. Remaining Buyer budgets were capped at the 99.5th percentile (£1,280,000).
- Rent budgets (`stated_rent_budget_pcm_gbp`, 13,061 non-null): 53 rows above £8,000 represented annual rent and were divided by 12. Values below £600 (24 rows, £450 to £550) were compared with viewed rentals (£675 to £1,012 pcm) and left unchanged as plausible low monthly budgets. Remaining Renter budgets were capped at the 99.5th percentile (£5,781.25 pcm).

## 4. Duplicate Customer Records and Lead Match Rate

- Matching on exact `email_sha256` (1,103 pairs) or exact `phone_sha256` (726 pairs, with 402 overlapping pairs) identified 1,427 deterministic duplicate customer pairs.
- The later-created duplicate IDs carried 1,407 leads, 230 transactions, and 2,237 web sessions. Each duplicate ID was merged onto its earliest `created_at` original `customer_id` across all activity tables before dropping the 1,427 duplicate customer rows.
- Row reconciliation: 102,000 raw customers minus 1,427 merged exact-hash duplicates equals 100,573 unique customers.
- Active-lead match rate: 100.00% (4,380 of 4,380 active leads, and 95,804 of 95,804 total leads, map to exactly one deduplicated `customer_id`), exceeding the 95% target.
- Roughly 573 remaining profile-only duplicates without matching email or phone hashes were left unmerged to avoid falsely combining distinct customers.

## 5. Standardised Categorical Labels

- `leads.lead_source`: 28 raw strings were mapped to 14 standard sources (for example `Right Move`, `RightMove`, and `rightmove` to Rightmove; `OTM` and `On The Market` to OnTheMarket; `FB` to Facebook; `Insta` to Instagram; `Walk-in` to Branch walk-in; `veltrix.co.uk` and `Website` to Veltrix website).
- `customers.country_of_residence`: 26 raw strings were mapped to 13 standard countries (for example `UK`, `England`, `Great Britain`, and `U.K.` to United Kingdom; `HK` and `Hong Kong SAR` to Hong Kong; `UAE` and `U.A.E.` to United Arab Emirates; `USA` and `US` to United States; `Mainland China` and `PRC` to China; `SG` to Singapore; `KSA` to Saudi Arabia).

## 6. Target Leakage Review

1. Strictly excluded (stored only in `features/customer_outcomes.parquet`): `leads.converted`, `leads.lead_stage`, `leads.lost_reason`, `leads.closed_date`, all `transactions` columns, all `payments` columns, and `site_visits.outcome`.
2. Verified intake fields: `customers.finance_type` aligns closely with `transactions.finance_type`, yet it is recorded at intake for all 102,000 customers (0 nulls) including non-converters, so it was kept as an intake attribute.
3. Flagged funnel features: `enquiry_count`, `virtual_visit_share`, `median_response_time_min`, `days_since_last_activity`, `main_lead_source`, and `main_interaction_channel` originate from downstream funnel tables. These 6 features were dropped in the Notebook 06 sensitivity check, which confirmed an ARI of 0.8878 against the full-feature clusters.
