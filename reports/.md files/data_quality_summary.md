# Data Quality Summary

## 1. Provided CSV Datasets (10 files in `data/raw/`)
- All 10 CSV files loaded cleanly with **0 duplicate rows** in every file.
- `04_monthly_sip_inflows.csv` (48 rows, 6 columns) has **12 missing values** in `yoy_growth_pct`.
- All other 9 datasets have **0 missing values**.

## 2. Fund Master & AMFI Code Validation
- **Fund Houses:** 10 unique fund houses across 40 schemes.
- **Categories:** 2 unique categories (`Equity`: 34, `Debt`: 6) and 12 unique sub-categories (led by `Large Cap`: 14, `Mid Cap`: 7, `Small Cap`: 6).
- **AMFI Code Structure:** All 40 codes are 6-digit numeric identifiers.
- **Cross-file Validation:** 40/40 unique AMFI codes in `fund_master` exist in `nav_history` (0 missing).

## 3. Live NAV API Pull (`mfapi.in`)
- Successfully fetched and saved raw CSVs for `125497` and the 5 key scheme codes (`119551`, `120503`, `118632`, `119092`, `120841`).
- **Note / Anomaly:** Several scheme codes returned different scheme names from `mfapi.in` than the labels listed in the task brief (only `118632` matched Nippon India Large Cap Fund).