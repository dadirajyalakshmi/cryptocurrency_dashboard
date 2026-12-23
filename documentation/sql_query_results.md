# SQL Query Results

Database: `data/crypto_market.db` (SQLite) | Dialect: SQLite | Queries executed: 22


## 01_top_10_by_market_cap — Top 10 cryptocurrencies by market capitalisation (latest snapshot)

**What it does:** Ranks the latest snapshot (2026-10-15) by market cap and shows price, market cap and volume in billions.

**Rows returned:** 10

| rank | symbol | name | price_usd | market_cap_bn | volume_bn |
|---|---|---|---|---|---|
| 1 | BTC | Bitcoin | 82,325 | 1,654.64 | 40.76 |
| 2 | ETH | Ethereum | 2,459.09 | 300.35 | 20.16 |
| 3 | USDT | Tether | 0.9991 | 183.88 | 75.13 |
| 4 | BNB | BNB | 731.17 | 97.37 | 1.05 |
| 5 | XRP | XRP | 1.34 | 84.69 | 2.35 |
| 6 | USDC | USDC | 0.9996 | 72.61 | 22.84 |
| 7 | SOL | Solana | 105.89 | 62.41 | 4.31 |
| 8 | TRX | TRON | 0.3324 | 31.58 | 0.43 |
| 9 | FIGR_HELOC | Figure Heloc | 1.037 | 24.8 | 0.04 |
| 10 | ZEC | Zcash | 1,239.19 | 21.05 | 1.4 |


## 02_top_10_by_trading_volume — Top 10 cryptocurrencies by 24h trading volume (latest snapshot)

**What it does:** Shows which assets have the most trading activity today, independent of market cap.

**Rows returned:** 10

| symbol | name | volume_bn | market_cap_bn | volume_to_mcap |
|---|---|---|---|---|
| USDT | Tether | 75.13 | 183.88 | 0.4086 |
| BTC | Bitcoin | 40.76 | 1,654.64 | 0.0246 |
| USDC | USDC | 22.84 | 72.61 | 0.3145 |
| ETH | Ethereum | 20.16 | 300.35 | 0.0671 |
| SOL | Solana | 4.31 | 62.41 | 0.069 |
| XRP | XRP | 2.35 | 84.69 | 0.0277 |
| DOGE | Dogecoin | 1.5 | 14.05 | 0.1066 |
| NEAR | NEAR Protocol | 1.41 | 7.02 | 0.2007 |
| ZEC | Zcash | 1.4 | 21.05 | 0.0667 |
| USD1 | USD1 | 1.37 | 4.07 | 0.3362 |


## 03_highest_priced_cryptocurrencies — Highest-priced cryptocurrencies (latest snapshot)

**What it does:** Top 10 by current price in USD. Price alone does not imply large market cap.

**Rows returned:** 10

| symbol | name | price_usd | market_cap_bn |
|---|---|---|---|
| BTC | Bitcoin | 82,325 | 1,654.64 |
| PAXG | PAX Gold | 4,168.85 | 1.84 |
| XAUT | Tether Gold | 4,162.84 | 3.37 |
| ETH | Ethereum | 2,459.09 | 300.35 |
| ZEC | Zcash | 1,239.19 | 21.05 |
| BNB | BNB | 731.17 | 97.37 |
| XMR | Monero | 546.59 | 10.28 |
| BCH | Bitcoin Cash | 279.53 | 5.62 |
| TAO | Bittensor | 278.59 | 3.16 |
| QNT | Quant | 208.35 | 3.03 |


## 04_lowest_priced_cryptocurrencies — Lowest-priced cryptocurrencies (latest snapshot)

**What it does:** Bottom 10 by current price in USD, showing their market cap tier.

**Rows returned:** 10

| symbol | name | price_usd | market_cap_bn |
|---|---|---|---|
| HTX | HTX DAO | 1.650e-06 | 1.46 |
| PEPE | Pepe | 4.140e-06 | 1.74 |
| SHIB | Shiba Inu | 5.150e-06 | 3.03 |
| PUMP | Pump.fun | 0.0046 | 2.13 |
| RAIN | Rain | 0.0095 | 6.75 |
| STABLE | ​​Stable | 0.0268 | 0.73 |
| AKE | Akedo | 0.0311 | 0.71 |
| XDC | XDC Network | 0.0342 | 0.68 |
| KAS | Kaspa | 0.0363 | 1.01 |
| NIGHT | Midnight | 0.0431 | 0.72 |


## 05_daily_gainers — Top 10 daily gainers (latest snapshot)

**What it does:** Cryptocurrencies with the highest positive 24h percentage change on the latest date.

**Rows returned:** 10

| symbol | name | change_24h_pct | price_usd | volume_mn |
|---|---|---|---|---|
| AKE | Akedo | 17.28 | 0.0311 | 36.4 |
| STRK | Starknet | 16.93 | 0.0895 | 454.3 |
| NEAR | NEAR Protocol | 12.16 | 5.37 | 1,409.6 |
| INJ | Injective | 10.87 | 8.41 | 207.5 |
| ZRO | LayerZero | 9.43 | 2.09 | 158 |
| ZEC | Zcash | 9.25 | 1,239.19 | 1,404 |
| PYTH | Pyth Network | 9.23 | 0.0941 | 185.3 |
| VVV | Venice Token | 7.35 | 25 | 53.7 |
| ARB | Arbitrum | 7.25 | 0.1941 | 233 |
| FIL | Filecoin | 7.15 | 1.16 | 224.3 |


## 06_daily_losers — Top 10 daily losers (latest snapshot)

**What it does:** Cryptocurrencies with the most negative 24h percentage change on the latest date.

**Rows returned:** 10

| symbol | name | change_24h_pct | price_usd | volume_mn |
|---|---|---|---|---|
| BTW | Bitway | -14.13 | 1.92 | 24.9 |
| CC | Canton | -8.36 | 0.1065 | 28 |
| JST | JUST | -6.08 | 0.1327 | 37.6 |
| STX | Stacks | -3.95 | 0.4044 | 50.4 |
| OKB | OKB | -3.49 | 118.02 | 51.5 |
| PUMP | Pump.fun | -2.68 | 0.0046 | 289.3 |
| KAS | Kaspa | -2.59 | 0.0363 | 22 |
| JUP | Jupiter | -2.19 | 0.3119 | 95.2 |
| M | MemeCore | -1.62 | 0.8169 | 1.3 |
| NIGHT | Midnight | -1.43 | 0.0431 | 18.8 |


## 07_average_price_change_by_crypto — Average 24h price change by cryptocurrency (all 176 dates)

**What it does:** Average, best and worst daily change per coin, plus how many days it moved up or down.

**Rows returned:** 143

| symbol | name | days | avg_change_pct | best_day_pct | worst_day_pct | up_days | down_days |
|---|---|---|---|---|---|---|---|
| MCAT | Marscat Token | 1 | 159.479 | 159.48 | 159.48 | 1 | 0 |
| VELVET | Velvet | 6 | 36.409 | 103.98 | -8.23 | 3 | 3 |
| STRK | Starknet | 3 | 25.564 | 48.33 | 11.44 | 3 | 0 |
| B | BUILDon | 3 | 20.462 | 58.12 | -0.64 | 2 | 1 |
| RAY | Raydium | 1 | 12.275 | 12.27 | 12.27 | 1 | 0 |
| PONS | Pons | 3 | 12.204 | 28.3 | -6.88 | 2 | 1 |
| LUNC | Terra Luna Classic | 3 | 10.838 | 24.58 | -5.52 | 2 | 1 |
| AKE | Akedo | 19 | 10.67 | 117.26 | -17.12 | 10 | 9 |
| H | Humanity | 11 | 10.095 | 74.03 | -57.37 | 6 | 5 |
| UB | Unibase | 2 | 8.934 | 12.48 | 5.39 | 2 | 0 |
| US | Talus | 4 | 7.2 | 22.4 | -2.4 | 2 | 2 |
| SKYAI | SkyAI | 6 | 7.174 | 58.68 | -25.61 | 5 | 1 |

_Showing first 12 of 143 rows._


## 08_market_cap_by_rank_category — Market capitalisation by rank category (latest snapshot)

**What it does:** Total market cap and percentage share for Top 10, Top 50 and Others.

**Rows returned:** 3

| rank_category | coins | market_cap_bn | share_pct |
|---|---|---|---|
| Top 10 | 10 | 2,533.38 | 90.53 |
| Top 50 | 40 | 205.79 | 7.35 |
| Others | 50 | 59.16 | 2.11 |


## 09_monthly_average_price_changes — Monthly average 24h price change

**What it does:** Average across all coin-days per calendar month, with gainers and losers counts.

**Rows returned:** 7

| year | month | month_name | observations | avg_change_pct | gainers | losers |
|---|---|---|---|---|---|---|
| 2026 | 4 | April | 1000 | -0.041 | 449 | 520 |
| 2026 | 5 | May | 3100 | 0.266 | 1478 | 1499 |
| 2026 | 6 | June | 3000 | -0.102 | 1332 | 1563 |
| 2026 | 7 | July | 3100 | 0.215 | 1404 | 1416 |
| 2026 | 8 | August | 3000 | 0.424 | 1231 | 1163 |
| 2026 | 9 | September | 2900 | 0.864 | 1493 | 1318 |
| 2026 | 10 | October | 1500 | -0.278 | 681 | 781 |


## 10_highest_trading_volume_dates — Highest total trading volume dates

**What it does:** Top 10 dates by summed 24h trading volume across the top 100 coins.

**Rows returned:** 10

| date | coins | total_volume_bn | total_market_cap_bn | avg_change_pct |
|---|---|---|---|---|
| 2026-06-04 | 100 | 371.3 | 2,234.66 | -2.909 |
| 2026-06-03 | 100 | 357.18 | 2,282.11 | -0.465 |
| 2026-06-05 | 100 | 280.31 | 2,090.89 | -7.645 |
| 2026-08-21 | 100 | 270.14 | 2,637.92 | 4.993 |
| 2026-09-21 | 100 | 258.8 | 2,964.2 | 3.789 |
| 2026-08-20 | 100 | 250.07 | 2,501.53 | 5.158 |
| 2026-08-22 | 100 | 237.57 | 2,648.83 | 1.59 |
| 2026-06-02 | 100 | 224.45 | 2,347.31 | -2.339 |
| 2026-05-04 | 100 | 217.7 | 2,666.59 | 1.641 |
| 2026-09-23 | 100 | 209.91 | 2,890.4 | -3.034 |


## 11_historical_price_comparison — Historical price comparison - first vs last snapshot

**What it does:** Price on a coin's first date vs its last date, with percentage change (only coins present on both dates).

**Rows returned:** 87

| symbol | name | start_price_usd | end_price_usd | change_pct | end_rank |
|---|---|---|---|---|---|
| ZEC | Zcash | 309.39 | 1,239.19 | 300.53 | 10 |
| NEAR | NEAR Protocol | 1.35 | 5.37 | 297.78 | 19 |
| QNT | Quant | 72.74 | 208.35 | 186.43 | 37 |
| PUMP | Pump.fun | 0.0018 | 0.0046 | 153.71 | 49 |
| UNI | Uniswap | 3.2 | 7.45 | 132.81 | 25 |
| HYPE | Hyperliquid | 38.96 | 82.22 | 111.04 | 11 |
| WLD | Worldcoin | 0.259 | 0.505 | 94.99 | 51 |
| JUP | Jupiter | 0.1679 | 0.3119 | 85.73 | 75 |
| ENA | Ethena | 0.1102 | 0.2037 | 84.79 | 41 |
| ONDO | Ondo | 0.2536 | 0.4664 | 83.91 | 47 |
| AAVE | Aave | 90.43 | 157.01 | 73.63 | 43 |
| JST | JUST | 0.0809 | 0.1327 | 63.91 | 73 |

_Showing first 12 of 87 rows._


## 12_ranking_changes — Cryptocurrency ranking changes (first vs last snapshot)

**What it does:** Rank on 2026-04-21 vs 2026-10-15. Positive rank_change = moved up the rankings.

**Rows returned:** 15

| symbol | name | first_rank | last_rank | rank_change |
|---|---|---|---|---|
| M | MemeCore | 17 | 54 | -37 |
| PI | Pi Network | 49 | 84 | -35 |
| QNT | Quant | 67 | 37 | 30 |
| ENA | Ethena | 71 | 41 | 30 |
| NEAR | NEAR Protocol | 47 | 19 | 28 |
| WLD | Worldcoin | 79 | 51 | 28 |
| UNI | Uniswap | 44 | 25 | 19 |
| WLFI | World Liberty Financial | 38 | 56 | -18 |
| SKY | Sky | 45 | 63 | -18 |
| PUMP | Pump.fun | 66 | 49 | 17 |
| JUP | Jupiter | 91 | 75 | 16 |
| MNT | Mantle | 43 | 58 | -15 |

_Showing first 12 of 15 rows._


## 13_daily_market_cap_trends — Daily market capitalisation trend

**What it does:** Total market cap, trading volume, gainers/losers and average change per snapshot date.

**Rows returned:** 176

| date | coins | total_market_cap_bn | total_volume_bn | avg_change_pct | gainers | losers |
|---|---|---|---|---|---|---|
| 2026-04-21 | 100 | 2,554.51 | 162.57 | -0.555 | 26 | 72 |
| 2026-04-22 | 100 | 2,656.01 | 194.78 | 1.814 | 79 | 19 |
| 2026-04-23 | 100 | 2,615.37 | 172.64 | -1.286 | 20 | 78 |
| 2026-04-24 | 100 | 2,613.07 | 134.87 | 1.016 | 61 | 36 |
| 2026-04-25 | 100 | 2,605.18 | 76.85 | -0.603 | 33 | 63 |
| 2026-04-26 | 100 | 2,629.78 | 72.44 | 0.941 | 72 | 22 |
| 2026-04-27 | 100 | 2,587.25 | 161.65 | -1.088 | 17 | 79 |
| 2026-04-28 | 100 | 2,569.76 | 128.31 | 0.352 | 53 | 45 |
| 2026-04-29 | 100 | 2,543.14 | 168.1 | -1.665 | 18 | 79 |
| 2026-04-30 | 100 | 2,568.44 | 129.24 | 0.659 | 70 | 27 |
| 2026-05-01 | 100 | 2,620.68 | 135.14 | 0.506 | 65 | 31 |
| 2026-05-02 | 100 | 2,621.93 | 77.77 | 0.125 | 44 | 51 |

_Showing first 12 of 176 rows._


## 14_missing_dates — Identify missing dates

**What it does:** Calendar days inside the date range that have no market snapshot (flagged has_data = 0 in Dim_Date).

**Rows returned:** 2

| date | weekday | quarter | has_data |
|---|---|---|---|
| 2026-08-27 | Thursday | Q3 | 0 |
| 2026-09-29 | Tuesday | Q3 | 0 |


## 15_duplicate_records — Identify duplicate records

**What it does:** Checks for duplicate (date, crypto_id) business keys in the fact table. Expected result: 0 rows.

**Rows returned:** 0

_No rows returned._


## 16_market_dominance_top10 — Market capitalisation dominance - Top 10 coins (latest snapshot)

**What it does:** Each coin's share of the total top-100 market cap and the cumulative share (concentration curve).

**Rows returned:** 10

| symbol | name | market_cap_bn | dominance_pct | cumulative_share_pct |
|---|---|---|---|---|
| BTC | Bitcoin | 1,654.64 | 59.13 | 59.13 |
| ETH | Ethereum | 300.35 | 10.73 | 69.86 |
| USDT | Tether | 183.88 | 6.57 | 76.43 |
| BNB | BNB | 97.37 | 3.48 | 79.91 |
| XRP | XRP | 84.69 | 3.03 | 82.94 |
| USDC | USDC | 72.61 | 2.59 | 85.53 |
| SOL | Solana | 62.41 | 2.23 | 87.77 |
| TRX | TRON | 31.58 | 1.13 | 88.89 |
| FIGR_HELOC | Figure Heloc | 24.8 | 0.89 | 89.78 |
| ZEC | Zcash | 21.05 | 0.75 | 90.53 |


## 17_market_concentration_by_category — Market concentration analysis by rank category (latest snapshot)

**What it does:** Share of total market cap held by Top 10, Top 50 and Others, plus the Herfindahl-Hirschman Index (HHI).

**Rows returned:** 3

| rank_category | coins | share_pct | hhi_contribution |
|---|---|---|---|
| Top 10 | 10 | 90.53 | 3,690.3 |
| Top 50 | 40 | 7.35 | 2 |
| Others | 50 | 2.11 | 0.1 |


## 18_highest_volatility_cryptocurrencies — Highest-volatility cryptocurrencies (minimum 30 valid days)

**What it does:** Average 24h intraday range % = (high - low) / low. Excludes illiquid coins with invalid ranges and requires >= 30 valid days.

**Rows returned:** 10

| symbol | name | valid_days | avg_volatility_pct | max_volatility_pct | avg_daily_change_pct |
|---|---|---|---|---|---|
| LAB | LAB | 39 | 51.09 | 328.43 | 4.92 |
| BEAT | Audiera | 62 | 30.6 | 123.16 | 3.324 |
| BTW | Bitway | 65 | 26.76 | 115.44 | 3.633 |
| M | MemeCore | 176 | 13.32 | 442.02 | -0.387 |
| HASH | Provenance Blockchain | 54 | 13.2 | 31.77 | 1.852 |
| DEXE | DeXe | 83 | 12.29 | 41.81 | 1.501 |
| VVV | Venice Token | 155 | 11.06 | 45.41 | 0.745 |
| TRUMP | Official Trump | 40 | 11 | 105.71 | 0.58 |
| ETHFI | Ether.fi | 49 | 10.25 | 23.2 | 0.703 |
| DASH | Dash | 63 | 10.21 | 32.76 | 0.842 |


## 19_lowest_volatility_cryptocurrencies — Lowest-volatility cryptocurrencies (minimum 30 valid days)

**What it does:** Same metric as query 18, ordered ascending. Stablecoins and tokenised funds dominate the low-volatility end.

**Rows returned:** 10

| symbol | name | valid_days | avg_volatility_pct | max_volatility_pct |
|---|---|---|---|---|
| BUIDL | BlackRock USD Institutional Digital Liquidity Fund | 176 | 0 | 0 |
| OUSG | OUSG | 39 | 0.009 | 0.035 |
| USTB | Invesco Short Duration US Government Securities Fund | 176 | 0.009 | 0.09 |
| JAAA | Janus Henderson Anemoy AAA CLO Fund | 105 | 0.012 | 0.096 |
| JTRSY | Janus Henderson Anemoy Treasury Fund | 132 | 0.014 | 0.909 |
| USYC | Circle USYC | 110 | 0.016 | 0.893 |
| USDGO | USDGO | 110 | 0.038 | 0.16 |
| USDT | Tether | 176 | 0.039 | 0.157 |
| YLDS | YLDS | 98 | 0.046 | 0.195 |
| DAI | Dai | 176 | 0.05 | 0.253 |


## 20_gainers_losers_by_market_cap_category — Gainers vs losers by market cap category (latest snapshot)

**What it does:** Breadth of the market by size tier: how many coins rose or fell on the latest date.

**Rows returned:** 4

| market_cap_category | coins | gainers | losers | unchanged | avg_change_pct |
|---|---|---|---|---|---|
| Small Cap | 21 | 14 | 6 | 1 | 3.479 |
| Large Cap | 11 | 5 | 6 | 0 | 1.257 |
| Mid Cap | 65 | 47 | 17 | 1 | 0.81 |
| Mega Cap | 3 | 2 | 1 | 0 | 0.789 |


## 21_volume_to_market_cap_activity — Most actively traded relative to size (latest snapshot, volume > 0)

**What it does:** Coins with the highest volume-to-market-cap ratio, a measure of trading turnover / speculative activity.

**Rows returned:** 10

| symbol | name | volume_to_mcap | volume_bn | market_cap_bn | change_24h_pct |
|---|---|---|---|---|---|
| STRK | Starknet | 0.6843 | 0.45 | 0.66 | 16.93 |
| USDT | Tether | 0.4086 | 75.13 | 183.88 | -0 |
| USD1 | USD1 | 0.3362 | 1.37 | 4.07 | -0 |
| USDC | USDC | 0.3145 | 22.84 | 72.61 | -0.01 |
| PYTH | Pyth Network | 0.2502 | 0.19 | 0.74 | 9.23 |
| INJ | Injective | 0.2468 | 0.21 | 0.84 | 10.87 |
| SUI | Sui | 0.2429 | 1.03 | 4.26 | 1.48 |
| USDG | Global Dollar | 0.2324 | 0.71 | 3.06 | 0.01 |
| FIL | Filecoin | 0.2314 | 0.22 | 0.97 | 7.15 |
| NEAR | NEAR Protocol | 0.2007 | 1.41 | 7.02 | 12.16 |


## 22_days_in_top10 — Most consistent top-10 cryptocurrencies

**What it does:** Number of snapshot dates each coin spent in the Top 10 rank category.

**Rows returned:** 10

| symbol | name | days_in_top10 | avg_market_cap_bn |
|---|---|---|---|
| BTC | Bitcoin | 176 | 1,449.36 |
| ETH | Ethereum | 176 | 257.68 |
| USDT | Tether | 176 | 185.5 |
| BNB | BNB | 176 | 86.78 |
| XRP | XRP | 176 | 79.14 |
| USDC | USDC | 176 | 74.44 |
| SOL | Solana | 176 | 50.9 |
| TRX | TRON | 176 | 31.7 |
| FIGR_HELOC | Figure Heloc | 176 | 20.77 |
| HYPE | Hyperliquid | 79 | 14.89 |
