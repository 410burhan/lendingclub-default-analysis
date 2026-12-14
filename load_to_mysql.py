"""
Load loans_clean.csv into the MySQL table lending.loans (created by load_mysql.sql).
Much faster and more reliable than the Workbench import wizard for 1.3M rows.

Install once:   pip3 install sqlalchemy pymysql
Usage:
    python3 load_to_mysql.py loans_clean.csv "mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/lending"

Replace USER and PASSWORD with your MySQL login. If your password has special
characters (@ : / #), URL-encode them (e.g. @ becomes %40).
"""
import sys
import pandas as pd
from sqlalchemy import create_engine, text


def main(csv_path, url):
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM loans"))  # start clean so re-runs don't duplicate

    loaded = 0
    for chunk in pd.read_csv(csv_path, chunksize=50_000, dtype={"id": str}):
        chunk.to_sql("loans", engine, if_exists="append", index=False,
                     method="multi", chunksize=5_000)
        loaded += len(chunk)
        print(f"loaded {loaded:,} rows", flush=True)

    with engine.connect() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM loans")).scalar()
    print(f"Done. loans table now has {n:,} rows.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
