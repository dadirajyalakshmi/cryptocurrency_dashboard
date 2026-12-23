# Business Insights & Findings

**Data window:** 2026-04-21 → 2026-10-15 (176 daily snapshots, 17,600 coin-day records, 143 unique cryptocurrencies, top 100 by market cap each day).
**Latest snapshot used for "current" figures:** 2026-10-15.
Every number below is calculated from the cleaned dataset — the raw calculations are saved in `documentation/insights_calculations.txt` (script: `python/05_business_insights.py`).

> **Important:** Historical returns and volatility are **descriptive** summaries of what already happened in this dataset. They are not forecasts or guarantees of future performance.

---

## Finding 1 — The market is extremely concentrated in Bitcoin and a handful of mega caps

On 2026-10-15 the top-100 coins had a combined market capitalisation of **$2.80 trillion**.

| Rank | Coin | Market cap | Share of top-100 | Cumulative share |
|---|---|---|---|---|
| 1 | Bitcoin (BTC) | $1,654.64B | **59.13%** | 59.13% |
| 2 | Ethereum (ETH) | $300.35B | **10.73%** | 69.86% |
| 3 | Tether (USDT) | $183.88B | 6.57% | 76.43% |
| 4 | BNB | $97.37B | 3.48% | 79.91% |
| 5 | XRP | $84.69B | 3.03% | 82.94% |

- The **Top 10 coins hold 90.53%** of the total market cap; ranks 51–100 together hold only **2.11%**.
- Bitcoin alone is larger than the other 99 coins combined (59.13% > 50%).
- The **Herfindahl-Hirschman Index (HHI)** of market-cap shares is **3,692** (on a 0–10,000 scale) — a highly concentrated market.

**Business meaning:** Market-cap-weighted "crypto market" performance is effectively a Bitcoin + Ethereum story; broad diversification requires looking beyond the top few names.

---

## Finding 2 — Total market value grew 9.54% over the period, with a large mid-period drawdown and recovery

| Metric | Value |
|---|---|
| Total market cap on 2026-04-21 (first snapshot) | $2.555 trillion |
| Total market cap on 2026-10-15 (last snapshot) | $2.798 trillion |
| Change over the period | **+9.54%** |
| Trough | **$2.072 trillion** on 2026-06-30 |
| Peak | **$2.964 trillion** on 2026-09-21 |

From the June trough to the September peak the market added roughly **+43%** ($2.07T → $2.96T), before pulling back into October. This shows that the headline +9.54% hides a volatile path.

---

## Finding 3 — On the latest day, market breadth was positive and small caps led

- **68 gainers vs 30 losers** (2 unchanged) on 2026-10-15.
- Average 24h change across the 100 coins: **+1.42%**; median **+0.56%**.
- Best performer: **Akedo (AKE) +17.28%**; worst performer: **Bitway (BTW) −14.13%**.
- Average change by size tier on that day:

| Market-cap tier | Coins | Gainers | Losers | Average 24h change |
|---|---|---|---|---|
| Small Cap (< $1B) | 21 | 14 | 6 | **+3.48%** |
| Large Cap ($10B–100B) | 11 | 5 | 6 | +1.26% |
| Mega Cap (≥ $100B) | 3 | 2 | 1 | +0.79% |
| Mid Cap ($1B–10B) | 65 | 47 | 17 | +0.81% |

**Business meaning:** On this day gains were broad and risk appetite was tilted toward smaller-cap assets — but one day is a snapshot, not a trend.

---

## Finding 4 — 52 of 87 coins present at both endpoints rose over the period; Zcash and NEAR led

Price change from 2026-04-21 to 2026-10-15 for the **87 coins present on both dates**:

| Coin | First price | Last price | Change |
|---|---|---|---|
| Zcash (ZEC) | $309.39 | $1,239.19 | **+300.53%** |
| NEAR Protocol (NEAR) | $1.35 | $5.37 | **+297.78%** |
| Quant (QNT) | $72.74 | $208.35 | +186.43% |
| Pump.fun (PUMP) | $0.001811 | $0.004595 | +153.71% |
| Uniswap (UNI) | $3.20 | $7.45 | +132.81% |
| Hyperliquid (HYPE) | $38.96 | $82.22 | +111.04% |
| Worldcoin (WLD) | $0.259 | $0.505 | +94.99% |

**Business meaning:** Alt-coin returns were highly dispersed — strong outliers existed far outside BTC (+9.80%) and ETH (+7.18%).

---

## Finding 5 — The biggest losses were severe, especially among previously hyped tokens

Worst performers across the same 87 comparable coins:

| Coin | First price | Last price | Change |
|---|---|---|---|
| MemeCore (M) | $4.26 | $0.8169 | **−80.82%** |
| Pi Network (PI) | $0.1669 | $0.0794 | **−52.44%** |
| Bitcoin Cash (BCH) | $441.95 | $279.53 | −36.75% |
| Canton (CC) | $0.1527 | $0.1065 | −30.25% |
| World Liberty Financial (WLFI) | $0.0784 | $0.0570 | −27.22% |

MemeCore also shows how extreme single-day moves can be: its worst 24h range was **442.02%** — larger than its entire period decline.

---

## Finding 6 — Trading volume is even more concentrated than market cap, and stablecoins dominate turnover

On the latest snapshot, total 24h volume was **$185.67 billion**:

| Coin | 24h volume | Market cap | Volume / Market cap |
|---|---|---|---|
| USDT | **$75.13B** | $183.88B | 0.409 |
| BTC | **$40.76B** | $1,654.64B | 0.025 |
| USDC | **$22.84B** | $72.61B | 0.315 |
| ETH | $20.16B | $300.35B | 0.067 |
| SOL | $4.31B | $62.41B | 0.069 |

- **USDT + BTC + USDC = 74.7%** of all top-100 trading volume.
- Stablecoins (USDT, USDC) have **very high turnover relative to their market cap**, while BTC trades only ~2.5% of its market cap per day.
- Highest turnover ratio on the day: **Starknet (STRK) 0.684** (with a +16.93% price move), followed by USDT (0.409), USD1 (0.336), USDC (0.315) and PYTH (0.250).

**Business meaning:** Volume measures *activity*, not size. High volume/market-cap ratios flag speculative or market-making-heavy assets.

---

## Finding 7 — Trading volume is positively but only moderately correlated with market capitalisation

| Scope | Pearson r (volume, mcap) | Spearman ρ | log–log r (volume > 0 only) | log–log slope |
|---|---|---|---|---|
| All 17,600 coin-days | **0.537** | **0.580** | 0.642 (n = 16,445) | 1.05 |
| Latest snapshot (100 coins) | **0.566** | **0.539** | 0.647 (n = 95) | — |

Larger coins tend to trade more, but the relationship is far from one-to-one: roughly 68–71% of the variation in volume is *not* explained linearly by market cap. Excluding zero-volume funds, log volume rises about 1.05% for every 1% increase in log market cap (close to proportional on average), yet individual coins deviate widely. Numerous mid/small caps show unusually high turnover (e.g. STRK, USD1, PYTH), and several large funds have **zero** volume (USYC, BUIDL, EURSAFO, BCAP, USTB on the latest date).

**Business meaning:** Market cap alone is a weak proxy for liquidity; analysts should screen on volume and turnover separately.

---

## Finding 8 — Volatility separates speculative tokens from stablecoins by orders of magnitude

Average 24h intraday range `(high − low) / low × 100` across the dataset: mean **4.71%**, median **3.19%**. Coins with at least 30 valid days:

**Highest volatility**

| Coin | Valid days | Avg 24h range | Max 24h range | Avg daily change |
|---|---|---|---|---|
| LAB | 39 | **51.09%** | 328.43% | +4.92% |
| Audiera (BEAT) | 62 | **30.60%** | 123.16% | +3.32% |
| Bitway (BTW) | 65 | **26.76%** | 115.44% | +3.63% |
| MemeCore (M) | 176 | 13.32% | 442.02% | −0.39% |
| Provenance Blockchain (HASH) | 54 | 13.20% | 31.77% | +1.85% |

**Lowest volatility**

| Coin | Valid days | Avg 24h range |
|---|---|---|
| BUIDL (BlackRock USD Institutional Digital Liquidity Fund) | 176 | **0.000%** |
| OUSG | 39 | 0.009% |
| USTB (Invesco Short Duration US Govt Securities Fund) | 176 | 0.009% |
| JAAA | 105 | 0.012% |
| USDT | 176 | 0.039% |

**Business meaning:** The highest-volatility names are small, newly listed tokens; the lowest are tokenised money-market funds and stablecoins. High past volatility is a risk description, **not** a prediction of future returns.

---

## Finding 9 — Monthly market performance peaked in September; June and October were negative

Average 24h percentage change across all coin-days, grouped by month:

| Month | Snapshot days | Avg 24h change | Gainers (coin-days) | Losers (coin-days) |
|---|---|---|---|---|
| April 2026 (from 21st) | 10 | −0.041% | 449 | 520 |
| May 2026 | 31 | +0.266% | 1,478 | 1,499 |
| June 2026 | 30 | **−0.102%** | 1,332 | 1,563 |
| July 2026 | 31 | +0.215% | 1,404 | 1,416 |
| August 2026 | 30 | +0.424% | 1,231 | 1,163 |
| September 2026 | 29 | **+0.864%** | 1,493 | 1,318 |
| October 2026 (to 15th) | 15 | **−0.278%** | 681 | 781 |

**Business meaning:** September was the strongest month by average daily change and September 21 marked the market-cap peak; June contained the market-cap trough (June 30). April and October are partial months and should not be compared directly without that caveat.

---

## Finding 10 — Trading volume spikes coincide with sharp market moves (stress and recovery days)

| Date | Total 24h volume | Avg 24h change | What it suggests |
|---|---|---|---|
| 2026-06-04 | **$371.3B** (highest) | **−2.91%** | Heavy selling / capitulation-type day |
| 2026-06-03 | $357.2B | −0.47% | Elevated activity before the drop |
| 2026-06-05 | $280.3B | **−7.65%** (worst avg day among top-volume days) | Panic selling; ETH bottomed at $1,554 on this date |
| 2026-08-21 | $270.1B | **+4.99%** | Strong rally day |
| 2026-08-20 | $250.1B | +5.16% | Rally begins |
| 2026-09-21 | $258.8B | +3.79% | Market-cap peak day ($2.964T) |

Average daily total volume over the period was **$129.27B**; the June 4 peak is ~2.9× that average.

---

## Finding 11 — Ranking churn is high: only 9 coins stayed in the Top 10 every single day

- **77 of the 87** coins present on both the first and last date changed rank during the period.
- Biggest rank improvements: **QNT 67 → 37 (+30)**, **ENA 71 → 41 (+30)**, **NEAR 47 → 19 (+28)**, **WLD 79 → 51 (+28)**, UNI 44 → 25 (+19), PUMP 66 → 49 (+17).
- Biggest rank declines: **M 17 → 54 (−37)**, **PI 49 → 84 (−35)**, **WLFI 38 → 56 (−18)**, **SKY 45 → 63 (−18)**, **MNT 43 → 58 (−15)**.
- **13 coins** present in the first snapshot had left the top 100 by 2026-10-15, and **13 new coins** entered.
- Only 9 coins spent all 176 days in the Top 10: BTC, ETH, USDT, USDC, BNB, XRP, SOL, TRX and FIGR_HELOC.

**Business meaning:** Rank is dynamic; a "top 10" holding requires rebalancing and newly listed coins can displace incumbents within months.

---

## Finding 12 — Large moves happen in small caps, while the mega-cap core is steadier

- On the latest day, **Small Cap** coins averaged **+3.48%** with 14 gainers vs 6 losers, versus Mega Cap **+0.79%**.
- The 3 Mega Cap coins held **$2.14T (76.43% of the market)** yet produced the smallest average daily move among the tiers on 2026-10-15.
- Extreme daily moves in the dataset reached **+363.1%** (BCAP, 2026-07-23) and **−67.8%** (LAB, 2026-07-07) — concentrated in micro/small-cap tokens.

**Business meaning:** Small caps offer higher upside potential but carry far higher dispersion and liquidity risk; risk management must be size-aware.

---

## Finding 13 — Bitcoin and Ethereum context: both rose modestly, with a deep mid-period drawdown

| Coin | First | Last | Period change | Period high | Period low |
|---|---|---|---|---|---|
| BTC | $74,976 | $82,325 | **+9.80%** | $86,651 (2026-09-21) | $58,640 (2026-06-30) |
| ETH | $2,294.25 | $2,459.09 | **+7.18%** | $2,767.76 (2026-09-21) | $1,554.42 (2026-06-05) |
| SOL | $84.52 | $105.89 | +25.28% | $122.85 (2026-09-27) | $61.68 (2026-06-06) |
| BNB | $626.19 | $731.17 | +16.76% | $803.60 (2026-09-21) | $546.63 (2026-06-30) |
| XRP | $1.42 | $1.34 | −5.63% | $1.58 (2026-09-22) | $0.9977 (2026-08-16) |
| ZEC | $309.39 | $1,239.19 | +300.53% | $1,607.40 (2026-09-27) | $309.39 (2026-04-21) |

BTC drew down **−21.8%** from its first-snapshot price to the June 30 low, then rallied **+47.8%** to the September 21 high before easing to $82,325.

---

## Finding 14 — Data quality is good overall but has specific, documented gaps

- **17,600** clean rows, **0** duplicate `(date, crypto_id)` keys, **0** negative prices/market caps/volumes.
- **2 missing snapshot dates** in the source: 2026-08-27 and 2026-09-29.
- **78 rows** have no 24h price change (USYC 50, JTRSY 16, FIGR_HELOC 12) → kept as NULL / `No Data`.
- **93 rows** have invalid 24h high/low (zero) — all tokenised funds (USYC 66, JTRSY 16, EUTBL 6, FIGR_HELOC 4, EURSAFO 1).
- **618 rows** show `current_price` outside the reported [low, high] (109 coins) — kept and flagged as `price_outside_range`.
- **1,155 rows** across 9 coins have zero trading volume — real zeros for tokenised funds, kept as 0.
- **43 coins** left the dataset before the final date and **56 unique IDs** are not present on both endpoint dates, so the panel is unbalanced; trend comparisons must state the coin universe used.

---

## So what? — Analyst takeaway for the dashboard

1. **For market watchers:** headline performance is dominated by BTC/ETH; track breadth (gainers/losers), total market cap and concentration to see what is really happening underneath.
2. **For risk analysis:** volatility tiers and turnover ratios reveal that "big" and "liquid" are different concepts; stablecoins are the low-volatility, high-turnover end of the market.
3. **For screening:** rank-change, return dispersion and volume/market-cap ratio identify emerging winners and deteriorating assets — but these are historical descriptions, not predictions.
4. **For data governance:** always publish the snapshot range, missing dates, coin-universe rules and NULL handling alongside any crypto KPI, because the top-100 universe changes constantly.

---

*All figures verified against `data/cleaned/crypto_market_clean.csv`; see `documentation/insights_calculations.txt` for the exact computation log and `documentation/sql_query_results.md` for the SQL evidence.*
