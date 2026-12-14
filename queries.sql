-- LendingClub default analysis 
-- is_default: 1 = Charged Off / Default, 0 = Fully Paid. Only finished loans are included.

USE lending;

-- 0. Sanity check: row count and overall default rate
SELECT COUNT(*) AS loans,
       ROUND(100 * AVG(is_default), 2) AS default_rate_pct,
       ROUND(AVG(int_rate), 2)         AS avg_int_rate,
       ROUND(SUM(loan_amnt) / 1e9, 2)  AS total_funded_billions
FROM loans;

-- 1. Default rate by grade (A = safest, G = riskiest)
SELECT grade,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct,
       ROUND(AVG(int_rate), 2)           AS avg_int_rate
FROM loans
GROUP BY grade
ORDER BY grade;

-- 2. Default rate by loan term
SELECT term_months,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY term_months
ORDER BY term_months;

-- 3. Default rate by loan purpose
SELECT purpose,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY purpose
ORDER BY default_rate_pct DESC;

-- 4. Default rate by state (states with at least 5,000 loans), ranked
SELECT addr_state,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct,
       RANK() OVER (ORDER BY AVG(is_default) DESC) AS risk_rank
FROM loans
GROUP BY addr_state
HAVING COUNT(*) >= 5000
ORDER BY risk_rank;

-- 5. Trend: default rate and volume by issue year, with year-over-year change
SELECT issue_year,
       loans,
       default_rate_pct,
       ROUND(default_rate_pct - LAG(default_rate_pct) OVER (ORDER BY issue_year), 2) AS yoy_change_pts
FROM (
    SELECT issue_year,
           COUNT(*)                        AS loans,
           ROUND(100 * AVG(is_default), 2) AS default_rate_pct
    FROM loans
    GROUP BY issue_year
) t
ORDER BY issue_year;

-- 6. Default rate by income band
SELECT income_band,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY income_band
ORDER BY default_rate_pct DESC;

-- 7. Default rate by debt-to-income band
SELECT dti_band,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY dti_band
ORDER BY dti_band;

-- 8. Default rate by FICO band
SELECT CASE
           WHEN fico_avg < 660 THEN '1) under 660'
           WHEN fico_avg < 700 THEN '2) 660-699'
           WHEN fico_avg < 740 THEN '3) 700-739'
           WHEN fico_avg < 780 THEN '4) 740-779'
           ELSE '5) 780+'
       END AS fico_band,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
WHERE fico_avg IS NOT NULL
GROUP BY fico_band
ORDER BY fico_band;

-- 9. Grade x term: where is risk concentrated?
SELECT grade, term_months,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY grade, term_months
ORDER BY grade, term_months;

-- 10. Does income verification matter?
SELECT verification_status,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY verification_status
ORDER BY default_rate_pct DESC;

-- 11. Home ownership
SELECT home_ownership,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
WHERE home_ownership IN ('RENT', 'OWN', 'MORTGAGE')
GROUP BY home_ownership
ORDER BY default_rate_pct DESC;

-- 12. Highest-risk segments: grade + purpose combinations with at least 2,000 loans
SELECT grade, purpose,
       COUNT(*)                          AS loans,
       ROUND(100 * AVG(is_default), 2)   AS default_rate_pct
FROM loans
GROUP BY grade, purpose
HAVING COUNT(*) >= 2000
ORDER BY default_rate_pct DESC
LIMIT 15;

-- 13. One flat summary table for Power BI (
DROP TABLE IF EXISTS loan_summary;
CREATE TABLE loan_summary AS
SELECT issue_year, grade, term_months, purpose, addr_state,
       income_band, dti_band, verification_status, home_ownership,
       COUNT(*)           AS loans,
       SUM(is_default)    AS defaults,
       SUM(loan_amnt)     AS total_funded,
       AVG(int_rate)      AS avg_int_rate,
       AVG(fico_avg)      AS avg_fico
FROM loans
GROUP BY issue_year, grade, term_months, purpose, addr_state,
         income_band, dti_band, verification_status, home_ownership;


SELECT * FROM lending.loan_summary;
