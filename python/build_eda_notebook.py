"""
Builds python/crypto_market_eda.ipynb (the executed notebook is the deliverable).

Run:  python python/build_eda_notebook.py
Then: jupyter nbconvert --to notebook --execute --inplace python/crypto_market_eda.ipynb
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "python" / "crypto_market_eda.ipynb"

md = lambda text: nbf.v4.new_markdown_cell(text.strip())
code = lambda text: nbf.v4.new_code_cell(text.strip())

cells = []

cells.append(md("""
# Cryptocurrency Market Intelligence — Exploratory Data Analysis (Python)

**Tools:** Python 3.13 · pandas · NumPy · Matplotlib · Seaborn

**Dataset:** Daily Crypto Tracker Dataset (`top_100_cryptocurrency_market_historical.csv`, CC BY 4.0, source: CoinGecko via GitHub `UrvishAhir1/daily-crypto-tracker-dataset`), downloaded 2026-12-23.

**What this notebook covers**
1. Data loading & schema inspection
2. Data cleaning verification (missing values, duplicates, ranges)
3. Dataset coverage over time
4. Market-level exploration (top coins, concentration, trends)
5. Price distribution & outlier analysis
6. Correlation analysis (volume vs market cap, returns, volatility)
7. Volatility analysis
8. Historical performance comparisons
9. Summary of findings

> All charts are saved to `screenshots/eda/` for the GitHub portfolio.
"""))

cells.append(md("## 1. Setup and data loading"))
cells.append(code("""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore")

# Resolve project root whether the notebook is executed from /python or the project root
ROOT = Path.cwd().parent if Path.cwd().name == "python" else Path.cwd()
CLEAN_CSV = ROOT / "data" / "cleaned" / "crypto_market_clean.csv"
EDA_DIR = ROOT / "screenshots" / "eda"
EDA_DIR.mkdir(parents=True, exist_ok=True)

# Consistent dark financial theme
NAVY, PANEL, GRID = "#0B1220", "#111A2E", "#1F2937"
TEXT, MUTED = "#E5E7EB", "#94A3B8"
GREEN, RED, BLUE, GOLD, PURPLE = "#22C55E", "#EF4444", "#38BDF8", "#F59E0B", "#A78BFA"

plt.rcParams.update({
    "figure.facecolor": NAVY, "axes.facecolor": PANEL, "savefig.facecolor": NAVY,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT, "text.color": TEXT,
    "xtick.color": MUTED, "ytick.color": MUTED, "grid.color": GRID,
    "grid.linestyle": "--", "grid.linewidth": 0.6, "axes.grid": True,
    "font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold",
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
})

def savefig(fig, name):
    fig.savefig(EDA_DIR / f"{name}.png")
    return fig

df = pd.read_csv(CLEAN_CSV, parse_dates=["date"])
print(f"Project root : {ROOT}")
print(f"Clean data   : {df.shape[0]:,} rows x {df.shape[1]} columns")
print(f"Date range   : {df['date'].min().date()} to {df['date'].max().date()}")
print(f"Cryptocurrencies: {df['crypto_id'].nunique()}")
df.head(3)
"""))

cells.append(md("""
## 2. Data types and cleaning verification

The cleaned table was produced by `python/02_clean_data.py` following the same rules as the Power Query script (`powerbi/power_query_crypto_cleaning.m`). Here we verify the result independently before analysis.
"""))
cells.append(code("""
print("Column data types:")
print(df.dtypes.to_string())
print("\\nMissing values per column (only columns with nulls):")
nulls = df.isna().sum()
print(nulls[nulls > 0].to_string())
print("\\nDuplicate (date, crypto_id) rows:", int(df.duplicated(subset=["date", "crypto_id"]).sum()))
print("Duplicate full rows:", int(df.duplicated().sum()))
print("Negative/zero current_price:", int((df["current_price_usd"] <= 0).sum()))
print("Negative market_cap:", int((df["market_cap_usd"] < 0).sum()))
print("Negative trading_volume:", int((df["trading_volume_usd"] < 0).sum()))
print("Rows where high < low:", int(((df["high_24h_usd"].notna()) & (df["high_24h_usd"] < df["low_24h_usd"])).sum()))
"""))

cells.append(code("""
missing_cols = ["price_change_pct_24h", "high_24h_usd", "low_24h_usd", "price_range_24h_usd", "volatility_pct_24h"]
counts = df[missing_cols].isna().sum()

fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.barh(counts.index, counts.values, color=[GOLD if c == "price_change_pct_24h" else BLUE for c in counts.index])
ax.bar_label(bars, padding=3, color=TEXT)
ax.set_title("Missing values by column — only 2 causes, fully documented")
ax.set_xlabel("Number of NULL rows (out of 17,600)")
ax.set_xlim(0, max(counts.values) * 1.25)
savefig(fig, "01_missing_values")
plt.show()
"""))

cells.append(code("""
# Who are the missing / invalid records?
missing_pct = df[df["price_change_pct_24h"].isna()]["symbol"].value_counts()
invalid_range = df[df["high_24h_usd"].isna()]["symbol"].value_counts()
print("NULL 24h price change by coin:", missing_pct.to_dict())
print("Invalid (zero) high/low by coin:", invalid_range.to_dict())
print("\\nRows flagged price_outside_range:", int(df["price_outside_range"].sum()),
      "across", df.loc[df["price_outside_range"], "symbol"].nunique(), "coins")
print("Zero-volume rows:", int((df["trading_volume_usd"] == 0).sum()),
      "across", df.loc[df["trading_volume_usd"] == 0, "symbol"].nunique(), "coins")
"""))

cells.append(md("""
## 3. Dataset coverage over time

We check daily record counts and calendar completeness so we can state the true coverage window.
"""))
cells.append(code("""
daily = df.groupby("date").agg(
    coins=("crypto_id", "nunique"),
    total_market_cap_usd=("market_cap_usd", "sum"),
    total_volume_usd=("trading_volume_usd", "sum"),
    avg_change_pct=("price_change_pct_24h", "mean"),
    gainers=("price_change_pct_24h", lambda s: int((s > 0).sum())),
    losers=("price_change_pct_24h", lambda s: int((s < 0).sum())),
)

full_calendar = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
missing_dates = full_calendar.difference(daily.index)
print(f"Snapshot dates: {len(daily)} | calendar days in span: {len(full_calendar)}")
print("Missing calendar dates:", [str(d.date()) for d in missing_dates])
print("Coins per snapshot -> min:", daily["coins"].min(), "max:", daily["coins"].max())
print("Coins on all 176 dates:", int((df.groupby("crypto_id")["date"].nunique() == len(daily)).sum()))
print("Total unique coins:", df["crypto_id"].nunique())
print("Coins that dropped out before final date:", int((df.groupby("crypto_id")["date"].max() < df["date"].max()).sum()))
daily.describe().round(2)
"""))

cells.append(md("""
## 4. Market-level exploration

### 4.1 Total market capitalisation trend
"""))
cells.append(code("""
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(daily.index, daily["total_market_cap_usd"] / 1e12, color=BLUE, linewidth=2.2)
ax.fill_between(daily.index, daily["total_market_cap_usd"] / 1e12, color=BLUE, alpha=0.12)

peak_d, peak_v = daily["total_market_cap_usd"].idxmax(), daily["total_market_cap_usd"].max()
trough_d, trough_v = daily["total_market_cap_usd"].idxmin(), daily["total_market_cap_usd"].min()
for d, v, label, color in [(peak_d, peak_v, "Peak", GREEN), (trough_d, trough_v, "Trough", RED)]:
    ax.scatter([d], [v / 1e12], color=color, zorder=5, s=45)
    ax.annotate(f"{label}: ${v/1e12:.2f}T\\n{d.date()}", (d, v / 1e12),
                textcoords="offset points", xytext=(0, 18 if label == "Peak" else -38),
                ha="center", color=color, fontsize=9, fontweight="bold")

ax.set_title("Total top-100 market capitalisation — 2026-04-21 to 2026-10-15")
ax.set_ylabel("Market cap (US$ trillions)")
ax.set_xlabel("")
savefig(fig, "02_total_market_cap_trend")
plt.show()
print(f"First: ${daily['total_market_cap_usd'].iloc[0]/1e12:.3f}T | Last: ${daily['total_market_cap_usd'].iloc[-1]/1e12:.3f}T | "
      f"Change: {(daily['total_market_cap_usd'].iloc[-1]/daily['total_market_cap_usd'].iloc[0]-1)*100:+.2f}%")
"""))

cells.append(md("### 4.2 Trading volume trend"))
cells.append(code("""
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.fill_between(daily.index, daily["total_volume_usd"] / 1e9, color=PURPLE, alpha=0.25)
ax.plot(daily.index, daily["total_volume_usd"] / 1e9, color=PURPLE, linewidth=1.6)
top_d = daily["total_volume_usd"].idxmax()
ax.scatter([top_d], [daily.loc[top_d, "total_volume_usd"] / 1e9], color=GOLD, zorder=5, s=50)
ax.annotate(f"Highest volume: ${daily.loc[top_d,'total_volume_usd']/1e9:,.1f}B on {top_d.date()}",
            (top_d, daily.loc[top_d, "total_volume_usd"] / 1e9), textcoords="offset points",
            xytext=(-10, 14), ha="right", color=GOLD, fontsize=9, fontweight="bold")
ax.set_title("Total 24h trading volume across the top 100 coins")
ax.set_ylabel("24h volume (US$ billions)")
savefig(fig, "03_total_volume_trend")
plt.show()
print(f"Average daily volume: ${daily['total_volume_usd'].mean()/1e9:,.2f}B | Max: ${daily['total_volume_usd'].max()/1e9:,.2f}B on {top_d.date()}")
"""))

cells.append(md("### 4.3 Top 10 cryptocurrencies by market capitalisation (latest snapshot)"))
cells.append(code("""
latest_date = df["date"].max()
last = df[df["date"] == latest_date].sort_values("market_cap_usd", ascending=False).copy()
last["share_pct"] = last["market_cap_usd"] / last["market_cap_usd"].sum() * 100

top10 = last.head(10).sort_values("market_cap_usd")
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(top10["symbol"], top10["market_cap_usd"] / 1e9, color=BLUE)
bars[-1].set_color(GREEN)
for b, (_, r) in zip(bars, top10.iterrows()):
    ax.text(b.get_width() + 18, b.get_y() + b.get_height() / 2,
            f"${r['market_cap_usd']/1e9:,.1f}B  ({r['share_pct']:.2f}%)", va="center", color=TEXT, fontsize=9)
ax.set_xlim(0, top10["market_cap_usd"].max() / 1e9 * 1.32)
ax.set_title(f"Top 10 cryptocurrencies by market capitalisation — {latest_date.date()}")
ax.set_xlabel("Market capitalisation (US$ billions)")
savefig(fig, "04_top10_market_cap")
plt.show()
print(f"Top 10 share of top-100 market cap: {last.head(10)['market_cap_usd'].sum()/last['market_cap_usd'].sum()*100:.2f}%")
print(f"BTC share: {last.iloc[0]['share_pct']:.2f}% | ETH share: {last.iloc[1]['share_pct']:.2f}%")
"""))

cells.append(md("### 4.4 Market concentration curve"))
cells.append(code("""
last_sorted = last.reset_index(drop=True)
last_sorted["cum_share"] = last_sorted["share_pct"].cumsum()

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(range(1, len(last_sorted) + 1), last_sorted["cum_share"], color=GREEN, linewidth=2.2)
ax.fill_between(range(1, len(last_sorted) + 1), last_sorted["cum_share"], color=GREEN, alpha=0.12)
for n, color in [(1, GOLD), (10, BLUE), (50, PURPLE)]:
    y = last_sorted.loc[n - 1, "cum_share"]
    ax.scatter([n], [y], color=color, zorder=5)
    ax.annotate(f"Top {n}: {y:.1f}%", (n, y), textcoords="offset points", xytext=(8, -12), color=color, fontweight="bold", fontsize=9)
ax.set_title("Cumulative market-cap share by rank (latest snapshot) — highly concentrated")
ax.set_xlabel("Number of coins (ranked by market cap)")
ax.set_ylabel("Cumulative share of top-100 market cap (%)")
savefig(fig, "05_concentration_curve")
plt.show()
"""))

cells.append(md("""
## 5. Price distribution and outliers

Crypto prices span many orders of magnitude (from fractions of a cent to ~$82k), so a linear histogram is unreadable. We inspect the distribution on a **log10 scale** and flag outliers with the IQR rule.
"""))
cells.append(code("""
prices = last["current_price_usd"]
log_prices = np.log10(prices)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
axes[0].hist(log_prices, bins=25, color=BLUE, edgecolor=NAVY)
axes[0].set_title("Distribution of prices (latest snapshot, log10)")
axes[0].set_xlabel("log10(price in USD)")
axes[0].set_ylabel("Number of coins")

axes[1].boxplot(log_prices, vert=False, patch_artist=True,
                boxprops=dict(facecolor=PANEL, color=BLUE), medianprops=dict(color=GOLD),
                whiskerprops=dict(color=MUTED), capprops=dict(color=MUTED), flierprops=dict(marker="o", markerfacecolor=RED, markeredgecolor=RED))
axes[1].set_title("Outlier view (log10 price, IQR rule)")
axes[1].set_yticks([])
axes[1].set_xlabel("log10(price in USD)")
savefig(fig, "06_price_distribution")
plt.tight_layout()
plt.show()

q1, q3 = log_prices.quantile([0.25, 0.75])
iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
outliers = last[(log_prices < lo) | (log_prices > hi)][["symbol", "name", "current_price_usd", "market_cap_usd"]]
print(f"Price skewness (raw): {prices.skew():.2f} | log10 skewness: {log_prices.skew():.2f}")
print(f"IQR outlier bounds on log10 price: [{lo:.2f}, {hi:.2f}] -> {len(outliers)} outliers")
print(outliers.sort_values('current_price_usd').to_string(index=False))
"""))

cells.append(md("""
## 6. Correlation analysis

We examine linear relationships between price, market cap, volume, rank, volatility and returns. Because volume and market cap are heavily right-skewed, we also compute correlations on `log1p` values and Spearman rank correlation.
"""))
cells.append(code("""
num_cols = ["current_price_usd", "market_cap_usd", "trading_volume_usd", "volume_market_cap_ratio",
            "rank", "price_change_pct_24h", "volatility_pct_24h", "high_24h_usd", "low_24h_usd"]
corr = df[num_cols].corr(numeric_only=True)

fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1,
            linewidths=0.5, linecolor=NAVY, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title("Correlation matrix — all 17,600 coin-days (Pearson)")
savefig(fig, "07_correlation_heatmap")
plt.tight_layout()
plt.show()

print("Correlation highlights (all rows):")
print(f"  market_cap vs trading_volume      : r = {df['market_cap_usd'].corr(df['trading_volume_usd']):.3f}")
print(f"  log(market_cap) vs log(volume)    : r = {np.log1p(df['market_cap_usd']).corr(np.log1p(df['trading_volume_usd'])):.3f}")
print(f"  Spearman rho (mcap vs volume)     : {df['market_cap_usd'].corr(df['trading_volume_usd'], method='spearman'):.3f}")
print(f"  rank vs market_cap                : r = {df['rank'].corr(df['market_cap_usd']):.3f}")
print(f"  price_change vs volatility        : r = {df['price_change_pct_24h'].corr(df['volatility_pct_24h']):.3f}")
print(f"  high vs low price                 : r = {df['high_24h_usd'].corr(df['low_24h_usd']):.3f}")
"""))

cells.append(md("### 6.1 Trading volume vs market capitalisation (log-log scatter)"))
cells.append(code("""
sub = df.dropna(subset=["market_cap_usd", "trading_volume_usd"]).copy()
sub = sub[sub["trading_volume_usd"] > 0]
x = np.log10(sub["market_cap_usd"])
y = np.log10(sub["trading_volume_usd"])

fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(sub["market_cap_usd"], sub["trading_volume_usd"], s=6, alpha=0.18, color=BLUE, edgecolors="none")
# Highlight latest snapshot
lv = last[last["trading_volume_usd"] > 0]
ax.scatter(lv["market_cap_usd"], lv["trading_volume_usd"], s=26, color=GOLD, edgecolors=NAVY, linewidth=0.5, label="Latest snapshot")
for _, r in lv.nlargest(5, "trading_volume_usd").iterrows():
    ax.annotate(r["symbol"], (r["market_cap_usd"], r["trading_volume_usd"]), textcoords="offset points",
                xytext=(4, 4), fontsize=8, color=TEXT)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_title("Trading volume vs market capitalisation (log-log) — moderate positive relationship")
ax.set_xlabel("Market capitalisation (USD, log scale)")
ax.set_ylabel("24h trading volume (USD, log scale)")
ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT)
savefig(fig, "08_volume_vs_market_cap")
plt.show()

slope, intercept = np.polyfit(x, y, 1)
print(f"All coin-days: Pearson r (log-log) = {x.corr(y):.3f} | slope = {slope:.2f} (volume rises ~{slope:.2f}% per 1% mcap)")
lv2 = lv.copy()
print(f"Latest snapshot: Pearson r = {lv2['market_cap_usd'].corr(lv2['trading_volume_usd']):.3f} | "
      f"log-log r = {np.log10(lv2['market_cap_usd']).corr(np.log10(lv2['trading_volume_usd'])):.3f} | "
      f"Spearman rho = {lv2['market_cap_usd'].corr(lv2['trading_volume_usd'], method='spearman'):.3f}")
"""))

cells.append(md("""
## 7. Volatility analysis

`volatility_pct_24h = (high_24h − low_24h) ÷ low_24h × 100` is an intraday-range volatility proxy. Rows with invalid high/low are excluded automatically (NULL).
"""))
cells.append(code("""
vol_valid = df.dropna(subset=["volatility_pct_24h"])
print(f"Valid volatility rows: {len(vol_valid):,} of {len(df):,} | mean = {vol_valid['volatility_pct_24h'].mean():.2f}% | "
      f"median = {vol_valid['volatility_pct_24h'].median():.2f}%")

vol_by_coin = (vol_valid.groupby(["crypto_id", "symbol"])
               .agg(days=("volatility_pct_24h", "size"), avg_vol=("volatility_pct_24h", "mean"),
                    max_vol=("volatility_pct_24h", "max"), avg_change=("price_change_pct_24h", "mean"))
               .reset_index())
vol_by_coin = vol_by_coin[vol_by_coin["days"] >= 30]

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
hi = vol_by_coin.nlargest(10, "avg_vol").sort_values("avg_vol")
lo = vol_by_coin.nsmallest(10, "avg_vol").sort_values("avg_vol", ascending=False)
axes[0].barh(hi["symbol"], hi["avg_vol"], color=RED)
axes[0].set_title("Highest average 24h volatility (min 30 valid days)")
axes[0].set_xlabel("Average 24h range (%)")
axes[1].barh(lo["symbol"], lo["avg_vol"], color=GREEN)
axes[1].set_title("Lowest average 24h volatility (min 30 valid days)")
axes[1].set_xlabel("Average 24h range (%)")
savefig(fig, "09_volatility_extremes")
plt.tight_layout()
plt.show()

print("\\nVolatility category distribution:")
print(df["volatility_category"].value_counts().to_string())
"""))

cells.append(md("### 7.1 Monthly average 24h price change"))
cells.append(code("""
df["month_str"] = df["date"].dt.strftime("%Y-%m")
monthly = df.groupby("month_str").agg(avg_change=("price_change_pct_24h", "mean"), days=("date", "nunique")).reset_index()

fig, ax = plt.subplots(figsize=(9, 4.2))
colors = [GREEN if v >= 0 else RED for v in monthly["avg_change"]]
bars = ax.bar(monthly["month_str"], monthly["avg_change"], color=colors)
ax.bar_label(bars, fmt="%+.3f%%", padding=3, color=TEXT, fontsize=9)
ax.axhline(0, color=MUTED, linewidth=0.8)
ax.set_title("Average 24h price change by month (all coins, all snapshot days)")
ax.set_ylabel("Average 24h change (%)")
ax.set_xlabel("")
savefig(fig, "10_monthly_avg_change")
plt.show()
monthly
"""))

cells.append(md("### 7.2 Daily gainers and losers (latest snapshot)"))
cells.append(code("""
gainers = last.nlargest(10, "price_change_pct_24h").sort_values("price_change_pct_24h")
losers = last.nsmallest(10, "price_change_pct_24h").sort_values("price_change_pct_24h")

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
axes[0].barh(gainers["symbol"], gainers["price_change_pct_24h"], color=GREEN)
axes[0].set_title(f"Top 10 gainers — {latest_date.date()}")
axes[0].set_xlabel("24h change (%)")
axes[1].barh(losers["symbol"], losers["price_change_pct_24h"], color=RED)
axes[1].set_title(f"Top 10 losers — {latest_date.date()}")
axes[1].set_xlabel("24h change (%)")
savefig(fig, "11_gainers_losers_latest")
plt.tight_layout()
plt.show()
"""))

cells.append(md("""
## 8. Historical performance comparisons

To compare coins with very different price levels, we rebase each price series to 100 at its first observation in the period (87 coins exist on both endpoints; we show six well-known names plus Zcash, the best performer).
"""))
cells.append(code("""
peers = ["BTC", "ETH", "BNB", "SOL", "XRP", "ZEC"]
prices_wide = df.pivot_table(index="date", columns="symbol", values="current_price_usd")[peers].dropna()
rebased = prices_wide / prices_wide.iloc[0] * 100

fig, ax = plt.subplots(figsize=(11, 5))
palette = {"BTC": GOLD, "ETH": BLUE, "BNB": "#FACC15", "SOL": PURPLE, "XRP": "#F472B6", "ZEC": GREEN}
for col in peers:
    ax.plot(rebased.index, rebased[col], label=col, linewidth=2, color=palette[col])
ax.axhline(100, color=MUTED, linewidth=0.8, linestyle="--")
ax.set_title("Historical price performance — rebased to 100 on 2026-04-21")
ax.set_ylabel("Index (first date = 100)")
ax.legend(ncol=6, facecolor=PANEL, edgecolor=GRID, labelcolor=TEXT, loc="upper left", fontsize=9)
savefig(fig, "12_historical_performance_rebased")
plt.show()

summary = pd.DataFrame({
    "first_price": prices_wide.iloc[0],
    "last_price": prices_wide.iloc[-1],
    "period_return_pct": (prices_wide.iloc[-1] / prices_wide.iloc[0] - 1) * 100,
    "max_price": prices_wide.max(),
    "max_date": prices_wide.idxmax().dt.strftime("%Y-%m-%d"),
    "min_price": prices_wide.min(),
    "min_date": prices_wide.idxmin().dt.strftime("%Y-%m-%d"),
}).round(2)
summary
"""))

cells.append(md("### 8.1 Top and bottom performers across all comparable coins"))
cells.append(code("""
first = df[df["date"] == df["date"].min()][["crypto_id", "symbol", "current_price_usd"]]
last_p = df[df["date"] == df["date"].max()][["crypto_id", "current_price_usd"]]
perf = first.merge(last_p, on="crypto_id", suffixes=("_first", "_last"))
perf["return_pct"] = (perf["current_price_usd_last"] / perf["current_price_usd_first"] - 1) * 100
perf = perf.sort_values("return_pct", ascending=False)
print(f"Comparable coins: {len(perf)} | Up: {(perf['return_pct']>0).sum()} | Down: {(perf['return_pct']<0).sum()}")

top_bottom = pd.concat([perf.head(10), perf.tail(10).iloc[::-1]])
fig, ax = plt.subplots(figsize=(9, 7))
colors = [GREEN if v >= 0 else RED for v in top_bottom["return_pct"]]
ax.barh(top_bottom["symbol"], top_bottom["return_pct"], color=colors)
ax.axvline(0, color=MUTED, linewidth=0.8)
ax.set_title("Best 10 and worst 10 performers — 2026-04-21 to 2026-10-15")
ax.set_xlabel("Price change over the period (%)")
ax.invert_yaxis()
savefig(fig, "13_best_worst_performers")
plt.tight_layout()
plt.show()

print(perf.head(10)[["symbol", "current_price_usd_first", "current_price_usd_last", "return_pct"]].to_string(index=False))
"""))

cells.append(md("""
## 9. Key EDA takeaways

- **Coverage:** 17,600 rows, 176 daily snapshots, 143 coins, 100 coins per day; 2 calendar dates missing in the source (2026-08-27, 2026-09-29); 80 coins appear on every date.
- **Market concentration:** on 2026-10-15 BTC holds **59.13%** of the $2.80T top-100 market cap; BTC + ETH = **69.86%**; Top 10 = **90.53%**.
- **Trend:** total market cap rose **+9.54%** over the window, but with a deep June drawdown (trough $2.07T on June 30) and a September peak ($2.96T on September 21).
- **Returns:** 52 of 87 comparable coins finished higher; ZEC (+300.53%) and NEAR (+297.78%) led, M (−80.82%) and PI (−52.44%) fell the most.
- **Volume:** USDT + BTC + USDC account for **74.7%** of latest-day volume; volume and market cap are only moderately correlated (latest Pearson r = **0.566**, Spearman ρ = **0.539**).
- **Volatility:** average 24h range is 4.71% (median 3.19%); speculative tokens such as LAB (51.1% average) dwarf stablecoins/funds such as USDT (0.039%) or BUIDL (0%).
- **Data quality:** 78 NULL price changes, 93 invalid zero high/low rows, 618 price-outside-range flags, 1,155 zero-volume rows — all preserved/flagged, none fabricated.

*Reminder: all volatility and return figures are descriptive summaries of past data, not predictions.*
"""))

# remove accidental broken line from a code cell (kept clean)
nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.13"},
}
nbf.write(nb, NB_PATH)
print(f"Wrote {NB_PATH}")
