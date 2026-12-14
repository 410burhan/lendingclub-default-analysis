# LendingClub Loan Default Analysis: One-Page Summary

**Burhan Awan** | github.com/410burhan | Tools: MySQL, Python (pandas, scikit-learn), Power BI

## Goal
Find which loan and borrower characteristics are associated with default, and test how well they predict it on future loans.

## What I did
- Cleaned the raw LendingClub accepted-loans file down to **1,348,099 resolved loans** (2007-2018) with chunked pandas processing.
- Loaded them into **MySQL** and wrote 13 queries using aggregations and window functions (RANK, LAG).
- Built a **logistic regression** with an out-of-time test (train 2012-2014, test 2015, 36-month loans).
- Built a **3-page Power BI dashboard**: Overview, Risk by segment, Model (DAX measures, slicers, matrix, map).

## Key results
- Overall default rate **19.98%**; **$19.42B** funded; average interest rate 13.24%.
- Default rate rises from **6.0% (grade A) to 49.7% (grade G)**; interest rates rise from 7.1% to 27.5%.
- 60-month loans default at 32.5% vs 16.0% for 36-month, but much of that gap is mix (82% of grade G loans are 60-month vs 2.7% of grade A).
- Higher DTI, lower FICO and lower income all go with higher default. Small-business loans are the riskiest purpose (29.9%).
- Model AUC on 2015 loans: **0.654 without LendingClub's grade, 0.684 with it** (grade alone: 0.668). Highest-risk decile defaulted at **28.3%** vs **4.6%** for the lowest.

## Caveats
- 2017-2018 default rates are understated because many loans were still open.
- The model slightly under-predicts the riskiest decile because default rates drifted upward after the training years.
- Only approved loans are in the data; results are associations, not causal effects.

## Resume bullets
- Cleaned and loaded 1.35M resolved LendingClub loans (2007-2018) into MySQL; used SQL aggregations and window functions to compare default rates by grade (6.0% to 49.7%), term, FICO, income, DTI, and purpose.
- Built a logistic regression default model with an out-of-time test (train 2012-2014, test 2015): AUC 0.65 without LendingClub's grade and 0.68 with it; the riskiest decile defaulted at 28.3% vs 4.6% for the lowest.
- Designed a 3-page Power BI dashboard (Power Query, DAX measures, slicers, matrix, state map) showing default and interest rates by grade, term, borrower segment, and model performance.
