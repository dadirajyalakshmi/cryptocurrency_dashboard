-- ============================================================================
-- Cryptocurrency Market Intelligence & Analytics - SQLite schema
-- Database: data/crypto_market.db
-- Grain of Fact_Crypto_Market: one row per cryptocurrency per snapshot date
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Fact_Crypto_Market;
DROP TABLE IF EXISTS Dim_Cryptocurrency;
DROP TABLE IF EXISTS Dim_Date;

CREATE TABLE Dim_Date (
    date          TEXT PRIMARY KEY,          -- ISO date YYYY-MM-DD
    year          INTEGER NOT NULL,
    quarter       TEXT    NOT NULL,
    month         INTEGER NOT NULL,
    month_name    TEXT    NOT NULL,
    day           INTEGER NOT NULL,
    weekday       TEXT    NOT NULL,
    weekday_num   INTEGER NOT NULL,
    is_weekend    INTEGER NOT NULL,          -- 1 = Saturday/Sunday
    has_data      INTEGER NOT NULL           -- 0 = source has no snapshot on this date
);

CREATE TABLE Dim_Cryptocurrency (
    crypto_id       TEXT PRIMARY KEY,        -- CoinGecko id
    symbol          TEXT NOT NULL,
    name            TEXT NOT NULL,
    last_seen_rank  INTEGER NOT NULL,
    rank_category   TEXT NOT NULL,
    first_seen_date TEXT NOT NULL,
    last_seen_date  TEXT NOT NULL,
    days_present    INTEGER NOT NULL
);

CREATE TABLE Fact_Crypto_Market (
    date                   TEXT    NOT NULL,
    crypto_id              TEXT    NOT NULL,
    current_price_usd      REAL    NOT NULL,
    market_cap_usd         REAL    NOT NULL,
    trading_volume_usd     REAL    NOT NULL,
    high_24h_usd           REAL,
    low_24h_usd            REAL,
    price_range_24h_usd    REAL,
    price_change_pct_24h   REAL,
    volume_market_cap_ratio REAL,
    volatility_pct_24h     REAL,
    rank                   INTEGER NOT NULL,
    rank_category          TEXT    NOT NULL,
    price_change_category  TEXT    NOT NULL,
    market_cap_category    TEXT    NOT NULL,
    volatility_category    TEXT    NOT NULL,
    high_low_valid         INTEGER NOT NULL,
    price_outside_range    INTEGER NOT NULL,
    last_updated_utc       TEXT    NOT NULL,
    PRIMARY KEY (date, crypto_id),
    FOREIGN KEY (date) REFERENCES Dim_Date(date),
    FOREIGN KEY (crypto_id) REFERENCES Dim_Cryptocurrency(crypto_id)
);

CREATE INDEX idx_fact_crypto ON Fact_Crypto_Market(crypto_id);
CREATE INDEX idx_fact_date   ON Fact_Crypto_Market(date);
CREATE INDEX idx_fact_rank   ON Fact_Crypto_Market(rank);
