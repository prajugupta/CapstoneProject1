-- DAY 2 Analytical SQL Queries

-- 1. Top 5 funds by AUM
SELECT scheme_name, fund_house, category, plan, aum_crore
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month for each fund
SELECT f.scheme_name,
       strftime('%Y-%m', n.date) AS month,
       ROUND(AVG(n.nav), 4) AS avg_monthly_nav
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
GROUP BY f.scheme_name, strftime('%Y-%m', n.date)
ORDER BY month, f.scheme_name;

-- 3. SIP YoY growth
SELECT month, sip_inflow_crore, yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;

-- 4. Transactions by state
SELECT state,
       COUNT(*) AS total_transactions,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense ratio below 1%
SELECT scheme_name, fund_house, category, plan, expense_ratio_pct
FROM fact_performance
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;

-- 6. Top 5 funds by 3-year return
SELECT scheme_name, fund_house, category, return_3yr_pct
FROM fact_performance
ORDER BY return_3yr_pct DESC
LIMIT 5;

-- 7. Risk grade distribution
SELECT risk_grade, COUNT(*) AS fund_count
FROM fact_performance
GROUP BY risk_grade
ORDER BY fund_count DESC;

-- 8. Category-wise average 3-year return and volatility
SELECT category,
       ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return_pct,
       ROUND(AVG(std_dev_ann_pct), 2) AS avg_std_dev_ann_pct
FROM fact_performance
GROUP BY category
ORDER BY avg_3yr_return_pct DESC;

-- 9. Transaction type summary
SELECT transaction_type,
       COUNT(*) AS txn_count,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr,
       ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- 10. Top sectors by portfolio market value
SELECT sector,
       ROUND(SUM(market_value_cr), 2) AS total_market_value_cr,
       ROUND(AVG(weight_pct), 2) AS avg_weight_pct
FROM portfolio_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC
LIMIT 10;
