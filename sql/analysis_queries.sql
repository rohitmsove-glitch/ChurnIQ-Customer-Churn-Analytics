-- ChurnIQ: 12 business questions answered in SQL (SQLite)
-- Run against data/churniq.db, table: customers
-- Fair-comparison rule used throughout: churn_within_6m, because recent
-- cohorts have had less time to churn (censoring).

-- Q1. Headline KPIs
SELECT COUNT(*)                                   AS total_customers,
       SUM(churned = 0)                           AS active_customers,
       SUM(churned = 1)                           AS churned_customers,
       ROUND(AVG(churn_within_6m) * 100, 1)       AS churn_6m_pct,
       SUM(CASE WHEN churned = 0 THEN monthly_charge_inr ELSE 0 END) AS active_mrr_inr,
       SUM(CASE WHEN churned = 1 THEN monthly_charge_inr ELSE 0 END) AS lost_mrr_inr
FROM customers;

-- Q2. Churn by contract type (the biggest divider)
SELECT contract_type,
       COUNT(*)                             AS customers,
       ROUND(AVG(churn_within_6m) * 100, 1) AS churn_6m_pct,
       ROUND(AVG(churned) * 100, 1)         AS observed_churn_pct
FROM customers
GROUP BY contract_type
ORDER BY churn_6m_pct DESC;

-- Q3. Churn by plan and payment method
SELECT plan_type, payment_method, COUNT(*) AS customers,
       ROUND(AVG(churn_within_6m) * 100, 1) AS churn_6m_pct
FROM customers
GROUP BY plan_type, payment_method
ORDER BY churn_6m_pct DESC;

-- Q4. Does auto-renew protect revenue?
SELECT auto_renew, COUNT(*) AS customers,
       ROUND(AVG(churn_within_6m) * 100, 1) AS churn_6m_pct,
       SUM(CASE WHEN churned = 0 THEN monthly_charge_inr ELSE 0 END) AS active_mrr_inr
FROM customers
GROUP BY auto_renew;

-- Q5. Support load vs churn (tickets in last 90 days = equal exposure window)
SELECT CASE WHEN support_tickets_last_90d = 0 THEN '0 tickets'
            WHEN support_tickets_last_90d <= 2 THEN '1-2 tickets'
            ELSE '3+ tickets' END AS support_band,
       COUNT(*) AS customers,
       ROUND(AVG(churn_within_6m) * 100, 1) AS churn_6m_pct
FROM customers
GROUP BY support_band
ORDER BY churn_6m_pct;

-- Q6. City ranking with window function (is geography a real driver?)
WITH city_stats AS (
    SELECT city, COUNT(*) AS customers,
           ROUND(AVG(churn_within_6m) * 100, 1) AS churn_6m_pct
    FROM customers GROUP BY city
)
SELECT city, customers, churn_6m_pct,
       RANK() OVER (ORDER BY churn_6m_pct DESC) AS churn_rank,
       ROUND(churn_6m_pct - AVG(churn_6m_pct) OVER (), 1) AS vs_average_pp
FROM city_stats
ORDER BY churn_rank;

-- Q7. Cohort retention at 1 / 3 / 6 / 9 / 12 months
SELECT substr(signup_cohort, 1, 4) || 'Q' ||
       ((CAST(substr(signup_cohort, 6, 2) AS INTEGER) - 1) / 3 + 1) AS cohort_quarter,
       COUNT(*) AS customers,
       ROUND(AVG(CASE WHEN churned = 0 OR churn_month > 1  THEN 1.0 ELSE 0 END) * 100, 1) AS retention_1m,
       ROUND(AVG(CASE WHEN churned = 0 OR churn_month > 3  THEN 1.0 ELSE 0 END) * 100, 1) AS retention_3m,
       ROUND(AVG(CASE WHEN churned = 0 OR churn_month > 6  THEN 1.0 ELSE 0 END) * 100, 1) AS retention_6m
FROM customers
GROUP BY cohort_quarter
ORDER BY cohort_quarter;

-- Q8. Monthly signups and month-on-month growth (LAG)
WITH monthly AS (
    SELECT signup_cohort, COUNT(*) AS signups FROM customers GROUP BY signup_cohort
)
SELECT signup_cohort, signups,
       LAG(signups) OVER (ORDER BY signup_cohort) AS prev_month,
       ROUND((signups - LAG(signups) OVER (ORDER BY signup_cohort)) * 100.0
             / LAG(signups) OVER (ORDER BY signup_cohort), 1) AS mom_growth_pct
FROM monthly;

-- Q9. Revenue at risk: active customers with risk score >= 55
SELECT risk_band, COUNT(*) AS active_customers,
       SUM(monthly_charge_inr) AS mrr_inr,
       ROUND(SUM(monthly_charge_inr) * 100.0 /
             SUM(SUM(monthly_charge_inr)) OVER (), 1) AS pct_of_active_mrr
FROM customers
WHERE churned = 0
GROUP BY risk_band
ORDER BY mrr_inr DESC;

-- Q10. Risk-score validation: does a higher band really churn more?
SELECT risk_band, COUNT(*) AS customers,
       ROUND(AVG(churn_within_6m) * 100, 1) AS actual_churn_6m_pct
FROM customers
GROUP BY risk_band
ORDER BY actual_churn_6m_pct;

-- Q11. RFM scoring with NTILE (recency inverted: fewer inactive days = better)
WITH rfm AS (
    SELECT customer_id, churned, monthly_charge_inr, total_paid_inr,
           NTILE(5) OVER (ORDER BY last_active_days_ago ASC)  AS r_score,
           NTILE(5) OVER (ORDER BY avg_monthly_sessions ASC)  AS f_score,
           NTILE(5) OVER (ORDER BY total_paid_inr ASC)        AS m_score
    FROM customers
)
SELECT CASE WHEN churned = 1 THEN 'Lost'
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score <= 2 AND m_score >= 3 THEN 'At Risk (valuable)'
            WHEN f_score >= 4 THEN 'Loyal'
            WHEN r_score >= 4 THEN 'Recent / Promising'
            ELSE 'Needs Attention' END AS segment,
       COUNT(*) AS customers,
       SUM(CASE WHEN churned = 0 THEN monthly_charge_inr ELSE 0 END) AS active_mrr_inr
FROM rfm
GROUP BY segment
ORDER BY customers DESC;

-- Q12. Top 20 save-list: highest-value active customers to contact first
SELECT customer_id, city, plan_type, contract_type, monthly_charge_inr,
       tenure_months, support_tickets_last_90d, last_active_days_ago,
       churn_risk_score
FROM customers
WHERE churned = 0 AND churn_risk_score >= 55
ORDER BY monthly_charge_inr DESC, churn_risk_score DESC
LIMIT 20;
