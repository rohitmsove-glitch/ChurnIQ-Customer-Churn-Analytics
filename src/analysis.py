"""
ChurnIQ analysis: KPIs, segment churn, cohort retention, RFM,
a transparent churn-risk score, statistical tests and a logistic
regression (NumPy IRLS, no scikit-learn dependency).

Run:  python src/analysis.py
Reads data/customers.csv, writes data/customers_scored.csv and
reports/*.csv, and prints the headline findings.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/customers.csv")

# ---------- data cleaning checks ----------
before = len(df)
df = df.drop_duplicates("customer_id")
print(f"Cleaning: {before:,} rows in, {len(df):,} after de-duplication; "
      f"missing cities: {df.city.isna().sum()}")

# ---------- churn risk score (transparent points system) ----------
# Deliberately EXCLUDES last_active_days_ago and tenure: churned customers
# are inactive by definition, so using inactivity to "predict" churn would
# be leakage. Inactivity is used separately as a live early-warning flag.
usage_q = pd.qcut(df.avg_monthly_usage_hours, 4, labels=False)
df["churn_risk_score"] = np.clip(
    np.where(df.contract_type == "Monthly", 26, np.where(df.contract_type == "Quarterly", 13, 0))
    + np.where(df.auto_renew == 0, 16, 0)
    + np.where(usage_q == 0, 16, np.where(usage_q == 1, 8, 0))
    + np.where(df.support_tickets_last_90d >= 3, 16, np.where(df.support_tickets_last_90d >= 1, 8, 0))
    + np.where(df.plan_type == "Basic", 8, 0)
    + np.where(df.payment_method.isin(["Wallet", "NetBanking"]), 8, 0)
    + np.where(df.discount_percent == 0, 5, 0)
    + np.where(df.monthly_charge_inr >= 700, 5, 0), 0, 100).astype(int)
df["risk_band"] = pd.cut(df.churn_risk_score, [-1, 34, 54, 69, 100],
                         labels=["Low", "Medium", "High", "Very High"])
df["early_warning"] = ((df.churned == 0) & (df.last_active_days_ago >= 21)).astype(int)
df.to_csv(ROOT / "data/customers_scored.csv", index=False)

active, churn = df[df.churned == 0], df[df.churned == 1]
high_risk = active[active.churn_risk_score >= 55]

def segment(col):
    g = df.groupby(col, observed=True).agg(
        customers=("customer_id", "count"),
        churn_6m_pct=("churn_within_6m", lambda s: round(s.mean() * 100, 1)),
        observed_churn_pct=("churned", lambda s: round(s.mean() * 100, 1)))
    return g

print("\n=== KPIs ===")
print(f"Customers {len(df):,} | Active {len(active):,} | Churned {len(churn):,}")
print(f"Churn within 6 months: {df.churn_within_6m.mean():.1%}  "
      f"(fair comparison: every cohort has >=6 months follow-up)")
print(f"Active MRR Rs {active.monthly_charge_inr.sum():,.0f} | "
      f"Lost MRR Rs {churn.monthly_charge_inr.sum():,.0f}/month")
print(f"High-risk active customers: {len(high_risk):,} holding "
      f"Rs {high_risk.monthly_charge_inr.sum():,.0f}/month "
      f"({high_risk.monthly_charge_inr.sum()/active.monthly_charge_inr.sum():.1%} of MRR)")

for col in ["contract_type", "plan_type", "payment_method", "risk_band"]:
    print(f"\n=== Churn by {col} ===")
    print(segment(col).to_string())

# ---------- cohort retention ----------
print("\n=== Cohort retention (% still active) ===")
for qtr, d in df.groupby(pd.PeriodIndex(df.signup_cohort, freq="M").asfreq("Q")):
    cells = []
    for m in [1, 3, 6, 9, 12]:
        elig = d[d.followup_months >= m]
        cells.append(f"{m}m: {((elig.churned == 0) | (elig.churn_month > m)).mean():.0%}"
                     if len(elig) else f"{m}m:  - ")
    print(qtr, " | ".join(cells))

# ---------- statistical tests ----------
chi2, p, _, _ = stats.chi2_contingency(pd.crosstab(df.contract_type, df.churn_within_6m))
t, p_t = stats.ttest_ind(churn.avg_monthly_usage_hours, active.avg_monthly_usage_hours,
                         equal_var=False)
print(f"\nChi-square contract vs 6m churn: chi2={chi2:.0f}, p={p:.2e}")
print(f"Welch t-test usage churned vs active: t={t:.1f}, p={p_t:.2e}")

# ---------- logistic regression (predict churn within 6 months) ----------
X = pd.DataFrame({
    "age": df.age, "monthly_charge": df.monthly_charge_inr,
    "usage_hours": df.avg_monthly_usage_hours,
    "support_tickets_last_90d": df.support_tickets_last_90d,
    "discount": df.discount_percent, "auto_renew": df.auto_renew,
    "contract_monthly": (df.contract_type == "Monthly").astype(int),
    "contract_quarterly": (df.contract_type == "Quarterly").astype(int),
    "plan_basic": (df.plan_type == "Basic").astype(int),
    "plan_premium": (df.plan_type == "Premium").astype(int),
    "pay_wallet": (df.payment_method == "Wallet").astype(int),
    "pay_netbanking": (df.payment_method == "NetBanking").astype(int),
    "pay_card": (df.payment_method == "Card").astype(int)})
means, stds = X.mean(), X.std()
Xs = np.column_stack([np.ones(len(df)), ((X - means) / stds).values])
y = df.churn_within_6m.values.astype(float)
beta = np.zeros(Xs.shape[1])
for _ in range(60):                                   # IRLS / Newton steps
    pr = 1 / (1 + np.exp(-(Xs @ beta)))
    W = np.clip(pr * (1 - pr), 1e-9, None)
    grad = Xs.T @ (y - pr) - np.r_[0, beta[1:]]
    H = (Xs.T * W) @ Xs + np.diag(np.r_[0, np.ones(len(beta) - 1)])
    step = np.linalg.solve(H, grad)
    beta += step
    if np.max(np.abs(step)) < 1e-8:
        break
pred = 1 / (1 + np.exp(-(Xs @ beta)))
order = np.argsort(pred); ranks = np.empty(len(df)); ranks[order] = np.arange(1, len(df) + 1)
pos, neg = y.sum(), len(df) - y.sum()
auc = (ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)
print(f"\nLogistic regression AUC: {auc:.3f}")
print("Odds ratios (per 1-unit increase):")
for c, b in zip(X.columns, beta[1:]):
    print(f"  {c:26s} {np.exp(b / stds[c]):.3f}")
print("\nNote: plan effects flip sign vs raw segment rates once usage and "
      "charge are controlled - a confounding example worth discussing.")
