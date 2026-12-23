"""
Stage 1 - Raw data profiling for the Cryptocurrency Market Intelligence project.

Purpose: inspect the raw dataset BEFORE cleaning so every later decision is
based on facts (coverage, missing values, duplicates, invalid values).

Run from the project root:
    python python/01_data_profiling.py > documentation/stage1_data_profile.txt
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
HIST = RAW / "top_100_cryptocurrency_market_historical.csv"
LATEST = RAW / "top_100_cryptocurrency_market_latest.csv"

NUM_COLS = [
    "rank", "current_price", "market_cap", "total_volume",
    "volume_market_cap_ratio", "high_24h", "low_24h",
    "price_range_24h", "price_change_percentage_24h",
]


def main() -> None:
    h = pd.read_csv(HIST)
    latest = pd.read_csv(LATEST)

    print("=" * 70)
    print("CRYPTO MARKET DATASET - RAW PROFILE")
    print("=" * 70)
    print(f"Historical rows x cols : {h.shape[0]} x {h.shape[1]}")
    print(f"Latest rows x cols     : {latest.shape[0]} x {latest.shape[1]}")
    print(f"Columns                : {', '.join(h.columns)}")

    h["fetch_date"] = pd.to_datetime(h["fetch_date"], errors="coerce")
    dates = pd.DatetimeIndex(sorted(h["fetch_date"].dropna().unique()))
    span = pd.date_range(dates.min(), dates.max(), freq="D")
    missing_dates = span.difference(dates)

    print("\n--- COVERAGE ---")
    print(f"Date range             : {dates.min().date()} to {dates.max().date()}")
    print(f"Unique snapshot dates  : {len(dates)}")
    print(f"Calendar days in span  : {len(span)}")
    print(f"Missing dates          : {len(missing_dates)} -> "
          f"{[str(d.date()) for d in missing_dates]}")
    print(f"Rows per date (min/max): {h.groupby('fetch_date').size().min()} / "
          f"{h.groupby('fetch_date').size().max()}")
    print(f"Unique ids             : {h['id'].nunique()}")
    print(f"Unique symbols         : {h['symbol'].nunique()}")
    print(f"Unique names           : {h['name'].nunique()}")
    print(f"Coins present all dates: {(h.groupby('id')['fetch_date'].nunique() == len(dates)).sum()}")

    print("\n--- NULLS ---")
    print(h.isna().sum().to_string())

    print("\n--- DUPLICATES ---")
    print(f"Duplicate full rows          : {int(h.duplicated().sum())}")
    print(f"Duplicate (fetch_date, id)   : {int(h.duplicated(subset=['fetch_date', 'id']).sum())}")
    print(f"Duplicate (fetch_date, symbol): {int(h.duplicated(subset=['fetch_date', 'symbol']).sum())}")

    print("\n--- NUMERIC SUMMARY ---")
    print(h[NUM_COLS].describe().T.round(4).to_string())

    print("\n--- ZEROS / NEGATIVES / RANGE CHECKS ---")
    zero_neg = pd.DataFrame({
        "zeros": (h[NUM_COLS] == 0).sum(),
        "negatives": (h[NUM_COLS] < 0).sum(),
    })
    print(zero_neg.to_string())
    print(f"high_24h < low_24h                 : {int((h['high_24h'] < h['low_24h']).sum())}")
    outside = (h["current_price"] < h["low_24h"]) | (h["current_price"] > h["high_24h"])
    print(f"current_price outside [low, high]  : {int(outside.sum())}")
    print(f"price_range_24h != high - low       : "
          f"{int(((h['price_range_24h'] - (h['high_24h'] - h['low_24h'])).abs() > 0.01).sum())}")
    calc_ratio = h["total_volume"] / h["market_cap"]
    print(f"volume_market_cap_ratio mismatch    : "
          f"{int(((calc_ratio - h['volume_market_cap_ratio']).abs() > 0.0001).sum())}")

    print("\n--- NAME / SYMBOL CONSISTENCY ---")
    multi = h.groupby("id").agg(names=("name", "nunique"), symbols=("symbol", "nunique"))
    multi = multi[(multi["names"] > 1) | (multi["symbols"] > 1)]
    if multi.empty:
        print("All ids have one name and one symbol.")
    for coin_id in multi.index:
        variants = h.loc[h["id"] == coin_id, ["symbol", "name"]].drop_duplicates()
        print(f"{coin_id}: {variants.to_dict('records')}")

    print("\n--- RANK CATEGORY ---")
    print(h["rank_category"].value_counts().to_string())
    print(f"Ranks are exactly 1..100 per date: "
          f"{bool(h.groupby('fetch_date')['rank'].apply(lambda s: sorted(s) == list(range(1, 101))).all())}")

    print("\n--- LATEST FILE vs HISTORICAL LAST SNAPSHOT ---")
    last_date = h["fetch_date"].max()
    hh = h[h["fetch_date"] == last_date]
    merged = hh.merge(latest, on="id", suffixes=("_h", "_l"))
    for col in ["current_price", "market_cap", "total_volume", "rank"]:
        print(f"  identical {col:14s}: {int((merged[col + '_h'] == merged[col + '_l']).sum())}/100")
    print(f"Latest file fetch_date: {latest['fetch_date'].unique().tolist()}")


if __name__ == "__main__":
    main()
