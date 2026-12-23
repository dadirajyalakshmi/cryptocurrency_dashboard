"""
Stage 3 - Load the cleaned star-schema tables into a SQLite database.

Reads : data/cleaned/dim_date.csv, dim_cryptocurrency.csv, fact_crypto_market.csv
Writes: data/crypto_market.db  (schema in sql/01_create_schema.sql)

Run from the project root:
    python python/03_load_database.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "cleaned"
DB = ROOT / "data" / "crypto_market.db"
SCHEMA = ROOT / "sql" / "01_create_schema.sql"


def main() -> None:
    if DB.exists():
        DB.unlink()

    con = sqlite3.connect(DB)
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = ON")

    tables = {
        "Dim_Date": CLEAN / "dim_date.csv",
        "Dim_Cryptocurrency": CLEAN / "dim_cryptocurrency.csv",
        "Fact_Crypto_Market": CLEAN / "fact_crypto_market.csv",
    }
    for table, path in tables.items():
        df = pd.read_csv(path)
        bool_cols = [c for c in df.columns if df[c].dtype == bool]
        for c in bool_cols:
            df[c] = df[c].astype(int)
        df.to_sql(table, con, if_exists="append", index=False)
        con.commit()
        count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table:22s}: {count:6d} rows loaded")

    # Integrity checks
    print("\nForeign key check:", con.execute("PRAGMA foreign_key_check").fetchall() or "OK")
    print("Integrity check   :", con.execute("PRAGMA integrity_check").fetchone()[0])
    print("SQLite version    :", sqlite3.sqlite_version)
    con.close()


if __name__ == "__main__":
    main()
