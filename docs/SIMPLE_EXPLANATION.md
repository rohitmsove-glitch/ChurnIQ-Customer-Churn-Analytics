# ChurnIQ — Simple Explanation

## What is this project in one line?
I studied 18,000 customers of a subscription company (like Netflix or Jio) to find **who will leave the company, why they will leave, and how much money the company will lose**.

## First, understand 4 easy words
- **Churn** = a customer stops using the service and leaves. Example: a person cancels Netflix.
- **MRR** = money the company gets every month from all customers.
- **Risk score** = a number from 0 to 100. High number = high chance the customer will leave.
- **Cohort** = a group of customers who joined in the same time, for example January to March 2024.

## What problem did I solve?
Every month, some customers leave. When they leave, the company loses money.
The company wants to know 3 things:
1. Which customers may leave soon?
2. Why do customers leave?
3. How much money is in danger?

My project answers all 3 questions.

## What data did I use?
- 18,000 customers from 12 Indian cities like Pune, Mumbai, Delhi and Bengaluru.
- For every customer I had: city, plan (Basic / Standard / Premium), monthly price, contract type (Monthly / Quarterly / Annual), payment method (UPI / Card / Wallet), how much they use the service, how many support complaints they made, and whether they left or not.
- This is practice data made by me, because real company data is not available to the public. I have clearly written this in the project. The same work can be done on real company data.

## What work did I do? (step by step)
1. **Cleaned the data** in Python — removed duplicate customers and fixed missing values.
2. **Saved the data** in a database (SQLite).
3. **Wrote 12 SQL queries** to answer business questions, for example: "Which contract type loses the most customers?"
4. **Made charts** in Python to see the patterns clearly.
5. **Gave every customer a risk score** from 0 to 100, based on contract type, auto-renew, usage, complaints, plan and payment method.
6. **Checked my risk score** — did high-score customers really leave more? Yes.
7. **Built a dashboard** in Streamlit. In the dashboard you can select a city or plan and see the results. You can also download a list of customers who may leave soon.
8. **Wrote suggestions** for the company, and made an Excel file and Power BI formulas also.

Tools used: **Python, SQL, SQLite, Streamlit, Excel, Power BI**.

## What did I find? (main results)
1. **Many customers leave early.** Out of every 100 customers, about 25 leave in the first 6 months.
2. **Monthly plan customers leave the most.** About 34 out of 100 monthly-plan customers leave in 6 months. Only about 10 out of 100 annual-plan customers leave. So annual plan is much better for the company.
3. **Auto-renew helps a lot.** Auto-renew means money is cut automatically every month. Customers without auto-renew leave more (34 out of 100) than customers with auto-renew (19 out of 100).
4. **Customers who use the service less, leave more.** Low-usage customers: 35 out of 100 leave. High-usage customers: only 17 out of 100 leave.
5. **More complaints = more leaving.** Customers with 3 or more complaints: 32 out of 100 leave. Customers with no complaints: 23 out of 100 leave.
6. **Wallet payment customers leave more** (32 out of 100) than card payment customers (22 out of 100).
7. **City does not matter much.** All cities are almost the same. So the company should not waste money on city-wise offers.
8. **Money in danger:** 2,381 customers may leave soon. They give the company ₹9.03 lakh every month. If the company saves only 15% of them, it can save about **₹16.3 lakh in one year**.
9. **My risk score works.** In the low-risk group, only 11 out of 100 customers left. In the very-high-risk group, 52 out of 100 left. So the score correctly finds the dangerous customers.

## What should the company do? (my suggestions)
1. Give monthly-plan customers a good offer to shift to the annual plan.
2. Ask every customer to turn on auto-renew / UPI autopay.
3. Help new customers in the first 3 months, so they start using the service more.
4. Call customers who complain again and again, and solve their problem fast.
5. Every week, contact the high-risk customers from my list first, because they give more money.
6. Do not spend money on city-wise offers, because city is not the problem.

## How to explain this project in the interview (simple lines)
"In this project, I studied 18,000 customers of a subscription company. My goal was to find which customers will leave and how much money the company can lose. I cleaned the data in Python, wrote SQL queries, and made charts. I found that monthly-plan customers leave much more than annual-plan customers — 34% compared to 10% in 6 months. I also made a risk score for every customer and a dashboard with a list of customers who may leave soon. About ₹9 lakh per month is in danger, and saving only 15% of these customers can save ₹16 lakh in a year."

## If the interviewer asks difficult questions
- **"Is this real data?"** — "No, sir/madam. Real company data is not public, so I made practice data with proper business logic. The same steps will work on real data."
- **"Why did you check only 6 months?"** — "Old customers had more time to leave. New customers had less time. So comparing total leaving is not fair. Every customer had at least 6 months, so 6-month comparison is fair."
- **"How do you know your risk score is correct?"** — "I checked it with real results. Low-risk customers left only 11%, and very-high-risk customers left 52%. So the score works."
- **"What is AUC 0.718?"** — "It is a score for my model. 0.5 means guessing, 1.0 means perfect. My model is 0.718, which is good."
- **"What is the biggest lesson?"** — "Keeping an old customer is cheaper than finding a new customer. Small things like annual plan and auto-renew save a lot of money."
