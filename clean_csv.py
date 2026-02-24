import argparse
import sys
import logging

try:
    import pandas as pd
except Exception:
    print("This script requires pandas. Install with: pip install pandas")
    raise

logging.basicConfig(level=logging.INFO, format="%(message)s")

INSTITUTIONS_COLS = [
    "UNITID",
    "INSTNM",
    "CITY",
    "STABBR",
    "ZIP",
    "INSTURL",
    "CONTROL",
    "MAIN",
    "REGION",
    "ADM_RATE",
    "C150_4",
    "RET_FT4",
]

INSTITUTIONS_INT_COLS = ["UNITID", "MAIN", "REGION"]
INSTITUTIONS_FLOAT_COLS = ["ADM_RATE", "C150_4", "RET_FT4"]

INTEREST_COLS = ["UNITID", "CIPCODE", "CREDLEV", "CIPDESC", "CREDDESC"]
INTEREST_INT_COLS = ["UNITID", "CREDLEV"]


def clean_file(infile, outpath, keep_cols, int_cols=None, float_cols=None):
    logging.info(f"Reading {infile}")
    df = pd.read_csv(infile, dtype=str, low_memory=False)
    present = [c for c in keep_cols if c in df.columns]
    missing = [c for c in keep_cols if c not in df.columns]
    if missing:
        logging.warning(f"Missing columns (will be absent in output): {missing}")
    if not present:
        logging.error("None of the requested columns are present. Exiting.")
        return False
    df = df[present].copy()

    if int_cols:
        for c in int_cols:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

    if float_cols:
        for c in float_cols:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors="coerce")

    df.to_csv(outpath, index=False)
    logging.info(f"Wrote cleaned file: {outpath} (kept {len(present)} cols)")
    return True


def main():
    p = argparse.ArgumentParser(description="Clean institution and interest CSVs by keeping only specific columns")
    p.add_argument("--institution", default="institution.csv", help="Path to institution CSV")
    p.add_argument("--interest", default="interest.csv", help="Path to interest CSV")
    p.add_argument("--out-institution", default="institution_cleaned.csv", help="Output path for cleaned institution CSV")
    p.add_argument("--out-interest", default="interest_cleaned.csv", help="Output path for cleaned interest CSV")
    args = p.parse_args()

    ok1 = clean_file(args.institution, args.out_institution, INSTITUTIONS_COLS, INSTITUTIONS_INT_COLS, INSTITUTIONS_FLOAT_COLS)
    ok2 = clean_file(args.interest, args.out_interest, INTEREST_COLS, INTEREST_INT_COLS, None)

    if not ok1 or not ok2:
        logging.error("One or more files failed to process.")
        sys.exit(2)
    logging.info("Done.")


if __name__ == "__main__":
    main()
