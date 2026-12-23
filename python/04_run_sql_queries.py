"""
Stage 3 - Execute every analytical query and export results to Markdown.

Reads : data/crypto_market.db, sql/02_analytical_queries.sql
Writes: documentation/sql_query_results.md

Run from the project root:
    python python/04_run_sql_queries.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "crypto_market.db"
QUERIES = ROOT / "sql" / "02_analytical_queries.sql"
OUT = ROOT / "documentation" / "sql_query_results.md"
MAX_ROWS_SHOWN = 12

MARKER = re.compile(
    r"--\s*@name:\s*(?P<name>\S+)\s*\n"
    r"--\s*@title:\s*(?P<title>.+?)\s*\n"
    r"--\s*@desc:\s*(?P<desc>.+?)\s*\n"
)


def split_queries(sql_text: str) -> list[dict]:
    matches = list(MARKER.finditer(sql_text))
    queries = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        body = sql_text[start:end].strip()
        queries.append({
            "name": m.group("name"),
            "title": m.group("title"),
            "desc": m.group("desc"),
            "sql": body,
        })
    return queries


def md_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows returned._"
    shown = df.head(MAX_ROWS_SHOWN).copy()
    headers = [str(c) for c in shown.columns]
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for _, row in shown.iterrows():
        cells = []
        for v in row:
            if pd.isna(v):
                cells.append("NULL")
            elif isinstance(v, float):
                if v != 0 and abs(v) < 0.001:
                    cells.append(f"{v:.3e}")
                else:
                    cells.append(f"{v:,.4f}".rstrip("0").rstrip("."))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    if len(df) > MAX_ROWS_SHOWN:
        lines.append(f"\n_Showing first {MAX_ROWS_SHOWN} of {len(df):,} rows._")
    return "\n".join(lines)


def main() -> None:
    con = sqlite3.connect(DB)
    queries = split_queries(QUERIES.read_text(encoding="utf-8"))
    print(f"Found {len(queries)} queries")

    parts = [
        "# SQL Query Results\n",
        "Database: `data/crypto_market.db` (SQLite) | Dialect: SQLite | "
        f"Queries executed: {len(queries)}\n",
    ]
    for q in queries:
        df = pd.read_sql_query(q["sql"], con)
        parts.append(f"\n## {q['name']} — {q['title']}\n")
        parts.append(f"**What it does:** {q['desc']}\n")
        parts.append(f"**Rows returned:** {len(df)}\n")
        parts.append(md_table(df) + "\n")
        print(f"  {q['name']:45s} rows={len(df):4d}")

    OUT.write_text("\n".join(parts), encoding="utf-8")
    con.close()
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
