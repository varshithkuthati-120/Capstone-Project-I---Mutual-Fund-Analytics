-- Top funds by risk-adjusted return
SELECT f.fund_name, f.asset_class, ROUND(p.sharpe_ratio, 2) AS sharpe_ratio,
       ROUND(p.cagr * 100, 2) AS cagr_pct
FROM performance_metrics p JOIN funds f USING (scheme_code)
ORDER BY p.sharpe_ratio DESC;

-- Annual cohort returns by category
SELECT f.category, c.year, ROUND(AVG(c.calendar_return) * 100, 2) AS avg_return_pct
FROM cohort_returns c JOIN funds f USING (scheme_code)
GROUP BY f.category, c.year
ORDER BY c.year, f.category;

-- Drawdown watchlist
SELECT f.fund_name, ROUND(p.max_drawdown * 100, 2) AS max_drawdown_pct,
       ROUND(p.var_95_daily * 100, 2) AS daily_var_95_pct
FROM performance_metrics p JOIN funds f USING (scheme_code)
ORDER BY p.max_drawdown ASC;
