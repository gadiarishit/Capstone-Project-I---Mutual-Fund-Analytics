-- 1. Top 5 funds by AUM
SELECT f.scheme_name, f.category, a.aum_crore
FROM fact_aum a
JOIN dim_fund f ON f.fund_key = a.fund_key
ORDER BY a.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT d.year, d.month, d.month_name, ROUND(AVG(n.nav), 2) AS avg_nav
FROM fact_nav n
JOIN dim_date d ON d.date_key = n.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 3. SIP YoY growth
WITH yearly_sip AS (
    SELECT d.year, SUM(t.amount_inr) AS sip_total
    FROM fact_transactions t
    JOIN dim_date d ON d.date_key = t.date_key
    WHERE UPPER(t.transaction_type) = 'SIP'
    GROUP BY d.year
)
SELECT year, sip_total,
       ROUND(100.0 * (sip_total - LAG(sip_total) OVER (ORDER BY year)) / NULLIF(LAG(sip_total) OVER (ORDER BY year), 0), 2) AS yoy_pct
FROM yearly_sip;

-- 4. Transactions by state
SELECT COALESCE(state, 'UNKNOWN') AS state, COUNT(*) AS txn_count, ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY COALESCE(state, 'UNKNOWN')
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense_ratio < 1%
SELECT f.scheme_name, f.plan, p.expense_ratio_pct
FROM fact_performance p
JOIN dim_fund f ON f.fund_key = p.fund_key
WHERE p.expense_ratio_pct < 1.0
ORDER BY p.expense_ratio_pct ASC;

-- 6. Average 3Y return vs benchmark by category
SELECT f.category, ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_ret, ROUND(AVG(p.benchmark_3yr_pct), 2) AS avg_bench_3yr
FROM fact_performance p
JOIN dim_fund f ON f.fund_key = p.fund_key
GROUP BY f.category;

-- 7. Top 10 funds by Sharpe ratio
SELECT f.scheme_name, p.sharpe_ratio, p.alpha
FROM fact_performance p
JOIN dim_fund f ON f.fund_key = p.fund_key
WHERE p.sharpe_ratio IS NOT NULL
ORDER BY p.sharpe_ratio DESC
LIMIT 10;

-- 8. Return anomalies flagged
SELECT f.scheme_name, p.return_1yr_pct, p.return_3yr_pct, p.return_anomaly_flag
FROM fact_performance p
JOIN dim_fund f ON f.fund_key = p.fund_key
WHERE p.return_anomaly_flag = 1;

-- 9. Transaction mix by payment mode
SELECT COALESCE(payment_mode, 'UNKNOWN') AS payment_mode, COUNT(*) AS txns, ROUND(SUM(amount_inr), 2) AS volume_inr
FROM fact_transactions
GROUP BY COALESCE(payment_mode, 'UNKNOWN')
ORDER BY volume_inr DESC;

-- 10. Month-end NAV snapshot count
SELECT d.full_date, COUNT(*) AS funds_reported
FROM fact_nav n
JOIN dim_date d ON d.date_key = n.date_key
WHERE d.is_month_end = 1
GROUP BY d.full_date
ORDER BY d.full_date DESC;
