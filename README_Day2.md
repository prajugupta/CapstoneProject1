# Day 2 — Data Cleaning + SQL Database Design

## Deliverables
- 10 cleaned CSV files in `data/processed/`
- `bluestock_mf.db`
- `sql/schema.sql`
- `sql/queries.sql`
- `data_dictionary.md`
- `reports/day2_cleaning_summary.md`

## How to Run
```powershell
python data_cleaning.py
python load_sqlite.py
```

## Validation
Check outputs:
```powershell
dir data\processed
dir reports
dir sql
```

Expected database:
```text
bluestock_mf.db
```

## Git Commit
```powershell
git add .
git commit -m "Day 2: Cleaned data + SQLite DB loaded"
git push
```
