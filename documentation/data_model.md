# Data Model (Star Schema)

![Star schema data model](../screenshots/data_model_diagram.png)

## 1. Why a star schema?

A star schema separates **events/measures** (the fact table) from **descriptive context** (dimension tables). It keeps the model fast, makes DAX measures simple and predictable, and avoids duplicated text across 17,600 rows. Every relationship is **one-to-many**, with dimensions on the "one" side filtering the fact table on the "many" side — no many-to-many relationships.

## 2. Tables

| Table | Grain / rows | Role | Key |
|---|---|---|---|
| **Fact_Crypto_Market** | one row per cryptocurrency per snapshot date · **17,600** | Measures & daily attributes | composite (`date`, `crypto_id`) |
| **Dim_Cryptocurrency** | one row per unique cryptocurrency · **143** | Descriptive identity (name, symbol, rank at last sighting) | `crypto_id` |
| **Dim_Date** | one row per calendar day 2026-04-21 → 2026-10-15 · **178** (176 with data) | Calendar attributes & time intelligence | `date` |

### Relationship diagram (Mermaid)

```mermaid
erDiagram
    Dim_Date ||--o{ Fact_Crypto_Market : "date (1 -> *)"
    Dim_Cryptocurrency ||--o{ Fact_Crypto_Market : "crypto_id (1 -> *)"

    Dim_Date {
        date date PK
        int year
        text quarter
        int month
        text month_name
        int day
        text weekday
        int weekday_num
        bool is_weekend
        bool has_data
    }
    Dim_Cryptocurrency {
        text crypto_id PK
        text symbol
        text name
        int last_seen_rank
        text rank_category
        date first_seen_date
        date last_seen_date
        int days_present
    }
    Fact_Crypto_Market {
        date date FK
        text crypto_id FK
        decimal current_price_usd
        decimal market_cap_usd
        decimal trading_volume_usd
        decimal high_24h_usd
        decimal low_24h_usd
        decimal price_range_24h_usd
        decimal price_change_pct_24h
        decimal volume_market_cap_ratio
        decimal volatility_pct_24h
        int rank
        text rank_category
        text price_change_category
        text market_cap_category
        text volatility_category
        bool high_low_valid
        bool price_outside_range
        datetime last_updated_utc
    }
```

## 3. Relationships in Power BI

| From (one side) | To (many side) | Cardinality | Cross-filter direction | Active |
|---|---|---|---|---|
| `Dim_Date[date]` | `Fact_Crypto_Market[date]` | One-to-many | Single | Yes |
| `Dim_Cryptocurrency[crypto_id]` | `Fact_Crypto_Market[crypto_id]` | One-to-many | Single | Yes |

**Click-by-click in Power BI Desktop:**

1. Open **Model view** (left sidebar, third icon).
2. Drag `Dim_Date[date]` onto `Fact_Crypto_Market[date]`. Confirm the relationship shows **1 to \***, `Dim_Date` on the one side.
3. Drag `Dim_Cryptocurrency[crypto_id]` onto `Fact_Crypto_Market[crypto_id]`. Confirm **1 to \***.
4. Double-click each relationship line → confirm **Cross filter direction: Single**, **Make this relationship active: Yes**.
5. Select `Dim_Date` → **Table tools → Mark as date table → Date = `date`** (requires unique, no blanks, no duplicates — already true).
6. In `Dim_Date`, select `month_name` → **Column tools → Sort by column → `month`**; select `weekday` → Sort by column → `weekday_num`.
7. Hide technical/duplicate columns from Report view (right-click → Hide in report view): `Fact_Crypto_Market[date]` and `[crypto_id]` can stay visible, but hide `Dim_Cryptocurrency[rank_category]` to avoid confusion with the daily `Fact_Crypto_Market[rank_category]` (use the Fact column for slicers/filters).
8. Set data categories: `Dim_Date[date]` → Date; `Dim_Cryptocurrency[symbol]` → text; price/volume/market-cap columns → Currency ($, 2 decimals); ratios → Decimal.

## 4. Model design rules followed

- **No duplicate business keys**: `(date, crypto_id)` is unique in the fact table (verified 0 duplicates).
- **No missing dimension keys**: every fact date exists in `Dim_Date`; every fact `crypto_id` exists in `Dim_Cryptocurrency`.
- **Unidirectional filtering**: dimensions filter the fact; fact does not filter dimensions (avoids ambiguous filter paths and circular dependencies).
- **No snowflaking**: everything needed for the four dashboard pages lives in these three tables; derived categories (`market_cap_category`, `volatility_category`, `price_change_category`) remain in the fact table because they vary by coin *and* date.
- **Unbalanced panel handled transparently**: `Dim_Date[has_data]` exposes missing source dates; `Dim_Cryptocurrency[days_present]` exposes partial-history coins.
- **Single source of truth**: the Power Query pipeline (`powerbi/power_query_crypto_cleaning.m`) produces `Clean_Crypto_Market`, from which `Fact_Crypto_Market`, `Dim_Cryptocurrency` and `Dim_Date` are derived — the same tables exported to `data/cleaned/` and loaded into SQLite.

## 5. SQLite database

The same schema is implemented in `sql/01_create_schema.sql` and loaded into `data/crypto_market.db` by `python/03_load_database.py`. SQLite foreign-key and integrity checks pass (`PRAGMA foreign_key_check` = OK, `PRAGMA integrity_check` = ok). All 22 analytical queries in `sql/02_analytical_queries.sql` run against this database.
