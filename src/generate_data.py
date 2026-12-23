"""
Generate the ChurnIQ simulated subscription dataset (18,000 customers).

Why simulated? Real company churn data is not public. The simulation is
documented and seeded (42) so every number in this project is reproducible,
and the same pipeline works unchanged on a real CRM export with these columns.

Method: each customer gets features at signup, then a monthly churn hazard
(logistic function of contract, auto-renew, engagement, support load,
payment method, plan and discount). We simulate month by month until the
customer churns or the observation window ends (Dec 2025). This creates
realistic censoring: recent cohorts have had less time to churn, which is
why the analysis compares churn *within 6 months* (every cohort has at
least 6 months of follow-up) instead of raw churned share.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
N = 18_000
OUT = Path(__file__).resolve().parents[1] / "data"

cities = ["Mumbai", "Pune", "Delhi", "Bengaluru", "Hyderabad", "Chennai",
          "Kolkata", "Ahmedabad", "Jaipur", "Lucknow", "Indore", "Nagpur"]
city_w = np.array([.15, .12, .14, .13, .10, .09, .07, .06, .05, .04, .03, .02])
city_w /= city_w.sum()
tier1 = {"Mumbai", "Pune", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Kolkata"}
city = rng.choice(cities, N, p=city_w)
plan = rng.choice(["Basic", "Standard", "Premium"], N, p=[.45, .35, .20])
charge = np.where(plan == "Basic", rng.integers(199, 300, N),
          np.where(plan == "Standard", rng.integers(399, 550, N),
                   rng.integers(699, 1000, N))).astype(float)
contract = rng.choice(["Monthly", "Quarterly", "Annual"], N, p=[.52, .28, .20])
payment = rng.choice(["UPI", "Card", "NetBanking", "Wallet"], N, p=[.48, .27, .15, .10])
age = np.clip(rng.normal(32, 10, N), 18, 65).round().astype(int)
gender = rng.choice(["Female", "Male"], N, p=[.46, .54])
discount = rng.choice([0, 10, 20, 30], N, p=[.55, .25, .13, .07])
auto_renew = (rng.random(N) < np.where(contract == "Annual", .82,
              np.where(contract == "Quarterly", .66, .48))).astype(int)
engagement = rng.normal(0, 1, N)
base_usage = np.where(plan == "Basic", 18, np.where(plan == "Standard", 32, 48))
usage_hours = np.clip(base_usage + engagement * 9 + rng.normal(0, 6, N), 1, 95).round(1)
sessions = np.clip(usage_hours * 1.4 + rng.normal(0, 5, N), 1, 140).round().astype(int)
support_rate = np.exp(rng.normal(-0.2, .65, N))   # expected tickets per 90 days

cohort_months = pd.period_range("2024-01", "2025-06", freq="M")
cw = np.linspace(0.75, 1.35, len(cohort_months)); cw /= cw.sum()
signup_period = cohort_months[rng.choice(len(cohort_months), N, p=cw)]
obs_end = pd.Period("2025-12", "M")
followup = np.array([(obs_end - p).n for p in signup_period])

def logit(x):
    return 1 / (1 + np.exp(-x))

hazard = (-4.30
          + np.where(contract == "Monthly", .85, np.where(contract == "Quarterly", .25, -.50))
          + np.where(plan == "Basic", .28, np.where(plan == "Premium", -.22, 0))
          + np.where(payment == "Wallet", .34, np.where(payment == "NetBanking", .16,
                     np.where(payment == "Card", -.12, 0)))
          + np.where(auto_renew == 0, .50, 0)
          - engagement * .42
          + np.clip(support_rate - .8, 0, 2.5) * .45
          - discount * .008
          + np.where(charge > 650, .12, 0))

tenure, churned, churn_month = followup.copy(), np.zeros(N, int), np.full(N, -1)
for m in range(1, 25):
    at_risk = (churned == 0) & (followup >= m)
    early = .35 if m <= 3 else (.10 if m <= 6 else 0.0)   # early-life churn is highest
    hit = at_risk & (rng.random(N) < logit(hazard + early))
    churned[hit], churn_month[hit], tenure[hit] = 1, m, m

# Tickets in the last 90 days: same exposure window for churned and active
# customers, so the comparison is not biased by tenure.
support_tickets = rng.poisson(support_rate)
last_active = np.where(churned == 1, rng.integers(30, 91, N),
              np.clip(15 - engagement * 7 + rng.normal(0, 6, N), 0, 45)).round().astype(int)
signup_date = (pd.to_datetime([str(p) + "-01" for p in signup_period])
               + pd.to_timedelta(rng.integers(0, 28, N), unit="D"))

df = pd.DataFrame({
    "customer_id": [f"CUST{100001 + i}" for i in range(N)],
    "signup_date": signup_date.strftime("%Y-%m-%d"),
    "signup_cohort": [str(p) for p in signup_period],
    "age": age, "gender": gender, "city": city,
    "city_tier": ["Tier 1" if c in tier1 else "Tier 2" for c in city],
    "plan_type": plan, "monthly_charge_inr": charge, "contract_type": contract,
    "payment_method": payment, "discount_percent": discount, "auto_renew": auto_renew,
    "tenure_months": tenure, "followup_months": followup,
    "avg_monthly_usage_hours": usage_hours, "avg_monthly_sessions": sessions,
    "support_tickets_last_90d": support_tickets, "last_active_days_ago": last_active,
    "total_paid_inr": (charge * (1 - discount / 100) * tenure).round(0),
    "churned": churned,
    "churn_within_6m": ((churned == 1) & (churn_month <= 6)).astype(int),
    "churn_month": np.where(churned == 1, churn_month, np.nan),
    "churn_date": [(signup_date[i] + pd.DateOffset(months=int(churn_month[i]))).strftime("%Y-%m-%d")
                   if churned[i] else "" for i in range(N)],
})

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    # Raw file with deliberate quality issues (25 duplicates, 40 missing cities)
    raw = df.copy()
    raw.loc[rng.choice(N, 40, replace=False), "city"] = np.nan
    raw = pd.concat([raw, raw.sample(25, random_state=7)], ignore_index=True)
    raw.to_csv(OUT / "customers_raw.csv", index=False)
    df.to_csv(OUT / "customers.csv", index=False)
    print(f"Wrote {len(df):,} customers | churned {df.churned.mean():.1%} | "
          f"churn within 6m {df.churn_within_6m.mean():.1%}")
