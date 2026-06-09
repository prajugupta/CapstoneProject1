import requests
import pandas as pd
from pathlib import Path

PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

SINGLE_SCHEME_CODE = 125497  # HDFC Top 100 Direct

KEY_SCHEMES = {
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

def fetch_scheme_nav(amfi_code: int, display_name: str = "") -> pd.DataFrame:
    url = f"https://api.mfapi.in/mf/{amfi_code}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    payload = response.json()
    meta = payload.get("meta", {})
    nav_rows = payload.get("data", [])

    df = pd.DataFrame(nav_rows)
    if df.empty:
        raise ValueError(f"No NAV data returned for AMFI code {amfi_code}")

    df["amfi_code"] = amfi_code
    df["display_name"] = display_name
    df["scheme_name"] = meta.get("scheme_name", "")
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")
    df["scheme_type"] = meta.get("scheme_type", "")

    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    return df

def main():
    print("Fetching single scheme NAV: HDFC Top 100 Direct")
    hdfc_df = fetch_scheme_nav(SINGLE_SCHEME_CODE, "HDFC Top 100 Direct")
    hdfc_df.to_csv(PROCESSED_DIR / "mfapi_hdfc_top100_125497.csv", index=False)

    all_schemes = []
    for code, name in KEY_SCHEMES.items():
        print(f"Fetching {name}: {code}")
        try:
            all_schemes.append(fetch_scheme_nav(code, name))
        except Exception as error:
            print(f"ERROR for {name} ({code}): {error}")

    if all_schemes:
        combined_df = pd.concat(all_schemes, ignore_index=True)
        combined_df.to_csv(PROCESSED_DIR / "mfapi_5_key_schemes_nav.csv", index=False)

    print("Live NAV fetch completed.")
    print("Saved files in data/processed/")

if __name__ == "__main__":
    main()
