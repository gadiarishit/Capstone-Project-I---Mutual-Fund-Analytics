from pathlib import Path
import pandas as pd
import numpy as np

root = Path(r"C://Users//Victus//OneDrive//Desktop//bfin")

nav_df = pd.read_csv(root/"data/processed/fact_nav.csv")
nav_df["date"] = pd.to_datetime(nav_df["date_key"].astype(str),format="%Y%m%d",errors="coerce")
nav_df = nav_df.sort_values(["fund_key","date"])

full_idx=pd.date_range(nav_df["date"].min(),nav_df["date"].max(),freq="D")
reindexed=[]
for fk,g in nav_df.groupby("fund_key"):
    s=(g.drop_duplicates("date").set_index("date")["nav"].reindex(full_idx).ffill())
    tmp=pd.DataFrame({
        "fund_key":fk,
        "date":full_idx,
        "nav_ffill":s.values
    })
    tmp["daily_return"]=tmp["nav_ffill"].pct_change()
    reindexed.append(tmp)
nav_full=pd.concat(reindexed,ignore_index=True)

nav_src = nav_full.copy()
sharpe_df = (
    nav_src.groupby("fund_key", as_index=False)
    .agg(sharpe_ratio=("daily_return",lambda r: (r.mean() * 252) / (r.std(ddof=1) * np.sqrt(252)),)))
sharpe_df

dim_fund=pd.read_csv(root/"data/processed/dim_fund.csv")


funds= sharpe_df.merge(dim_fund[["fund_key","scheme_name","risk_grade"]],on="fund_key",how="left")
grade_buckets={
    "low":{"low"},
    "moderate":{"moderate"},
    "high":{"high","moderately high","very high"}
}

def recommend_funds(risk_appetite:str,funds:pd.DataFrame,top_n:int=3)->pd.DataFrame:
    key=risk_appetite.strip().lower()
    grades=funds["risk_grade"].astype(str).str.strip().str.lower()
    return(
        funds.loc[grades.isin(grade_buckets[key]),funds.columns]
        .sort_values("sharpe_ratio",ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

for appetite in ["Low", "Moderate", "High"]:
    rec = recommend_funds(appetite, funds, top_n=3)
    print(f"\nTop 3 Funds: {appetite}")
    print(rec.round(3).to_string(index=False))