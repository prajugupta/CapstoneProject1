import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
REPORT_DIR = Path("reports")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

def inspect_csv(file_path: Path) -> dict:
    df = pd.read_csv(file_path)

    print("\n" + "=" * 80)
    print(f"FILE: {file_path.name}")
    print("=" * 80)
    print("Shape:", df.shape)
    print("\nDtypes:")
    print(df.dtypes)
    print("\nHead:")
    print(df.head())
    print("\nMissing values:")
    print(df.isna().sum())
    print("\nDuplicate rows:", df.duplicated().sum())

    # Save raw copy as processed copy for Day 1
    df.to_csv(PROCESSED_DIR / file_path.name, index=False)

    return {
        "file_name": file_path.name,
        "rows": df.shape[0],
        "columns": df.shape[1],
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "column_names": ", ".join(df.columns.astype(str).tolist())
    }

def main():
    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError("No CSV files found in data/raw. Put all provided datasets inside data/raw first.")

    summaries = []
    for file_path in csv_files:
        try:
            summaries.append(inspect_csv(file_path))
        except Exception as error:
            print(f"ERROR while reading {file_path.name}: {error}")
            summaries.append({
                "file_name": file_path.name,
                "rows": None,
                "columns": None,
                "missing_values": None,
                "duplicate_rows": None,
                "column_names": f"ERROR: {error}"
            })

    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(PROCESSED_DIR / "day1_ingestion_summary.csv", index=False)

    print("\nDay 1 ingestion completed.")
    print("Saved summary: data/processed/day1_ingestion_summary.csv")

if __name__ == "__main__":
    main()
