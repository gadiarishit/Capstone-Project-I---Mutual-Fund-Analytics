# Data Dictionary — Mutual Fund Analytics

- **Database:** `data/processed/bluestock_mf.db` (SQLite, loaded via SQLAlchemy)
- **DDL:** `sql/schema.sql`
- **Analytical Queries:** `sql/queries.sql`
- **Processed CSVs (10):** `scheme_performance.csv`, `nav_history.csv`, `investor_transaction.csv`, `dim_fund.csv`, `dim_date.csv`, `fact_nav.csv`, `fact_performance.csv`, `fact_aum.csv`, `fact_transactions.csv`, `fund_summary.csv`

---

## 1. `dim_fund` (40 rows)
Dimension table of mutual fund schemes. **PK:** `fund_key` | **Unique:** `amfi_code`.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `fund_key` | INTEGER | Surrogate primary key | Generated |
| `amfi_code` | TEXT | Unique AMFI scheme identifier | `scheme_performance.csv` |
| `scheme_name` | TEXT | Official mutual fund scheme name | `scheme_performance.csv` |
| `fund_house` | TEXT | Asset Management Company (AMC) | `scheme_performance.csv` |
| `category` | TEXT | Scheme category (e.g., Equity, Debt, Hybrid) | `scheme_performance.csv` |
| `plan` | TEXT | Plan type (Direct / Regular) | `scheme_performance.csv` |
| `risk_grade` | TEXT | Risk classification label | `scheme_performance.csv` |
| `morningstar_rating` | INTEGER | Morningstar star rating (if available) | `scheme_performance.csv` |

## 2. `dim_date` (1,608 rows)
Calendar dimension for time-series joins. **PK:** `date_key` (`YYYYMMDD`).

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `date_key` | INTEGER | Surrogate integer date key (`YYYYMMDD`) | Derived from dates |
| `full_date` | TEXT | ISO date (`YYYY-MM-DD`) | Derived from dates |
| `year` | INTEGER | Calendar year | Derived |
| `quarter` | INTEGER | Calendar quarter (1–4) | Derived |
| `month` | INTEGER | Month number (1–12) | Derived |
| `month_name` | TEXT | Full month name | Derived |
| `day_of_month` | INTEGER | Day of month (1–31) | Derived |
| `day_of_week` | INTEGER | Day of week index (0 = Monday, 6 = Sunday) | Derived |
| `is_month_end` | INTEGER | `1` if month-end date, else `0` | Derived |

## 3. `fact_nav` (64,320 rows)
Daily Net Asset Value observations. **PK:** `nav_id` | **FKs:** `fund_key` → `dim_fund`, `date_key` → `dim_date`.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `nav_id` | INTEGER | Surrogate primary key | Generated |
| `fund_key` | INTEGER | Foreign key to `dim_fund` | Mapped via `amfi_code` |
| `date_key` | INTEGER | Foreign key to `dim_date` | Mapped via date |
| `nav` | REAL | Net Asset Value per unit | `nav_history.csv` |
| `repurchase_price` | REAL | Redemption/repurchase price (nullable) | `nav_history.csv` |
| `sale_price` | REAL | Subscription/sale price (nullable) | `nav_history.csv` |

## 4. `fact_performance` (40 rows)
Scheme return, risk, and expense metrics. **PK:** `performance_id` | **FKs:** `fund_key` → `dim_fund`, `as_of_date_key` → `dim_date`.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `performance_id` | INTEGER | Surrogate primary key | Generated |
| `fund_key` | INTEGER | Foreign key to `dim_fund` | Mapped via `amfi_code` |
| `as_of_date_key` | INTEGER | Snapshot date key (nullable) | Derived |
| `return_1yr_pct` | REAL | 1-year return (%) | `scheme_performance.csv` |
| `return_3yr_pct` | REAL | 3-year annualized return (%) | `scheme_performance.csv` |
| `return_5yr_pct` | REAL | 5-year annualized return (%) | `scheme_performance.csv` |
| `benchmark_3yr_pct` | REAL | 3-year benchmark return (%) | `scheme_performance.csv` |
| `alpha` | REAL | Jensen's alpha vs benchmark | `scheme_performance.csv` |
| `beta` | REAL | Market sensitivity (beta) | `scheme_performance.csv` |
| `sharpe_ratio` | REAL | Risk-adjusted return (Sharpe ratio) | `scheme_performance.csv` |
| `sortino_ratio` | REAL | Downside risk-adjusted return (Sortino ratio) | `scheme_performance.csv` |
| `std_dev_ann_pct` | REAL | Annualized standard deviation / volatility (%) | `scheme_performance.csv` |
| `max_drawdown_pct` | REAL | Maximum peak-to-trough drawdown (%) | `scheme_performance.csv` |
| `expense_ratio_pct` | REAL | Total expense ratio (%) | `scheme_performance.csv` |
| `expense_ratio_flag` | INTEGER | Binary validation flag (`0`/`1`) | `scheme_performance.csv` |
| `return_anomaly_flag` | INTEGER | Binary anomaly flag (`0`/`1`) | `scheme_performance.csv` |

## 5. `fact_aum` (40 rows)
Assets Under Management snapshots. **PK:** `aum_id` | **FKs:** `fund_key` → `dim_fund`, `date_key` → `dim_date`.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `aum_id` | INTEGER | Surrogate primary key | Generated |
| `fund_key` | INTEGER | Foreign key to `dim_fund` | Mapped via `amfi_code` |
| `date_key` | INTEGER | Snapshot date key (nullable) | Derived |
| `aum_crore` | REAL | Assets Under Management in INR crores | `scheme_performance.csv` |

## 6. `fact_transactions` (13,048 rows)
Investor cash-flow transactions. **PK:** `transaction_id` | **FKs:** `fund_key` → `dim_fund`, `date_key` → `dim_date`.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `transaction_id` | INTEGER | Surrogate primary key | Generated |
| `fund_key` | INTEGER | Foreign key to `dim_fund` | Mapped via `amfi_code` |
| `date_key` | INTEGER | Foreign key to `dim_date` | Mapped via `transaction_date` |
| `investor_id` | TEXT | Unique investor identifier | `investor_transaction.csv` |
| `transaction_type` | TEXT | Transaction type (SIP / Lumpsum / Redemption) | `investor_transaction.csv` |
| `amount_inr` | REAL | Transaction amount in INR | `investor_transaction.csv` |
| `state` | TEXT | Investor state | `investor_transaction.csv` |
| `city` | TEXT | Investor city | `investor_transaction.csv` |
| `city_tier` | TEXT | City tier classification | `investor_transaction.csv` |
| `age_group` | TEXT | Investor age bucket | `investor_transaction.csv` |
| `gender` | TEXT | Investor gender | `investor_transaction.csv` |
| `annual_income_lakh` | REAL | Annual income in INR lakhs | `investor_transaction.csv` |
| `payment_mode` | TEXT | Payment channel used | `investor_transaction.csv` |
| `kyc_status` | TEXT | KYC verification status | `investor_transaction.csv` |

## 7. `fund_summary.csv` (40 rows — exported analytical view)
Denormalized summary joining `dim_fund`, `fact_aum`, and `fact_performance` for BI reporting.

| Column | Type | Business Definition | Source |
|---|---|---|---|
| `amfi_code` | TEXT | Unique AMFI scheme identifier | `dim_fund` |
| `scheme_name` | TEXT | Official mutual fund scheme name | `dim_fund` |
| `fund_house` | TEXT | Asset Management Company (AMC) | `dim_fund` |
| `category` | TEXT | Scheme category | `dim_fund` |
| `plan` | TEXT | Plan type (Direct / Regular) | `dim_fund` |
| `risk_grade` | TEXT | Risk classification label | `dim_fund` |
| `morningstar_rating` | INTEGER | Morningstar star rating | `dim_fund` |
| `aum_crore` | REAL | Assets Under Management in INR crores | `fact_aum` |
| `return_1yr_pct` | REAL | 1-year return (%) | `fact_performance` |
| `return_3yr_pct` | REAL | 3-year annualized return (%) | `fact_performance` |
| `return_5yr_pct` | REAL | 5-year annualized return (%) | `fact_performance` |
| `sharpe_ratio` | REAL | Risk-adjusted return (Sharpe ratio) | `fact_performance` |
| `expense_ratio_pct` | REAL | Total expense ratio (%) | `fact_performance` |
