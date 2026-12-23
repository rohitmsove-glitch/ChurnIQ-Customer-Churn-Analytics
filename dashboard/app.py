"""
ChurnIQ Streamlit dashboard.
Run from the project root:  streamlit run dashboard/app.py
"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="ChurnIQ", layout="wide")
DATA = Path(__file__).resolve().parents[1] / "data" / "customers_scored.csv"

@st.cache_data
def load():
    return pd.read_csv(DATA)

df = load()
st.title("ChurnIQ - Customer Churn & Revenue Retention Analytics")
st.caption("18,000 subscription customers | Jan 2024 - Dec 2025 | "
           "Churn compared within 6 months of signup (fair across cohorts)")

# ---- filters ----
c1, c2, c3, c4 = st.columns(4)
city = c1.multiselect("City", sorted(df.city.unique()))
plan = c2.multiselect("Plan", sorted(df.plan_type.unique()))
contract = c3.multiselect("Contract", sorted(df.contract_type.unique()))
tier = c4.multiselect("City tier", sorted(df.city_tier.unique()))
f = df.copy()
if city: f = f[f.city.isin(city)]
if plan: f = f[f.plan_type.isin(plan)]
if contract: f = f[f.contract_type.isin(contract)]
if tier: f = f[f.city_tier.isin(tier)]

active = f[f.churned == 0]
high_risk = active[active.churn_risk_score >= 55]

# ---- KPI cards ----
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers", f"{len(f):,}")
k2.metric("Churn within 6m", f"{f.churn_within_6m.mean():.1%}" if len(f) else "-")
k3.metric("Active MRR", f"Rs {active.monthly_charge_inr.sum()/1e5:.1f} lakh")
k4.metric("Revenue at risk / month", f"Rs {high_risk.monthly_charge_inr.sum()/1e5:.1f} lakh",
          f"{len(high_risk):,} high-risk customers")
k5.metric("ARPU (active)", f"Rs {active.monthly_charge_inr.mean():,.0f}" if len(active) else "-")

left, right = st.columns(2)
with left:
    g = (f.groupby("contract_type").churn_within_6m.mean().mul(100)
           .reindex(["Monthly", "Quarterly", "Annual"]).reset_index())
    st.plotly_chart(px.bar(g, x="contract_type", y="churn_within_6m",
                    title="6-month churn by contract type (%)",
                    color="contract_type",
                    color_discrete_sequence=["#D64545", "#F2A541", "#0E9594"]),
                    use_container_width=True)
with right:
    g = (f.groupby("risk_band", observed=True).churn_within_6m.mean().mul(100)
           .reindex(["Low", "Medium", "High", "Very High"]).reset_index())
    st.plotly_chart(px.bar(g, x="risk_band", y="churn_within_6m",
                    title="Risk-score validation: actual 6-month churn by band (%)"),
                    use_container_width=True)

# ---- cohort retention heatmap ----
rows = []
for qtr, d in f.groupby(pd.PeriodIndex(f.signup_cohort, freq="M").asfreq("Q")):
    row = {"cohort": str(qtr)}
    for m in [1, 3, 6, 9, 12]:
        elig = d[d.followup_months >= m]
        row[f"{m}m"] = round(((elig.churned == 0) | (elig.churn_month > m)).mean() * 100, 1) if len(elig) else None
    rows.append(row)
cohort = pd.DataFrame(rows).set_index("cohort")
st.subheader("Cohort retention (% still active)")
st.plotly_chart(px.imshow(cohort, text_auto=True, color_continuous_scale="YlGnBu",
                zmin=50, zmax=100), use_container_width=True)

# ---- save-list ----
st.subheader("Save-list: high-risk active customers (contact these first)")
save_list = (high_risk.sort_values(["monthly_charge_inr", "churn_risk_score"], ascending=False)
             [["customer_id", "city", "plan_type", "contract_type", "monthly_charge_inr",
               "tenure_months", "support_tickets_last_90d", "last_active_days_ago",
               "churn_risk_score"]].head(100))
st.dataframe(save_list, use_container_width=True)
st.download_button("Download save-list (CSV)", save_list.to_csv(index=False),
                   "churniq_save_list.csv", "text/csv")
st.caption("Risk score uses contract, auto-renew, usage, support load, plan and "
           "payment method. Inactivity is a separate early-warning flag, not part "
           "of the score, to avoid leakage.")
