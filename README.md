# LendingClub Loan Default Analysis (MySQL, Python, Power BI)

End-to-end analysis of 1.35 million finished LendingClub loans (2007-2018): data cleaning in Python, SQL analysis in MySQL, a logistic regression default model with an out-of-time test, and a three-page Power BI dashboard.

## Dashboard

| Overview | Risk by segment | Model |
|---|---|---|
| ![Overview](screenshots/overview.png) | ![Risk by segment](screenshots/risk_by_segment.png) | ![Model](screenshots/model.png) |

The Power BI file is `dashboard_loan_data.pbix` (open with Power BI Desktop on Windows).

## Data

LendingClub accepted loans, 2007 to 2018 Q4 (`accepted_2007_to_2018Q4.csv`, available on Kaggle). The raw file is not included here because of its size.

- Kept only **resolved** loans: Fully Paid, Charged Off, Default (and the "does not meet the credit policy" variants). Current and late loans are excluded because their outcome is unknown.
- **Default = Charged Off or Default.** Result: 1,348,099 loans, $19.42B funded, 19.98% default rate, 13.24% average interest rate.
- Kept 25 columns and added: `is_default`, `term_months`, `issue_year`, `fico_avg`, `dti_band`, `income_band`.

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1 | `prep_lendingclub.py` | Reads the raw CSV in 200k-row chunks, filters to resolved loans, builds features, writes `loans_clean.csv` |
| 2 | `load_mysql.sql` | Creates the `lending` database and `loans` table |
| 3 | `load_to_mysql.py` | Loads the clean CSV into MySQL in chunks |
| 4 | `queries.sql` | 13 analysis queries (aggregations, window functions `RANK` and `LAG`) plus the `loan_summary` table used by Power BI |
| 5 | `default_model.py` | Logistic regression, writes `model_metrics.csv`, `model_deciles.csv`, `model_coefficients.csv` |
| 6 | `dashboard_loan_data.pbix` | Power BI dashboard (Power Query, DAX measures) |

To reproduce: run `prep_lendingclub.py`, run `load_mysql.sql` in MySQL, then
`python3 load_to_mysql.py loans_clean.csv "mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/lending"`, then `queries.sql`, then `default_model.py`.

## Findings

**Grade is a strong separator.** Default rate rises from 6.0% (grade A) to 49.7% (grade G) while the average interest rate rises from 7.1% to 27.5%.

**Term looks like a big effect, but mostly is not.** 60-month loans default at 32.5% vs 16.0% for 36-month loans. Part of that gap is mix: 82% of grade G loans are 60-month, versus 2.7% of grade A. Within the same grade the gap shrinks (A: 5.9% vs 10.6%; G: 46.7% vs 50.3%), but 60-month loans are still riskier at every grade.

**Borrower measures all move in the expected direction.**
- FICO: 7.1% default at 780+, 10.6% at 740-779, 16.1% at 700-739.
- DTI: 14.9% for 0-10 up to 30.6% for 40+.
- Income: 23.6% under $40k down to 15.3% at $120k+.
- Purpose: small business is highest (29.9%); wedding is lowest (12.4%, only 2,350 loans). Debt consolidation is 58% of all loans at 21.2%.

## Default model

Logistic regression on **36-month loans only**, trained on 2012-2014 loans (306,462) and tested on 2015 loans (283,026). This out-of-time split mimics predicting future loans, and 36-month loans avoid the problem that most 60-month loans from later years had not finished yet.

| Model | Test AUC |
|---|---|
| FICO only | 0.602 |
| LendingClub grade only | 0.668 |
| Full model, no grade | 0.654 |
| Full model + grade | 0.684 |

- Ranking works: the highest-risk decile defaulted at 28.3% and the lowest at 4.6%.
- Largest odds ratios: small-business purpose (1.63), recent credit inquiries (1.18), DTI (1.15), loan amount (1.14).
- The model slightly **under-predicts the top decile** (25.8% predicted vs 28.3% actual) because default rates rose from the training years to 2015.

## Limitations

- **Censoring:** 2017-2018 loans were still open at the end of the data, so their default rates are understated. The year chart carries a note.
- **Survivorship in the sample:** only loans LendingClub approved are in the data; there is no information on rejected applicants.
- **Verification status:** "Not Verified" income has a lower odds ratio, which is a selection effect (LendingClub verified riskier borrowers more often), not evidence that verifying income causes defaults.
- **Modest AUC:** the model is a baseline. Without LendingClub's own grade it reaches 0.654, and adding grade gives 0.684. These are associations in historical data, not causal effects.

## Tools

Python (pandas, scikit-learn, SQLAlchemy), MySQL 8, Power BI (Power Query, DAX).
