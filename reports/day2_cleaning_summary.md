# Day 2 Cleaning Summary

| Dataset | Rows | Columns | Missing Values | Duplicates |
|---|---:|---:|---:|---:|
| fund_master | 40 | 15 | 0 | 0 |
| nav_history | 64320 | 4 | 0 | 0 |
| aum_by_fund_house | 90 | 5 | 0 | 0 |
| monthly_sip_inflows | 48 | 6 | 12 | 0 |
| category_inflows | 144 | 3 | 0 | 0 |
| industry_folio_count | 21 | 6 | 0 | 0 |
| scheme_performance | 40 | 21 | 0 | 0 |
| investor_transactions | 32778 | 13 | 0 | 0 |
| portfolio_holdings | 322 | 8 | 0 | 0 |
| benchmark_indices | 8050 | 3 | 0 | 0 |

## Validation Rules Applied
- NAV history: dates parsed, sorted by AMFI code and date, duplicates removed, NAV > 0 enforced, missing calendar dates forward-filled.
- Investor transactions: transaction types standardized to SIP/Lumpsum/Redemption, amount > 0 enforced, dates parsed, KYC values standardized.
- Scheme performance: numeric return columns validated, anomaly flags created, expense ratio range 0.1% to 2.5% checked.
- Other datasets: dates/months standardized, duplicates removed, numeric columns converted.