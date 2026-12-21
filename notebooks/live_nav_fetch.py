from pathlib import Path
import time
import pandas as pd
import requests

BASE_URL = "https://api.mfapi.in/mf"
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

KEY_SCHEMES = {
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip",
}


def fetch_scheme_nav(scheme_code: int, timeout: int = 15) -> tuple[pd.DataFrame, dict]:
    """Fetch NAV JSON for a single AMFI scheme code and parse historical NAV rows."""
    url = f"{BASE_URL}/{scheme_code}"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    rows = payload.get("data", [])

    df = pd.DataFrame(rows)
    df["amfi_code"] = scheme_code
    df["scheme_name_api"] = meta.get("scheme_name", "")
    df["fund_house_api"] = meta.get("fund_house", "")
    df["scheme_category_api"] = meta.get("scheme_category", "")
    df["fetched_at_utc"] = pd.Timestamp.now("UTC").isoformat()
    return df, meta


def main() -> None:
    hdfc_df, hdfc_meta = fetch_scheme_nav(125497)
    hdfc_out = RAW_DIR / "live_nav_125497_hdfc_top_100_direct.csv"
    hdfc_df.to_csv(hdfc_out, index=False)
    print(f"Saved {hdfc_out.name} ({len(hdfc_df)} rows) -> {hdfc_meta.get('scheme_name')}")

    for idx, (code, slug) in enumerate(KEY_SCHEMES.items()):
        if idx > 0 or True:
            time.sleep(0.5)
        scheme_df, scheme_meta = fetch_scheme_nav(code)
        out_path = RAW_DIR / f"live_nav_{code}_{slug}.csv"
        scheme_df.to_csv(out_path, index=False)
        print(f"Saved {out_path.name} ({len(scheme_df)} rows) -> {scheme_meta.get('scheme_name')}")


if __name__ == "__main__":
    main()