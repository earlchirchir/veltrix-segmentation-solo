"""Veltrix Customer & Buyer Segmentation: Interactive Streamlit App."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "model" / "kprototypes_k7_bundle.joblib"
ASSETS_DIR = APP_DIR / "assets"

st.set_page_config(
    page_title="Veltrix Customer Segmentation",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_table(name: str) -> pd.DataFrame:
    json_p = ASSETS_DIR / f"{name}.json"
    if json_p.exists():
        return pd.read_json(json_p)
    return pd.read_csv(ASSETS_DIR / f"{name}.csv")


def predict_customer(inputs: dict, bundle: dict) -> tuple[int, dict, list[str]]:
    """Run exact training preprocessing + K-Prototypes K=7 prediction."""
    num_cols = bundle["num_cols"]
    cat_cols = bundle["cat_cols"]
    log_cols = set(bundle["log_cols"])
    scaler = bundle["scaler"]
    model = bundle["model"]
    cat_idx = bundle["cat_idx"]

    num_vals = []
    for c in num_cols:
        v = float(inputs[c])
        if c in log_cols:
            v = float(np.log1p(max(v, 0.0)))
        num_vals.append(v)

    X_num_s = scaler.transform(pd.DataFrame([num_vals], columns=num_cols))
    X_cat_s = np.array([[str(inputs[c]) for c in cat_cols]], dtype=object)
    X_row = np.hstack([X_num_s.astype(object), X_cat_s])

    seg_id = int(model.predict(X_row, categorical=cat_idx)[0])
    persona = bundle["persona_lookup"][seg_id]

    # Key drivers behind this prediction
    reasons = []
    if inputs["primary_intent"] == "Rent":
        reasons.append(f"Rent intent with £{inputs['clean_rent_budget_pcm_gbp']:,.0f}/pcm budget")
    else:
        reasons.append(f"Buy intent with £{inputs['clean_buy_budget_gbp']:,.0f} budget ({inputs['finance_type']})")
    if inputs["customer_type"] != "Individual":
        reasons.append(f"Organisation account ({inputs['customer_type']})")
    if inputs["is_overseas"] == 1 or inputs["night_session_share"] >= 0.20:
        reasons.append(f"Overseas / off-hours browsing ({inputs['night_session_share']*100:.0f}% night sessions)")
    if inputs["total_sessions"] == 0:
        reasons.append("Offline engagement (0 web sessions, phone/branch channel)")
    elif inputs["total_sessions"] >= 20 and inputs["enquiry_count"] == 0:
        reasons.append(f"Heavy browsing ({int(inputs['total_sessions'])} sessions) with 0 enquiries")
    if inputs["budget_missing"] == 1:
        reasons.append("Stated buy budget left blank (strong browser signal)")
    reasons.append(f"Preferred search: {inputs['preferred_property_type']} in {inputs['preferred_region_viewed']}")
    return seg_id, persona, reasons


TIER_META = {
    "P1": ("#1b7837", "Fast-Track Priority (< 1 hour senior-agent SLA)"),
    "P2": ("#2166ac", "Active Nurture (Same-day channel-matched follow-up)"),
    "P3": ("#b2182b", "Low-Touch Automated Nurture (Email/retargeting only; no manual calls until enquiry)"),
}

PRESETS = {
    "Custom / Median Customer": None,
    "Extreme High-Budget Overseas Investor": {
        "customer_type": "Individual", "age_band": "45-54", "uk_region_clean": "Overseas",
        "buyer_position": "Overseas investor", "finance_type": "Cash", "primary_intent": "Buy",
        "primary_device": "Desktop", "preferred_property_type": "Flat", "preferred_region_viewed": "London",
        "main_lead_source": "Overseas agent partner", "main_interaction_channel": "Video call",
        "is_overseas": 1, "budget_missing": 0, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 1150000.0, "clean_rent_budget_pcm_gbp": 0.0,
        "total_sessions": 18, "night_session_share": 0.35, "mobile_session_share": 0.25,
        "avg_session_duration_sec": 720.0, "virtual_tour_share": 0.25, "save_share": 0.12,
        "new_build_view_share": 0.85, "avg_viewed_yield_pct": 4.2, "enquiry_count": 1,
        "virtual_visit_share": 0.80, "median_response_time_min": 90.0,
        "days_since_last_activity": 20, "campaign_response_count": 4,
    },
    "SPV Buy-to-Let Portfolio Landlord": {
        "customer_type": "Limited company (SPV)", "age_band": "Not applicable (Org)", "uk_region_clean": "North West",
        "buyer_position": "Portfolio landlord", "finance_type": "Buy-to-let mortgage", "primary_intent": "Buy",
        "primary_device": "Desktop", "preferred_property_type": "Flat", "preferred_region_viewed": "North West",
        "main_lead_source": "Rightmove", "main_interaction_channel": "Email",
        "is_overseas": 0, "budget_missing": 0, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 190000.0, "clean_rent_budget_pcm_gbp": 0.0,
        "total_sessions": 10, "night_session_share": 0.12, "mobile_session_share": 0.30,
        "avg_session_duration_sec": 540.0, "virtual_tour_share": 0.05, "save_share": 0.10,
        "new_build_view_share": 0.15, "avg_viewed_yield_pct": 6.8, "enquiry_count": 3,
        "virtual_visit_share": 0.0, "median_response_time_min": 80.0,
        "days_since_last_activity": 15, "campaign_response_count": 6,
    },
    "Offline Chain-Free Cash Downsizer": {
        "customer_type": "Individual", "age_band": "65+", "uk_region_clean": "South West",
        "buyer_position": "Downsizer (chain-free)", "finance_type": "Cash", "primary_intent": "Buy",
        "primary_device": "No sessions", "preferred_property_type": "No views", "preferred_region_viewed": "No views",
        "main_lead_source": "Branch walk-in", "main_interaction_channel": "Phone",
        "is_overseas": 0, "budget_missing": 0, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 340000.0, "clean_rent_budget_pcm_gbp": 0.0,
        "total_sessions": 0, "night_session_share": 0.0, "mobile_session_share": 0.0,
        "avg_session_duration_sec": 0.0, "virtual_tour_share": 0.0, "save_share": 0.0,
        "new_build_view_share": 0.0, "avg_viewed_yield_pct": 5.61, "enquiry_count": 1,
        "virtual_visit_share": 0.0, "median_response_time_min": 60.0,
        "days_since_last_activity": 45, "campaign_response_count": 1,
    },
    "Heavy-Browsing Window Shopper": {
        "customer_type": "Individual", "age_band": "25-34", "uk_region_clean": "London",
        "buyer_position": "Not stated", "finance_type": "Mortgage", "primary_intent": "Buy",
        "primary_device": "Mobile", "preferred_property_type": "Flat", "preferred_region_viewed": "London",
        "main_lead_source": "No enquiry", "main_interaction_channel": "No interaction",
        "is_overseas": 0, "budget_missing": 1, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 335000.0, "clean_rent_budget_pcm_gbp": 0.0,
        "total_sessions": 45, "night_session_share": 0.14, "mobile_session_share": 0.85,
        "avg_session_duration_sec": 420.0, "virtual_tour_share": 0.05, "save_share": 0.08,
        "new_build_view_share": 0.20, "avg_viewed_yield_pct": 5.1, "enquiry_count": 0,
        "virtual_visit_share": 0.0, "median_response_time_min": 207.0,
        "days_since_last_activity": 10, "campaign_response_count": 3,
    },
    "Young London Renter": {
        "customer_type": "Individual", "age_band": "25-34", "uk_region_clean": "London",
        "buyer_position": "Renter", "finance_type": "Renting", "primary_intent": "Rent",
        "primary_device": "Mobile", "preferred_property_type": "Flat", "preferred_region_viewed": "London",
        "main_lead_source": "Rightmove", "main_interaction_channel": "WhatsApp",
        "is_overseas": 0, "budget_missing": 0, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 0.0, "clean_rent_budget_pcm_gbp": 1450.0,
        "total_sessions": 9, "night_session_share": 0.15, "mobile_session_share": 0.85,
        "avg_session_duration_sec": 300.0, "virtual_tour_share": 0.04, "save_share": 0.09,
        "new_build_view_share": 0.10, "avg_viewed_yield_pct": 5.4, "enquiry_count": 1,
        "virtual_visit_share": 0.0, "median_response_time_min": 95.0,
        "days_since_last_activity": 12, "campaign_response_count": 2,
    },
    "South East Family Home Mover": {
        "customer_type": "Individual", "age_band": "35-44", "uk_region_clean": "South East",
        "buyer_position": "Home mover (in chain)", "finance_type": "Mortgage", "primary_intent": "Buy",
        "primary_device": "Desktop", "preferred_property_type": "Semi-detached", "preferred_region_viewed": "South East",
        "main_lead_source": "Zoopla", "main_interaction_channel": "Phone",
        "is_overseas": 0, "budget_missing": 0, "rent_budget_missing": 0,
        "clean_buy_budget_gbp": 485000.0, "clean_rent_budget_pcm_gbp": 0.0,
        "total_sessions": 8, "night_session_share": 0.12, "mobile_session_share": 0.45,
        "avg_session_duration_sec": 500.0, "virtual_tour_share": 0.03, "save_share": 0.10,
        "new_build_view_share": 0.10, "avg_viewed_yield_pct": 4.9, "enquiry_count": 1,
        "virtual_visit_share": 0.0, "median_response_time_min": 140.0,
        "days_since_last_activity": 30, "campaign_response_count": 2,
    },
}

def main():
    bundle = load_bundle()

    st.sidebar.title("🏠 Veltrix Segmentation")
    st.sidebar.caption("Winning model: K-Prototypes (K = 7, gamma = 0.5)\nSynthetic UK estate agency dataset (100,573 deduplicated customers).")
    page = st.sidebar.radio("Navigate", ["Predict my segment", "Compare models", "Personas"])

    if page == "Predict my segment":
        st.title("Predict My Customer Segment & Routing Tier")
        st.write(
            "Enter a customer's profile, budget, and browsing behaviour below (or pick a quick demo preset) to assign one of the "
            "7 Veltrix Personas and its P1 to P3 sales routing tier using the exact training preprocessing pipeline."
        )

        preset_name = st.selectbox("Quick-fill demo profile (optional)", list(PRESETS.keys()))
        preset = PRESETS[preset_name]
        opts = bundle["cat_options"]
        defs = bundle["num_defaults"]

        def get_cat(col, fallback=None):
            if preset and col in preset:
                return preset[col]
            if fallback and fallback in opts[col]:
                return fallback
            return opts[col][0]

        def get_num(col):
            if preset and col in preset:
                return preset[col]
            return defs[col]

        with st.form("predict_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                st.subheader("1. Profile & Intent")
                primary_intent = st.selectbox("Primary intent", opts["primary_intent"], index=opts["primary_intent"].index(get_cat("primary_intent", "Buy")))
                customer_type = st.selectbox("Customer type", opts["customer_type"], index=opts["customer_type"].index(get_cat("customer_type", "Individual")))
                age_band = st.selectbox("Age band", opts["age_band"], index=opts["age_band"].index(get_cat("age_band", "25-34")))
                buyer_position = st.selectbox("Buyer position", opts["buyer_position"], index=opts["buyer_position"].index(get_cat("buyer_position", "First-time buyer")))
                finance_type = st.selectbox("Finance type", opts["finance_type"], index=opts["finance_type"].index(get_cat("finance_type", "Mortgage")))
                is_overseas = 1 if st.checkbox("Overseas resident", value=bool(get_num("is_overseas"))) else 0
                uk_region_clean = st.selectbox("UK region of residence", opts["uk_region_clean"], index=opts["uk_region_clean"].index(get_cat("uk_region_clean", "London")))

            with c2:
                st.subheader("2. Budget & Search")
                clean_buy_budget_gbp = st.number_input("Buy budget (£)", min_value=0.0, max_value=1280000.0, value=float(get_num("clean_buy_budget_gbp")), step=10000.0)
                clean_rent_budget_pcm_gbp = st.number_input("Rent budget (£ pcm)", min_value=0.0, max_value=5800.0, value=float(get_num("clean_rent_budget_pcm_gbp")), step=100.0)
                budget_missing = 1 if st.checkbox("Buy budget originally missing", value=bool(get_num("budget_missing"))) else 0
                rent_budget_missing = 1 if st.checkbox("Rent budget originally missing", value=bool(get_num("rent_budget_missing"))) else 0
                preferred_property_type = st.selectbox("Preferred property type viewed", opts["preferred_property_type"], index=opts["preferred_property_type"].index(get_cat("preferred_property_type", "Flat")))
                preferred_region_viewed = st.selectbox("Preferred region viewed", opts["preferred_region_viewed"], index=opts["preferred_region_viewed"].index(get_cat("preferred_region_viewed", "London")))
                avg_viewed_yield_pct = st.slider("Avg gross yield of viewed area (%)", 2.5, 9.0, float(get_num("avg_viewed_yield_pct")), 0.1)

            with c3:
                st.subheader("3. Web & Funnel Activity")
                total_sessions = st.number_input("Total web sessions", min_value=0, max_value=112, value=int(round(get_num("total_sessions"))), step=1)
                primary_device = st.selectbox("Primary device", opts["primary_device"], index=opts["primary_device"].index(get_cat("primary_device", "Mobile")))
                night_session_share = st.slider("Night session share (22:00 to 06:00 UK)", 0.0, 1.0, float(get_num("night_session_share")), 0.01)
                mobile_session_share = st.slider("Mobile session share", 0.0, 1.0, float(get_num("mobile_session_share")), 0.05)
                avg_session_duration_sec = st.number_input("Avg session duration (sec)", min_value=0.0, max_value=2000.0, value=float(get_num("avg_session_duration_sec")), step=30.0)
                virtual_tour_share = st.slider("Virtual tour view share", 0.0, 1.0, float(get_num("virtual_tour_share")), 0.01)
                save_share = st.slider("Saved-property view share", 0.0, 1.0, float(get_num("save_share")), 0.01)
                new_build_view_share = st.slider("New-build view share", 0.0, 1.0, float(get_num("new_build_view_share")), 0.05)

            with st.expander("4. Sales Funnel & Marketing Inputs (optional, defaults to dataset medians)", expanded=False):
                f1, f2, f3 = st.columns(3)
                with f1:
                    enquiry_count = st.number_input("Enquiry count (leads)", min_value=0, max_value=15, value=int(round(get_num("enquiry_count"))), step=1)
                    main_lead_source = st.selectbox("Main lead source", opts["main_lead_source"], index=opts["main_lead_source"].index(get_cat("main_lead_source", "Rightmove")))
                with f2:
                    main_interaction_channel = st.selectbox("Main interaction channel", opts["main_interaction_channel"], index=opts["main_interaction_channel"].index(get_cat("main_interaction_channel", "Phone")))
                    virtual_visit_share = st.slider("Virtual / proxy site-visit share", 0.0, 1.0, float(get_num("virtual_visit_share")), 0.05)
                with f3:
                    median_response_time_min = st.number_input("Median agent response time (min)", min_value=0.0, max_value=2300.0, value=float(get_num("median_response_time_min")), step=15.0)
                    days_since_last_activity = st.number_input("Days since last activity", min_value=0, max_value=1400, value=int(round(get_num("days_since_last_activity"))), step=10)
                    campaign_response_count = st.number_input("Campaign responses", min_value=0, max_value=50, value=int(round(get_num("campaign_response_count"))), step=1)

            submitted = st.form_submit_button("Predict Segment & Routing Tier", type="primary", width="stretch")

        if submitted:
            user_inputs = {
                "is_overseas": is_overseas, "budget_missing": budget_missing, "rent_budget_missing": rent_budget_missing,
                "clean_buy_budget_gbp": clean_buy_budget_gbp if primary_intent == "Buy" else 0.0,
                "clean_rent_budget_pcm_gbp": clean_rent_budget_pcm_gbp if primary_intent == "Rent" else 0.0,
                "total_sessions": total_sessions, "night_session_share": night_session_share,
                "mobile_session_share": mobile_session_share, "avg_session_duration_sec": avg_session_duration_sec,
                "virtual_tour_share": virtual_tour_share, "save_share": save_share,
                "new_build_view_share": new_build_view_share, "avg_viewed_yield_pct": avg_viewed_yield_pct,
                "enquiry_count": enquiry_count, "virtual_visit_share": virtual_visit_share,
                "median_response_time_min": median_response_time_min, "days_since_last_activity": days_since_last_activity,
                "campaign_response_count": campaign_response_count,
                "customer_type": customer_type, "age_band": age_band, "uk_region_clean": uk_region_clean,
                "buyer_position": buyer_position, "finance_type": finance_type, "primary_intent": primary_intent,
                "primary_device": primary_device, "preferred_property_type": preferred_property_type,
                "preferred_region_viewed": preferred_region_viewed, "main_lead_source": main_lead_source,
                "main_interaction_channel": main_interaction_channel,
            }
            seg_id, persona, reasons = predict_customer(user_inputs, bundle)
            tier = persona["tier"]
            color, sla = TIER_META[tier]

            st.markdown("---")
            st.markdown(
                f"<div style='padding:18px;border-radius:10px;border-left:8px solid {color};background:#f8f9fa;'>"
                f"<h2 style='margin:0;color:{color};'>Tier {tier}: {persona['persona_name']} (Segment {seg_id})</h2>"
                f"<p style='margin:6px 0 0 0;font-size:16px;'>Recommended Action: {sla}</p>"
                f"</div>",
                unsafe_allow_html=True,
            )
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Segment Share", f"{persona['share_pct']:.1f}%")
            m2.metric("Historical Conversion", f"{persona['conversion_rate_pct']:.1f}%")
            m3.metric("Mean Revenue / Cust", f"£{persona['mean_revenue_gbp']:,.0f}")
            m4.metric("Late-Payment Rate (Payers)", f"{persona['late_payment_rate_pct']:.1f}%")

            st.subheader("Segment summary")
            desc_text = str(persona["description"]).replace("\u2013", " to ").replace("\u2014", ", ")
            st.write(desc_text)
            st.write("Key signals from the entered inputs:")
            for r in reasons:
                st.write(f"- {r}")

    elif page == "Compare models":
        st.title("Model Comparison & Validation")
        st.write(
            "K-Means (K = 2 to 12), K-Prototypes (K = 6 to 9, gamma = 0.5), K-Modes (K = 6 to 9) and "
            "Hierarchical Ward (K = 8 sanity check, ARI = 0.5786 against K-Prototypes) were compared. All runs were logged in MLflow (random_state = 42)."
        )

        val_df = load_table("validation_candidates")
        st.subheader("Shortlisted Candidate Validation Table")
        st.dataframe(
            val_df[[
                "model", "K", "silhouette_gower", "silhouette_euclid", "smallest_cluster_pct",
                "boot_ari_mean", "boot_ari_std", "conv_cramers_v", "conv_spread_pp", "rev_eps2", "late_eps2"
            ]].rename(columns={
                "silhouette_gower": "Gower Sil (n=8k)",
                "silhouette_euclid": "Euclid Sil (n=15k)",
                "smallest_cluster_pct": "Smallest Cluster %",
                "boot_ari_mean": "Bootstrap ARI (Mean)",
                "boot_ari_std": "Bootstrap ARI (SD)",
                "conv_cramers_v": "Conv Cramer's V",
                "conv_spread_pp": "Conv Spread (pp)",
                "rev_eps2": "Revenue Eps-Sq",
                "late_eps2": "Late-Pay Eps-Sq",
            }),
            width="stretch",
            hide_index=True,
        )

        st.success(
            "Selected model: K-Prototypes (K = 7, gamma = 0.5). It achieved a mixed-data Gower silhouette of 0.1663, "
            "30-resample bootstrap stability of 0.8055 (SD 0.1169), a 29.5 pp conversion spread, a 44x revenue ratio, "
            "leakage sensitivity ARI of 0.8878 without funnel features, and post-lock answer-key ARI of 0.6361."
        )

        st.subheader("Candidate Comparison Chart")
        st.image(str(ASSETS_DIR / "candidate_model_comparison.png"), width="stretch")

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("K-Means Elbow & Silhouette Curve")
            st.image(str(ASSETS_DIR / "kmeans_elbow_silhouette.png"), width="stretch")
        with c2:
            st.subheader("All Models (K = 6 to 9) Silhouette & Balance")
            st.image(str(ASSETS_DIR / "clustering_model_comparison.png"), width="stretch")

    else:
        st.title("Winning Personas & P1 to P3 Routing Tiers")
        personas_df = load_table("personas")

        st.subheader("7 Customer Personas (K-Prototypes K = 7)")
        st.dataframe(
            personas_df[[
                "tier", "segment", "persona_name", "customers", "share_pct",
                "median_buy_budget_gbp", "median_rent_budget_pcm_gbp", "median_sessions",
                "conversion_rate_pct", "mean_revenue_gbp", "payers_n", "late_payment_rate_pct"
            ]].rename(columns={
                "tier": "Tier", "segment": "Seg", "persona_name": "Persona",
                "customers": "Customers", "share_pct": "Share %",
                "median_buy_budget_gbp": "Med Buy £", "median_rent_budget_pcm_gbp": "Med Rent £/pcm",
                "median_sessions": "Med Sessions", "conversion_rate_pct": "Conv %",
                "mean_revenue_gbp": "Mean Rev £", "payers_n": "Payers (n)", "late_payment_rate_pct": "Late Pay %"
            }),
            width="stretch",
            hide_index=True,
        )

        st.subheader("Business Outcomes by Persona & Tier")
        st.image(str(ASSETS_DIR / "outcomes_by_persona.png"), width="stretch")

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("2-D UMAP Projection (n = 20,000)")
            st.image(str(ASSETS_DIR / "umap_winning_segments.png"), width="stretch")
        with c2:
            st.subheader("Segment Profile Heatmap (Z-Scores)")
            st.image(str(ASSETS_DIR / "segment_profile_heatmap.png"), width="stretch")


if __name__ == '__main__':
    main()
