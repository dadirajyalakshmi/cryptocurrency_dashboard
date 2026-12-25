# DAX Measures Guide (Beginner-Friendly)

The complete measure library is in **`powerbi/dax_measures.dax`** — **78 measures** in six groups, all wired into the Power BI model (`powerbi/Crypto_Market_Intelligence.pbix` / `.pbit`). Paste a measure into Power BI Desktop via **Modeling → New measure** (or the Data pane → right-click `_Measures` → New measure).

**Model assumed:** `Fact_Crypto_Market` (17,600 rows, grain = coin per day) is connected many-to-one to `Dim_Date[date]` (178 rows) and `Dim_Cryptocurrency[crypto_id]` (143 rows). `Dim_Date` is marked as the official date table. All measures live in the dedicated `_Measures` table.

> **Golden rule — snapshots are not additive.** Market cap, price and volume are *point-in-time snapshots*. Adding `market_cap_usd` across 176 dates would count the same coin 176 times. Almost every KPI therefore starts with `VAR LatestDate = [Latest Snapshot Date]` and then evaluates only on that date: `CALCULATE ( ..., Fact_Crypto_Market[date] = LatestDate )`.

---

## Library at a glance

| Group | Measures | Used on | Purpose |
|---|---|---|---|
| 0. Helper measures | 6 | everywhere | Latest date, refresh label, selected coin, dynamic title |
| 1. Market overview KPIs | 12 | Executive Overview | Snapshot KPIs for the latest day in context |
| 2. Advanced analytical measures | 20 | Drill-through, Risk page | Dominance, returns, moving averages, volatility, rank |
| 3. Additional report measures | 28 | Pages 1–4 | Display labels, period growth, period performance, volatility stats |
| 4. Concentration & headline shares | 4 | Executive Overview, Risk page | BTC dominance, BTC+ETH, top-10, USDT volume share |
| 5. Coin Explorer guarded measures | 8 | Performance Analysis | Single-coin cards that say "Pick a coin" on *All* |
| **Total** | **78** | | |

`powerbi/dax_measures.dax` is the single source of truth. The annotations after `--` in that file explain each formula inline.

---

## 0. Helper measures (6)

| Measure | DAX | Plain-English explanation | Expected value (no filters) |
|---|---|---|---|
| Latest Snapshot Date | `MAX ( Fact_Crypto_Market[date] )` | Newest date visible after slicers/filters. Every KPI uses this so cards always describe the latest day in the selection. | 2026-10-15 |
| Last Data Refresh (UTC) | `MAX ( Fact_Crypto_Market[last_updated_utc] )` | Timestamp of the most recent source refresh. | 2026-10-15 20:42:51 |
| Last Data Refresh Label | `"Last refreshed: " & FORMAT ( MAX ( Fact_Crypto_Market[last_updated_utc] ), "dd mmm yyyy HH:nn" ) & " UTC"` | Same value as a ready-to-display text label. | "Last refreshed: 15 Oct 2026 20:42 UTC" |
| Selected Cryptocurrency | `SELECTEDVALUE ( Dim_Cryptocurrency[name], "All Cryptocurrencies" )` | If exactly one coin is selected in a slicer, returns its name; otherwise the fallback text. Useful in dynamic titles. | "All Cryptocurrencies" |
| Dynamic Title - Top 10 Market Cap | `"Top 10 Cryptocurrencies by Market Cap — " & FORMAT ( [Latest Snapshot Date], "dd mmm yyyy" )` | Builds a chart title that updates when the date slicer changes. In Format visual → Title → fx → select this measure. | "Top 10 Cryptocurrencies by Market Cap — 15 Oct 2026" |
| Missing Source Dates | `CALCULATE ( COUNTROWS ( Dim_Date ), Dim_Date[has_data] = FALSE )` | Counts calendar days with no market snapshot. | 2 (2026-08-27, 2026-09-29) |

---

## 1. Market overview KPIs (12)

Every measure here starts with `VAR LatestDate = [Latest Snapshot Date]` and applies `Fact_Crypto_Market[date] = LatestDate` inside `CALCULATE`.

| # | Measure | DAX (core idea) | What it means | Validation on 2026-10-15 |
|---|---|---|---|---|
| 1 | Total Cryptocurrencies | `CALCULATE ( DISTINCTCOUNT ( Fact_Crypto_Market[crypto_id] ), Fact_Crypto_Market[date] = LatestDate )` | Counts unique coins in the latest snapshot, not rows across all history. | **100** |
| 2 | Total Market Capitalization | `CALCULATE ( SUM ( Fact_Crypto_Market[market_cap_usd] ), Fact_Crypto_Market[date] = LatestDate )` | Sums the market value of all coins on that one day. | **$2,798,324,382,944** |
| 3 | Total Trading Volume | `CALCULATE ( SUM ( Fact_Crypto_Market[trading_volume_usd] ), Fact_Crypto_Market[date] = LatestDate )` | Sums 24h trading volume on that one day. | **$185,671,555,382** |
| 4 | Average 24h Price Change | `CALCULATE ( AVERAGE ( Fact_Crypto_Market[price_change_pct_24h] ), Fact_Crypto_Market[date] = LatestDate )` | Average percentage move of all coins that day. NULLs (78 rows overall) are ignored automatically by AVERAGE. | **1.419%** |
| 5 | Highest Cryptocurrency Price | `CALCULATE ( MAX ( Fact_Crypto_Market[current_price_usd] ), Fact_Crypto_Market[date] = LatestDate )` | Price of the most expensive coin (per unit). | **$82,325.00** (BTC) |
| 6 | Lowest Cryptocurrency Price | `CALCULATE ( MIN ( Fact_Crypto_Market[current_price_usd] ), Fact_Crypto_Market[date] = LatestDate )` | Price of the cheapest coin (per unit). | **$0.00000165** (HTX) |
| 7 | Total Market Gainers | `CALCULATE ( COUNTROWS ( Fact_Crypto_Market ), Fact_Crypto_Market[date] = LatestDate, Fact_Crypto_Market[price_change_pct_24h] > 0 )` | Counts coins whose 24h change is positive. | **68** |
| 8 | Total Market Losers | same with `< 0` | Counts coins whose 24h change is negative. | **30** |
| 9 | Best Performing Cryptocurrency | `VAR BestChange = CALCULATE ( MAX ( Fact_Crypto_Market[price_change_pct_24h] ), Fact_Crypto_Market[date] = LatestDate )` then `CONCATENATEX ( FILTER ( ALLSELECTED ( Fact_Crypto_Market ), Fact_Crypto_Market[date] = LatestDate && Fact_Crypto_Market[price_change_pct_24h] = BestChange ), RELATED ( Dim_Cryptocurrency[symbol] ), ", " )` | Finds the highest 24h change, keeps the fact rows that match it (inside the user's current selection via `ALLSELECTED`) and joins their ticker symbols (so ties are handled). `RELATED` pulls the symbol from the dimension table. | **AKE** |
| 10 | Worst Performing Cryptocurrency | same as #9 using `MIN ( ... )` | Finds the lowest 24h change and returns the ticker. | **BTW** |
| 11 | Best Performer 24h Change % | `CALCULATE ( MAX ( Fact_Crypto_Market[price_change_pct_24h] ), Fact_Crypto_Market[date] = LatestDate )` | The best performer's percentage change (stored as percentage points, e.g. 17.28). | **+17.28%** |
| 12 | Worst Performer 24h Change % | `CALCULATE ( MIN ( Fact_Crypto_Market[price_change_pct_24h] ), Fact_Crypto_Market[date] = LatestDate )` | The worst performer's percentage change. | **−14.13%** |

**Why `CALCULATE`?** `CALCULATE` changes the filter context for the expression inside it. Here it says: "ignore whatever dates are on the visual axis and calculate using only the latest snapshot date".

---

## 2. Advanced analytical measures (20)

### 2.1 Concentration and liquidity

| Measure | DAX (core idea) | Plain-English explanation | Validation |
|---|---|---|---|
| Market Capitalization Dominance % | `DIVIDE ( [coin market cap on LatestDate], CALCULATE ( SUM ( market_cap_usd ), date = LatestDate, ALL ( Dim_Cryptocurrency ), ALL ( Fact_Crypto_Market[rank_category] ) ) )` | The coin's share of the total top-100 market cap. The denominator removes row/coin and size-tier filters (but keeps the date context and date slicer), so it always means "share of the latest top 100". | BTC **59.13%**, ETH **10.73%** |
| Trading Volume Share % | Same pattern with `trading_volume_usd`. | The coin's share of all 24h volume that day. | USDT **40.47%** |
| Volume-to-Market-Cap Ratio | `DIVIDE ( [Total Trading Volume], [Total Market Capitalization] )` | How much of the market's value changed hands in 24h ("turnover"). | **0.0664** (6.64%) |

### 2.2 Price change, returns and moving averages

| Measure | DAX (core idea) | Plain-English explanation | Validation |
|---|---|---|---|
| Previous Day Price | `VAR AnchorDate = MAX ( Dim_Date[date] )` `VAR PrevDate = CALCULATE ( MAX ( Dim_Date[date] ), Dim_Date[date] < AnchorDate )` `RETURN CALCULATE ( SUM ( Fact_Crypto_Market[current_price_usd] ), Dim_Date[date] = PrevDate )` | Reads the price on the **previous available snapshot day** before the anchor date. Using `MAX ( date ) < AnchorDate` instead of a fixed `-1 day` means it looks across calendar gaps sensibly; it never invents a price for a missing day. Use on a visual with one date per row or one coin in context. | BTC on 2026-10-15: previous available day 2026-10-14 = **$81,686** |
| Daily Price Change | `VAR LatestP = [Latest Price]` `VAR PrevP = [Previous Day Price]` `RETURN IF ( NOT ISBLANK ( LatestP ) && NOT ISBLANK ( PrevP ), LatestP - PrevP )` | Today's price minus the previous day's price in USD. Returning BLANK when either side is missing avoids fake −100% moves. | BTC 10-15: **+$639.00** |
| Daily Return % | `DIVIDE ( [Daily Price Change], [Previous Day Price] )` | Same change expressed as a fraction (0.0078 = +0.78%). | BTC 10-15: **+0.78%** |
| Avg Price 7-Day | `VAR EndDate = MAX ( Dim_Date[date] )` `RETURN CALCULATE ( AVERAGE ( Fact_Crypto_Market[current_price_usd] ), DATESINPERIOD ( Dim_Date[date], EndDate, -7, DAY ) )` | Moving average: the last 7 calendar days ending on the last visible date. Use with one coin selected. | BTC ending 10-15: **$82,595.86** |
| Avg Price 30-Day | Same with `-30` | 30-calendar-day moving average. Because 2026-09-29 has no snapshot, the window contains 29 rows. | BTC ending 10-15: **$83,174.79** |
| Historical Highest Price | `CALCULATE ( MAX ( Fact_Crypto_Market[current_price_usd] ), ALLSELECTED ( Dim_Date[date] ) )` | Highest price of the coin in the selected date range. `ALLSELECTED` removes the row-by-row date filter (so every row shows the period high) while still respecting slicers. | BTC: **$86,651** (2026-09-21) |
| Historical Lowest Price | `CALCULATE ( MIN ( Fact_Crypto_Market[current_price_usd] ), ALLSELECTED ( Dim_Date[date] ) )` | Lowest price in the selected period. | BTC: **$58,640** (2026-06-30) |

> **Beginner note:** The dataset has two different "24h change" numbers: `price_change_pct_24h` (reported by the data source, CoinGecko) and `[Daily Return %]` (computed by us from consecutive snapshot prices). On the BTC drill-through page they differ slightly (**+0.73%** source vs **+0.78%** computed) because the source's rolling 24h window is not exactly the gap between two daily snapshots. Both are shown, clearly labelled.

### 2.3 Volatility

| Measure | DAX | Plain-English explanation | Validation |
|---|---|---|---|
| Return Volatility (Std Dev %) | `STDEVX.S ( VALUES ( Dim_Date[date] ), [Daily Return %] ) * 100` | Sample standard deviation of daily returns across the visible dates, from 173 non-blank daily returns per long-running coin. `STDEVX.S` iterates over each date value, evaluates `[Daily Return %]` in that day's context and computes the sample standard deviation (N−1). BLANK returns (date after a missing snapshot, or first date) are ignored. Multiplied by 100 so the result is in percentage points; the visual format is `0.00"%"` (a *literal* % sign, so 2.03 displays as **2.03%**). **Descriptive, not predictive.** | BTC **2.03%**, ETH **2.74%**, SOL **3.17%**, ZEC **7.17%**, M **9.55%** — identical to pandas `std(ddof=1) * 100` |
| Avg 24h Volatility % | `AVERAGE ( Fact_Crypto_Market[volatility_pct_24h] )` | Average intraday range `(high − low) / low × 100` over the visible dates. The source column is stored **already in percentage points** (BTC = 2.746, USDT = 0.0389). BLANK rows (invalid zero high/low) are ignored. | BTC **2.746%**, ETH **3.590%**, SOL **4.188%**; test coin Aave = 5.87% on Explorer card |

### 2.4 Rank measures

| Measure | DAX | Plain-English explanation | Validation |
|---|---|---|---|
| Current Rank | `VAR LatestDate = [Latest Snapshot Date]` `RETURN CALCULATE ( AVERAGE ( Fact_Crypto_Market[rank] ), Fact_Crypto_Market[date] = LatestDate )` | The coin's top-100 rank on the latest snapshot date in context (1 = largest market cap). | BTC: **1** |
| Previous Day Rank | `VAR AnchorDate = MAX ( Dim_Date[date] )` `VAR PrevDate = CALCULATE ( MAX ( Dim_Date[date] ), Dim_Date[date] < AnchorDate )` `RETURN CALCULATE ( AVERAGE ( Fact_Crypto_Market[rank] ), Dim_Date[date] = PrevDate )` | Rank on the previous available snapshot day. | BTC: **1** |
| Market Rank Change | `[Previous Day Rank] - [Current Rank]` | Positive = moved **up** the leaderboard (e.g. 5 → 3 = +2); negative = slipped down. | BTC: **0** |

### 2.5 Single-coin latest snapshot helpers (5)

Used by the hidden **Coin Drillthrough** page cards (one coin in context):

| Measure | Definition | BTC on 2026-10-15 |
|---|---|---|
| Latest Price | `CALCULATE ( SUM ( current_price_usd ), date = LatestDate )` | **$82,325.00** |
| Latest Market Cap | `CALCULATE ( SUM ( market_cap_usd ), date = LatestDate )` | **$1,654,638,552,086** ($1.65T) |
| Latest 24h Change % | `CALCULATE ( SUM ( price_change_pct_24h ), date = LatestDate )` | **+0.73%** |
| Latest 24h High | `CALCULATE ( SUM ( high_24h_usd ), date = LatestDate )` | **$82,508** |
| Latest 24h Low | `CALCULATE ( SUM ( low_24h_usd ), date = LatestDate )` | **$79,806** |

> High/low rows exist only for illiquid tokenised funds, so the "Latest 24h High/Low" card is blank for those coins — the correct behaviour (no invented values).

---

## 3. Additional report measures (28)

These measures power the KPI cards, labels and charts on the four visible pages.

### 3.1 Friendly labels

| Measure | Definition | Displays as |
|---|---|---|
| Market Breadth Label | `[Total Market Gainers] & " gainers  /  " & [Total Market Losers] & " losers"` | "68 gainers  /  30 losers" |
| Best Performer Label | `[Best Performing Cryptocurrency] & "  " & FORMAT ( [Best Performer 24h Change %] / 100, "+0.00%;-0.00%;0.00%" )` | "AKE  +17.28%" |
| Worst Performer Label | Same with worst performer | "BTW  -14.13%" |
| Period Breadth Label | `[Coins with Positive Period Return] & " up  /  " & [Coins with Negative Period Return] & " down"` | "52 up  /  33 down" |
| Best Period Performer Label | `[Best Period Performer] & "  " & FORMAT ( [Best Period Return %], "+0.00%;-0.00%;0.00%" )` | "ZEC  +300.53%" |
| Worst Period Performer Label | Same with worst performer | "M  -80.82%" |

> **Scale note:** `price_change_pct_24h` is stored in **percentage points** (17.28), so the label divides by 100 before applying the `%` format. `Period Return %` is a true fraction (3.0053), so its label formats the fraction directly.

### 3.2 Market trend / period summary

| Measure | Definition | Validation (full range) |
|---|---|---|
| Period Avg 24h Change % | `AVERAGE ( Fact_Crypto_Market[price_change_pct_24h] )` — recalculation per month powers the monthly bar chart | Overall **+0.256%**; September **+0.864%** (best), October **−0.278%** (weakest); June −0.102% |
| Market Cap at Range Start | Total market cap evaluated on `MIN ( Dim_Date[date] )` | **$2,554,511,598,674** (21 Apr 2026) |
| Market Cap at Range End | Total market cap evaluated on `MAX ( Dim_Date[date] )` | **$2,798,324,382,944** (15 Oct 2026) |
| Market Cap Growth (Period) % | `DIVIDE ( [Market Cap at Range End] - [Market Cap at Range Start], [Market Cap at Range Start] )` | **+9.54%** |
| Period Peak Market Cap | `MAXX ( VALUES ( Dim_Date[date] ), [Total Market Capitalization] )` | **$2,964,204,322,019** |
| Peak Market Cap Date | `CONCATENATEX ( FILTER ( VALUES ( Dim_Date[date] ), [Total Market Capitalization] = [Period Peak Market Cap] ), FORMAT ( Dim_Date[date], "dd mmm yyyy" ), ", " )` | **21 Sep 2026** |
| Period Peak 24h Volume | `MAXX ( VALUES ( Dim_Date[date] ), [Total Trading Volume] )` | **$371,300,926,082** (4 Jun 2026) |
| Avg Daily Volume (Period) | `AVERAGEX ( VALUES ( Dim_Date[date] ), [Total Trading Volume] )` | **$129,270,376,295** |

> **Why the date-filtering trick in `Market Cap at Range Start`?** `[Total Market Capitalization]` already reduces to the *latest* date. Setting `Dim_Date[date] = FirstDt` in `CALCULATE` moves "latest" to the first visible date, which lets the same KPI measure serve both ends of the range. This makes the growth KPI respond correctly to the page-2 date slicer.

### 3.3 Period return and leaderboard movement (per coin)

All period measures share the same careful date logic:

```dax
VAR VisibleMin = CALCULATE ( MIN ( Dim_Date[date] ), ALLSELECTED ( Dim_Date ) )
VAR VisibleMax = CALCULATE ( MAX ( Dim_Date[date] ), ALLSELECTED ( Dim_Date ) )
VAR FirstDt    = CALCULATE ( MIN ( Fact_Crypto_Market[date] ), REMOVEFILTERS ( Dim_Date ),
                             Fact_Crypto_Market[date] >= VisibleMin, Fact_Crypto_Market[date] <= VisibleMax )
VAR LastDt     = CALCULATE ( MAX ( Fact_Crypto_Market[date] ), REMOVEFILTERS ( Dim_Date ),
                             Fact_Crypto_Market[date] >= VisibleMin, Fact_Crypto_Market[date] <= VisibleMax )
```

`REMOVEFILTERS ( Dim_Date )` removes the per-coin/per-row date context so we can find *that coin's own* first and last snapshot inside the visible window. The final `IF` requires `FirstDt = VisibleMin && LastDt = VisibleMax`, so a coin that was listed only halfway through the period returns **BLANK** instead of a misleading partial-period return. That is why 52 + 33 = **87** coins have a period return (present on both 21 Apr and 15 Oct), not all 143.

| Measure | Definition (after the shared VAR block) | Validation |
|---|---|---|
| Period Return % | `DIVIDE ( LastPrice - FirstPrice, FirstPrice )` when both endpoints exist, otherwise BLANK | ZEC **+300.53%** ($309.39 → $1,239.19), M **−80.82%** ($4.26 → $0.82), BTC **+9.80%** |
| Period Rank Change | `FirstRank - LastRank` when both endpoints exist | QNT **+30** (67 → 37), ENA **+30**, NEAR **+28**, M **−37**, PI **−35** |
| Rebased Performance (Start = 100) | `DIVIDE ( CurrentPrice, FirstPrice ) * 100` where `FirstPrice` is the coin's first visible price | ZEC ends near **400**, BTC near **110** on the page-2 line chart |
| Coins with Positive Period Return | `COUNTROWS ( FILTER ( VALUES ( Dim_Cryptocurrency[crypto_id] ), [Period Return %] > 0 ) )` | **52** |
| Coins with Negative Period Return | same with `< 0` | **33** |
| Best Period Return % | `MAXX ( VALUES ( Dim_Cryptocurrency[crypto_id] ), [Period Return %] )` | **+300.53%** |
| Worst Period Return % | `MINX ( VALUES ( Dim_Cryptocurrency[crypto_id] ), [Period Return %] )` | **−80.82%** |
| Best Period Performer | `ADDCOLUMNS` adds `@Return = [Period Return %]` per coin; `TOPN ( 1, FILTER ( ..., NOT ISBLANK ( [@Return] ) ), [@Return], DESC )` picks the top; `CONCATENATEX ( ..., SELECTEDVALUE ( symbol ), ", " )` returns its ticker | **ZEC** |
| Worst Period Performer | Same with `TOPN ( 1, ..., [@Return], ASC )` | **M** |

### 3.4 Data-quality and volatility statistics

| Measure | Definition | Validation |
|---|---|---|
| Row Count | `COUNTROWS ( Fact_Crypto_Market )` | **17,600** |
| Zero Volume Rows | `CALCULATE ( COUNTROWS ( Fact_Crypto_Market ), Fact_Crypto_Market[trading_volume_usd] = 0 )` | **1,155** |
| Market Avg 24h Volatility % | `AVERAGE ( Fact_Crypto_Market[volatility_pct_24h] )` | **4.71%** |
| Highest Coin Avg Volatility % | `MAXX ( FILTER ( VALUES ( crypto_id ), valid volatility days >= 30 ), [Avg 24h Volatility %] )` | **51.09%** (LAB) |
| Lowest Coin Avg Volatility % | same with `MINX` | **0.0000%** (BUIDL) |

> **Why the `>= 30 valid days` filter?** A coin listed for only a few days could show an extreme average range from one spike. Requiring at least 30 valid volatility days keeps the "most/calmest volatile coin" cards fair. Coins with fewer days (e.g. recent listings) are excluded from these two cards only; the 17,600-row regime donut still counts every coin-day as "Insufficient Data" when high/low are invalid.

---

## 4. Concentration & headline share measures (4)

Self-contained measures used on cards that have **no coin filter**: the coin filter is applied *inside* the measure.

| Measure | DAX | Validation on 2026-10-15 |
|---|---|---|
| BTC Dominance % | `DIVIDE ( CALCULATE ( [Total Market Capitalization], Dim_Cryptocurrency[crypto_id] = "bitcoin" ), [Total Market Capitalization] )` | **59.13%** |
| BTC + ETH Dominance % | Same with `Dim_Cryptocurrency[crypto_id] IN { "bitcoin", "ethereum" }` in the numerator | **69.86%** |
| Top 10 Dominance % | `DIVIDE ( CALCULATE ( [Total Market Capitalization], Fact_Crypto_Market[rank] <= 10 ), [Total Market Capitalization] )` | **90.53%** |
| USDT Volume Share % | `CALCULATE ( [Trading Volume Share %], Dim_Cryptocurrency[crypto_id] = "tether" )` | **40.47%** |

---

## 5. Coin Explorer guarded measures (8)

The four **Coin Explorer** cards on the *Performance Analysis* page only make sense for **one** selected coin. On the default "All" state they show a friendly **"Pick a coin"** prompt instead of a misleading market-wide total.

### 5.1 Guarded numeric measures

```dax
Explorer Latest Price       = IF ( HASONEVALUE ( Dim_Cryptocurrency[crypto_id] ), [Latest Price] )
Explorer Latest Market Cap  = IF ( HASONEVALUE ( Dim_Cryptocurrency[crypto_id] ), [Latest Market Cap] )
Explorer Period Return %    = IF ( HASONEVALUE ( Dim_Cryptocurrency[crypto_id] ), [Period Return %] )
Explorer Avg 24h Volatility % = IF ( HASONEVALUE ( Dim_Cryptocurrency[crypto_id] ), [Avg 24h Volatility %] )
```

`HASONEVALUE` returns TRUE only when the slicer/cross-filter leaves exactly one `crypto_id`. With "All" the result is BLANK.

### 5.2 Display measures (text cards)

| Measure | Behaviour | Example when one coin is selected |
|---|---|---|
| Explorer Price Display | Compact currency: `$1.65T`, `$2.42B`, `$157.01`, depending on magnitude | Aave → **$157.01** |
| Explorer Market Cap Display | Same compact currency ladder for market cap | Aave → **$2.42B** |
| Explorer Return Display | `FORMAT ( v, "+0.00%;-0.00%;0.00%" )` on the fractional `Period Return %` | Aave → **+73.63%** |
| Explorer Volatility Display | `FORMAT ( v, "0.00" ) & "%"` — **literal** `%` appended because `Avg 24h Volatility %` is already in percentage points | Aave → **5.87%** |

When the slicer is on "All", all four display measures return **"Pick a coin"**; if a coin legitimately has no value they return **"n/a"**.

> **Bug fixed & verified:** an earlier draft used `FORMAT ( v, "0.00%" )` for Explorer Volatility Display. Because `v` is already in percentage points, that rendered 5.87 as "587.00%". The released measure appends a literal `%`. Verified in the saved PBIX by selecting *Aave* in the slicer — the card shows **5.87%** while price, market cap and return show **$157.01**, **$2.42B**, **+73.63%**.

---

## 6. How we validated the DAX logic

Every DAX measure was cross-checked against Python/SQL calculations on the cleaned dataset, both in the Desktop authoring session and in the exported PDF.

| Check | DAX | Python / SQL | Match |
|---|---|---|---|
| Latest snapshot date | 2026-10-15 | 2026-10-15 | ✅ |
| Total market cap | $2,798,324,382,944 | $2,798,324,382,944 | ✅ |
| Total volume | $185,671,555,382 | $185,671,555,382 | ✅ |
| Average 24h change | 1.419% | 1.419% | ✅ |
| Gainers / Losers | 68 / 30 | 68 / 30 | ✅ |
| Best / worst performer | AKE +17.28% / BTW −14.13% | AKE +17.275% / BTW −14.134% | ✅ |
| BTC dominance | 59.13% | 59.13% | ✅ |
| BTC + ETH dominance | 69.86% | 69.86% | ✅ |
| Top-10 dominance | 90.53% | 90.53% | ✅ |
| USDT volume share | 40.47% | 40.47% | ✅ |
| Period market cap growth | +9.54% | +9.54% | ✅ |
| Period breadth | 52 up / 33 down | 52 / 33 (of 87 coins present on both dates) | ✅ |
| Best / worst period return | ZEC +300.53% / M −80.82% | ZEC +300.53% / M −80.82% | ✅ |
| BTC 7-day average (calendar) | $82,595.86 | $82,595.86 | ✅ |
| BTC 30-day average (calendar) | $83,174.79 | $83,174.79 | ✅ |
| BTC daily-return std dev | 2.03% | 2.0279% (`std(ddof=1)*100`) | ✅ |
| ETH / SOL / ZEC / M daily-return std dev | 2.74% / 3.17% / 7.17% / 9.55% | 2.741% / 3.171% / 7.201% / 9.554% | ✅ |
| BTC avg intraday range | 2.746% | 2.746% | ✅ |
| BTC 10-15 daily price change / return | +$639.00 / +0.78% | 82325 − 81686 = +639; +0.782% | ✅ |
| BTC 10-15 previous day price | $81,686 | $81,686 | ✅ |
| Explorer card test (Aave) | $157.01 · $2.42B · +73.63% · 5.87% | verified in saved PBIX | ✅ |

---

## 7. Formatting & display conventions (used by the PBIX theme)

| Data type | Stored as | DAX display format | Example |
|---|---|---|---|
| Market cap, volume, prices | USD currency | `$#,##0.00` or compact `$#,##0.00,,,.00 "T"` / `"B"` / `"M"` | `$2.80T`, `$185.67bn` |
| Very small prices | USD currency | custom `$0.00000000` (or general for sub-cent coins) | `$0.00000165` |
| Fraction returns, dominance, growth (`Daily Return %`, `Period Return %`, `Market Capitalization Dominance %`, `Market Cap Growth (Period) %`) | fraction (`0.0954`) | `+0.00%;-0.00%;0.00%` or `0.00%` | `+9.54%` |
| Percentage-point columns and stats (`price_change_pct_24h` averages, `Avg 24h Volatility %`, `Market Avg 24h Volatility %`, `Return Volatility (Std Dev %)` after `*100`) | percentage points (`1.419`, `4.71`, `2.03`) | **literal** `%` sign: `+0.00"%";-0.00"%";0.00"%"` or `0.00"%"` | `+1.42%`, `2.03%` |
| Counts | integer | `#,##0` or `#,0` | `68`, `17,600` |
| Dates | date | `dd mmm yyyy` | `15 Oct 2026` |

**Theme colours used in the report**

| Role | Hex |
|---|---|
| Canvas background | `#0B1220` |
| Panel | `#111B2E` |
| Panel border / grid | `#1E2A44` |
| Primary text | `#E8EEF9` |
| Muted text | `#8EA0BD` |
| Positive / gains | `#22C55E` |
| Negative / losses | `#EF4444` |
| Sky (accent) / gold | `#38BDF8` / `#F59E0B` |
| Violet | `#A78BFA` |

Conditional formatting: positive returns green `#22C55E`, negative red `#EF4444` (Format → Conditional formatting → Font colour → Rules).

---

## 8. Beginner pitfalls this library avoids

1. **Summing snapshots.** Use `[Total Market Capitalization]` (latest day only), never `SUM ( market_cap_usd )` on a multi-day visual unless you intentionally want coin-days.
2. **`DATEADD ( -1, DAY )` vs previous available day.** `DATEADD` returns BLANK when the previous calendar day has no snapshot. `Previous Day Price` / `Previous Day Rank` instead pick the most recent snapshot `< anchor date`, so they survive the two missing calendar days honestly (while still never inventing a price for a missing day).
3. **`ALL` vs `ALLSELECTED` vs `REMOVEFILTERS`.** Dominance denominators use `ALL ( Dim_Cryptocurrency )` so tier filters don't distort "share of top 100". Period measures use `REMOVEFILTERS ( Dim_Date )` to look up each coin's own endpoints inside the user's selected window.
4. **Partial periods.** `Period Return %` and `Period Rank Change` return BLANK unless the coin exists on **both** window endpoints, so 43 late-listed coins don't pollute breadth or "best/worst" cards.
5. **One-coin measures on "All".** `HASONEVALUE` guards (section 5) prevent a meaningless sum across 100 coins; the text display measures turn that BLANK into "Pick a coin".
6. **`STDEVX.S` and blanks.** Use `STDEVX.S ( VALUES ( Dim_Date[date] ), [Daily Return %] )`; dates whose return is BLANK are ignored, which is why BTC's N is 173 (176 snapshot dates minus the first date and the two days after missing snapshots).
7. **Percentage points vs fractions.** The biggest silent bug is formatting a percentage-point value with `0.00%` (multiplies by 100) or a fraction with a literal `%` (does not multiply). Section 7 lists which measures are which.

> **Disclaimer:** All returns, volatility and dominance measures are **descriptive summaries of the 176 historical snapshots from 21 Apr to 15 Oct 2026**. They are not forecasts, trading signals or investment advice.
