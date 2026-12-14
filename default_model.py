"""
Default-risk model for LendingClub loans.

Usage:
    python3 default_model.py loans_clean.csv

Design (so the evaluation is honest):
  - Only 36-month loans. A 36-month loan issued by Dec 2015 is finished by the end
    of the data (Dec 2018), so every loan in the test set has a real outcome.
    (60-month and 2016+ loans are still open in the data, which biases them.)
  - Train on loans issued 2012-2014, test on loans issued in 2015 (out-of-time test).
  - Compare three models: FICO only, LendingClub grade only, full model.

Outputs (written next to the CSV):
  model_metrics.csv      AUC for each model
  model_deciles.csv      default rate by predicted-risk decile (full model)
  model_coefficients.csv odds ratios for the full model
"""
import sys
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["loan_amnt", "annual_inc", "dti", "fico_avg", "revol_util", "inq_last_6mths",
       "delinq_2yrs", "open_acc", "pub_rec", "total_acc", "emp_years"]
CAT = ["home_ownership", "verification_status", "purpose"]


def emp_years(s):
    s = s.astype(str)
    out = s.str.extract(r"(\d+)")[0].astype(float)
    out[s.str.contains("<")] = 0.0
    out[s.str.lower().isin(["nan", "none"])] = np.nan
    return out


def make_pipeline(num, cat):
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler())]), num),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore"))]), cat),
    ])
    return Pipeline([("pre", pre), ("lr", LogisticRegression(max_iter=1000))])


def main(path):
    df = pd.read_csv(path, dtype={"id": str})
    df = df[(df["term_months"] == 36) & df["issue_year"].between(2012, 2015)].copy()
    df["emp_years"] = emp_years(df["emp_length"])
    df["annual_inc"] = df["annual_inc"].clip(upper=df["annual_inc"].quantile(0.99))
    df["dti"] = df["dti"].clip(upper=60)

    train = df[df["issue_year"] <= 2014]
    test = df[df["issue_year"] == 2015]
    print(f"train: {len(train):,} loans (2012-2014)   test: {len(test):,} loans (2015)")
    print(f"default rate  train {train['is_default'].mean():.1%}   test {test['is_default'].mean():.1%}")

    specs = {
        "FICO only": (["fico_avg"], []),
        "LendingClub grade only": ([], ["grade"]),
        "Full model (no grade)": (NUM, CAT),
        "Full model + grade": (NUM, CAT + ["grade"]),
    }
    rows, fitted = [], {}
    for name, (num, cat) in specs.items():
        m = make_pipeline(num, cat).fit(train[num + cat], train["is_default"])
        p = m.predict_proba(test[num + cat])[:, 1]
        auc = roc_auc_score(test["is_default"], p)
        rows.append({"model": name, "test_auc": round(auc, 4)})
        fitted[name] = (m, num, cat, p)
        print(f"{name:26s} AUC = {auc:.3f}")
    pd.DataFrame(rows).to_csv("model_metrics.csv", index=False)

    # deciles for the full model without grade (independent of LendingClub's own grading)
    m, num, cat, p = fitted["Full model (no grade)"]
    t = test[["is_default"]].copy()
    t["pred"] = p
    t["decile"] = pd.qcut(t["pred"].rank(method="first"), 10, labels=range(1, 11))
    dec = t.groupby("decile", observed=True).agg(
        loans=("is_default", "size"),
        avg_predicted=("pred", "mean"),
        actual_default_rate=("is_default", "mean")).round(4).reset_index()
    dec.to_csv("model_deciles.csv", index=False)
    print("\nDefault rate by predicted-risk decile (1 = lowest risk, 10 = highest):")
    print(dec.to_string(index=False))

    lr = m.named_steps["lr"]
    names = m.named_steps["pre"].get_feature_names_out()
    coef = pd.DataFrame({"feature": names, "odds_ratio": np.exp(lr.coef_[0]).round(3)})
    coef = coef.sort_values("odds_ratio", ascending=False)
    coef.to_csv("model_coefficients.csv", index=False)
    print("\nTop 5 risk-increasing / top 5 risk-reducing features (odds ratio per 1 std for numeric):")
    print(pd.concat([coef.head(5), coef.tail(5)]).to_string(index=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
