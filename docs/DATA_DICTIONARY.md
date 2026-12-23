# Data Dictionary — customers.csv (18,000 rows)

| Column | Type | Meaning |
|---|---|---|
| customer_id | text | Unique customer ID (CUST100001…) |
| signup_date | date | Date the customer subscribed |
| signup_cohort | text | Signup month, YYYY-MM (Jan 2024 – Jun 2025) |
| age | int | Customer age in years |
| gender | text | Female / Male |
| city | text | One of 12 Indian cities |
| city_tier | text | Tier 1 (Mumbai, Pune, Delhi, Bengaluru, Hyderabad, Chennai, Kolkata) or Tier 2 |
| plan_type | text | Basic / Standard / Premium |
| monthly_charge_inr | float | Monthly-equivalent subscription price in Rs |
| contract_type | text | Monthly / Quarterly / Annual |
| payment_method | text | UPI / Card / NetBanking / Wallet |
| discount_percent | int | Discount applied: 0 / 10 / 20 / 30 |
| auto_renew | int | 1 if auto-renewal is on, else 0 |
| tenure_months | int | Months subscribed until churn or Dec 2025 |
| followup_months | int | Months observable from signup to Dec 2025 (censoring window) |
| avg_monthly_usage_hours | float | Average usage hours per month |
| avg_monthly_sessions | int | Average sessions per month |
| support_tickets_last_90d | int | Support tickets in the last 90 days (fixed window for fair comparison) |
| last_active_days_ago | int | Days since last activity (early-warning signal; excluded from risk score to avoid leakage) |
| total_paid_inr | float | Lifetime revenue from the customer (charge × discount × tenure) |
| churned | int | 1 if the customer has churned by Dec 2025 |
| churn_within_6m | int | 1 if churned within 6 months of signup (main comparison metric) |
| churn_month | float | Month of subscription when churn happened (blank if active) |
| churn_date | date | Churn date (blank if active) |
| churn_risk_score | int | 0–100 points score (scored file only): contract, auto-renew, usage, support, plan, payment |
| risk_band | text | Low (<35) / Medium (35–54) / High (55–69) / Very High (70+) |
| early_warning | int | 1 if active but inactive 21+ days (scored file only) |

## Quality checks performed
- Raw file contains 25 duplicate rows and 40 missing cities (deliberate); cleaned file de-duplicates on customer_id and has 18,000 unique customers.
- No negative charges, tenure never exceeds follow-up, churn_month is present exactly when churned = 1.
- KPI reconciliation: active MRR + lost MRR and segment customer counts sum back to the full base in SQL, Python and Excel.
