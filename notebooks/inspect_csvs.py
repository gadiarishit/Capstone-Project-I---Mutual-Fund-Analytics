from pathlib import Path
import pandas as pd

raw_dir = Path("data/raw")
csv_files = sorted(raw_dir.glob("*.csv"))

print(f"Found {len(csv_files)} CSV files in {raw_dir}\n")

for idx, file_path in enumerate(csv_files, start=1):
    print("=" * 75)
    print(f"[{idx}] FILE: {file_path.name}")
    try:
        df = pd.read_csv(file_path)
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin1")

    print(f"Shape (rows, columns): {df.shape}")
    print("\nColumns, Dtypes, and Missing Values:")
    print(pd.DataFrame({"dtype": df.dtypes, "nulls": df.isna().sum()}))
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print("\nFirst 3 rows:")
    print(df.head(3))
    
    print("\nNumeric summary (min/max/outliers):")
    print(df.describe(include="number").T[["min", "mean", "max"]])

    print("\nTop values in text columns (check casing/spaces/weird labels):")
    for col in df.select_dtypes(include="object").columns:
        print(f"--- {col} (unique: {df[col].nunique(dropna=True)}) ---")
        print(df[col].value_counts(dropna=False).head(5))