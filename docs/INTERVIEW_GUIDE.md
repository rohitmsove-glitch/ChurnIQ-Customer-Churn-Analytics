# Interview Guide — ChurnIQ

Read this before adding the project to your resume. The project impresses only if you can explain it without reading. Aim: explain any number below from memory.

## 30-second pitch
"I built ChurnIQ, a customer churn and revenue-retention analysis on 18,000 subscription customers using Python, SQL and Streamlit. I found 24.8% of customers churn within 6 months, monthly-contract customers churn 3.4 times more than annual ones, and 2,381 high-risk active customers hold Rs 9 lakh a month — 18% of MRR — at risk. I built a transparent risk score that separates 11% churn in the low band from 52% in the very-high band, plus a dashboard with a save-list the retention team can act on."

## 2-minute pitch (use STAR)
- **Situation:** Subscription businesses lose revenue silently; the team needs to know who will leave and what it costs.
- **Task:** Find churn drivers, quantify revenue at risk, and produce an actionable save-list.
- **Action:** Built a reproducible pipeline — data cleaning, SQLite database, 12 SQL business queries with CTEs and window functions, Python EDA with cohort retention and RFM segmentation, chi-square and t-tests, a points-based risk score, and a logistic regression. Built a Streamlit dashboard with filters and a downloadable save-list, an Excel summary, and Power BI DAX measures.
- **Result:** Contract type is the biggest divider (33.6% vs 9.9% 6-month churn), auto-renew and usage are the next levers, geography is noise. Revenue at risk is Rs 9.03 lakh/month; saving 15% of it is worth ~Rs 16.3 lakh/year. I turned that into a 5-step retention playbook with success metrics.

## 3-minute demo flow
1. Open the Streamlit dashboard. Show KPI cards, filter to Pune + Monthly contract, watch churn jump.
2. Show cohort heatmap: "retention falls 94 → 85 → 75 in 6 months, so onboarding is where money leaks."
3. Show risk-band chart: "the score is validated — actual churn rises 11% to 52% across bands."
4. Open the save-list: "this is the deliverable a manager actually uses — who to call first, sorted by revenue."
5. If asked about SQL, open `sql/analysis_queries.sql` Q6 (RANK) or Q11 (NTILE RFM).

## Numbers to memorise
- 18,000 customers; 10,823 active; 7,177 churned; 24.8% churn within 6 months
- Monthly 33.6% / Quarterly 19.2% / Annual 9.9% (6-month churn)
- No auto-renew 33.6% vs auto-renew 18.7%
- Lowest usage quartile 34.5% vs highest 16.8%
- 3+ support tickets 31.8% vs 0 tickets 23.2%
- Wallet 32.3% vs Card 21.9% vs UPI 24.3%
- Active MRR Rs 49.9 lakh; lost MRR Rs 30.8 lakh/month; ARPU Rs 461
- High-risk active: 2,381 customers, Rs 9.03 lakh/month = 18.1% of MRR
- Risk bands actual churn: Low 11.4 / Medium 22.3 / High 35.9 / Very High 51.7
- Logistic regression AUC 0.718; monthly contract odds ratio 4.16; auto-renew 0.56
- Champions: 2,800 customers, Rs 18.5 lakh/month MRR
- City churn range only 22.4%–25.9% (geography is not a driver)

## Likely questions and strong answers
1. **Why churn within 6 months instead of overall churn?** Censoring. A customer who joined in June 2025 has had 6 months to churn; one from Jan 2024 has had 24. Comparing raw churned share punishes older cohorts. Every cohort here has at least 6 months of follow-up, so 6-month churn is a fair comparison.
2. **Is the data real?** No — real churn data is not public, so I simulated it with documented business logic and a fixed seed, which makes every number reproducible. The pipeline is identical for a real CRM export with the same columns. I would rather be honest about that than present scraped data I cannot explain.
3. **Why is inactivity not in your risk score?** Leakage. Churned customers are inactive by definition, so the score would look brilliant and be useless. Inactivity is a separate early-warning flag for active customers only.
4. **Why count support tickets over 90 days?** Exposure bias. Lifetime tickets grow with tenure, so survivors look unhappy. A fixed 90-day window compares everyone equally.
5. **How did you validate the risk score?** Against actual outcomes: 6-month churn rises monotonically 11.4% → 22.3% → 35.9% → 51.7% across bands. A logistic regression on the same features gives AUC 0.718.
6. **What does AUC 0.718 mean?** If I pick one random churner and one random non-churner, the model ranks the churner higher 71.8% of the time. 0.5 is guessing, 1.0 is perfect.
7. **Odds ratio 4.16 for monthly contract — meaning?** Holding other features constant, a monthly-contract customer's odds of churning within 6 months are about 4.2x an annual customer's. Odds are not probability, but direction and size are clear.
8. **Basic plan churns most, but your model says plan_basic odds < 1. Why?** Confounding. Basic customers use the product less; once usage and charge are controlled, plan itself adds little. Raw segment rates and model effects answer different questions.
9. **Which SQL did you use?** Aggregations, CTEs, RANK and NTILE window functions for city ranking and RFM, LAG for month-on-month signup growth, CASE for support bands and segments. 12 queries in the repo.
10. **What would you do with real data?** Event-level usage logs instead of snapshots, time-based train/test split, survival analysis (Kaplan-Meier / Cox), A/B test the annual-plan offer, and track save rate to measure real ROI instead of a scenario estimate.
11. **How is revenue at risk calculated?** Sum of monthly charges of active customers with risk score >= 55: 2,381 customers, Rs 9.03 lakh/month. The 15% save scenario is an assumption, clearly labelled, not a measured result.
12. **What is RFM here?** Recency = days since last active, Frequency = sessions per month, Monetary = lifetime paid. Champions (high R/F/M) are 2,800 customers producing Rs 18.5 lakh/month.
13. **Biggest limitation?** Simulated drivers are cleaner than real behaviour, and usage/support are aggregates, not time series. Also correlation is not causation — the playbook needs A/B tests before spending.
14. **Why Streamlit and Power BI both?** Streamlit shows Python + interactivity and a downloadable save-list; Power BI DAX shows I can deliver the same KPIs in the tool most business teams use.
15. **If the manager has budget for one action?** Annual-plan migration offer to high-risk monthly customers, A/B tested — contract is the strongest, most controllable lever.

## Resume bullets (copy these)
**ChurnIQ — Customer Churn & Revenue Retention Analytics | Python, SQL, SQLite, Streamlit, Power BI**
- Analysed 18,000 subscription customers end to end (cleaning, SQLite, 12 SQL queries with CTEs/window functions, Python EDA) and found 24.8% churn within 6 months, with monthly-contract customers churning 3.4x more than annual (33.6% vs 9.9%).
- Built cohort-retention, RFM segmentation and a validated churn risk score (actual churn 11.4% Low band to 51.7% Very High; logistic regression AUC 0.718), avoiding censoring and leakage traps.
- Quantified Rs 9.03 lakh/month revenue at risk (18.1% of MRR) across 2,381 high-risk customers and delivered a Streamlit dashboard with filters and a downloadable save-list, plus Excel summary and Power BI DAX measures.

Short 2-line version (when space is tight):
- Built end-to-end churn analytics on 18,000 customers (Python/SQL/Streamlit): cohort retention, RFM, risk scoring (AUC 0.718) and revenue-at-risk of Rs 9.03 lakh/month.
- Found contract type drives churn (33.6% monthly vs 9.9% annual in 6 months) and delivered a dashboard save-list plus a 5-step retention playbook.

## Where it fits in your resume
- Put ChurnIQ **first** for Data Analyst roles; keep E-Commerce second, Indian Restaurants third, TaskFlow for full-stack roles.
- **Remove "Market Trade Analysis Using AI"** — it is vague and weakens the section. ChurnIQ replaces it.
- Add the GitHub link only after you upload the repo and run the dashboard yourself once.

## 3-day learn-it plan (so it is genuinely yours)
- **Day 1:** Run `python src/analysis.py` and `streamlit run dashboard/app.py`. Read README + data dictionary. Change one filter and one chart title yourself.
- **Day 2:** Read the 12 SQL queries; run Q2, Q6, Q11 in SQLite and explain each line aloud. Practise the 2-minute pitch twice.
- **Day 3:** Build the Power BI page from `docs/POWERBI_DAX.md`, export PDF, upload everything to GitHub, add the link to your resume. Answer the 15 questions above without looking.

## GitHub upload checklist
1. Create repo `ChurnIQ-Customer-Churn-Analytics` (public).
2. Upload the whole project folder (data CSVs are ~2 MB each, fine for GitHub).
3. Check README renders with charts on the repo home page.
4. Pin the repo on your profile; add the link to your resume and LinkedIn.

## What NOT to claim
- Do not say the data is from a real company, or that you saved a company Rs 16 lakh — that is a scenario estimate.
- Do not claim deep ML expertise; say "logistic regression and a transparent risk score, AUC 0.718".
- Do not add it to the resume before you can answer questions 1–5 above. Interviewers respect honesty about simulated data far more than bluffing.
