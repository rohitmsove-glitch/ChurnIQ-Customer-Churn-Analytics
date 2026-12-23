# ChurnIQ — Customer Churn & Revenue Retention Analytics

**Which customers are about to leave, how much revenue is at risk, and what should the business do first?**

An end-to-end data analytics project on 18,000 subscription customers (Jan 2024 – Dec 2025) using **Python (Pandas, NumPy, SciPy), SQL (SQLite), Streamlit, Excel and Power BI-ready DAX**.

## Headline findings

| Question | Answer |
|---|---|
| How many customers churn early? | **24.8% churn within 6 months** of signup; 6-month retention is 75.2%, 12-month retention ~62% |
| What is the biggest churn divider? | **Contract type** — Monthly 33.6% vs Quarterly 19.2% vs Annual 9.9% churn within 6 months |
| How much revenue is at risk right now? | **2,381 high-risk active customers** hold **Rs 9.03 lakh/month (18.1% of active MRR)** |
| What is a realistic save worth? | Retaining just **15%** of that high-risk MRR saves **~Rs 16.3 lakh/year** |
| Does the risk score work? | Actual 6-month churn rises from **11.4% (Low band) to 51.7% (Very High band)** — a 4.5x separation |
| Model check | Logistic regression AUC **0.718**; monthly contract = **4.16x odds** of 6-month churn vs annual |

![Churn drivers](reports/04_churn_drivers.svg)

## Key insights

1. **Contract beats everything.** Monthly-contract customers churn at 3.4x the annual rate within 6 months (33.6% vs 9.9%, chi-square p < 0.001). Moving monthly customers to longer contracts is the highest-leverage retention lever.
2. **Auto-renew is a silent saver.** Customers without auto-renew churn at 33.6% vs 18.7% with it; in the logistic model auto-renew cuts churn odds by ~44% (odds ratio 0.56).
3. **Low usage is an early warning.** The lowest usage quartile churns at 34.5% vs 16.8% for the highest. Retention falls fastest in the first 6 months (94% → 85% → 75%), so onboarding and activation in the first 90 days matter most.
4. **Support pain shows up in churn.** Customers with 3+ support tickets in 90 days churn at 31.8% vs 23.2% with none; each extra ticket raises churn odds ~15%.
5. **Payment method matters.** Wallet payers churn most (32.3%), card payers least (21.9%), UPI sits in between (24.3%) — failed-payment recovery (dunning) is a concrete fix.
6. **Geography is not the story.** City churn ranges only 22.4%–25.9%. Spending on city-specific campaigns would be chasing noise; contract and engagement are the real drivers.
7. **Champions fund the business.** 2,800 RFM "Champions" generate Rs 18.5 lakh/month of the Rs 49.9 lakh active MRR. Protecting them is cheaper than replacing them.

![Cohort retention](reports/03_cohort_retention.svg)
![Revenue at risk](reports/05_revenue_at_risk.svg)

## Retention playbook (what I would recommend)

| Priority | Action | Target segment | Success metric |
|---|---|---|---|
| 1 | Annual-plan migration offer (e.g. 2 months free), A/B tested | Monthly contract, risk score >= 55 | 90-day retention, margin per saved customer |
| 2 | Auto-renew / UPI autopay nudge at signup and renewal; payment retry flow | No auto-renew, Wallet payers | Auto-renew adoption %, failed-payment recovery % |
| 3 | First-90-days activation journey (usage milestones, week-2 check-in) | Lowest usage quartile, tenure < 3 months | % reaching usage threshold by day 30 |
| 4 | Proactive callback after 2nd support ticket in 90 days | 3+ tickets segment | Churn of contacted vs control group |
| 5 | Weekly save-list (risk >= 55, sorted by MRR) to retention team | 2,381 high-risk active customers | Save rate, Rs MRR saved |
| 6 | Do **not** run city-wise churn campaigns | — | Reallocate budget to priorities 1–4 |

## Method (and the traps I avoided)

- **Censoring:** recent cohorts have had less time to churn, so raw "churned %" unfairly favours them. All comparisons use **churn within 6 months**, because every cohort has at least 6 months of follow-up.
- **Leakage:** churned customers are inactive by definition, so `last_active_days_ago` and tenure are **excluded** from the risk score. Inactivity is used only as a live early-warning flag for active customers (2,503 currently inactive 21+ days).
- **Exposure bias:** support tickets are counted over a fixed **last-90-days** window for everyone; counting lifetime tickets would make long-tenure survivors look like the unhappy ones.
- **Confounding:** Basic plan has the highest raw churn (27.9%), but its effect flips in the logistic model once usage and charge are controlled — plan is partly a proxy for engagement.
- **Validation:** the points-based risk score is checked against actual churn by band (11.4% → 51.7%), and a logistic regression (NumPy IRLS) gives AUC 0.718 with interpretable odds ratios.

## Project structure

```
ChurnIQ-Customer-Churn-Analytics/
├── data/
│   ├── customers_raw.csv        # with deliberate duplicates / missing values
│   ├── customers.csv            # cleaned, 18,000 customers
│   ├── customers_scored.csv     # + churn risk score, band, early-warning flag
│   ├── rfm_segments.csv
│   └── churniq.db               # SQLite database
├── src/
│   ├── generate_data.py         # seeded simulation, fully reproducible
│   └── analysis.py              # KPIs, cohorts, RFM, stats tests, logistic regression
├── sql/analysis_queries.sql     # 12 business questions (CTEs, window functions, NTILE, LAG)
├── dashboard/app.py             # Streamlit dashboard with filters + save-list download
├── reports/                     # charts (SVG), segment tables, metrics.json
└── docs/
    ├── DATA_DICTIONARY.md
    ├── SIMPLE_EXPLANATION.md    # same project in simple, easy English
    ├── POWERBI_DAX.md           # DAX measures + dashboard page layout
    └── INTERVIEW_GUIDE.md       # pitch, demo flow, Q&A, resume bullets
```

## How to run

```bash
pip install -r requirements.txt
python src/generate_data.py     # rebuild the dataset (seed 42)
python src/analysis.py          # KPIs, segment churn, cohorts, model
streamlit run dashboard/app.py  # interactive dashboard
sqlite3 data/churniq.db < sql/analysis_queries.sql
```

## Data note

Real company churn data is not public, so the dataset is **simulated with documented business logic** (monthly churn hazard driven by contract, auto-renew, engagement, support load, payment method, plan and discount) and a fixed seed. Every number above is reproducible from `src/generate_data.py`, and the pipeline works unchanged on a real CRM export with the same columns. Limitations: simulated drivers are cleaner than real behaviour, usage/support are snapshot aggregates rather than event logs, and the save scenario is an estimate, not a measured campaign result.

**Author:** Rohit Madhukar Patil — MCA student, Dnyaan Prasad Global University, Pune
