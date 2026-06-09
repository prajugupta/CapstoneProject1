# Day 1 Data Quality Summary

## Dataset Coverage
- Total CSV datasets loaded: 10
- Fund master records: 40
- NAV history records: 46000
- Unique AMFI codes in fund master: 40
- Unique AMFI codes in NAV history: 40

## Fund Master Exploration
- Unique fund houses: 10
- Unique categories: 2
- Unique sub-categories: 12
- Unique risk grades: 5

## AMFI Validation
- Codes missing in NAV history: 0
- Extra codes in NAV history: 0

## Observation
All provided datasets were loaded using Pandas. Shape, data types, sample rows, missing values, and duplicate rows were inspected. AMFI code validation was performed by comparing `01_fund_master.csv` with `02_nav_history.csv`.

