# Day 2 Data Dictionary — Mutual Fund Analytics

## Source References
Raw data source folder: `data/raw/`  
Cleaned output folder: `data/processed/`  
SQLite database: `bluestock_mf.db`

## Tables

### dim_fund
Business meaning: Master mutual fund scheme details.

| Column | Type | Definition | Source |
|---|---|---|---|
| amfi_code | INTEGER | Unique AMFI scheme code | 01_fund_master.csv |
| fund_house | TEXT | Mutual fund company/AMC | 01_fund_master.csv |
| scheme_name | TEXT | Full scheme name | 01_fund_master.csv |
| category | TEXT | Broad fund category | 01_fund_master.csv |
| sub_category | TEXT | SEBI/category subtype | 01_fund_master.csv |
| plan | TEXT | Direct or Regular plan | 01_fund_master.csv |
| launch_date | TEXT | Scheme launch date | 01_fund_master.csv |
| benchmark | TEXT | Benchmark index | 01_fund_master.csv |
| expense_ratio_pct | REAL | Expense ratio percentage | 01_fund_master.csv |
| risk_category | TEXT | Risk category | 01_fund_master.csv |

### dim_date
Business meaning: Date dimension for time-based analysis.

| Column | Type | Definition | Source |
|---|---|---|---|
| date | TEXT | Calendar date | Derived |
| year | INTEGER | Year value | Derived |
| month | INTEGER | Month number | Derived |
| month_name | TEXT | Month name | Derived |
| quarter | INTEGER | Calendar quarter | Derived |
| day_of_week | TEXT | Day name | Derived |

### fact_nav
Business meaning: Daily NAV history by AMFI scheme.

| Column | Type | Definition | Source |
|---|---|---|---|
| amfi_code | INTEGER | Fund AMFI code | 02_nav_history.csv |
| date | TEXT | NAV date | 02_nav_history.csv |
| nav | REAL | Net Asset Value | 02_nav_history.csv |
| is_forward_filled | INTEGER | Flag for filled holiday/weekend value | Derived |

### fact_transactions
Business meaning: Investor transaction-level data.

| Column | Type | Definition | Source |
|---|---|---|---|
| investor_id | TEXT | Investor identifier | 08_investor_transactions.csv |
| transaction_date | TEXT | Transaction date | 08_investor_transactions.csv |
| amfi_code | INTEGER | Scheme AMFI code | 08_investor_transactions.csv |
| transaction_type | TEXT | SIP, Lumpsum, or Redemption | 08_investor_transactions.csv |
| amount_inr | REAL | Transaction amount in INR | 08_investor_transactions.csv |
| state | TEXT | Investor state | 08_investor_transactions.csv |
| city | TEXT | Investor city | 08_investor_transactions.csv |
| kyc_status | TEXT | KYC verification status | 08_investor_transactions.csv |

### fact_performance
Business meaning: Scheme-level performance and risk metrics.

| Column | Type | Definition | Source |
|---|---|---|---|
| amfi_code | INTEGER | Scheme AMFI code | 07_scheme_performance.csv |
| return_1yr_pct | REAL | 1-year return percentage | 07_scheme_performance.csv |
| return_3yr_pct | REAL | 3-year return percentage | 07_scheme_performance.csv |
| return_5yr_pct | REAL | 5-year return percentage | 07_scheme_performance.csv |
| alpha | REAL | Alpha versus benchmark | 07_scheme_performance.csv |
| beta | REAL | Beta versus benchmark | 07_scheme_performance.csv |
| sharpe_ratio | REAL | Risk-adjusted return metric | 07_scheme_performance.csv |
| std_dev_ann_pct | REAL | Annualized standard deviation | 07_scheme_performance.csv |
| max_drawdown_pct | REAL | Worst drawdown percentage | 07_scheme_performance.csv |
| aum_crore | REAL | Assets under management in crore | 07_scheme_performance.csv |
| expense_ratio_valid | INTEGER | 1 if expense ratio is between 0.1 and 2.5 | Derived |
| return_anomaly_flag | INTEGER | 1 if return magnitude appears abnormal | Derived |

### fact_aum
Business meaning: AMC/fund-house level AUM by date.

| Column | Type | Definition | Source |
|---|---|---|---|
| date | TEXT | Reporting date | 03_aum_by_fund_house.csv |
| fund_house | TEXT | AMC/fund house | 03_aum_by_fund_house.csv |
| aum_lakh_crore | REAL | AUM in lakh crore | 03_aum_by_fund_house.csv |
| aum_crore | REAL | AUM in crore | 03_aum_by_fund_house.csv |
| num_schemes | INTEGER | Number of schemes | 03_aum_by_fund_house.csv |

## Cleaning Rules
- Duplicates removed from all datasets.
- Date columns converted into standard date/month format.
- NAV values validated as greater than zero.
- Transaction amount values validated as greater than zero.
- Transaction types standardized to `SIP`, `Lumpsum`, and `Redemption`.
- Scheme returns converted to numeric.
- Expense ratio checked within the 0.1% to 2.5% range.
