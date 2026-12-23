# Data Quality & Validation Report

**Dataset:** Daily Crypto Tracker Dataset — historical top-100 snapshots (`top_100_cryptocurrency_market_historical.csv`)
**Source:** GitHub `UrvishAhir1/daily-crypto-tracker-dataset` (collected from the CoinGecko public API) · **Licence:** CC BY 4.0
**Downloaded:** 2026-12-23 · **Profiling script:** `python/01_data_profiling.py` · **Cleaning script:** `python/02_clean_data.py` · **Validation log:** `documentation/stage2_validation.txt`

---

## 1. Data-quality checklist

| # | Check | Expected | Actual result | Status |
|---|---|---|---|---|
| 1 | Unique cryptocurrencies (`id`) | Stable identity per coin | **143** unique IDs (144 symbols, 145 names in raw due to 2 mid-period renames) | ✅ Resolved — latest name/symbol applied per ID |
| 2 | Historical records | 176 dates × 100 coins | **17,600** raw = **17,600** clean rows | ✅ Pass |
| 3 | Date coverage | Continuous daily snapshots | **2026-04-21 → 2026-10-15**, 176 snapshots across 178 calendar days | ⚠️ 2 dates missing (documented) |
| 4 | Rows per date | 100 each | min 100 / max 100 / median 100 | ✅ Pass |
| 5 | Missing calendar dates | None | **2026-08-27, 2026-09-29** flagged `has_data = FALSE` in `Dim_Date`; no rows fabricated | ⚠️ Documented limitation |
| 6 | Missing values | Minimal, explainable | Only `price_change_percentage_24h`: **78** NULLs (USYC 50, JTRSY 16, FIGR_HELOC 12). Kept as NULL → `No Data` | ✅ Handled |
| 7 | Duplicate full rows | 0 | **0** | ✅ Pass |
| 8 | Duplicate `(fetch_date, id)` | 0 | **0** in raw and clean data; SQL query 15 returns 0 rows | ✅ Pass |
| 9 | Duplicate `(fetch_date, symbol)` | 0 | **0** | ✅ Pass |
| 10 | Invalid prices | No prices ≤ 0 | `current_price` min = **$0.0000016**, 0 zeros, 0 negatives | ✅ Pass |
| 11 | Negative market cap / volume | 0 | **0** negatives in market cap and volume | ✅ Pass |
| 12 | High/low sanity | `high_24h ≥ low_24h` | **0** violations; **93** rows have high = low = 0 (illiquid funds) → set to NULL, volatility `Insufficient Data` | ✅ Handled |
| 13 | Price range consistency | `price_range_24h = high − low` | **0** mismatches > $0.01 in raw; recalculated from cleaned high/low | ✅ Pass |
| 14 | `current_price` inside [low, high] | Should be inside | **618** rows outside (109 coins) — snapshot timing / zero-range artefacts; rows kept and flagged `price_outside_range = TRUE` | ⚠️ Flagged |
| 15 | Zero trading volume | Real zero or missing? | **1,155** rows across 9 tokenised funds; treated as real zeros (kept) | ✅ Documented |
| 16 | Volume/market-cap ratio | `volume ÷ market_cap` | **0** mismatches > 0.0001 | ✅ Pass |
| 17 | Ranks | Exactly 1–100 per snapshot | Verified TRUE for all 176 dates | ✅ Pass |
| 18 | `rank_category` values | Top 10 / Top 50 / Others | Top 10 1,760 · Top 50 7,040 · Others 8,800 rows; consistent with rank bands | ✅ Pass |
| 19 | Market cap values | Positive, plausible | All > 0; **0** nulls; max $1.74T (BTC) | ✅ Pass |
| 20 | Trading volume values | Non-negative | All ≥ 0; **0** nulls | ✅ Pass |
| 21 | Relationships | All fact keys exist in dimensions | 0 fact dates missing from `Dim_Date`; 0 fact `crypto_id` missing from `Dim_Cryptocurrency`; SQLite `PRAGMA foreign_key_check` = OK | ✅ Pass |
| 22 | Accuracy of DAX measures | Matches Python/SQL | 10/10 validation checks match (see §4) | ✅ Pass |
| 23 | Data types | Correct after cleaning | `date` = Date, `last_updated_utc` = UTC DateTime, numeric fields = decimal/whole number | ✅ Pass |
| 24 | Leading/trailing spaces or case issues | None | 0 symbols/spaces issues after trim + upper-case | ✅ Pass |

---

## 2. Data-quality summary

| Metric | Value |
|---|---|
| Raw rows | 17,600 |
| Clean fact rows | 17,600 (100% retained — no rows dropped) |
| Unique cryptocurrencies | 143 (100 on the latest date) |
| Snapshot dates | 176 |
| Calendar days in range | 178 |
| Missing dates | 2 (2026-08-27, 2026-09-29) |
| Coins present on all 176 dates | 80 |
| Coins that left the top 100 before 2026-10-15 | 43 |
| Columns in clean table | 28 |
| Null `price_change_pct_24h` | 78 (0.44% of rows) |
| Null `high_24h_usd` / `low_24h_usd` / `volatility_pct_24h` | 93 each (0.53% of rows) |
| `price_outside_range = TRUE` | 618 (3.51% of rows) |
| Zero trading volume rows | 1,155 (6.56% of rows) |
| Duplicate business keys | 0 |
| Negative/invalid prices | 0 |
| Total market cap (raw) | 436,959,286,836,984 |
| Total market cap (clean) | 436,959,286,836,984 — exact match |
| Total volume (raw) | 22,751,586,227,842.70 |
| Total volume (clean) | 22,751,586,227,842.70 — exact match |
| SQLite integrity check | ok |
| SQLite foreign key check | OK |

---

## 3. Cleaning decisions log

| Issue | Decision | Reason |
|---|---|---|
| 78 NULL 24h price changes | Keep NULL → `price_change_category = "No Data"` | Inventing 0% would falsely label them "Unchanged" |
| 93 rows with high/low = 0 | Set high/low/range/volatility to NULL → volatility `Insufficient Data` | Zero is not a real traded price for these tokenised funds |
| 1,155 zero-volume rows | Keep `trading_volume_usd = 0` | Funds genuinely had no trading volume |
| 1,194 rows with 0% price change | Keep as `Unchanged` | Real unchanged prices (mostly stablecoins/funds; 594 have high = low) |
| 618 rows with current price outside [low, high] | Keep row and price; flag `price_outside_range` | Price is valid as snapshot price; flag makes the inconsistency transparent |
| 2 coins renamed mid-period | Apply latest name/symbol to all dates of that ID | One consistent identity per `crypto_id` for the dimension table |
| 2 missing dates | Include them in `Dim_Date` with `has_data = FALSE` | Honest coverage; prevents false gaps in time intelligence |

---

## 4. DAX measure validation

| KPI | DAX target | Python/SQL value | Result |
|---|---|---|---|
| Total Cryptocurrencies (latest) | 100 | 100 | ✅ |
| Total Market Capitalization (latest) | $2,798,324,382,944 | $2,798,324,382,944 | ✅ |
| Total Trading Volume (latest) | $185,671,555,382 | $185,671,555,382 | ✅ |
| Average 24h Price Change (latest) | 1.419% | 1.419% | ✅ |
| Total Gainers / Losers (latest) | 68 / 30 | 68 / 30 | ✅ |
| Best / Worst performer (latest) | AKE +17.28% / BTW −14.13% | AKE +17.28% / BTW −14.13% | ✅ |
| BTC market cap dominance | 59.13% | 59.13% | ✅ |
| USDT volume share | 40.47% | 40.47% | ✅ |
| BTC 7-day average price (ending 2026-10-15) | $82,595.86 | $82,595.86 | ✅ |
| BTC daily-return standard deviation (DATEADD logic) | 2.028% | 2.028% | ✅ |

Details and the complete formula explanations are in `documentation/dax_measures_guide.md`.

---

## 5. Dataset limitations

1. **Daily snapshots only** — each row is one observation per day (~20:40 UTC in recent data); no intraday prices, order-book or on-chain data.
2. **Unbalanced panel** — the universe is always the current top 100 by market cap. 43 coins left the top 100 during the window and 13 new coins entered between the first and last snapshot, so long-run comparisons are only valid for coins present on both dates (87 coins). Survivorship/selection bias exists.
3. **Two missing dates** — 2026-08-27 and 2026-09-29 have no data at all; time-series measures return BLANK across these gaps rather than interpolated values.
4. **Snapshot timing mismatch** — 618 rows have `current_price` outside the reported 24h high/low, likely because the price and the rolling 24h window were captured at slightly different moments. These rows are flagged, not altered.
5. **Illiquid tokenised funds** — several `rank_category`/volatility outliers are money-market-style funds (BUIDL, USTB, USYC, JTRSY, etc.) with zero volume or zero/near-zero volatility; they are valid records but distort naive "crypto market" averages if not segmented.
6. **Rename events** — TON/Toncoin became GRAM/Gram (`the-open-network`) and the USTB fund name changed; the latest identity is used for all dates.
7. **No external validation** — prices are taken as reported by the dataset author's CoinGecko pipeline; they were not independently re-fetched from the exchange/API.
8. **Descriptive only** — all returns and volatility measures describe the 2026-04-21 → 2026-10-15 window and must not be presented as forecasts.
9. **Latest file duplicated** — `top_100_cryptocurrency_market_latest.csv` is identical to the 2026-10-15 historical snapshot (100/100 rows equal), so only the historical file was used for analysis.
