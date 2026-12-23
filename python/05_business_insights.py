"""
Stage 4 - Compute verified business insights from the cleaned dataset.

Reads : data/cleaned/crypto_market_clean.csv
Writes: documentation/insights_calculations.txt

Every number used in documentation/insights_and_findings.md and the README
comes from this script - no hand-typed or invented figures.

Run from the project root:
    python python/05_business_insights.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned" / "crypto_market_clean.csv"
OUT = ROOT / "documentation" / "insights_calculations.txt"

lines: list[str] = []


def p(text: str = "") -> None:
    lines.append(text)
    print(text)


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["date"])
    first_date, last_date = df["date"].min(), df["date"].max()
    last = df[df["date"] == last_date].copy()
    first = df[df["date"] == first_date].copy()

    p("=" * 72)
    p("BUSINESS INSIGHT CALCULATIONS (all values computed from cleaned data)")
    p("=" * 72)

    p("\n[1] DATASET COVERAGE")
    p(f"rows={len(df)} dates={df['date'].nunique()} coins={df['crypto_id'].nunique()} "
      f"range={first_date.date()}..{last_date.date()}")
    p(f"coins present on all dates={(df.groupby('crypto_id')['date'].nunique() == df['date'].nunique()).sum()}")
    p(f"coins that left before last date={(df.groupby('crypto_id')['date'].max() < last_date).sum()}")
    p(f"missing dates={[str(d.date()) for d in pd.date_range(first_date, last_date).difference(df['date'].unique())]}")

    p("\n[2] LATEST SNAPSHOT TOTALS (2026-10-15)")
    p(f"coins={len(last)} total_mcap_usd={last['market_cap_usd'].sum():,.0f} "
      f"total_volume_usd={last['trading_volume_usd'].sum():,.0f}")
    p(f"avg_change_pct={last['price_change_pct_24h'].mean():.3f} "
      f"median_change_pct={last['price_change_pct_24h'].median():.3f}")
    p(f"gainers={(last['price_change_pct_24h'] > 0).sum()} losers={(last['price_change_pct_24h'] < 0).sum()} "
      f"unchanged={(last['price_change_pct_24h'] == 0).sum()} nodata={last['price_change_pct_24h'].isna().sum()}")
    p(f"highest_price={last.loc[last['current_price_usd'].idxmax(), 'symbol']} "
      f"{last['current_price_usd'].max():,.2f} | lowest_price={last.loc[last['current_price_usd'].idxmin(), 'symbol']} "
      f"{last['current_price_usd'].min():.3e}")
    best = last.loc[last["price_change_pct_24h"].idxmax()]
    worst = last.loc[last["price_change_pct_24h"].idxmin()]
    p(f"best_performer={best['symbol']} {best['price_change_pct_24h']:.2f}% | "
      f"worst_performer={worst['symbol']} {worst['price_change_pct_24h']:.2f}%")

    p("\n[3] MARKET DOMINANCE / CONCENTRATION (latest)")
    last_sorted = last.sort_values("market_cap_usd", ascending=False).reset_index(drop=True)
    total = last_sorted["market_cap_usd"].sum()
    last_sorted["share"] = last_sorted["market_cap_usd"] / total * 100
    last_sorted["cum_share"] = last_sorted["share"].cumsum()
    for i in range(5):
        r = last_sorted.iloc[i]
        p(f"  #{i+1} {r['symbol']:10s} mcap_bn={r['market_cap_usd']/1e9:,.2f} share={r['share']:.2f}% cum={r['cum_share']:.2f}%")
    p(f"top10 share={last_sorted['share'].head(10).sum():.2f}% | top3 share={last_sorted['share'].head(3).sum():.2f}% | "
      f"BTC+ETH={last_sorted['share'].head(2).sum():.2f}%")
    p(f"top10-50 share={last_sorted['share'].iloc[10:50].sum():.2f}% | ranks 51-100 share={last_sorted['share'].iloc[50:].sum():.2f}%")
    p(f"HHI (0-10000)={((last_sorted['share']/100)**2).sum()*10000:.1f}")
    p(f"coins needed to reach 50% of mcap={(last_sorted['cum_share'] < 50).sum() + 1}")

    p("\n[4] MARKET CHANGE OVER THE PERIOD")
    first_mcap, last_mcap = first["market_cap_usd"].sum(), last["market_cap_usd"].sum()
    daily = df.groupby("date").agg(total_mcap=("market_cap_usd", "sum"), total_vol=("trading_volume_usd", "sum"))
    p(f"first_mcap={first_mcap:,.0f} last_mcap={last_mcap:,.0f} change_pct={(last_mcap/first_mcap-1)*100:.2f}%")
    p(f"peak_mcap={daily['total_mcap'].max():,.0f} on {daily['total_mcap'].idxmax().date()} | "
      f"trough_mcap={daily['total_mcap'].min():,.0f} on {daily['total_mcap'].idxmin().date()}")
    p(f"peak_volume={daily['total_vol'].max():,.0f} on {daily['total_vol'].idxmax().date()} | "
      f"avg_daily_volume={daily['total_vol'].mean():,.0f}")

    p("\n[5] TOP & WORST PRICE PERFORMERS (coins on both first and last date)")
    merged = first[["crypto_id", "symbol", "current_price_usd", "rank"]].merge(
        last[["crypto_id", "current_price_usd", "rank"]], on="crypto_id", suffixes=("_first", "_last"))
    merged["change_pct"] = (merged["current_price_usd_last"] / merged["current_price_usd_first"] - 1) * 100
    p(f"comparable coins={len(merged)}")
    p("top 10 gains:")
    for _, r in merged.nlargest(10, "change_pct").iterrows():
        p(f"  {r['symbol']:8s} {r['current_price_usd_first']:.6g} -> {r['current_price_usd_last']:.6g}  {r['change_pct']:+.2f}%")
    p("worst 10 declines:")
    for _, r in merged.nsmallest(10, "change_pct").iterrows():
        p(f"  {r['symbol']:8s} {r['current_price_usd_first']:.6g} -> {r['current_price_usd_last']:.6g}  {r['change_pct']:+.2f}%")
    p(f"coins up={int((merged['change_pct']>0).sum())} down={int((merged['change_pct']<0).sum())} of {len(merged)}")

    p("\n[6] TRADING VOLUME (latest)")
    for _, r in last.nlargest(5, "trading_volume_usd").iterrows():
        p(f"  {r['symbol']:8s} volume_bn={r['trading_volume_usd']/1e9:,.2f} mcap_bn={r['market_cap_usd']/1e9:,.2f} ratio={r['volume_market_cap_ratio']:.4f}")
    p(f"top 3 coins volume share={(last.nlargest(3, 'trading_volume_usd')['trading_volume_usd'].sum()/last['trading_volume_usd'].sum())*100:.1f}%")
    p("highest volume/mcap ratio (vol>0, latest):")
    for _, r in last[last["trading_volume_usd"] > 0].nlargest(8, "volume_market_cap_ratio").iterrows():
        p(f"  {r['symbol']:8s} ratio={r['volume_market_cap_ratio']:.4f} change={r['price_change_pct_24h']:+.2f}%")
    p(f"coins with zero volume latest: {last.loc[last['trading_volume_usd']==0,'symbol'].tolist()}")
    p(f"zero-volume rows overall: {int((df['trading_volume_usd']==0).sum())} across "
      f"{df.loc[df['trading_volume_usd']==0,'symbol'].nunique()} coins")

    p("\n[7] VOLUME vs MARKET CAP CORRELATION")
    valid = df.dropna(subset=["market_cap_usd", "trading_volume_usd"])
    pos = valid[valid["trading_volume_usd"] > 0]
    p(f"all rows (n={len(valid)}) Pearson r(volume, mcap)={valid['trading_volume_usd'].corr(valid['market_cap_usd']):.3f} | "
      f"Spearman rho={valid['trading_volume_usd'].corr(valid['market_cap_usd'], method='spearman'):.3f}")
    p(f"all rows, volume>0 (n={len(pos)}) Pearson r={pos['trading_volume_usd'].corr(pos['market_cap_usd']):.3f} | "
      f"log-log r={np.log10(pos['trading_volume_usd']).corr(np.log10(pos['market_cap_usd'])):.3f} | "
      f"slope={np.polyfit(np.log10(pos['market_cap_usd']), np.log10(pos['trading_volume_usd']), 1)[0]:.2f}")
    lv = last.dropna(subset=["market_cap_usd", "trading_volume_usd"])
    lvp = lv[lv["trading_volume_usd"] > 0]
    p(f"latest snapshot all n={len(lv)}: Pearson r={lv['trading_volume_usd'].corr(lv['market_cap_usd']):.3f} | "
      f"Spearman rho={lv['trading_volume_usd'].corr(lv['market_cap_usd'], method='spearman'):.3f}")
    p(f"latest snapshot volume>0 n={len(lvp)}: Pearson r={lvp['trading_volume_usd'].corr(lvp['market_cap_usd']):.3f} | "
      f"log-log r={np.log10(lvp['trading_volume_usd']).corr(np.log10(lvp['market_cap_usd'])):.3f} | "
      f"Spearman rho={lvp['trading_volume_usd'].corr(lvp['market_cap_usd'], method='spearman'):.3f}")

    p("\n[8] MONTHLY SEASONALITY")
    df["month_str"] = df["date"].dt.strftime("%Y-%m")
    monthly = df.groupby("month_str").agg(avg_change=("price_change_pct_24h", "mean"),
                                           gainers=("price_change_pct_24h", lambda s: (s > 0).sum()),
                                           losers=("price_change_pct_24h", lambda s: (s < 0).sum()),
                                           days=("date", "nunique"))
    for idx, r in monthly.iterrows():
        p(f"  {idx}: days={int(r['days'])} avg_change={r['avg_change']:+.3f}% gainers={int(r['gainers'])} losers={int(r['losers'])}")

    p("\n[9] VOLATILITY (avg 24h range %, min 30 valid days)")
    v = df.dropna(subset=["volatility_pct_24h"]).groupby(["crypto_id", "symbol"]).agg(
        days=("volatility_pct_24h", "size"), avg_vol=("volatility_pct_24h", "mean"),
        max_vol=("volatility_pct_24h", "max"), avg_change=("price_change_pct_24h", "mean")).reset_index()
    v = v[v["days"] >= 30]
    p("highest avg volatility:")
    for _, r in v.nlargest(8, "avg_vol").iterrows():
        p(f"  {r['symbol']:8s} days={int(r['days'])} avg_vol={r['avg_vol']:.2f}% max={r['max_vol']:.2f}% avg_change={r['avg_change']:+.2f}%")
    p("lowest avg volatility:")
    for _, r in v.nsmallest(8, "avg_vol").iterrows():
        p(f"  {r['symbol']:8s} days={int(r['days'])} avg_vol={r['avg_vol']:.3f}%")
    p(f"overall mean volatility_pct_24h={df['volatility_pct_24h'].mean():.3f}% | median={df['volatility_pct_24h'].median():.3f}%")

    p("\n[10] RANKING CHANGES (first vs last date)")
    rk = first[["crypto_id", "symbol", "rank"]].merge(last[["crypto_id", "rank"]], on="crypto_id", suffixes=("_first", "_last"))
    rk["rank_change"] = rk["rank_first"] - rk["rank_last"]
    p("biggest improvements:")
    for _, r in rk.nlargest(6, "rank_change").iterrows():
        p(f"  {r['symbol']:8s} {int(r['rank_first'])} -> {int(r['rank_last'])} (+{int(r['rank_change'])})")
    p("biggest declines:")
    for _, r in rk.nsmallest(6, "rank_change").iterrows():
        p(f"  {r['symbol']:8s} {int(r['rank_first'])} -> {int(r['rank_last'])} ({int(r['rank_change'])})")
    dropped = set(first["crypto_id"]) - set(last["crypto_id"])
    entered = set(last["crypto_id"]) - set(first["crypto_id"])
    p(f"coins present on both dates={len(rk)} | coins changed rank={int((rk['rank_change'] != 0).sum())} | "
      f"left top100 since first date={len(dropped)} | new on last date={len(entered)} | "
      f"unique ids not on both endpoint dates={df['crypto_id'].nunique() - len(rk)}")
    top10_days = df[df['rank'] <= 10].groupby('symbol')['date'].nunique().sort_values(ascending=False)
    p(f"coins with 176 days in top10: {top10_days[top10_days == 176].index.tolist()}")

    p("\n[11] MARKET CAP TIERS & BREADTH (latest)")
    tier = last.groupby("market_cap_category").agg(coins=("crypto_id", "count"), mcap_bn=("market_cap_usd", lambda s: s.sum() / 1e9),
                                                    avg_change=("price_change_pct_24h", "mean"))
    p(tier.round(3).to_string())

    p("\n[12] HISTORICAL EXTREMES FOR MAJOR COINS")
    for sym in ["BTC", "ETH", "USDT", "BNB", "XRP", "SOL", "ZEC"]:
        sub = df[df["symbol"] == sym]
        if len(sub) == 0:
            continue
        hi = sub.loc[sub["current_price_usd"].idxmax()]
        lo = sub.loc[sub["current_price_usd"].idxmin()]
        p(f"  {sym:5s} first={sub.iloc[0]['current_price_usd']:.6g} last={sub.iloc[-1]['current_price_usd']:.6g} "
          f"({(sub.iloc[-1]['current_price_usd']/sub.iloc[0]['current_price_usd']-1)*100:+.2f}%) | "
          f"high={hi['current_price_usd']:.6g} on {hi['date'].date()} | low={lo['current_price_usd']:.6g} on {lo['date'].date()} | days={len(sub)}")

    p("\n[13] DATA QUALITY COUNTS")
    p(f"null price_change_pct_24h={int(df['price_change_pct_24h'].isna().sum())} "
      f"coins={df.loc[df['price_change_pct_24h'].isna(),'symbol'].value_counts().to_dict()}")
    p(f"invalid high/low (null)={int(df['high_24h_usd'].isna().sum())} coins={df.loc[df['high_24h_usd'].isna(),'symbol'].value_counts().to_dict()}")
    p(f"price_outside_range={int(df['price_outside_range'].sum())} coins={df.loc[df['price_outside_range'],'symbol'].nunique()}")
    p(f"unchanged pct=0 rows={int((df['price_change_pct_24h']==0).sum())} | high_low_valid=False rows={int((~df['high_low_valid']).sum())}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
