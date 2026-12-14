"""
Clean the LendingClub *accepted* loans file into a smaller CSV for SQL + Power BI.

Usage:
    python3 prep_lendingclub.py accepted_2007_to_2018Q4.csv loans_clean.csv

What it does:
  - reads only the columns we need (the raw file is ~1.7 GB)
  - keeps resolved loans only (Fully Paid / Charged Off / Default)
  - adds: is_default (0/1), issue_year, term_months, dti_band, income_band
  - writes loans_clean.csv (about 1.3M rows, a few hundred MB)
"""
import sys
import pandas as pd

COLS = [
    "id", "loan_amnt", "term", "int_rate", "installment", "grade", "sub_grade",
    "emp_length", "home_ownership", "annual_inc", "verification_status",
    "issue_d", "loan_status", "purpose", "addr_state", "dti",
    "fico_range_low", "fico_range_high", "delinq_2yrs", "inq_last_6mths",
    "open_acc", "pub_rec", "revol_util", "total_acc", "application_type",
]

# fixed output order (matches the CREATE TABLE in load_mysql.sql)
OUT_COLS = [
    "id", "loan_amnt", "int_rate", "installment", "grade", "sub_grade",
    "emp_length", "home_ownership", "annual_inc", "verification_status",
    "loan_status", "purpose", "addr_state", "dti", "fico_range_low",
    "fico_range_high", "delinq_2yrs", "inq_last_6mths", "open_acc", "pub_rec",
    "revol_util", "total_acc", "application_type", "is_default", "term_months",
    "issue_year", "fico_avg", "dti_band", "income_band",
]

RESOLVED = {
    "Fully Paid": 0,
    "Charged Off": 1,
    "Default": 1,
    "Does not meet the credit policy. Status:Fully Paid": 0,
    "Does not meet the credit policy. Status:Charged Off": 1,
}


def main(src, dst):
    header = pd.read_csv(src, nrows=0).columns.tolist()
    missing = [c for c in COLS if c not in header]
    if missing:
        print("These expected columns are not in your file:", missing)
        print("Columns that ARE in your file:")
        print(header)
        sys.exit(1)

    chunks = []
    total = 0
    for chunk in pd.read_csv(src, usecols=COLS, dtype={"id": str}, chunksize=200_000, low_memory=False):
        total += len(chunk)
        chunk = chunk[chunk["loan_status"].isin(RESOLVED)].copy()
        chunk["is_default"] = chunk["loan_status"].map(RESOLVED)
        chunks.append(chunk)

    df = pd.concat(chunks, ignore_index=True)
    # the raw file has a few junk rows at the bottom with no id
    df = df[df["id"].notna()]

    df["term_months"] = df["term"].astype(str).str.extract(r"(\d+)").astype(float)
    df["issue_date"] = pd.to_datetime(df["issue_d"], format="%b-%Y", errors="coerce")
    df["issue_year"] = df["issue_date"].dt.year
    df["fico_avg"] = (df["fico_range_low"] + df["fico_range_high"]) / 2

    df["dti_band"] = pd.cut(
        df["dti"], bins=[-1, 10, 20, 30, 40, 1000],
        labels=["0-10", "10-20", "20-30", "30-40", "40+"],
    )
    df["income_band"] = pd.cut(
        df["annual_inc"], bins=[-1, 40_000, 60_000, 80_000, 120_000, 1e12],
        labels=["<40k", "40-60k", "60-80k", "80-120k", "120k+"],
    )

    df = df[OUT_COLS]
    df.to_csv(dst, index=False)

    print(f"Read {total:,} rows, kept {len(df):,} resolved loans -> {dst}")
    print(f"Overall default rate: {df['is_default'].mean():.1%}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
