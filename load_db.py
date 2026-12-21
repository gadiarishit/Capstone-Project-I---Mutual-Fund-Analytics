from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

PROC_DIR = Path("data/processed")
DB_PATH = PROC_DIR / "bluestock_mf.db"
SCHEMA_PATH = Path("sql/schema.sql")

engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")

with engine.begin() as conn:
    conn.exec_driver_sql("PRAGMA foreign_keys = ON;")
    for stmt in SCHEMA_PATH.read_text(encoding="utf-8").split(";"):
        s = stmt.strip()
        if s and not s.upper().startswith("PRAGMA"):
            conn.exec_driver_sql(s)

csv_files = sorted(PROC_DIR.glob("*.csv"))
print(f"Found {len(csv_files)} CSVs in data/processed/")

perf_path = PROC_DIR / "scheme_performance.csv"
nav_path = PROC_DIR / "nav_history.csv"
tx_path = PROC_DIR / "investor_transactions.csv"

if perf_path.exists():
    perf_df = pd.read_csv(perf_path)
    perf_df.columns = perf_df.columns.str.strip().str.lower()
    perf_df["amfi_code"] = perf_df["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()

    dim_cols = [c for c in ["amfi_code", "scheme_name", "fund_house", "category", "plan", "risk_grade", "morningstar_rating"] if c in perf_df.columns]
    dim_fund = perf_df[dim_cols].drop_duplicates(subset=["amfi_code"])
    existing_codes = set()
    with engine.connect() as conn:
        existing_codes = {r[0] for r in conn.execute(text("SELECT amfi_code FROM dim_fund")).fetchall()}
    dim_fund = dim_fund[~dim_fund["amfi_code"].isin(existing_codes)]
    if not dim_fund.empty:
        dim_fund.to_sql("dim_fund", engine, if_exists="append", index=False)

    with engine.connect() as conn:
        fund_map = dict(conn.execute(text("SELECT amfi_code, fund_key FROM dim_fund")).fetchall())
        aum_cnt = conn.execute(text("SELECT COUNT(*) FROM fact_aum")).scalar()
        perf_cnt = conn.execute(text("SELECT COUNT(*) FROM fact_performance")).scalar()

    if "aum_crore" in perf_df.columns and aum_cnt == 0:
        fact_aum = pd.DataFrame({
            "fund_key": perf_df["amfi_code"].map(fund_map),
            "date_key": None,
            "aum_crore": pd.to_numeric(perf_df["aum_crore"], errors="coerce"),
        }).dropna(subset=["fund_key", "aum_crore"])
        fact_aum.to_sql("fact_aum", engine, if_exists="append", index=False)

    if perf_cnt == 0:
        perf_cols = [
            "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
            "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
            "max_drawdown_pct", "expense_ratio_pct", "expense_ratio_flag", "return_anomaly_flag",
        ]
        fact_perf = pd.DataFrame({"fund_key": perf_df["amfi_code"].map(fund_map), "as_of_date_key": None})
        for c in perf_cols:
            if c in perf_df.columns:
                fact_perf[c] = perf_df[c]
        fact_perf["expense_ratio_flag"] = pd.to_numeric(fact_perf.get("expense_ratio_flag", 1), errors="coerce").fillna(1).astype(int)
        fact_perf["return_anomaly_flag"] = pd.to_numeric(fact_perf.get("return_anomaly_flag", 0), errors="coerce").fillna(0).astype(int)
        fact_perf.dropna(subset=["fund_key"]).to_sql("fact_performance", engine, if_exists="append", index=False)
    print(f"CSV scheme_performance.csv: {len(perf_df)} rows")

if nav_path.exists():
    nav_df = pd.read_csv(nav_path)
    nav_df.columns = nav_df.columns.str.strip().str.lower()
    dt = pd.to_datetime(nav_df["date"], errors="coerce")
    nav_df = nav_df.loc[dt.notna()].copy()
    dt = dt.loc[dt.notna()]

    dates = pd.DataFrame({"full_date": dt.dt.strftime("%Y-%m-%d")}).drop_duplicates()
    d = pd.to_datetime(dates["full_date"])
    dates["date_key"] = d.dt.strftime("%Y%m%d").astype(int)
    dates["year"] = d.dt.year
    dates["quarter"] = d.dt.quarter
    dates["month"] = d.dt.month
    dates["month_name"] = d.dt.strftime("%B")
    dates["day_of_month"] = d.dt.day
    dates["day_of_week"] = d.dt.dayofweek
    dates["is_month_end"] = d.dt.is_month_end.astype(int)

    with engine.connect() as conn:
        existing_dates = {r[0] for r in conn.execute(text("SELECT date_key FROM dim_date")).fetchall()}
    dates = dates[~dates["date_key"].isin(existing_dates)]
    if not dates.empty:
        dates[["date_key", "full_date", "year", "quarter", "month", "month_name", "day_of_month", "day_of_week", "is_month_end"]].to_sql(
            "dim_date", engine, if_exists="append", index=False
        )

    with engine.connect() as conn:
        fund_map = dict(conn.execute(text("SELECT amfi_code, fund_key FROM dim_fund")).fetchall())
        existing_nav = set(conn.execute(text("SELECT fund_key, date_key FROM fact_nav")).fetchall())

    codes = nav_df["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    fact_nav = pd.DataFrame({
        "fund_key": codes.map(fund_map),
        "date_key": dt.dt.strftime("%Y%m%d").astype(int),
        "nav": pd.to_numeric(nav_df["nav"], errors="coerce"),
        "repurchase_price": None,
        "sale_price": None,
    }).dropna(subset=["fund_key", "nav"]).drop_duplicates(subset=["fund_key", "date_key"])
    fact_nav = fact_nav[~fact_nav.apply(lambda r: (int(r["fund_key"]), int(r["date_key"])) in existing_nav, axis=1)]
    if not fact_nav.empty:
        fact_nav.to_sql("fact_nav", engine, if_exists="append", index=False)
    print(f"CSV nav_history.csv: {len(nav_df)} rows (loaded {len(fact_nav)} new unique)")

if tx_path.exists():
    tx_df = pd.read_csv(tx_path)
    print(f"CSV investor_transactions.csv: {len(tx_df)} rows")

with engine.connect() as conn:
    for t in ["dim_fund", "dim_date", "fact_nav", "fact_transactions", "fact_performance", "fact_aum"]:
        cnt = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
        print(f"DB {t}: {cnt} rows")
