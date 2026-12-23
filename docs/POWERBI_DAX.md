# Power BI version — DAX measures and page layout

Import `data/customers_scored.csv` as table `customers`. Create these measures:

```dax
Total Customers = COUNTROWS(customers)

Active Customers = CALCULATE(COUNTROWS(customers), customers[churned] = 0)

Churned Customers = CALCULATE(COUNTROWS(customers), customers[churned] = 1)

Churn 6M % = DIVIDE(SUM(customers[churn_within_6m]), [Total Customers])

Observed Churn % = DIVIDE([Churned Customers], [Total Customers])

Retention 6M % = 1 - [Churn 6M %]

Active MRR = CALCULATE(SUM(customers[monthly_charge_inr]), customers[churned] = 0)

Lost MRR = CALCULATE(SUM(customers[monthly_charge_inr]), customers[churned] = 1)

ARPU Active = DIVIDE([Active MRR], [Active Customers])

High-Risk Active Customers =
CALCULATE(COUNTROWS(customers),
          customers[churned] = 0,
          customers[churn_risk_score] >= 55)

Revenue at Risk =
CALCULATE(SUM(customers[monthly_charge_inr]),
          customers[churned] = 0,
          customers[churn_risk_score] >= 55)

Revenue at Risk % of MRR = DIVIDE([Revenue at Risk], [Active MRR])

Save Scenario 15% Annual = [Revenue at Risk] * 0.15 * 12

Early Warning Customers =
CALCULATE(COUNTROWS(customers), customers[early_warning] = 1)
```

## Suggested 3-page report

**Page 1 — Executive overview:** KPI cards (Total Customers, Churn 6M %, Active MRR, Revenue at Risk, ARPU), bar chart Churn 6M % by contract_type, bar chart by risk_band. Slicers: city, plan_type, contract_type.

**Page 2 — Drivers:** Churn 6M % by auto_renew, payment_method, plan_type and support band (create a calculated column for support band); scatter of avg usage vs churn by city (bubble size = customers) to show geography is weak.

**Page 3 — Action list:** table of active customers with churn_risk_score >= 55 sorted by monthly_charge_inr descending (customer_id, city, plan, contract, charge, support tickets, last active, score) with conditional formatting on the score; card for Save Scenario 15% Annual.

Format Churn 6M % / Retention 6M % as percentages with 1 decimal, MRR measures as Rs with thousand separators. Publish the .pbix and a PDF export to GitHub next to this file.
