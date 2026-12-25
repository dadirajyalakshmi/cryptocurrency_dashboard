-- ============================================================================
-- Cryptocurrency Market Intelligence & Analytics
-- 22 analytical SQL queries (SQLite dialect) against data/crypto_market.db
-- Each query is preceded by a marker consumed by python/04_run_sql_queries.py
-- Markers:  -- @name: <id>   -- @title: <title>   -- @desc: <explanation>
-- ============================================================================

-- @name: 01_top_10_by_market_cap
-- @title: Top 10 cryptocurrencies by market capitalisation (latest snapshot)
-- @desc: Ranks the latest snapshot (2026-10-15) by market cap and shows price, market cap and volume in billions.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT f.rank,
       c.symbol,
       c.name,
       ROUND(f.current_price_usd, 4)          AS price_usd,
       ROUND(f.market_cap_usd / 1e9, 2)       AS market_cap_bn,
       ROUND(f.trading_volume_usd / 1e9, 2)   AS volume_bn
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
ORDER BY f.market_cap_usd DESC
LIMIT 10;

-- @name: 02_top_10_by_trading_volume
-- @title: Top 10 cryptocurrencies by 24h trading volume (latest snapshot)
-- @desc: Shows which assets have the most trading activity today, independent of market cap.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol,
       c.name,
       ROUND(f.trading_volume_usd / 1e9, 2)      AS volume_bn,
       ROUND(f.market_cap_usd / 1e9, 2)          AS market_cap_bn,
       ROUND(f.volume_market_cap_ratio, 4)       AS volume_to_mcap
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
ORDER BY f.trading_volume_usd DESC
LIMIT 10;

-- @name: 03_highest_priced_cryptocurrencies
-- @title: Highest-priced cryptocurrencies (latest snapshot)
-- @desc: Top 10 by current price in USD. Price alone does not imply large market cap.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol,
       c.name,
       f.current_price_usd                    AS price_usd,
       ROUND(f.market_cap_usd / 1e9, 2)       AS market_cap_bn
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
ORDER BY f.current_price_usd DESC
LIMIT 10;

-- @name: 04_lowest_priced_cryptocurrencies
-- @title: Lowest-priced cryptocurrencies (latest snapshot)
-- @desc: Bottom 10 by current price in USD, showing their market cap tier.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol,
       c.name,
       f.current_price_usd                    AS price_usd,
       ROUND(f.market_cap_usd / 1e9, 2)       AS market_cap_bn
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
ORDER BY f.current_price_usd ASC
LIMIT 10;

-- @name: 05_daily_gainers
-- @title: Top 10 daily gainers (latest snapshot)
-- @desc: Cryptocurrencies with the highest positive 24h percentage change on the latest date.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol,
       c.name,
       ROUND(f.price_change_pct_24h, 2)       AS change_24h_pct,
       ROUND(f.current_price_usd, 4)          AS price_usd,
       ROUND(f.trading_volume_usd / 1e6, 1)   AS volume_mn
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.price_change_pct_24h > 0
ORDER BY f.price_change_pct_24h DESC
LIMIT 10;

-- @name: 06_daily_losers
-- @title: Top 10 daily losers (latest snapshot)
-- @desc: Cryptocurrencies with the most negative 24h percentage change on the latest date.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol,
       c.name,
       ROUND(f.price_change_pct_24h, 2)       AS change_24h_pct,
       ROUND(f.current_price_usd, 4)          AS price_usd,
       ROUND(f.trading_volume_usd / 1e6, 1)   AS volume_mn
FROM Fact_Crypto_Market f
JOIN latest        ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.price_change_pct_24h < 0
ORDER BY f.price_change_pct_24h ASC
LIMIT 10;

-- @name: 07_average_price_change_by_crypto
-- @title: Average 24h price change by cryptocurrency (all 176 dates)
-- @desc: Average, best and worst daily change per coin, plus how many days it moved up or down.
SELECT c.symbol,
       c.name,
       COUNT(*)                                              AS days,
       ROUND(AVG(f.price_change_pct_24h), 3)                 AS avg_change_pct,
       ROUND(MAX(f.price_change_pct_24h), 2)                 AS best_day_pct,
       ROUND(MIN(f.price_change_pct_24h), 2)                 AS worst_day_pct,
       SUM(CASE WHEN f.price_change_pct_24h > 0 THEN 1 ELSE 0 END) AS up_days,
       SUM(CASE WHEN f.price_change_pct_24h < 0 THEN 1 ELSE 0 END) AS down_days
FROM Fact_Crypto_Market f
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
GROUP BY f.crypto_id
ORDER BY avg_change_pct DESC;

-- @name: 08_market_cap_by_rank_category
-- @title: Market capitalisation by rank category (latest snapshot)
-- @desc: Total market cap and percentage share for Top 10, Top 50 and Others.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT rank_category,
       COUNT(*)                                          AS coins,
       ROUND(SUM(market_cap_usd) / 1e9, 2)               AS market_cap_bn,
       ROUND(100.0 * SUM(market_cap_usd) / (SELECT SUM(market_cap_usd) FROM Fact_Crypto_Market WHERE date = latest.d), 2) AS share_pct
FROM Fact_Crypto_Market, latest
WHERE date = latest.d
GROUP BY rank_category
ORDER BY market_cap_bn DESC;

-- @name: 09_monthly_average_price_changes
-- @title: Monthly average 24h price change
-- @desc: Average across all coin-days per calendar month, with gainers and losers counts.
SELECT d.year,
       d.month,
       d.month_name,
       COUNT(*)                                   AS observations,
       ROUND(AVG(f.price_change_pct_24h), 3)      AS avg_change_pct,
       SUM(CASE WHEN f.price_change_pct_24h > 0 THEN 1 ELSE 0 END) AS gainers,
       SUM(CASE WHEN f.price_change_pct_24h < 0 THEN 1 ELSE 0 END) AS losers
FROM Fact_Crypto_Market f
JOIN Dim_Date d ON d.date = f.date
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

-- @name: 10_highest_trading_volume_dates
-- @title: Highest total trading volume dates
-- @desc: Top 10 dates by summed 24h trading volume across the top 100 coins.
SELECT date,
       COUNT(*)                              AS coins,
       ROUND(SUM(trading_volume_usd) / 1e9, 2) AS total_volume_bn,
       ROUND(SUM(market_cap_usd) / 1e9, 2)     AS total_market_cap_bn,
       ROUND(AVG(price_change_pct_24h), 3)     AS avg_change_pct
FROM Fact_Crypto_Market
GROUP BY date
ORDER BY total_volume_bn DESC
LIMIT 10;

-- @name: 11_historical_price_comparison
-- @title: Historical price comparison - first vs last snapshot
-- @desc: Price on a coin's first date vs its last date, with percentage change (only coins present on both dates).
WITH first_date AS (SELECT MIN(date) AS d FROM Fact_Crypto_Market),
     last_date  AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market),
     start_prices AS (
         SELECT f.crypto_id, f.current_price_usd AS start_price
         FROM Fact_Crypto_Market f JOIN first_date ON f.date = first_date.d
     ),
     end_prices AS (
         SELECT f.crypto_id, f.current_price_usd AS end_price, f.rank AS end_rank
         FROM Fact_Crypto_Market f JOIN last_date ON f.date = last_date.d
     )
SELECT c.symbol, c.name,
       ROUND(s.start_price, 6) AS start_price_usd,
       ROUND(e.end_price, 6)   AS end_price_usd,
       ROUND((e.end_price / s.start_price - 1) * 100, 2) AS change_pct,
       e.end_rank
FROM start_prices s
JOIN end_prices e ON e.crypto_id = s.crypto_id
JOIN Dim_Cryptocurrency c ON c.crypto_id = s.crypto_id
ORDER BY change_pct DESC;

-- @name: 12_ranking_changes
-- @title: Cryptocurrency ranking changes (first vs last snapshot)
-- @desc: Rank on 2026-04-21 vs 2026-10-15. Positive rank_change = moved up the rankings.
WITH first_date AS (SELECT MIN(date) AS d FROM Fact_Crypto_Market),
     last_date  AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market),
     a AS (SELECT f.crypto_id, f.rank AS first_rank FROM Fact_Crypto_Market f JOIN first_date ON f.date = first_date.d),
     b AS (SELECT f.crypto_id, f.rank AS last_rank  FROM Fact_Crypto_Market f JOIN last_date  ON f.date = last_date.d)
SELECT c.symbol, c.name, a.first_rank, b.last_rank,
       (a.first_rank - b.last_rank) AS rank_change
FROM a
JOIN b ON b.crypto_id = a.crypto_id
JOIN Dim_Cryptocurrency c ON c.crypto_id = a.crypto_id
WHERE a.first_rank <> b.last_rank
ORDER BY ABS(a.first_rank - b.last_rank) DESC
LIMIT 15;

-- @name: 13_daily_market_cap_trends
-- @title: Daily market capitalisation trend
-- @desc: Total market cap, trading volume, gainers/losers and average change per snapshot date.
SELECT f.date,
       COUNT(*)                                    AS coins,
       ROUND(SUM(f.market_cap_usd) / 1e9, 2)       AS total_market_cap_bn,
       ROUND(SUM(f.trading_volume_usd) / 1e9, 2)   AS total_volume_bn,
       ROUND(AVG(f.price_change_pct_24h), 3)       AS avg_change_pct,
       SUM(CASE WHEN f.price_change_pct_24h > 0 THEN 1 ELSE 0 END) AS gainers,
       SUM(CASE WHEN f.price_change_pct_24h < 0 THEN 1 ELSE 0 END) AS losers
FROM Fact_Crypto_Market f
GROUP BY f.date
ORDER BY f.date;

-- @name: 14_missing_dates
-- @title: Identify missing dates
-- @desc: Calendar days inside the date range that have no market snapshot (flagged has_data = 0 in Dim_Date).
SELECT date, weekday, quarter, has_data
FROM Dim_Date
WHERE has_data = 0
ORDER BY date;

-- @name: 15_duplicate_records
-- @title: Identify duplicate records
-- @desc: Checks for duplicate (date, crypto_id) business keys in the fact table. Expected result: 0 rows.
SELECT date, crypto_id, COUNT(*) AS duplicate_rows
FROM Fact_Crypto_Market
GROUP BY date, crypto_id
HAVING COUNT(*) > 1;

-- @name: 16_market_dominance_top10
-- @title: Market capitalisation dominance - Top 10 coins (latest snapshot)
-- @desc: Each coin's share of the total top-100 market cap and the cumulative share (concentration curve).
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market),
     totals AS (SELECT SUM(market_cap_usd) AS total_mcap FROM Fact_Crypto_Market, latest WHERE date = latest.d),
     ranked AS (
         SELECT c.symbol, c.name, f.market_cap_usd,
                SUM(f.market_cap_usd) OVER (ORDER BY f.market_cap_usd DESC) AS cumulative_mcap
         FROM Fact_Crypto_Market f
         JOIN latest ON f.date = latest.d
         JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
     )
SELECT symbol, name,
       ROUND(market_cap_usd / 1e9, 2)                              AS market_cap_bn,
       ROUND(100.0 * market_cap_usd / totals.total_mcap, 2)        AS dominance_pct,
       ROUND(100.0 * cumulative_mcap / totals.total_mcap, 2)       AS cumulative_share_pct
FROM ranked, totals
ORDER BY market_cap_usd DESC
LIMIT 10;

-- @name: 17_market_concentration_by_category
-- @title: Market concentration analysis by rank category (latest snapshot)
-- @desc: Share of total market cap held by Top 10, Top 50 and Others, plus the Herfindahl-Hirschman Index (HHI).
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market),
     shares AS (
         SELECT crypto_id, rank_category,
                market_cap_usd / (SELECT SUM(market_cap_usd) FROM Fact_Crypto_Market WHERE date = latest.d) AS share
         FROM Fact_Crypto_Market, latest
         WHERE date = latest.d
     )
SELECT rank_category,
       COUNT(*)                                   AS coins,
       ROUND(100.0 * SUM(share), 2)               AS share_pct,
       ROUND(SUM(share * share) * 10000, 1)       AS hhi_contribution
FROM shares
GROUP BY rank_category
ORDER BY share_pct DESC;

-- @name: 18_highest_volatility_cryptocurrencies
-- @title: Highest-volatility cryptocurrencies (minimum 30 valid days)
-- @desc: Average 24h intraday range % = (high - low) / low. Excludes illiquid coins with invalid ranges and requires >= 30 valid days.
SELECT c.symbol, c.name,
       COUNT(*)                                     AS valid_days,
       ROUND(AVG(f.volatility_pct_24h), 2)          AS avg_volatility_pct,
       ROUND(MAX(f.volatility_pct_24h), 2)          AS max_volatility_pct,
       ROUND(AVG(f.price_change_pct_24h), 3)        AS avg_daily_change_pct
FROM Fact_Crypto_Market f
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.volatility_pct_24h IS NOT NULL
GROUP BY f.crypto_id
HAVING COUNT(*) >= 30
ORDER BY avg_volatility_pct DESC
LIMIT 10;

-- @name: 19_lowest_volatility_cryptocurrencies
-- @title: Lowest-volatility cryptocurrencies (minimum 30 valid days)
-- @desc: Same metric as query 18, ordered ascending. Stablecoins and tokenised funds dominate the low-volatility end.
SELECT c.symbol, c.name,
       COUNT(*)                                     AS valid_days,
       ROUND(AVG(f.volatility_pct_24h), 3)          AS avg_volatility_pct,
       ROUND(MAX(f.volatility_pct_24h), 3)          AS max_volatility_pct
FROM Fact_Crypto_Market f
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.volatility_pct_24h IS NOT NULL
GROUP BY f.crypto_id
HAVING COUNT(*) >= 30
ORDER BY avg_volatility_pct ASC
LIMIT 10;

-- @name: 20_gainers_losers_by_market_cap_category
-- @title: Gainers vs losers by market cap category (latest snapshot)
-- @desc: Breadth of the market by size tier: how many coins rose or fell on the latest date.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT f.market_cap_category,
       COUNT(*) AS coins,
       SUM(CASE WHEN f.price_change_category = 'Gainer' THEN 1 ELSE 0 END) AS gainers,
       SUM(CASE WHEN f.price_change_category = 'Loser'  THEN 1 ELSE 0 END) AS losers,
       SUM(CASE WHEN f.price_change_category = 'Unchanged' THEN 1 ELSE 0 END) AS unchanged,
       ROUND(AVG(f.price_change_pct_24h), 3) AS avg_change_pct
FROM Fact_Crypto_Market f, latest
WHERE f.date = latest.d
GROUP BY f.market_cap_category
ORDER BY avg_change_pct DESC;

-- @name: 21_volume_to_market_cap_activity
-- @title: Most actively traded relative to size (latest snapshot, volume > 0)
-- @desc: Coins with the highest volume-to-market-cap ratio, a measure of trading turnover / speculative activity.
WITH latest AS (SELECT MAX(date) AS d FROM Fact_Crypto_Market)
SELECT c.symbol, c.name,
       ROUND(f.volume_market_cap_ratio, 4)       AS volume_to_mcap,
       ROUND(f.trading_volume_usd / 1e9, 2)      AS volume_bn,
       ROUND(f.market_cap_usd / 1e9, 2)          AS market_cap_bn,
       ROUND(f.price_change_pct_24h, 2)          AS change_24h_pct
FROM Fact_Crypto_Market f
JOIN latest ON f.date = latest.d
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.trading_volume_usd > 0
ORDER BY f.volume_market_cap_ratio DESC
LIMIT 10;

-- @name: 22_days_in_top10
-- @title: Most consistent top-10 cryptocurrencies
-- @desc: Number of snapshot dates each coin spent in the Top 10 rank category.
SELECT c.symbol, c.name,
       COUNT(*) AS days_in_top10,
       ROUND(AVG(f.market_cap_usd) / 1e9, 2) AS avg_market_cap_bn
FROM Fact_Crypto_Market f
JOIN Dim_Cryptocurrency c ON c.crypto_id = f.crypto_id
WHERE f.rank <= 10
GROUP BY f.crypto_id
ORDER BY days_in_top10 DESC, avg_market_cap_bn DESC
LIMIT 10;
