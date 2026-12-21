from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")


def main() -> None:
    csv_files = sorted(
        p for p in RAW_DIR.glob("*.csv") if not p.name.startswith("live_nav_")
    )
    print(f"Found {len(csv_files)} provided CSVs\n")

    dfs = {}
    for i, path in enumerate(csv_files, start=1):
        try:
            df = pd.read_csv(path)
        except UnicodeDecodeError:
            df = pd.read_csv(path, encoding="latin1")
        dfs[path.name] = df
        print(f"[{i}] {path.name} -> shape={df.shape}, nulls={df.isna().sum().sum()}, dups={df.duplicated().sum()}")
        print("Columns:", list(df.columns))
        print(df.head(2), "\n")

    fund_master = next(
        (df for df in dfs.values() if {"amfi_code", "fund_house"}.issubset(df.columns)),
        None,
    )
    if fund_master is not None:
        print("FUND MASTER")
        for col in ["fund_house", "category", "sub_category", "subcategory", "risk_grade"]:
            if col in fund_master.columns:
                print(f"\nUnique {col} ({fund_master[col].nunique(dropna=False)}):")
                print(fund_master[col].value_counts(dropna=False).head(10))

        codes = fund_master["amfi_code"].astype(str).str.strip()
        print("\nAMFI code lengths:", codes.str.len().value_counts().to_dict())
        print("All digits?:", codes.str.isdigit().all())

        nav_df = next(
            (df for df in dfs.values() if "amfi_code" in df.columns and df is not fund_master),
            None,
        )
        if nav_df is not None:
            master_set = set(fund_master["amfi_code"].dropna().astype(str).str.strip())
            nav_set = set(nav_df["amfi_code"].dropna().astype(str).str.strip())
            missing = sorted(master_set - nav_set)
            print("\nAMFI VALIDATION")
            print("Unique codes in fund_master:", len(master_set))
            print("Unique codes in nav file:", len(nav_set))
            print("In fund_master but missing in nav file:", len(missing), missing[:10])


if __name__ == "__main__":
    main()