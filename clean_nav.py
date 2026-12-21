from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_FILE =Path("data/processed/nav_history.csv")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_DIR / "1788499983331-4389156d-02_nav_history.csv")
print(f"Raw shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

df.columns = df.columns.str.strip().str.lower()

df['date'] = pd.to_datetime(df['date'], errors="coerce")
df['nav'] = pd.to_numeric(df['nav'], errors="coerce")
df['amfi_code'] = df['amfi_code'].astype(str).str.strip()
    

bad_keys = df['date'].isna() | df['amfi_code'].isna() | df['amfi_code'] == ""
if bad_keys.any():
    print(f"Dropping {bad_keys.sum()} rows with invalid date or amfi_code")
    df = df[~bad_keys].copy()

length_before_dupl = len(df)
df = df.drop_duplicates(subset=['amfi_code', 'date'], keep="last")
print(f"Duplicates Removed! {length_before_dupl - len(df)} rows removed.")

df = df.sort_values(['amfi_code', 'date']).reset_index(drop=True)

filled_parts = []
for code, group in df.groupby('amfi_code', sort=False):
    group = group.set_index('date')
    full_range = pd.date_range(start=group.index.min(),end=group.index.max(), freq="D")
    group = group.reindex(full_range)
    group.index.name = 'date'
    group['amfi_code'] = code
    group = group.ffill()
    filled_parts.append(group.reset_index())
    
df_clean = pd.concat(filled_parts,ignore_index=True)
df_clean = df_clean.sort_values(['amfi_code','date']).reset_index(drop=True)

null_val = df_clean['nav'].isna().sum()
non_pos_val = (df_clean['nav'] <= 0).sum()
print(f"Missing NAVs after ffill: {null_val}")
print(f"Non-positive NAVs: {non_pos_val}")
df_clean = df_clean[df_clean['nav'].notna() & (df_clean['nav'] > 0)].copy()

df_clean['date'] = df_clean['date'].dt.strftime("%Y-%m-%d")
df_clean.to_csv(OUTPUT_FILE, index=False)

print(f"\nSaved cleaned file to: {OUTPUT_FILE}")
print(f"Clean shape: {df_clean.shape}")
print(f"Unique AMFI codes: {df_clean['amfi_code'].nunique()}")
print(f"Date range: {df_clean['date'].min()} to {df_clean['date'].max()}")











