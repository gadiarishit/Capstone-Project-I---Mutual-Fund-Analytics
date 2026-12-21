from pathlib import Path
import pandas as pd
import numpy as np

RAW_DIR = Path("data/raw")
OUTPUT_FILE =Path("data/processed/scheme_performance.csv")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_DIR / "1788499985420-bb134abf-07_scheme_performance.csv")
print(f"Raw shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

df.columns = df.columns.str.strip().str.lower()

return_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
for col in return_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    
df['expense_ratio_pct'] = pd.to_numeric(df['expense_ratio_pct'],errors="coerce")
df["expense_ratio_flag"] = (
df["expense_ratio_pct"].between(0.1, 2.5, inclusive="both").fillna(False).astype(int))

bad_return = pd.Series(False, index=df.index)
for col in return_cols:
    bad_return |= df[col].isna() | (df[col] < -80) | (df[col] > 150)
df["return_anomaly_flag"] = bad_return.fillna(True).astype(int)

df.to_csv(OUTPUT_FILE, index=False)

print(f"\nSaved to {OUTPUT_FILE}")