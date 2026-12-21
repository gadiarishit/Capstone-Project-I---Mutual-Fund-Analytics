PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_fund (
    fund_key            INTEGER PRIMARY KEY,
    amfi_code           TEXT NOT NULL UNIQUE,
    scheme_name         TEXT NOT NULL,
    fund_house          TEXT,
    category            TEXT,
    plan                TEXT,
    risk_grade          TEXT,
    morningstar_rating  INTEGER
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key            INTEGER PRIMARY KEY,
    full_date           TEXT NOT NULL UNIQUE,
    year                INTEGER NOT NULL,
    quarter             INTEGER NOT NULL,
    month               INTEGER NOT NULL,
    month_name          TEXT NOT NULL,
    day_of_month        INTEGER NOT NULL,
    day_of_week         INTEGER NOT NULL,
    is_month_end        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id              INTEGER PRIMARY KEY,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    nav                 REAL NOT NULL,
    repurchase_price    REAL,
    sale_price          REAL,
    FOREIGN KEY (fund_key) REFERENCES dim_fund(fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    UNIQUE (fund_key, date_key)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id      INTEGER PRIMARY KEY,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    investor_id         TEXT NOT NULL,
    transaction_type    TEXT NOT NULL,
    amount_inr          REAL NOT NULL,
    state               TEXT,
    city                TEXT,
    city_tier           TEXT,
    age_group           TEXT,
    gender              TEXT,
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT,
    FOREIGN KEY (fund_key) REFERENCES dim_fund(fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_performance (
    performance_id      INTEGER PRIMARY KEY,
    fund_key            INTEGER NOT NULL,
    as_of_date_key      INTEGER,
    return_1yr_pct      REAL,
    return_3yr_pct      REAL,
    return_5yr_pct      REAL,
    benchmark_3yr_pct   REAL,
    alpha               REAL,
    beta                REAL,
    sharpe_ratio        REAL,
    sortino_ratio       REAL,
    std_dev_ann_pct     REAL,
    max_drawdown_pct    REAL,
    expense_ratio_pct   REAL,
    expense_ratio_flag  INTEGER NOT NULL DEFAULT 1,
    return_anomaly_flag INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (fund_key) REFERENCES dim_fund(fund_key),
    FOREIGN KEY (as_of_date_key) REFERENCES dim_date(date_key)
);

CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id              INTEGER PRIMARY KEY,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER,
    aum_crore           REAL NOT NULL,
    FOREIGN KEY (fund_key) REFERENCES dim_fund(fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);