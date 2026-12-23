"""
Stage 2 - Data Cleaning & Transformation.

Reads the raw historical snapshot CSV and produces:
  data/cleaned/crypto_market_clean.csv   (flat analytical table, 1 row per coin per day)
  data/cleaned/fact_crypto_market.csv    (star-schema fact table)
  data/cleaned/dim_cryptocurrency.csv    (one row per cryptocurrency, 143 rows)
  data/cleaned/dim_date.csv              (calendar table, 178 days incl. 2 missing dates)

Cleaning rules (documented in documentation/data_dictionary.md):
  1.  fetch_date -> date, last_updated -> UTC datetime (timezone removed).
  2.  No duplicate removal needed: 0 duplicates on (fetch_date, id) in raw data.
  3.  Price change %: 78 NULLs are KEPT as NULL and categorised as "No Data".
  4.  total_volume = 0 is a real zero (no trading) -> kept as 0.
  5.  high_24h / low_24h = 0 (93 rows, illiquid funds) -> treated as missing.
  6.  price_range_24h is recalculated as high - low when the range is valid.
  7.  Symbols are trimmed and upper-cased. For the 2 coins that were renamed,
      the most recent name/symbol is applied to all dates (one identity per id).
  8.  current_price outside [low, high] is kept; flagged with price_outside_range.

Run from the project root:
    python python/02_clean_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "top_100_cryptocurrency_market_historical.csv"
OUT = ROOT / "data" / "cleaned"
OUT.mkdir(parents=True, exist_ok=True)

MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def categorise_market_cap(value: float) -> str:
    if value >= 100_000_000_000:
        return "Mega Cap"
    if value >= 10_000_000_000:
        return "Large Cap"
    if value >= 1_000_000_000:
        return "Mid Cap"
    return "Small Cap"


def categorise_volatility(vol_pct) -> str:
    if pd.isna(vol_pct):
        return "Insufficient Data"
    if vol_pct < 1:
        return "Low"
    if vol_pct < 3:
        return "Moderate"
    if vol_pct < 10:
        return "High"
    return "Very High"


def categorise_price_change(value) -> str:
    if pd.isna(value):
        return "No Data"
    if value > 0:
        return "Gainer"
    if value < 0:
        return "Loser"
    return "Unchanged"


def main() -> None:
    raw = pd.read_csv(RAW)

    df = raw.copy()

    # --- 1. Dates and types -------------------------------------------------
    df["date"] = pd.to_datetime(df["fetch_date"]).dt.date
    df["last_updated_utc"] = (pd.to_datetime(df["last_updated"], utc=True)
                              .dt.tz_convert(None))
    df["date"] = pd.to_datetime(df["date"])

    # --- 2. Standardise identity ------------------------------------------
    df["crypto_id"] = df["id"].astype(str).str.strip().str.lower()
    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["name"] = df["name"].astype(str).str.strip()
    df["rank_category"] = df["rank_category"].astype(str).str.strip()

    # Apply the most recent name/symbol to every row of the same crypto id
    latest_identity = (df.sort_values("date").groupby("crypto_id")[["name", "symbol"]]
                       .last())
    df["name"] = df["crypto_id"].map(latest_identity["name"])
    df["symbol"] = df["crypto_id"].map(latest_identity["symbol"])

    # --- 3. Duplicates ------------------------------------------------------
    before = len(df)
    df = df.drop_duplicates(subset=["date", "crypto_id"], keep="last").copy()
    assert len(df) == before, "Unexpected duplicates found - check raw data"

    # --- 4. Clean numeric fields & flags -----------------------------------
    df["high_24h_usd"] = df["high_24h"].where(df["high_24h"] > 0)
    df["low_24h_usd"] = df["low_24h"].where(df["low_24h"] > 0)
    df["high_low_valid"] = df["high_24h_usd"].notna() & df["low_24h_usd"].notna() & (
        df["high_24h_usd"] >= df["low_24h_usd"]
    )
    df.loc[~df["high_low_valid"], ["high_24h_usd", "low_24h_usd"]] = np.nan

    df["price_range_24h_usd"] = df["high_24h_usd"] - df["low_24h_usd"]
    df["volatility_pct_24h"] = (df["price_range_24h_usd"] / df["low_24h_usd"]) * 100

    df["price_outside_range"] = df["high_low_valid"] & (
        (df["current_price"] < df["low_24h_usd"]) | (df["current_price"] > df["high_24h_usd"])
    )

    # Keep meaningful zeros, preserve NULL price change
    df["trading_volume_usd"] = df["total_volume"].fillna(0)
    df["price_change_pct_24h"] = df["price_change_percentage_24h"]

    # --- 5. Calendar attributes --------------------------------------------
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.month.map(lambda m: MONTH_NAMES[m - 1])
    df["quarter"] = "Q" + df["date"].dt.quarter.astype(str)
    df["day"] = df["date"].dt.day
    df["weekday"] = df["date"].dt.weekday.map(lambda d: WEEKDAY_NAMES[d])
    df["weekday_num"] = df["date"].dt.weekday + 1  # Monday = 1 ... Sunday = 7

    # --- 6. Category columns ------------------------------------------------
    df["price_change_category"] = df["price_change_pct_24h"].map(categorise_price_change)
    df["market_cap_category"] = df["market_cap"].map(categorise_market_cap)
    df["volatility_category"] = df["volatility_pct_24h"].map(categorise_volatility)

    # --- 7. Final column naming & ordering ---------------------------------
    clean = pd.DataFrame({
        "date": df["date"].dt.strftime("%Y-%m-%d"),
        "year": df["year"],
        "quarter": df["quarter"],
        "month": df["month"],
        "month_name": df["month_name"],
        "day": df["day"],
        "weekday": df["weekday"],
        "weekday_num": df["weekday_num"],
        "crypto_id": df["crypto_id"],
        "symbol": df["symbol"],
        "name": df["name"],
        "rank": df["rank"],
        "rank_category": df["rank_category"],
        "current_price_usd": df["current_price"],
        "market_cap_usd": df["market_cap"],
        "trading_volume_usd": df["trading_volume_usd"],
        "volume_market_cap_ratio": df["volume_market_cap_ratio"],
        "high_24h_usd": df["high_24h_usd"],
        "low_24h_usd": df["low_24h_usd"],
        "price_range_24h_usd": df["price_range_24h_usd"],
        "price_change_pct_24h": df["price_change_pct_24h"],
        "volatility_pct_24h": df["volatility_pct_24h"],
        "price_change_category": df["price_change_category"],
        "market_cap_category": df["market_cap_category"],
        "volatility_category": df["volatility_category"],
        "high_low_valid": df["high_low_valid"],
        "price_outside_range": df["price_outside_range"],
        "last_updated_utc": df["last_updated_utc"].dt.strftime("%Y-%m-%d %H:%M:%S"),
    }).sort_values(["date", "rank"]).reset_index(drop=True)

    # --- 8. Star schema tables ---------------------------------------------
    fact = clean[[
        "date", "crypto_id", "current_price_usd", "market_cap_usd", "trading_volume_usd",
        "high_24h_usd", "low_24h_usd", "price_range_24h_usd", "price_change_pct_24h",
        "volume_market_cap_ratio", "volatility_pct_24h", "rank", "rank_category",
        "price_change_category", "market_cap_category", "volatility_category",
        "high_low_valid", "price_outside_range", "last_updated_utc",
    ]]

    latest_rows = clean.sort_values("date").groupby("crypto_id").tail(1)
    first_seen = clean.groupby("crypto_id")["date"].min()
    days_present = clean.groupby("crypto_id")["date"].nunique()
    dim_crypto = pd.DataFrame({
        "crypto_id": latest_rows["crypto_id"].values,
        "symbol": latest_rows["symbol"].values,
        "name": latest_rows["name"].values,
        "last_seen_rank": latest_rows["rank"].values,
        "rank_category": latest_rows["rank_category"].values,
        "first_seen_date": latest_rows["crypto_id"].map(first_seen).values,
        "last_seen_date": latest_rows["date"].values,
        "days_present": latest_rows["crypto_id"].map(days_present).values,
    }).sort_values("last_seen_rank").reset_index(drop=True)

    all_dates = pd.date_range(clean["date"].min(), clean["date"].max(), freq="D")
    present = set(clean["date"])
    dim_date = pd.DataFrame({"date": all_dates})
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = "Q" + dim_date["date"].dt.quarter.astype(str)
    dim_date["month"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.month.map(lambda m: MONTH_NAMES[m - 1])
    dim_date["day"] = dim_date["date"].dt.day
    dim_date["weekday"] = dim_date["date"].dt.weekday.map(lambda d: WEEKDAY_NAMES[d])
    dim_date["weekday_num"] = dim_date["date"].dt.weekday + 1
    dim_date["is_weekend"] = dim_date["weekday_num"] >= 6
    dim_date["has_data"] = dim_date["date"].dt.strftime("%Y-%m-%d").isin(present)
    dim_date["date"] = dim_date["date"].dt.strftime("%Y-%m-%d")

    # --- 9. Save ------------------------------------------------------------
    clean.to_csv(OUT / "crypto_market_clean.csv", index=False)
    fact.to_csv(OUT / "fact_crypto_market.csv", index=False)
    dim_crypto.to_csv(OUT / "dim_cryptocurrency.csv", index=False)
    dim_date.to_csv(OUT / "dim_date.csv", index=False)

    # --- 10. Verification summary ------------------------------------------
    print("Clean flat table :", clean.shape)
    print("Fact table       :", fact.shape)
    print("Dim crypto       :", dim_crypto.shape)
    print("Dim date         :", dim_date.shape,
          "| days without data:", dim_date.loc[~dim_date["has_data"], "date"].tolist())
    print("Unique crypto ids:", clean["crypto_id"].nunique())
    print("Nulls in key measures:")
    print(clean[["current_price_usd", "market_cap_usd", "trading_volume_usd",
                 "price_change_pct_24h", "high_24h_usd", "low_24h_usd",
                 "volatility_pct_24h", "price_range_24h_usd"]].isna().sum().to_string())
    print("\nPrice change category:\n", clean["price_change_category"].value_counts().to_string())
    print("\nMarket cap category:\n", clean["market_cap_category"].value_counts().to_string())
    print("\nVolatility category:\n", clean["volatility_category"].value_counts().to_string())
    print("\nprice_outside_range flagged:", int(clean["price_outside_range"].sum()))
    print("Renamed identities:")
    print(clean.loc[clean["crypto_id"].isin(["the-open-network", "superstate-short-duration-us-government-securities-fund-ustb"]),
                    ["crypto_id", "symbol", "name"]].drop_duplicates().to_string(index=False))


if __name__ == "__main__":
    main()
