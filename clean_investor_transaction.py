from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_FILE =Path("data/processed/investor_transaction.csv")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_DIR / "1788499980509-304c1255-08_investor_transactions.csv")
print(f"Raw shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

df.columns = df.columns.str.strip().str.lower()

print(df['transaction_type'].value_counts())

txn_map = {
    "sip": "SIP",
    "systematic investment plan": "SIP",
    "lumpsum": "Lumpsum",
    "lump sum": "Lumpsum",
    "lump-sum": "Lumpsum",
    "purchase": "Lumpsum",
    "redemption": "Redemption",
    "redeem": "Redemption",
    "withdrawal": "Redemption",
}
raw_txn = df["transaction_type"].str.lower()
df["transaction_type"] = raw_txn.map(txn_map).fillna(df["transaction_type"])
valid_txn = {"SIP", "Lumpsum", "Redemption"}

parsed_dates = pd.to_datetime(df["transaction_date"], errors="coerce", dayfirst=True)
bad_dates = int(parsed_dates.isna().sum())
print(f"\nUnparseable transaction_date rows dropped: {bad_dates}")
df = df[parsed_dates.notna()].copy()
df["transaction_date"] = parsed_dates[parsed_dates.notna()].dt.strftime("%Y-%m-%d")

df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
bad_amt = df["amount_inr"].isna() | (df["amount_inr"] <= 0)
print(f"Invalid/non-positive amount_inr rows dropped: {int(bad_amt.sum())}")
df = df[~bad_amt].copy()
df["annual_income_lakh"] = pd.to_numeric(df["annual_income_lakh"], errors="coerce")

kyc_map = {
    "verified": "Verified",
    "kyc verified": "Verified",
    "pending": "Pending",
    "rejected": "Rejected",
    "expired": "Expired",
}
raw_kyc = df["kyc_status"].str.lower()
df["kyc_status"] = raw_kyc.map(kyc_map).fillna(df["kyc_status"].str.title())

allowed_kyc = {"Verified", "Pending", "Rejected", "Expired"}
found_kyc = set(df["kyc_status"].dropna().unique())
print("\nkyc_status counts:")
print(df["kyc_status"].value_counts(dropna=False))
if found_kyc - allowed_kyc:
    print(f"WARNING - non-standard kyc_status values: {sorted(found_kyc - allowed_kyc)}")
    
df.to_csv(OUTPUT_FILE, index=False)

print(f"\nSaved cleaned file to: {OUTPUT_FILE}")
print(f"Clean shape: {df.shape}")