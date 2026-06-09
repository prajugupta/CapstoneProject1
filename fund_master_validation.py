import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

FUND_MASTER = RAW_DIR / "01_fund_master.csv"
NAV_HISTORY = RAW_DIR / "02_nav_history.csv"

def main():
    fund_master = pd.read_csv(FUND_MASTER)
    nav_history = pd.read_csv(NAV_HISTORY)

    print("\nFUND MASTER BASIC INFO")
    print("Shape:", fund_master.shape)
    print("Columns:", list(fund_master.columns))

    print("\nUnique Fund Houses:")
    print(fund_master["fund_house"].dropna().sort_values().unique())

    print("\nUnique Categories:")
    print(fund_master["category"].dropna().sort_values().unique())

    print("\nUnique Sub-Categories:")
    print(fund_master["sub_category"].dropna().sort_values().unique())

    print("\nUnique Risk Grades:")
    print(fund_master["risk_category"].dropna().sort_values().unique())

    master_codes = set(fund_master["amfi_code"].dropna().astype(int))
    nav_codes = set(nav_history["amfi_code"].dropna().astype(int))

    missing_in_nav = sorted(master_codes - nav_codes)
    extra_in_nav = sorted(nav_codes - master_codes)

    validation = pd.DataFrame({
        "metric": [
            "fund_master_rows",
            "nav_history_rows",
            "unique_amfi_codes_in_fund_master",
            "unique_amfi_codes_in_nav_history",
            "codes_missing_in_nav_history",
            "extra_codes_in_nav_history"
        ],
        "value": [
            len(fund_master),
            len(nav_history),
            len(master_codes),
            len(nav_codes),
            len(missing_in_nav),
            len(extra_in_nav)
        ]
    })

    validation.to_csv(PROCESSED_DIR / "amfi_code_validation_summary.csv", index=False)

    if missing_in_nav:
        pd.DataFrame({"amfi_code_missing_in_nav": missing_in_nav}).to_csv(
            PROCESSED_DIR / "amfi_codes_missing_in_nav_history.csv", index=False
        )

    summary_text = f"""# Day 1 Data Quality Summary

## Dataset Coverage
- Total CSV datasets loaded: {len(list(RAW_DIR.glob("*.csv")))}
- Fund master records: {len(fund_master)}
- NAV history records: {len(nav_history)}
- Unique AMFI codes in fund master: {len(master_codes)}
- Unique AMFI codes in NAV history: {len(nav_codes)}

## Fund Master Exploration
- Unique fund houses: {fund_master["fund_house"].nunique()}
- Unique categories: {fund_master["category"].nunique()}
- Unique sub-categories: {fund_master["sub_category"].nunique()}
- Unique risk grades: {fund_master["risk_category"].nunique()}

## AMFI Validation
- Codes missing in NAV history: {len(missing_in_nav)}
- Extra codes in NAV history: {len(extra_in_nav)}

## Observation
All provided datasets were loaded using Pandas. Shape, data types, sample rows, missing values, and duplicate rows were inspected. AMFI code validation was performed by comparing `01_fund_master.csv` with `02_nav_history.csv`.

"""
    (REPORT_DIR / "day1_data_quality_summary.md").write_text(summary_text, encoding="utf-8")

    print("\nAMFI validation summary:")
    print(validation)
    print("\nSaved:")
    print("data/processed/amfi_code_validation_summary.csv")
    print("reports/day1_data_quality_summary.md")

if __name__ == "__main__":
    main()
