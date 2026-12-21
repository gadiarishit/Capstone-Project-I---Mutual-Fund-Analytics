import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("data/processed/mutual_fund_analytics.db")
SCHEMA_PATH = Path("schema.sql")
PERF_CSV = Path("data/processed/scheme_performance.csv")
NAV_CSV = Path("data/processed/nav_history.csv")

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")
conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

perf_df = pd.read_csv(PERF_CSV) if PERF_CSV.exists() else pd.DataFrame()
nav_df = pd.read_csv(NAV_CSV) if NAV_CSV.exists() else pd.DataFrame()

if not perf_df.empty:
    perf_df.columns = perf_df.columns.str.strip().str.lower()
    perf_df["amfi_code"] = perf_df["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()

    dim_cols = [c for c in ["amfi_code", "scheme_name", "fund_house", "category", "plan", "risk_grade", "morningstar_rating"] if c in perf_df.columns]
    dim_fund = perf_df[dim_cols].drop_duplicates(subset=["amfi_code"]).copy()
    existing_codes = {r[0] for r in conn.execute("SELECT amfi_code FROM dim_fund").fetchall()}
    dim_fund = dim_fund[~dim_fund["amfi_code"].isin(existing_codes)]
    if not dim_fund.empty:
        dim_fund.to_sql("dim_fund", conn, if_exists="append", index=False)

    fund_map = dict(conn.execute("SELECT amfi_code, fund_key FROM dim_fund").fetchall())

    if "aum_crore" in perf_df.columns and conn.execute("SELECT COUNT(*) FROM fact_aum").fetchone()[0] == 0:
        fact_aum = pd.DataFrame({
            "fund_key": perf_df["amfi_code"].map(fund_map),
            "date_key": None,
            "aum_crore": pd.to_numeric(perf_df["aum_crore"], errors="coerce"),
        }).dropna(subset=["fund_key", "aum_crore"])
        fact_aum.to_sql("fact_aum", conn, if_exists="append", index=False)

    if conn.execute("SELECT COUNT(*) FROM fact_performance").fetchone()[0] == 0:
        perf_cols = [
            "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
            "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
            "max_drawdown_pct", "expense_ratio_pct", "expense_ratio_flag", "return_anomaly_flag",
        ]
        fact_perf = pd.DataFrame({"fund_key": perf_df["amfi_code"].map(fund_map), "as_of_date_key": None})
        for col in perf_cols:
            if col in perf_df.columns:
                fact_perf[col] = perf_df[col]
        fact_perf["expense_ratio_flag"] = pd.to_numeric(fact_perf.get("expense_ratio_flag", 1), errors="coerce").fillna(1).astype(int)
        fact_perf["return_anomaly_flag"] = pd.to_numeric(fact_perf.get("return_anomaly_flag", 0), errors="coerce").fillna(0).astype(int)
        fact_perf = fact_perf.dropna(subset=["fund_key"])
        fact_perf.to_sql("fact_performance", conn, if_exists="append", index=False)

if not nav_df.empty:
    nav_df.columns = nav_df.columns.str.strip().str.lower()
    dt = pd.to_datetime(nav_df["date"], errors="coerce")
    valid = dt.notna()
    nav_df = nav_df.loc[valid].copy()
    dt = dt.loc[valid]

    dates = pd.DataFrame({"full_date": dt.dt.strftime("%Y-%m-%d")}).drop_duplicates()
    d_parsed = pd.to_datetime(dates["full_date"])
    dates["date_key"] = d_parsed.dt.strftime("%Y%m%d").astype(int)
    dates["year"] = d_parsed.dt.year
    dates["quarter"] = d_parsed.dt.quarter
    dates["month"] = d_parsed.dt.month
    dates["month_name"] = d_parsed.dt.strftime("%B")
    dates["day_of_month"] = d_parsed.dt.day
    dates["day_of_week"] = d_parsed.dt.dayofweek
    dates["is_month_end"] = d_parsed.dt.is_month_end.astype(int)

    existing_dates = {r[0] for r in conn.execute("SELECT date_key FROM dim_date").fetchall()}
    dates = dates[~dates["date_key"].isin(existing_dates)]
    if not dates.empty:
        dates[["date_key", "full_date", "year", "quarter", "month", "month_name", "day_of_month", "day_of_week", "is_month_end"]].to_sql(
            "dim_date", conn, if_exists="append", index=False
        )

    fund_map = dict(conn.execute("SELECT amfi_code, fund_key FROM dim_fund").fetchall())
    nav_codes = nav_df["amfi_code"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()

    fact_nav = pd.DataFrame({
        "fund_key": nav_codes.map(fund_map),
        "date_key": dt.dt.strftime("%Y%m%d").astype(int),
        "nav": pd.to_numeric(nav_df["nav"], errors="coerce"),
        "repurchase_price": None,
        "sale_price": None,
    }).dropna(subset=["fund_key", "nav"]).drop_duplicates(subset=["fund_key", "date_key"])

    existing_nav = set(conn.execute("SELECT fund_key, date_key FROM fact_nav").fetchall())
    fact_nav = fact_nav[~fact_nav.apply(lambda r: (int(r["fund_key"]), int(r["date_key"])) in existing_nav, axis=1)]
    if not fact_nav.empty:
        fact_nav.to_sql("fact_nav", conn, if_exists="append", index=False)

conn.commit()
for t in ["dim_date", "dim_fund", "fact_aum", "fact_nav", "fact_performance", "fact_transactions"]:
    cnt = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"{t}: {cnt} rows")
conn.close()
