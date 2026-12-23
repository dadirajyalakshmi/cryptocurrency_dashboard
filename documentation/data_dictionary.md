# Data Dictionary

## Source dataset

- **Dataset:** Daily Crypto Tracker Dataset — `top_100_cryptocurrency_market_historical.csv`
- **Source:** https://github.com/UrvishAhir1/daily-crypto-tracker-dataset (data collected from the CoinGecko public API)
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Downloaded:** 2026-12-23
- **Raw coverage:** 17,600 rows, 15 columns, 176 daily snapshots (2026-04-21 → 2026-10-15), 100 coins per snapshot, 143 unique cryptocurrencies.
- **Missing dates in source:** 2026-08-27, 2026-09-29.

---

## 1. Clean analytical table — `data/cleaned/crypto_market_clean.csv`

One row per **cryptocurrency per day** (17,600 rows × 28 columns).

| Column | Type | Description | Source / Rule |
|---|---|---|---|
| `date` | Date | Snapshot date | Renamed from `fetch_date` |
| `year` | Whole number | Calendar year | Derived from `date` |
| `quarter` | Text | Quarter label (`Q2`, `Q3`, `Q4`) | Derived from `date` |
| `month` | Whole number | Month number (1–12), used to sort month names | Derived from `date` |
| `month_name` | Text | Month name (January … December) | Derived from `date` |
| `day` | Whole number | Day of month | Derived from `date` |
| `weekday` | Text | Day name (Monday … Sunday) | Derived from `date` |
| `weekday_num` | Whole number | Monday = 1 … Sunday = 7, used to sort weekdays | Derived from `date` |
| `crypto_id` | Text | Unique CoinGecko ID (e.g. `bitcoin`) | Renamed from `id`, trimmed, lower-cased |
| `symbol` | Text | Ticker symbol (e.g. `BTC`) | Trimmed, upper-cased; most recent symbol applied to all dates |
| `name` | Text | Cryptocurrency name | Trimmed; most recent name applied to all dates |
| `rank` | Whole number | Market-cap rank on that date (1–100) | From `rank` |
| `rank_category` | Text | `Top 10`, `Top 50`, `Others` | From `rank_category` |
| `current_price_usd` | Decimal (USD) | Price at snapshot time | From `current_price` |
| `market_cap_usd` | Decimal (USD) | Market capitalisation | From `market_cap` |
| `trading_volume_usd` | Decimal (USD) | 24-hour trading volume; `0` kept as real zero | From `total_volume` |
| `volume_market_cap_ratio` | Decimal | Trading volume ÷ market cap | From `volume_market_cap_ratio` |
| `high_24h_usd` | Decimal (USD) | Highest price in last 24h; **NULL** when source high/low = 0 (93 rows) | From `high_24h` |
| `low_24h_usd` | Decimal (USD) | Lowest price in last 24h; **NULL** when source high/low = 0 (93 rows) | From `low_24h` |
| `price_range_24h_usd` | Decimal (USD) | `high_24h_usd − low_24h_usd` when range valid, else NULL | Recalculated |
| `price_change_pct_24h` | Decimal (%) | 24h percentage price change; **NULL** preserved (78 rows) | From `price_change_percentage_24h` |
| `volatility_pct_24h` | Decimal (%) | Intraday range proxy: `(high − low) ÷ low × 100`; NULL when range invalid | Derived |
| `price_change_category` | Text | `Gainer` (> 0), `Loser` (< 0), `Unchanged` (= 0), `No Data` (NULL) | Derived |
| `market_cap_category` | Text | `Mega Cap` (≥ $100B), `Large Cap` ($10B–$100B), `Mid Cap` ($1B–$10B), `Small Cap` (< $1B) | Derived |
| `volatility_category` | Text | `Low` (< 1%), `Moderate` (1%–3%), `High` (3%–10%), `Very High` (≥ 10%), `Insufficient Data` | Derived |
| `high_low_valid` | True/False | TRUE when high/low exist, are > 0 and high ≥ low | Derived |
| `price_outside_range` | True/False | TRUE when `current_price` is outside the reported [low, high] (618 rows) — row kept, flagged for transparency | Derived |
| `last_updated_utc` | DateTime (UTC) | Source timestamp converted to UTC without timezone suffix | From `last_updated` |

---

## 2. `Fact_Crypto_Market` — `data/cleaned/fact_crypto_market.csv`

17,600 rows × 19 columns. Grain: one row per cryptocurrency per date.

| Column | Role |
|---|---|
| `date` | Foreign key → `Dim_Date[date]` |
| `crypto_id` | Foreign key → `Dim_Cryptocurrency[crypto_id]` |
| `current_price_usd`, `market_cap_usd`, `trading_volume_usd`, `high_24h_usd`, `low_24h_usd`, `price_range_24h_usd`, `price_change_pct_24h`, `volume_market_cap_ratio`, `volatility_pct_24h` | Measures (numeric facts) |
| `rank`, `rank_category`, `price_change_category`, `market_cap_category`, `volatility_category` | Daily attributes / degenerate dimensions |
| `high_low_valid`, `price_outside_range` | Data-quality flags |
| `last_updated_utc` | Source timestamp |

---

## 3. `Dim_Cryptocurrency` — `data/cleaned/dim_cryptocurrency.csv`

143 rows (one per unique cryptocurrency).

| Column | Description |
|---|---|
| `crypto_id` | Primary key |
| `symbol` | Standardised ticker (e.g. `BTC`) |
| `name` | Standardised name (e.g. `Bitcoin`) |
| `last_seen_rank` | Rank on the coin's most recent snapshot date |
| `rank_category` | Rank category on the coin's most recent snapshot date |
| `first_seen_date` | First date the coin appears in the dataset |
| `last_seen_date` | Last date the coin appears |
| `days_present` | Number of snapshot dates the coin appears on |

> Note: 43 coins dropped out of the top 100 before 2026-10-15, so `last_seen_rank` is taken from each coin's own last date and is not unique across all 143 coins.

---

## 4. `Dim_Date` — `data/cleaned/dim_date.csv`

178 rows — every calendar day from 2026-04-21 to 2026-10-15 (includes the 2 dates with no market snapshot).

| Column | Description |
|---|---|
| `date` | Primary key |
| `year`, `quarter`, `month`, `month_name`, `day`, `weekday`, `weekday_num` | Calendar attributes |
| `is_weekend` | TRUE for Saturday/Sunday |
| `has_data` | FALSE for 2026-08-27 and 2026-09-29 (missing source dates) |

---

## 5. Known data-quality notes & limitations

- Source is a **daily snapshot** (one timestamp per day per coin), not intraday data.
- 2 missing snapshot dates (2026-08-27, 2026-09-29) — no rows were invented.
- 78 rows have no 24h price change (USYC, JTRSY, FIGR_HELOC) — kept as NULL / `No Data`.
- 93 rows have zero high/low (tokenised funds) — treated as missing, volatility = `Insufficient Data`.
- 618 rows have `current_price` outside the reported 24h high/low (snapshot timing difference) — kept and flagged.
- Coin universe is the top 100 by market cap each day; 43 coins left the top 100 during the period, so the panel is unbalanced (80 coins present on all 176 dates).
- Two identities changed name/symbol mid-period: `the-open-network` (TON/Toncoin → GRAM/Gram) and `superstate-...-ustb` (renamed 2026-06-07). The latest identity is applied to all dates.
- Historical volatility and returns are **descriptive** measures of past data, not predictions of future performance.
