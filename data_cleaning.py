import pandas as pd
import numpy as np
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

RAW_FILES = {
    "fund_master": "01_fund_master.csv",
    "nav_history": "02_nav_history.csv",
    "aum_by_fund_house": "03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "category_inflows": "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance": "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings": "09_portfolio_holdings.csv",
    "benchmark_indices": "10_benchmark_indices.csv",
}


def read_csv(name: str) -> pd.DataFrame:
    path = RAW_DIR / RAW_FILES[name]
    if not path.exists():
        raise FileNotFoundError(f"Missing raw file: {path}")
    return pd.read_csv(path)


def save_clean(df: pd.DataFrame, filename: str) -> None:
    out = PROCESSED_DIR / filename
    df.to_csv(out, index=False)
    print(f"Saved {out} | rows={len(df):,}, cols={len(df.columns)}")


def clean_fund_master() -> pd.DataFrame:
    df = read_csv("fund_master")
    df = df.drop_duplicates(subset=["amfi_code"]).copy()
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce").dt.date
    for col in ["fund_house", "scheme_name", "category", "sub_category", "plan", "benchmark", "fund_manager", "risk_category", "sebi_category_code"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    for col in ["expense_ratio_pct", "exit_load_pct", "min_sip_amount", "min_lumpsum_amount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[df["amfi_code"].notna()]
    save_clean(df, "cleaned_01_fund_master.csv")
    return df


def clean_nav_history() -> pd.DataFrame:
    df = read_csv("nav_history")
    before = len(df)
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["amfi_code", "date"])
    df = df[df["nav"] > 0]
    df = df.drop_duplicates(subset=["amfi_code", "date"], keep="last")
    df = df.sort_values(["amfi_code", "date"])

    # Forward-fill missing dates for holidays/weekends within each scheme.
    filled = []
    for code, group in df.groupby("amfi_code"):
        group = group.set_index("date").sort_index()
        full_dates = pd.date_range(group.index.min(), group.index.max(), freq="D")
        group = group.reindex(full_dates)
        group.index.name = "date"
        group["amfi_code"] = code
        group["nav"] = group["nav"].ffill()
        group["is_forward_filled"] = group["nav"].isna().astype(int)
        group = group.dropna(subset=["nav"]).reset_index()
        filled.append(group)
    out = pd.concat(filled, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"]).dt.date
    out["is_forward_filled"] = out["is_forward_filled"].fillna(0).astype(int)
    save_clean(out, "cleaned_02_nav_history.csv")
    print(f"NAV rows before cleaning: {before:,}; after daily forward-fill: {len(out):,}")
    return out


def clean_aum_by_fund_house() -> pd.DataFrame:
    df = read_csv("aum_by_fund_house")
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df["fund_house"] = df["fund_house"].astype(str).str.strip()
    for col in ["aum_lakh_crore", "aum_crore", "num_schemes"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["date", "fund_house"])
    df = df[df["aum_crore"] > 0]
    df = df.drop_duplicates(subset=["date", "fund_house"])
    save_clean(df, "cleaned_03_aum_by_fund_house.csv")
    return df


def clean_monthly_sip_inflows() -> pd.DataFrame:
    df = read_csv("monthly_sip_inflows")
    df["month"] = pd.to_datetime(df["month"], errors="coerce").dt.to_period("M").astype(str)
    numeric_cols = ["sip_inflow_crore", "active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates(subset=["month"])
    save_clean(df, "cleaned_04_monthly_sip_inflows.csv")
    return df


def clean_category_inflows() -> pd.DataFrame:
    df = read_csv("category_inflows")
    df["month"] = pd.to_datetime(df["month"], errors="coerce").dt.to_period("M").astype(str)
    df["category"] = df["category"].astype(str).str.strip()
    df["net_inflow_crore"] = pd.to_numeric(df["net_inflow_crore"], errors="coerce")
    df = df.drop_duplicates(subset=["month", "category"])
    save_clean(df, "cleaned_05_category_inflows.csv")
    return df


def clean_industry_folio_count() -> pd.DataFrame:
    df = read_csv("industry_folio_count")
    df["month"] = pd.to_datetime(df["month"], errors="coerce").dt.to_period("M").astype(str)
    for col in df.columns:
        if col != "month":
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates(subset=["month"])
    save_clean(df, "cleaned_06_industry_folio_count.csv")
    return df


def clean_scheme_performance() -> pd.DataFrame:
    df = read_csv("scheme_performance")
    df = df.drop_duplicates(subset=["amfi_code"]).copy()
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    text_cols = ["scheme_name", "fund_house", "category", "plan", "risk_grade"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
    numeric_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["expense_ratio_valid"] = df["expense_ratio_pct"].between(0.1, 2.5)
    df["return_anomaly_flag"] = (
        df[["return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]].abs().gt(100).any(axis=1)
    )
    df = df[df["amfi_code"].notna()]
    save_clean(df, "cleaned_07_scheme_performance.csv")
    return df


def clean_investor_transactions() -> pd.DataFrame:
    df = read_csv("investor_transactions")
    before = len(df)
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce").dt.date
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    tx_map = {
        "sip": "SIP", "SIP": "SIP",
        "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "Lumpsum": "Lumpsum",
        "redemption": "Redemption", "redeem": "Redemption", "Redemption": "Redemption",
    }
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().map(lambda x: tx_map.get(x, x.title()))
    allowed_tx = {"SIP", "Lumpsum", "Redemption"}
    allowed_kyc = {"Verified", "Pending", "Rejected"}
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()
    df.loc[~df["kyc_status"].isin(allowed_kyc), "kyc_status"] = "Unknown"
    for col in ["state", "city", "city_tier", "age_group", "gender", "payment_mode"]:
        df[col] = df[col].astype(str).str.strip()
    df = df.dropna(subset=["transaction_date", "amfi_code", "amount_inr"])
    df = df[df["amount_inr"] > 0]
    df = df[df["transaction_type"].isin(allowed_tx)]
    df = df.drop_duplicates()
    save_clean(df, "cleaned_08_investor_transactions.csv")
    print(f"Transactions before cleaning: {before:,}; after cleaning: {len(df):,}")
    return df


def clean_portfolio_holdings() -> pd.DataFrame:
    df = read_csv("portfolio_holdings")
    df["portfolio_date"] = pd.to_datetime(df["portfolio_date"], errors="coerce").dt.date
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    for col in ["stock_symbol", "stock_name", "sector"]:
        df[col] = df[col].astype(str).str.strip()
    for col in ["weight_pct", "market_value_cr", "current_price_inr"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["amfi_code", "portfolio_date", "stock_symbol"])
    df = df[df["weight_pct"].between(0, 100)]
    df = df.drop_duplicates(subset=["amfi_code", "stock_symbol", "portfolio_date"])
    save_clean(df, "cleaned_09_portfolio_holdings.csv")
    return df


def clean_benchmark_indices() -> pd.DataFrame:
    df = read_csv("benchmark_indices")
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df["index_name"] = df["index_name"].astype(str).str.strip()
    df["close_value"] = pd.to_numeric(df["close_value"], errors="coerce")
    df = df.dropna(subset=["date", "index_name", "close_value"])
    df = df[df["close_value"] > 0]
    df = df.drop_duplicates(subset=["date", "index_name"])
    save_clean(df, "cleaned_10_benchmark_indices.csv")
    return df


def make_cleaning_summary(cleaned: dict) -> None:
    rows = []
    for name, df in cleaned.items():
        rows.append({
            "dataset": name,
            "rows": len(df),
            "columns": len(df.columns),
            "missing_values": int(df.isna().sum().sum()),
            "duplicates": int(df.duplicated().sum()),
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(PROCESSED_DIR / "day2_cleaning_summary.csv", index=False)

    md = ["# Day 2 Cleaning Summary", ""]
    md.append("| Dataset | Rows | Columns | Missing Values | Duplicates |")
    md.append("|---|---:|---:|---:|---:|")
    for _, r in summary.iterrows():
        md.append(f"| {r['dataset']} | {r['rows']} | {r['columns']} | {r['missing_values']} | {r['duplicates']} |")
    md.append("")
    md.append("## Validation Rules Applied")
    md.append("- NAV history: dates parsed, sorted by AMFI code and date, duplicates removed, NAV > 0 enforced, missing calendar dates forward-filled.")
    md.append("- Investor transactions: transaction types standardized to SIP/Lumpsum/Redemption, amount > 0 enforced, dates parsed, KYC values standardized.")
    md.append("- Scheme performance: numeric return columns validated, anomaly flags created, expense ratio range 0.1% to 2.5% checked.")
    md.append("- Other datasets: dates/months standardized, duplicates removed, numeric columns converted.")
    (REPORTS_DIR / "day2_cleaning_summary.md").write_text("\n".join(md), encoding="utf-8")
    print("Saved reports/day2_cleaning_summary.md")


if __name__ == "__main__":
    cleaned = {
        "fund_master": clean_fund_master(),
        "nav_history": clean_nav_history(),
        "aum_by_fund_house": clean_aum_by_fund_house(),
        "monthly_sip_inflows": clean_monthly_sip_inflows(),
        "category_inflows": clean_category_inflows(),
        "industry_folio_count": clean_industry_folio_count(),
        "scheme_performance": clean_scheme_performance(),
        "investor_transactions": clean_investor_transactions(),
        "portfolio_holdings": clean_portfolio_holdings(),
        "benchmark_indices": clean_benchmark_indices(),
    }
    make_cleaning_summary(cleaned)
    print("Day 2 data cleaning completed successfully.")
