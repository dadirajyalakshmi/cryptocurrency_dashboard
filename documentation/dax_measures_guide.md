# DAX Measures Guide (Beginner-Friendly)

The complete measure library is in **`powerbi/dax_measures.dax`**. Paste measures into Power BI Desktop via **Modeling → New measure** (or the Data pane → right-click table → New measure).

**Model assumed:** `Fact_Crypto_Market` is connected many-to-one to `Dim_Date[date]` and `Dim_Cryptocurrency[crypto_id]`. `Dim_Date` is marked as the official date table.

> **Golden rule:** market cap and volume are **snapshots**. Adding them across 176 dates would count the same coin 176 times. All overview KPIs below first find the latest date in the filter context and then calculate only on that date.

---

## 1. Helper measures

| Measure | DAX | Plain-English explanation | Expected value |
|---|---|---|---|
| Latest Snapshot Date | `MAX ( Fact_Crypto_Market[date] )` | Looks at the dates visible after slicers/filters and returns the newest one. Every KPI uses this so cards always describe the latest day in the selection. | 2026-10-15 (no filters) |
| Last Data Refresh (UTC) | `MAX ( Fact_Crypto_Market[last_updated_utc] )` | The timestamp of the most recent source update. Put it in a card labelled "Last data refresh". | 2026-10-15 20:42:51 |
| Last Data Refresh Label | `"Last refreshed: " & FORMAT(MAX(...), "dd mmm yyyy HH:nn") & " UTC"` | Same as above but returns a ready-to-read text label. | "Last refreshed: 15 Oct 2026 20:42 UTC" |
| Selected Cryptocurrency | `SELECTEDVALUE ( Dim_Cryptocurrency[name], "All Cryptocurrencies" )` | If exactly one coin is selected in a slicer, returns its name; otherwise shows "All Cryptocurrencies". Use in dynamic titles. | "Bitcoin" when BTC selected |
| Dynamic Title - Top 10 Market Cap | `"Top 10 Cryptocurrencies by Market Cap — " & FORMAT([Latest Snapshot Date], "dd mmm yyyy")` | Builds a chart title that updates when the date slicer changes. In Format visual → Title → fx → select this measure. | "Top 10 Cryptocurrencies by Market Cap — 15 Oct 2026" |
| Missing Source Dates | `CALCULATE(COUNTROWS(Dim_Date), Dim_Date[has_data] = FALSE)` | Counts calendar days with no market snapshot. | 2 (2026-08-27, 2026-09-29) |

---

## 2. Market Overview KPIs (snapshot-based)

Every measure here starts with `VAR LatestDate = [Latest Snapshot Date]` and then applies `CALCULATE(..., Fact_Crypto_Market[date] = LatestDate)`.

| # | Measure | DAX (core) | What it means | Validation on 2026-10-15 |
|---|---|---|---|---|
| 1 | Total Cryptocurrencies | `CALCULATE(DISTINCTCOUNT(Fact[crypto_id]), Fact[date]=LatestDate)` | Counts unique coins in the latest snapshot, not rows across all history. | **100** |
| 2 | Total Market Capitalization | `CALCULATE(SUM(Fact[market_cap_usd]), Fact[date]=LatestDate)` | Sums the market value of all coins on that one day. | **$2,798,324,382,944** |
| 3 | Total Trading Volume | `CALCULATE(SUM(Fact[trading_volume_usd]), Fact[date]=LatestDate)` | Sums 24h trading volume on that one day. | **$185,671,555,382** |
| 4 | Average 24h Price Change | `CALCULATE(AVERAGE(Fact[price_change_pct_24h]), Fact[date]=LatestDate)` | Average percentage move of all coins that day; blanks (NULL) are ignored automatically. | **1.419%** |
| 5 | Highest Cryptocurrency Price | `CALCULATE(MAX(Fact[current_price_usd]), Fact[date]=LatestDate)` | Price of the most expensive coin (per unit). | **$82,325.00** (BTC) |
| 6 | Lowest Cryptocurrency Price | `CALCULATE(MIN(Fact[current_price_usd]), Fact[date]=LatestDate)` | Price of the cheapest coin (per unit). | **$0.00000165** (HTX) |
| 7 | Total Market Gainers | `CALCULATE(COUNTROWS(Fact), Fact[date]=LatestDate, Fact[price_change_pct_24h] > 0)` | Counts coins whose 24h change is positive. | **68** |
| 8 | Total Market Losers | `CALCULATE(COUNTROWS(Fact), Fact[date]=LatestDate, Fact[price_change_pct_24h] < 0)` | Counts coins whose 24h change is negative. | **30** |
| 9 | Best Performing Cryptocurrency | `VAR BestChange = CALCULATE(MAX(...), Fact[date]=LatestDate) ... CONCATENATEX(BestRows, RELATED(Dim_Cryptocurrency[symbol]), ", ")` | Finds the highest 24h change, keeps rows matching it, and joins their ticker symbols (handles ties). `RELATED` pulls the symbol from the dimension table. | **AKE** |
| 10 | Worst Performing Cryptocurrency | same as #9 using `MIN(...)` | Finds the lowest 24h change and returns the ticker. | **BTW** |
| — | Best Performer 24h Change % | `CALCULATE(MAX(Fact[price_change_pct_24h]), Fact[date]=LatestDate)` | The best performer's percentage change. | **+17.28%** |
| — | Worst Performer 24h Change % | `CALCULATE(MIN(Fact[price_change_pct_24h]), Fact[date]=LatestDate)` | The worst performer's percentage change. | **−14.13%** |

**Why `CALCULATE`?** `CALCULATE` changes the filter context for the calculation inside it. Here it says: "ignore whatever other dates are in the visual, and calculate using only the latest date".

---

## 3. Advanced analytical measures

| Measure | DAX | Plain-English explanation | Validation |
|---|---|---|---|
| Market Capitalization Dominance % | `DIVIDE(CoinMarketCap, TotalMarketCap)` where the denominator uses `ALL(Dim_Cryptocurrency)` and `ALL(Fact[rank_category])` | The coin's share of the total top-100 market cap. The denominator removes row/coin filters (but keeps the date context and any date slicer). | BTC **59.13%**, ETH **10.73%** |
| Trading Volume Share % | same pattern with `trading_volume_usd` | The coin's share of all 24h volume that day. | USDT **40.47%** |
| Volume-to-Market-Cap Ratio | `DIVIDE([Total Trading Volume], [Total Market Capitalization])` | How much of the market's value changed hands in 24h. | **0.0664** (6.64%) |
| Previous Day Price | `CALCULATE(SUM(Fact[current_price_usd]), DATEADD(Dim_Date[date], -1, DAY))` | Shifts the date filter back one calendar day, then reads the price. Use in visuals with a single date row or a date axis. If the previous calendar day has no snapshot (e.g. after 2026-08-27), it returns BLANK — honest, not invented. | BTC on 2026-10-15: prev day (10-14) = **$81,686** |
| Daily Price Change | `SUM(Fact[current_price_usd]) - [Previous Day Price]` | Today's price minus yesterday's price in USD. Use with one coin in context. | BTC 10-15: **+$639** |
| Daily Return % | `DIVIDE([Daily Price Change], [Previous Day Price])` | Same change expressed as a percentage. | BTC 10-15: **+0.78%** |
| Avg Price 7-Day | `CALCULATE(AVERAGE(Fact[current_price_usd]), DATESINPERIOD(Dim_Date[date], EndDate, -7, DAY))` | A moving average: takes the last 7 calendar days ending at the last visible date and averages the price. Use with one coin selected. | BTC ending 10-15: **$82,595.86** |
| Avg Price 30-Day | same with `-30` | 30-calendar-day moving average. Because 2026-09-29 has no snapshot, the window contains 29 rows. | BTC ending 10-15: **$83,174.79** |
| Historical Highest Price | `CALCULATE(MAX(Fact[current_price_usd]), ALLSELECTED(Dim_Date[date]))` | The highest price of the coin in the selected date range. `ALLSELECTED` removes the row-by-row date filter (so every row shows the period high) while respecting slicers. Use per coin. | BTC: **$86,651** (2026-09-21) |
| Historical Lowest Price | `CALCULATE(MIN(Fact[current_price_usd]), ALLSELECTED(Dim_Date[date]))` | The lowest price in the selected period. | BTC: **$58,640** (2026-06-30) |
| Return Volatility (Std Dev %) | `STDEV.SX(VALUES(Dim_Date[date]), [Daily Return %])` | Measures how much daily returns bounce around their average. Sample standard deviation ignores BLANK returns (e.g. dates right after missing snapshot days). **Descriptive, not predictive.** | BTC ≈ **2.03%** daily; ETH ≈ 2.74%; SOL ≈ 3.17% |
| Avg 24h Volatility % | `AVERAGE(Fact[volatility_pct_24h])` | Average intraday range `(high − low) / low × 100` over the visible dates. BLANK (invalid high/low) rows are ignored. | BTC **2.746%**, ETH **3.590%**, SOL **4.188%** |
| Current Rank | `AVERAGE(Fact[rank])` | The coin's rank in the current date row. | BTC on 10-15: 1 |
| Previous Day Rank | `CALCULATE(AVERAGE(Fact[rank]), DATEADD(Dim_Date[date], -1, DAY))` | Rank on the previous calendar day. | BTC: 1 |
| Market Rank Change | `[Previous Day Rank] - [Current Rank]` | Positive = moved up (e.g. 5 → 3 = +2); negative = slipped down. | BTC: 0 |
| Latest Price / Market Cap / 24h Change % / High / Low | `CALCULATE(SUM(Fact[...]), Fact[date]=LatestDate)` | Detail-page helper measures for a single selected coin (card visuals on the asset page). | BTC on 2026-10-15: price $82,325 · market cap $1.654T · 24h change +0.73% · 24h high $82,508 · 24h low $79,806 |

> Blank high/low rows exist only for illiquid funds, so the "Latest 24h High/Low" card is blank for those coins — which is the correct behaviour (no invented values).

---

## 4. How we validated the DAX logic

The DAX measures were cross-checked against Python/SQL calculations on the cleaned dataset:

| Check | DAX expects | Python/SQL result | Match |
|---|---|---|---|
| Latest snapshot date | 2026-10-15 | 2026-10-15 | ✅ |
| Total market cap | $2,798,324,382,944 | $2,798,324,382,944 | ✅ |
| Total volume | $185,671,555,382 | $185,671,555,382 | ✅ |
| Average 24h change | 1.419% | 1.419% | ✅ |
| Gainers / Losers | 68 / 30 | 68 / 30 | ✅ |
| BTC dominance | 59.13% | 59.13% | ✅ |
| USDT volume share | 40.47% | 40.47% | ✅ |
| BTC recent 7-day average (calendar) | $82,595.86 | $82,595.86 | ✅ |
| BTC recent 30-day calendar average | $83,174.79 | $83,174.79 | ✅ |
| BTC daily-return std-dev (DATEADD-style, 173 returns) | 2.028% | 2.028% | ✅ |

---

## 5. Formatting & display recommendations

| Measure type | Format |
|---|---|
| Market cap, volume, prices ≥ $1 | Currency `$#,##0.00` or `$#,##0,,.00 "B"` for cards in billions |
| Very small prices | Scientific or custom `$0.00000000` (for HTX etc.) |
| Percentages | `0.00%` (DAX stores 1.419% as 0.01419) |
| Volatility / ratios | `0.000` or `0.00%` depending on the measure |
| Dates | Short date `dd mmm yyyy` |
| Conditional colours | Positive returns green `#22C55E`, negative red `#EF4444` (Format → Conditional formatting → Font colour → Rules: greater than 0 → green, less than 0 → red) |

**Important disclaimer for the risk page:** Volatility and return measures are **descriptive summaries of historical data**. They do not predict future prices or guarantee future performance.
