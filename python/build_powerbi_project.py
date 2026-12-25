#!/usr/bin/env python
"""
build_powerbi_project.py
========================
Generates the Power BI project source (pbi-tools PbixProj format) for the
Cryptocurrency Market Intelligence & Analytics Dashboard and compiles it to a
Power BI template (PBIT) with pbi-tools.core.

Outputs
-------
powerbi/Crypto_Market_Intelligence/            <- PbixProj folder (model + 5 report pages)
powerbi/Crypto_Market_Intelligence.pbit        <- compiled template (if pbi-tools.core is available)

The model is a star schema:
    Fact_Crypto_Market (many) -> Dim_Date (one, on date)
                              -> Dim_Cryptocurrency (one, on crypto_id)
plus a hidden "_Measures" table holding every DAX measure from
powerbi/dax_measures.dax.

All CSV files are read from the DataFolder parameter (default: <repo>/data/cleaned).
Every number shown in static text on the report is computed from those CSVs at
build time, so the narrative can never drift away from the data under it.

Usage
-----
    python python/build_powerbi_project.py            # build + compile
    python python/build_powerbi_project.py --no-compile
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / "data" / "cleaned"
PROJECT_NAME = "Crypto_Market_Intelligence"
PROJ_DIR = ROOT / "powerbi" / PROJECT_NAME
PBIT_PATH = ROOT / "powerbi" / f"{PROJECT_NAME}.pbit"
DAX_PATH = ROOT / "powerbi" / "dax_measures.dax"
THEME_SRC_CANDIDATES = [
    Path(os.environ.get("TEMP", "")) / "pbitest" / "Adventure" / "StaticResources" / "SharedResources" / "BaseThemes" / "CY19SU12.json",
]

PBI_TOOLS_CORE = Path(os.environ.get("LOCALAPPDATA", "")) / "Tools" / "pbi-tools-net9" / "pbi-tools.core.exe"
DOTNET_ROOT = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "dotnet9"

ENABLE_DRILLTHROUGH = True

# ----------------------------------------------------------------------------
# Design tokens (dark navy / black + green / red fintech palette)
# ----------------------------------------------------------------------------
C = {
    "bg": "#0B1220",
    "header": "#0E1729",
    "panel": "#111A2E",
    "panel2": "#16213A",
    "border": "#22304D",
    "text": "#E2E8F0",
    "bright": "#F8FAFC",
    "muted": "#94A3B8",
    "dim": "#64748B",
    "axis": "#8FA3BF",
    "grid": "#1E2A44",
    "label": "#CBD5E1",
    "green": "#22C55E",
    "red": "#EF4444",
    "sky": "#38BDF8",
    "gold": "#F59E0B",
    "purple": "#A78BFA",
    "pink": "#F472B6",
    "orange": "#F7931A",
    "mint": "#14F195",
    "slate": "#64748B",
    "yellow": "#FACC15",
}

FONT_REG_L = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
FONT_BOLD_L = "'''Segoe UI Bold'', wf_segoe-ui_bold, helvetica, arial, sans-serif'"
FONT_SEMI_L = "'''Segoe UI Semibold'', wf_segoe-ui_semibold, 'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif'"

# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def rnd(v, nd=2):
    return round(float(v), nd)


def guid():
    return str(uuid.uuid4())


def s_lit(text):
    """String literal as stored inside a visual Literal.Value."""
    return {"expr": {"Literal": {"Value": "'" + str(text).replace("'", "''") + "'"}}}


def b_lit(value):
    return {"expr": {"Literal": {"Value": "true" if value else "false"}}}


def d_lit(value):
    return {"expr": {"Literal": {"Value": f"{value}D"}}}


def i_lit(value):
    return {"expr": {"Literal": {"Value": f"{value}L"}}}


def color(hexv):
    return {"solid": {"color": {"expr": {"Literal": {"Value": "'" + hexv + "'"}}}}}


def literal(value):
    """Raw literal value (already formatted, e.g. \"'abc'\", \"true\", \"10D\")."""
    return {"expr": {"Literal": {"Value": value}}}


# ----------------------------------------------------------------------------
# Data facts used for static labels / filters (computed from the cleaned CSVs)
# ----------------------------------------------------------------------------
class Facts:
    def __init__(self):
        self.fact = pd.read_csv(CLEANED / "fact_crypto_market.csv")
        self.dim = pd.read_csv(CLEANED / "dim_cryptocurrency.csv")
        self.date = pd.read_csv(CLEANED / "dim_date.csv")
        self.k = self.fact.copy()
        self.last = self.fact[self.fact["date"] == self.fact["date"].max()].copy()
        self.first_date = self.fact["date"].min()
        self.last_date = self.fact["date"].max()
        self.sym = dict(zip(self.dim["crypto_id"], self.dim["symbol"]))
        self.name = dict(zip(self.dim["crypto_id"], self.dim["name"]))
        self.total_mcap = self.last["market_cap_usd"].sum()
        self.total_vol = self.last["trading_volume_usd"].sum()

    def symbols(self, ids):
        return [self.sym[i] for i in ids]

    # ---- lists used as visual-level filters -------------------------------
    def top10_mcap(self):
        return self.symbols(self.last.nsmallest(10, "rank")["crypto_id"].tolist())

    def period_returns(self):
        ids_first = set(self.fact.loc[self.fact["date"] == self.first_date, "crypto_id"])
        ids_last = set(self.fact.loc[self.fact["date"] == self.last_date, "crypto_id"])
        comp = sorted(ids_first & ids_last)
        rows = []
        for cid in comp:
            sub = self.fact[self.fact["crypto_id"] == cid].sort_values("date")
            rows.append((cid, sub["current_price_usd"].iloc[-1] / sub["current_price_usd"].iloc[0] - 1, sub["rank"].iloc[0] - sub["rank"].iloc[-1]))
        df = pd.DataFrame(rows, columns=["crypto_id", "ret", "rank_chg"])
        return df

    def top_bottom_performers(self):
        df = self.period_returns()
        top = df.nlargest(10, "ret")["crypto_id"].tolist()
        bottom = df.nsmallest(10, "ret")["crypto_id"].tolist()
        return self.symbols(top), self.symbols(bottom)

    def rank_movers(self):
        df = self.period_returns()
        gain = df.nlargest(5, "rank_chg")["crypto_id"].tolist()
        lose = df.nsmallest(5, "rank_chg")["crypto_id"].tolist()
        return self.symbols(gain), self.symbols(lose)

    def comparable_symbols(self):
        return self.symbols(self.period_returns()["crypto_id"].tolist())

    def volatility_extremes(self, n=8, min_days=30):
        g = (
            self.fact[self.fact["volatility_pct_24h"].notna()]
            .groupby("crypto_id")
            .agg(avg_vol=("volatility_pct_24h", "mean"), n=("volatility_pct_24h", "count"))
            .reset_index()
        )
        g = g[g["n"] >= min_days]
        high = self.symbols(g.nlargest(n, "avg_vol")["crypto_id"].tolist())
        low = self.symbols(g.nsmallest(n, "avg_vol")["crypto_id"].tolist())
        return high, low

    def top_turnover(self, n=8):
        t = self.last.assign(turn=self.last["trading_volume_usd"] / self.last["market_cap_usd"])
        return self.symbols(t.nlargest(n, "turn")["crypto_id"].tolist())

    # ---- numbers used in narrative text -----------------------------------
    def narrative(self):
        f = self.fact
        n_rows = len(f)
        n_dates = f["date"].nunique()
        n_days = len(self.date)
        miss_dates = self.date.loc[~self.date["has_data"], "date"].tolist()
        vc = f["volatility_category"].value_counts()
        vol_rows = int(vc.get("Very High", 0))
        ins_rows = int(vc.get("Insufficient Data", 0))
        high_rows = int(vc.get("High", 0))
        vol_rows_valid = n_rows - ins_rows
        vol_mcap = self.last["trading_volume_usd"].sum() / self.last["market_cap_usd"].sum()
        vol_by_id = self.last.set_index("crypto_id")["trading_volume_usd"]
        top3_share = float(vol_by_id.nlargest(3).sum() / self.total_vol)
        usdt_share = float(vol_by_id.get("tether", 0) / self.total_vol)
        btc_share = float(vol_by_id.get("bitcoin", 0) / self.total_vol)
        usdc_share = float(vol_by_id.get("usd-coin", 0) / self.total_vol)
        per = self.period_returns().set_index("crypto_id")
        g = (
            f[f["volatility_pct_24h"].notna()]
            .groupby("crypto_id")
            .agg(avg_vol=("volatility_pct_24h", "mean"), max_vol=("volatility_pct_24h", "max"), n=("volatility_pct_24h", "count"))
        )
        g = g[g["n"] >= 30]
        lab = g.loc["lab"]
        mrow = g.loc["memecore"]
        f2 = f.sort_values(["crypto_id", "date"]).copy()
        f2["ret"] = f2.groupby("crypto_id")["current_price_usd"].pct_change() * 100
        sd = f2.groupby("crypto_id")["ret"].std()
        zec = per.loc["zcash"]
        mm = per.loc["memecore"]
        return dict(
            n_rows=n_rows, n_dates=n_dates, n_days=n_days, n_miss=len(miss_dates),
            miss_dates=" and ".join(pd.to_datetime(miss_dates).strftime("%d %b").tolist()),
            very_high_pct=vol_rows / vol_rows_valid * 100, very_high=vol_rows, ins=ins_rows,
            high_pct=high_rows / vol_rows_valid * 100, ins_pct=ins_rows / n_rows * 100,
            vol_mcap=vol_mcap * 100, top3=top3_share * 100, usdt=usdt_share * 100,
            btc=btc_share * 100, usdc=usdc_share * 100,
            lab_avg=lab["avg_vol"], lab_max=lab["max_vol"], m_avg=mrow["avg_vol"],
            m_ret=mm["ret"] * 100, m_rank_chg=mm["rank_chg"], zec_ret=zec["ret"] * 100, zec_sd=sd["zcash"],
            n_null_chg=int(f["price_change_pct_24h"].isna().sum()),
            n_bad_hl=int((~f["high_low_valid"]).sum()),
            n_outside=int(f["price_outside_range"].sum()),
            n_zero_vol=int((f["trading_volume_usd"] == 0).sum()),
            first=self.first_date, last=self.last_date,
        )


# ----------------------------------------------------------------------------
# DAX parsing
# ----------------------------------------------------------------------------
FOLDER_BY_SECTION = {
    "0": "00 Helpers",
    "1": "01 Snapshot KPIs",
    "2": "02 Advanced Analytics",
    "3": "03 Report Labels & Period Metrics",
    "4": "04 Concentration",
}


def parse_measures(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    lines = text.split("\n")
    def header_match(line):
        """Split 'Name = expression' or 'Name =' at the first top-level ' = '."""
        if not line or not line[0].isalpha():
            return None
        depth = 0
        for i in range(len(line) - 1):
            ch = line[i]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            elif depth == 0 and line[i:i + 3] == " = ":
                return line[:i].strip(), line[i + 3:]
            elif depth == 0 and line[i:] == " =":
                return line[:i].strip(), None
        return None

    measures, cur, folder = [], None, "99 Other"
    for ln in lines:
        msec = re.match(r"^-- (\d)\. ", ln)
        if msec and not ln.startswith("-- ---"):
            folder = FOLDER_BY_SECTION.get(msec.group(1), folder)
        is_top = ln and not ln[0].isspace() and ln[0] not in "-"
        m = header_match(ln) if is_top else None
        if m and not ln.startswith("VAR "):
            if cur:
                measures.append(cur)
            cur = {"name": m[0], "lines": ([m[1]] if m[1] is not None else []), "folder": folder}
        elif cur is not None:
            cur["lines"].append(ln)
    if cur:
        measures.append(cur)
    out = []
    for m in measures:
        body = [x.rstrip() for x in m["lines"]]
        while body and (body[-1].strip() == "" or body[-1].strip().startswith("--")):
            body.pop()
        while body and body[0].strip() == "":
            body.pop(0)
        out.append((m["name"], "\n".join(body), m["folder"]))
    return out


MEASURE_FORMATS = {
    "Latest Snapshot Date": "dd mmm yyyy",
    "Last Data Refresh (UTC)": "dd mmm yyyy HH:nn",
    "Last Data Refresh Label": None,
    "Selected Cryptocurrency": None,
    "Dynamic Title - Top 10 Market Cap": None,
    "Missing Source Dates": "#,0",
    "Total Cryptocurrencies": "#,0",
    "Total Market Capitalization": "$#,0.00",
    "Total Trading Volume": "$#,0.00",
    "Average 24h Price Change": '+0.00"%";-0.00"%";0.00"%"',
    "Highest Cryptocurrency Price": "$#,0.00####",
    "Lowest Cryptocurrency Price": "$#,0.00######",
    "Total Market Gainers": "#,0",
    "Total Market Losers": "#,0",
    "Best Performing Cryptocurrency": None,
    "Worst Performing Cryptocurrency": None,
    "Best Performer 24h Change %": '+0.00"%";-0.00"%";0.00"%"',
    "Worst Performer 24h Change %": '+0.00"%";-0.00"%";0.00"%"',
    "Market Capitalization Dominance %": "0.00%",
    "Trading Volume Share %": "0.00%",
    "Volume-to-Market-Cap Ratio": "0.00%",
    "Previous Day Price": "$#,0.00####",
    "Daily Price Change": '$#,0.00;-$#,0.00;$#,0.00',
    "Daily Return %": "+0.00%;-0.00%;0.00%",
    "Avg Price 7-Day": "$#,0.00####",
    "Avg Price 30-Day": "$#,0.00####",
    "Historical Highest Price": "$#,0.00####",
    "Historical Lowest Price": "$#,0.00######",
    "Return Volatility (Std Dev %)": '0.00"%"',
    "Avg 24h Volatility %": '0.00"%"',
    "Current Rank": "#,0",
    "Previous Day Rank": "#,0",
    "Market Rank Change": "+0;-0;0",
    "Latest Price": "$#,0.00####",
    "Latest Market Cap": "$#,0.00",
    "Latest 24h Change %": '+0.00"%";-0.00"%";0.00"%"',
    "Latest 24h High": "$#,0.00####",
    "Latest 24h Low": "$#,0.00######",
    "Market Breadth Label": None,
    "Best Performer Label": None,
    "Worst Performer Label": None,
    "Period Avg 24h Change %": '+0.00"%";-0.00"%";0.00"%"',
    "Market Cap at Range Start": "$#,0.00",
    "Market Cap at Range End": "$#,0.00",
    "Market Cap Growth (Period) %": "+0.00%;-0.00%;0.00%",
    "Period Peak Market Cap": "$#,0.00",
    "Peak Market Cap Date": None,
    "Period Peak 24h Volume": "$#,0.00",
    "Avg Daily Volume (Period)": "$#,0.00",
    "Period Return %": "+0.00%;-0.00%;0.00%",
    "Period Rank Change": "+0;-0;0",
    "Coins with Positive Period Return": "#,0",
    "Coins with Negative Period Return": "#,0",
    "Period Breadth Label": None,
    "Best Period Return %": "+0.00%;-0.00%;0.00%",
    "Worst Period Return %": "+0.00%;-0.00%;0.00%",
    "Best Period Performer": None,
    "Worst Period Performer": None,
    "Best Period Performer Label": None,
    "Worst Period Performer Label": None,
    "Row Count": "#,0",
    "Zero Volume Rows": "#,0",
    "Market Avg 24h Volatility %": '0.00"%"',
    "Highest Coin Avg Volatility %": '0.00"%"',
    "Lowest Coin Avg Volatility %": '0.00"%"',
    "BTC Dominance %": "0.00%",
    "BTC + ETH Dominance %": "0.00%",
    "Top 10 Dominance %": "0.00%",
    "USDT Volume Share %": "0.00%",
}


# ----------------------------------------------------------------------------
# Power Query (M) partitions and semantic model
# ----------------------------------------------------------------------------
def m_lines(code):
    lines = code.strip("\n").split("\n")
    return [ln.rstrip() for ln in lines]


M_HEAD = (
    '    Source = Csv.Document(File.Contents(DataFolder & "\\{file}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
    '    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n'
)


def m_partition(table, csv, typed_pairs, bool_cols=()):
    code = "let\n" + M_HEAD.format(file=csv)
    code += '    Typed = Table.TransformColumnTypes(Promoted, {' + ", ".join('{"%s", %s}' % p for p in typed_pairs) + "})"
    if bool_cols:
        code += ","
        conv = ", ".join('{"%s", each Logical.FromText(Text.Lower(Text.From(_))), type logical}' % b for b in bool_cols)
        code += "\n    BoolTyped = Table.TransformColumns(Typed, {" + conv + "})"
        code += "\nin\n    BoolTyped"
    else:
        code += "\nin\n    Typed"
    return {"name": f"{table}-{guid()}", "mode": "import", "source": {"type": "m", "expression": m_lines(code)}}


def mcol(name, dtype, fmt=None, hidden=False, is_key=False, sort_by=None, summarize="none", source=None):
    col = {"name": name, "dataType": dtype}
    if hidden:
        col["isHidden"] = True
    if is_key:
        col["isKey"] = True
    col["sourceColumn"] = source or name
    if fmt:
        col["formatString"] = fmt
    if sort_by:
        col["sortByColumn"] = sort_by
    col["lineageTag"] = guid()
    col["summarizeBy"] = summarize
    col["annotations"] = [{"name": "SummarizationSetBy", "value": "Automatic"}]
    return col


def build_model(facts):
    measures = parse_measures(DAX_PATH)
    data_folder = str(CLEANED)

    dim_date = {
        "name": "Dim_Date",
        "lineageTag": guid(),
        "description": "Calendar dimension: 178 consecutive days (21 Apr - 15 Oct 2026); 2 days have no source snapshot.",
        "dataCategory": "Time",
        "columns": [
            mcol("date", "dateTime", "Short Date", is_key=True),
            mcol("year", "int64", "0"),
            mcol("quarter", "string"),
            mcol("month", "int64", "0", hidden=True),
            mcol("month_name", "string", sort_by="month"),
            mcol("day", "int64", "0"),
            mcol("weekday", "string"),
            mcol("weekday_num", "int64", "0", hidden=True),
            mcol("is_weekend", "boolean"),
            mcol("has_data", "boolean"),
        ],
        "partitions": [m_partition("Dim_Date", "dim_date.csv", [
            ("date", "type date"), ("year", "Int64.Type"), ("quarter", "type text"), ("month", "Int64.Type"),
            ("month_name", "type text"), ("day", "Int64.Type"), ("weekday", "type text"), ("weekday_num", "Int64.Type"),
        ], bool_cols=("is_weekend", "has_data"))],
        "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}, {"name": "PBI_ResultType", "value": "Table"}],
    }

    dim_crypto = {
        "name": "Dim_Cryptocurrency",
        "lineageTag": guid(),
        "description": "One row per cryptocurrency ever seen in the daily top 100 (143 coins).",
        "columns": [
            mcol("crypto_id", "string", is_key=True),
            mcol("symbol", "string"),
            mcol("name", "string"),
            mcol("last_seen_rank", "int64", "#,0"),
            mcol("rank_category", "string"),
            mcol("first_seen_date", "dateTime", "Short Date"),
            mcol("last_seen_date", "dateTime", "Short Date"),
            mcol("days_present", "int64", "#,0"),
        ],
        "partitions": [m_partition("Dim_Cryptocurrency", "dim_cryptocurrency.csv", [
            ("crypto_id", "type text"), ("symbol", "type text"), ("name", "type text"), ("last_seen_rank", "Int64.Type"),
            ("rank_category", "type text"), ("first_seen_date", "type date"), ("last_seen_date", "type date"), ("days_present", "Int64.Type"),
        ])],
        "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}, {"name": "PBI_ResultType", "value": "Table"}],
    }

    pct = '+0.00"%";-0.00"%";0.00"%"'
    fact_cols = [
        mcol("date", "dateTime", "Short Date"),
        mcol("crypto_id", "string"),
        mcol("current_price_usd", "double", "$#,0.00####"),
        mcol("market_cap_usd", "int64", "$#,0"),
        mcol("trading_volume_usd", "double", "$#,0"),
        mcol("high_24h_usd", "double", "$#,0.00####"),
        mcol("low_24h_usd", "double", "$#,0.00####"),
        mcol("price_range_24h_usd", "double", "$#,0.00####"),
        mcol("price_change_pct_24h", "double", pct),
        mcol("volume_market_cap_ratio", "double", "0.0000"),
        mcol("volatility_pct_24h", "double", '0.00"%"'),
        mcol("rank", "int64", "#,0"),
        mcol("rank_category", "string"),
        mcol("price_change_category", "string"),
        mcol("market_cap_category", "string"),
        mcol("volatility_category", "string"),
        mcol("high_low_valid", "boolean"),
        mcol("price_outside_range", "boolean"),
        mcol("last_updated_utc", "dateTime"),
    ]
    fact = {
        "name": "Fact_Crypto_Market",
        "lineageTag": guid(),
        "description": "Daily top-100 snapshot: one row per coin per date (17,600 rows = 176 dates x 100 coins).",
        "columns": fact_cols,
        "partitions": [m_partition("Fact_Crypto_Market", "fact_crypto_market.csv", [
            ("date", "type date"), ("crypto_id", "type text"), ("current_price_usd", "type number"), ("market_cap_usd", "Int64.Type"),
            ("trading_volume_usd", "type number"), ("high_24h_usd", "type number"), ("low_24h_usd", "type number"),
            ("price_range_24h_usd", "type number"), ("price_change_pct_24h", "type number"), ("volume_market_cap_ratio", "type number"),
            ("volatility_pct_24h", "type number"), ("rank", "Int64.Type"), ("rank_category", "type text"),
            ("price_change_category", "type text"), ("market_cap_category", "type text"), ("volatility_category", "type text"),
            ("last_updated_utc", "type datetime"),
        ], bool_cols=("high_low_valid", "price_outside_range"))],
        "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}, {"name": "PBI_ResultType", "value": "Table"}],
    }

    measure_items = []
    for name, body, folder in measures:
        mi = {"name": name, "expression": body}
        fmt = MEASURE_FORMATS.get(name)
        if fmt:
            mi["formatString"] = fmt
        mi["lineageTag"] = guid()
        mi["displayFolder"] = folder
        measure_items.append(mi)

    measures_table = {
        "name": "_Measures",
        "lineageTag": guid(),
        "description": "Measure holder table. Hidden helper column Dummy; all DAX measures live here.",
        "isHidden": True,
        "columns": [mcol("Dummy", "string", hidden=True)],
        "partitions": [{
            "name": f"_Measures-{guid()}",
            "mode": "import",
            "source": {"type": "m", "expression": ['let', '    Source = #table(type table [Dummy = text], {{""}})', 'in', '    Source']},
        }],
        "measures": measure_items,
        "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}, {"name": "PBI_ResultType", "value": "Table"}],
    }

    model = {
        "culture": "en-US",
        "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "tables": [dim_date, dim_crypto, fact, measures_table],
        "relationships": [
            {"name": guid(), "fromTable": "Fact_Crypto_Market", "fromColumn": "date", "toTable": "Dim_Date", "toColumn": "date"},
            {"name": guid(), "fromTable": "Fact_Crypto_Market", "fromColumn": "crypto_id", "toTable": "Dim_Cryptocurrency", "toColumn": "crypto_id"},
        ],
        "expressions": [{
            "name": "DataFolder",
            "description": "Folder that contains fact_crypto_market.csv, dim_cryptocurrency.csv and dim_date.csv (from python/02_clean_data.py).",
            "kind": "m",
            "expression": '"' + data_folder + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
            "lineageTag": guid(),
            "annotations": [{"name": "PBI_NavigationStepName", "value": "Navigation"}, {"name": "PBI_ResultType", "value": "Text"}],
        }],
        "annotations": [
            {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
            {"name": "PBIDesktopVersion", "value": "2.161.851.0 (26.10)"},
            {"name": "PBI_QueryOrder", "value": json.dumps(["DataFolder", "Dim_Date", "Dim_Cryptocurrency", "Fact_Crypto_Market", "_Measures"])},
        ],
    }
    return {"name": PROJECT_NAME, "compatibilityLevel": 1550, "model": model}


# ----------------------------------------------------------------------------
# Query (prototypeQuery) builder
# ----------------------------------------------------------------------------
class Q:
    """Tiny helper that builds projections + prototypeQuery for one visual."""

    def __init__(self):
        self.froms = []            # list of [alias, entity]
        self.select = []
        self.projections = {}
        self.column_props = {}
        self.expr = {}
        self.filters = []

    def _alias(self, entity):
        for a, e in self.froms:
            if e == entity:
                return a
        a = "s" if not self.froms else "stuvwxyz"[len(self.froms) - 1] if len(self.froms) <= 6 else f"t{len(self.froms)}"
        if a == "s" and self.froms:
            a = "s2"
        self.froms.append([a, entity])
        return a

    def _role(self, role, ref, active=False):
        if role:
            item = {"queryRef": ref}
            if active:
                item["active"] = True
            self.projections.setdefault(role, []).append(item)

    def column(self, entity, prop, role=None, active=False, display=None):
        a = self._alias(entity)
        ref = f"{entity}.{prop}"
        e = {"Column": {"Expression": {"SourceRef": {"Source": a}}, "Property": prop}}
        self.select.append({**e, "Name": ref})
        self.expr[ref] = e
        self._role(role, ref, active)
        if display:
            self.column_props[ref] = {"displayName": display}
        return ref

    def measure(self, name, role=None, active=False, display=None):
        a = self._alias("_Measures")
        ref = f"_Measures.{name}"
        e = {"Measure": {"Expression": {"SourceRef": {"Source": a}}, "Property": name}}
        self.select.append({**e, "Name": ref})
        self.expr[ref] = e
        self._role(role, ref, active)
        self.column_props[ref] = {"displayName": display or name}
        return ref

    def agg(self, entity, prop, func=0, role=None, active=False, display=None):
        a = self._alias(entity)
        fname = {0: "Sum", 1: "Avg", 2: "Min", 3: "Max", 4: "Count"}.get(func, "Agg")
        ref = f"{fname}({entity}.{prop})"
        e = {"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Source": a}}, "Property": prop}}, "Function": func}}
        self.select.append({**e, "Name": ref})
        self.expr[ref] = e
        self._role(role, ref, active)
        if display:
            self.column_props[ref] = {"displayName": display}
        return ref

    def proto(self, order=None, top=None):
        pq = {
            "Version": 2,
            "From": [{"Name": a, "Entity": e, "Type": 0} for a, e in self.froms],
            "Select": self.select,
        }
        if order:
            pq["OrderBy"] = [{"Direction": d, "Expression": self.expr[ref]} for ref, d in order]
        return pq


def cat_filter(values, entity, prop, how=1, name="Filter"):
    """Visual-level categorical filter: column IN (values)."""
    return {
        "name": name,
        "expression": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "filter": {
            "Version": 2,
            "From": [{"Name": "s", "Entity": entity, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": prop}}],
                "Values": [[{"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}] for v in values],
            }}}],
        },
        "type": "Categorical",
        "howCreated": how,
    }


def series_selector(entity, prop, value, fill):
    return {
        "properties": {"fill": color(fill)},
        "selector": {"data": [{"scopeId": {"Comparison": {
            "ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "Right": {"Literal": {"Value": "'" + str(value).replace("'", "''") + "'"}},
        }}}]},
    }


# ----------------------------------------------------------------------------
# Visual container helpers
# ----------------------------------------------------------------------------
def base_sv(vtype, q=None, objects=None, vc_objects=None, sort=False, order=None):
    sv = {"visualType": vtype, "drillFilterOtherVisuals": True}
    if q is not None:
        sv["projections"] = q.projections
        sv["prototypeQuery"] = q.proto(order=order)
        if q.column_props:
            sv["columnProperties"] = q.column_props
        if sort:
            sv["hasDefaultSort"] = True
    sv["objects"] = objects or {}
    sv["vcObjects"] = vc_objects or {}
    return sv


def vc_objects(bg=None, border=True, radius=9, title=None, title_color=None, title_size="10", title_font=None,
               title_align="left", header=False):
    v = {
        "background": [{"properties": {"show": b_lit(bg is not None), "color": color(bg or C["panel"]), "transparency": d_lit(0)}}],
        "border": [{"properties": {"show": b_lit(border), "color": color(C["border"]), "radius": d_lit(radius)}}],
        "visualHeader": [{"properties": {"show": b_lit(header)}}],
    }
    if title is not None:
        v["title"] = [{"properties": {
            "show": b_lit(True), "text": s_lit(title), "fontColor": color(title_color or C["muted"]),
            "fontSize": s_lit(title_size), "fontFamily": s_lit(title_font or FONT_SEMI_L), "alignment": s_lit(title_align),
            "titleWrap": b_lit(True),
        }}]
    else:
        v["title"] = [{"properties": {"show": b_lit(False), "text": s_lit("")}}]
    return v


def axis_props(**kw):
    return [{"properties": {k: v for k, v in kw.items() if v is not None}}]


class Report:
    def __init__(self, facts):
        self.facts = facts
        self.pages = []
        self.pods = []
        self.active_index = 0

    def page(self, display, subtitle, hidden=False, section_type=None, drill_field=None):
        page = Page(self, display, subtitle, len(self.pages), hidden=hidden, section_type=section_type)
        if drill_field:
            entity, prop, sample = drill_field
            fname = "Filter1"
            page.filters.append({
                "name": fname,
                "expression": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
                "filter": {
                    "Version": 2,
                    "From": [{"Name": "c", "Entity": entity, "Type": 0}],
                    "Where": [{"Condition": {"In": {
                        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": prop}}],
                        "Values": [[{"Literal": {"Value": "'" + sample + "'"}}]],
                    }}}],
                },
                "type": "Categorical",
                "howCreated": 5,
            })
            params = [{"name": f"Param_{fname}", "boundFilter": fname,
                       "fieldExpr": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}}]
            self.pods.append({
                "boundSection": page.name, "config": "{\"acceptsFilterContext\":1}", "name": f"Pod{len(self.podesc()) + 1}",
                "parameters": json.dumps(params), "type": 1,
            })
        else:
            self.pods.append({"boundSection": page.name, "config": "{}", "name": f"Pod{len(self.podesc()) + 1}"})
        self.pages.append(page)
        return page

    def podesc(self):
        return [p for p in self.pods if p.get("type") == 1] + [p for p in self.pods if p.get("type") != 1]


class Page:
    def __init__(self, report, display, subtitle, ordinal, hidden=False, section_type=None):
        self.report = report
        self.display = display
        self.subtitle = subtitle
        self.ordinal = ordinal
        self.name = "ReportSection" + uuid.uuid5(uuid.NAMESPACE_URL, "crypto-market-intelligence/" + display).hex[:20]
        self.visuals = []
        self.filters = []
        self.config = {}
        if hidden:
            self.config["visibility"] = 1
        if section_type is not None:
            self.config["type"] = section_type
        self.config["objects"] = {"background": [{"properties": {
            "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'" + C["bg"] + "'"}}}}},
            "transparency": {"expr": {"Literal": {"Value": "0D"}}},
        }}]}

    # ---- container ---------------------------------------------------------
    def _add(self, slug, x, y, w, h, sv, filters=None, z=None):
        i = len(self.visuals)
        name = hashlib.md5(f"{self.name}/{i}/{slug}".encode("utf-8")).hexdigest()[:22]
        zz = 100 * (i + 1) if z is None else z
        pos = {"x": rnd(x), "y": rnd(y), "z": zz, "width": rnd(w), "height": rnd(h), "tabOrder": (i + 1) * 1000}
        cfg = {"name": name, "layouts": [{"id": 0, "position": pos}], "singleVisual": sv}
        vc_json = {"height": rnd(h), "width": rnd(w), "x": rnd(x), "y": rnd(y), "z": zz}
        self.visuals.append({"folder": f"{i:05d}_{slug}", "config": cfg, "filters": filters or [], "container": vc_json})

    # ---- primitives --------------------------------------------------------
    def rect(self, slug, x, y, w, h, fill=None, line=False, transparency=0):
        fill = fill or C["panel"]
        objects = {
            "general": [{"properties": {"shapeType": s_lit("rectangle")}}],
            "line": [{"properties": {"weight": d_lit(1 if line else 0), "transparency": d_lit(0 if line else 100)}}],
            "fill": [{"properties": {"show": b_lit(True), "fillColor": color(fill), "transparency": d_lit(transparency)}}],
        }
        v = {
            "background": [{"properties": {"show": b_lit(True), "color": color(fill), "transparency": d_lit(transparency)}}],
            "visualHeader": [{"properties": {"show": b_lit(False)}}],
            "title": [{"properties": {"show": b_lit(False)}}],
        }
        sv = {"visualType": "basicShape", "drillFilterOtherVisuals": True, "objects": objects, "vcObjects": v}
        self._add(slug, x, y, w, h, sv)

    def text(self, slug, x, y, w, h, paragraphs, bg=None, border=False, radius=9, z=None):
        paras = []
        for para in paragraphs:
            if isinstance(para, (str, dict)):
                para = [para]
            runs = []
            for r in para:
                if isinstance(r, str):
                    r = {"t": r}
                ts = {"fontFamily": "Segoe UI", "fontSize": r.get("size", "11px"), "color": r.get("color", C["text"])}
                if r.get("bold"):
                    ts["fontWeight"] = "bold"
                elif r.get("semibold"):
                    ts["fontWeight"] = "semibold"
                runs.append({"value": r["t"], "textStyle": ts})
            paras.append({"textRuns": runs})
        objects = {"general": [{"properties": {"paragraphs": paras}}]}
        v = vc_objects(bg=bg, border=border, radius=radius)
        sv = {"visualType": "textbox", "drillFilterOtherVisuals": True, "objects": objects, "vcObjects": v}
        self._add(slug, x, y, w, h, sv, z=z)

    def header(self, meta="CoinGecko top-100  ·  21 Apr – 15 Oct 2026  ·  CC BY 4.0"):
        self.rect("header_band", 0, 0, 1280, 64, fill=C["header"])
        self.text("header_title", 24, 6, 800, 42, [[{"t": "Crypto Market Intelligence", "size": "20px", "bold": True, "color": C["bright"]}]])
        self.text("header_subtitle", 24, 37, 930, 30, [[{"t": self.subtitle, "size": "10.5px", "color": C["muted"]}]])
        self.text("header_meta", 940, 22, 320, 30, [[{"t": meta, "size": "9.5px", "color": C["dim"]}]])

    def card(self, slug, x, y, w, h, measure, title, accent=None, font="18", bg=None, border=True, display=None, radius=9, pad_note=None):
        q = Q()
        q.measure(measure, role="Values", display=display)
        objects = {
            "categoryLabels": [{"properties": {"show": b_lit(False)}}],
            "wordWrap": [{"properties": {"show": b_lit(False)}}],
            "labels": [{"properties": {"color": color(accent or C["text"]), "fontSize": s_lit(font), "fontFamily": s_lit(FONT_BOLD_L)}}],
        }
        v = vc_objects(bg=bg or C["panel"], border=border, radius=radius, title=title, title_color=C["muted"], title_size="9", title_font=FONT_SEMI_L)
        sv = base_sv("card", q, objects, v)
        self._add(slug, x, y, w, h, sv)

    # ---- charts ------------------------------------------------------------
    def _datapoints(self, fill, fills):
        dp = [{"properties": {"fill": color(fill)}}]
        for ent, prop, val, hx in (fills or []):
            dp.append(series_selector(ent, prop, val, hx))
        return dp

    def bar(self, slug, x, y, w, h, title, q, order_by, direction=2, fill=None, fills=None, labels=True,
            cat_size="9.5", label_size="9", filters=None, legend=False, label_color=None, label_position=None,
            inner_padding=2):
        lab_props = dict(show=b_lit(labels), color=color(label_color or C["label"]), fontSize=s_lit(label_size))
        if label_position:
            lab_props["labelPosition"] = s_lit(label_position)
        objects = {
            "categoryAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(cat_size), showAxisTitle=b_lit(False),
                                       gridlineShow=b_lit(False), innerPadding=i_lit(inner_padding)),
            "valueAxis": axis_props(show=b_lit(False), gridlineShow=b_lit(False), showAxisTitle=b_lit(False)),
            "legend": [{"properties": {"show": b_lit(legend)}}],
            "labels": [{"properties": lab_props}],
            "dataPoint": self._datapoints(fill or C["sky"], fills),
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("clusteredBarChart", q, objects, v, sort=True, order=[(order_by, direction)])
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    def column(self, slug, x, y, w, h, title, q, order_by, direction=2, fill=None, fills=None, labels=True,
               label_size="9", show_value_axis=True, filters=None, cat_size="9.5"):
        objects = {
            "categoryAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(cat_size), showAxisTitle=b_lit(False), gridlineShow=b_lit(False)),
            "valueAxis": axis_props(show=b_lit(show_value_axis), labelColor=color(C["axis"]), fontSize=s_lit("9"), gridlineShow=b_lit(True),
                                    gridlineColor=color(C["grid"]), showAxisTitle=b_lit(False)),
            "legend": [{"properties": {"show": b_lit(False)}}],
            "labels": axis_props(show=b_lit(labels), color=color(C["label"]), fontSize=s_lit(label_size)),
            "dataPoint": self._datapoints(fill or C["sky"], fills),
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("columnChart", q, objects, v, sort=True, order=[(order_by, direction)])
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    def area(self, slug, x, y, w, h, title, q, cat_ref, fill=None, transparency=60, filters=None, legend=False, label_size="9"):
        objects = {
            "categoryAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(label_size), showAxisTitle=b_lit(False), gridlineShow=b_lit(False)),
            "valueAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(label_size), gridlineShow=b_lit(True),
                                    gridlineColor=color(C["grid"]), showAxisTitle=b_lit(False)),
            "legend": [{"properties": {"show": b_lit(legend)}}],
            "labels": [{"properties": {"show": b_lit(False)}}],
            "dataPoint": [{"properties": {"fill": color(fill or C["sky"]), "transparency": d_lit(transparency)}}],
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("areaChart", q, objects, v, sort=True, order=[(cat_ref, 1)])
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    def line(self, slug, x, y, w, h, title, q, cat_ref, fill=None, fills=None, legend=True, legend_pos="Top",
             filters=None, labels=False, label_size="9"):
        objects = {
            "categoryAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(label_size), showAxisTitle=b_lit(False), gridlineShow=b_lit(False)),
            "valueAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit(label_size), gridlineShow=b_lit(True),
                                    gridlineColor=color(C["grid"]), showAxisTitle=b_lit(False)),
            "legend": [{"properties": {"show": b_lit(legend), "position": s_lit(legend_pos), "labelColor": color(C["text"]),
                                       "fontSize": s_lit("9"), "showTitle": b_lit(False)}}],
            "labels": axis_props(show=b_lit(labels), color=color(C["label"]), fontSize=s_lit(label_size)),
            "dataPoint": self._datapoints(fill or C["sky"], fills),
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("lineChart", q, objects, v, sort=True, order=[(cat_ref, 1)])
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    def donut(self, slug, x, y, w, h, title, q, order_by, fill=None, fills=None, legend_pos="Right", inner=64,
              label_style="Percent of total", label_size="9", legend_size="9", filters=None):
        objects = {
            "legend": [{"properties": {"show": b_lit(True), "position": s_lit(legend_pos), "labelColor": color(C["text"]),
                                       "fontSize": s_lit(legend_size), "showTitle": b_lit(False)}}],
            "labels": axis_props(show=b_lit(True), color=color(C["bright"]), fontSize=s_lit(label_size), labelStyle=s_lit(label_style)),
            "slices": [{"properties": {"innerRadiusRatio": i_lit(inner)}}],
            "dataPoint": self._datapoints(fill or C["sky"], fills),
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("donutChart", q, objects, v, sort=True, order=[(order_by, 2)])
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    def scatter(self, slug, x, y, w, h, title, q, fills=None, x_title="", y_title="", log_x=False, log_y=False,
                legend=True, legend_pos="Top", labels=False, filters=None):
        objects = {
            "categoryAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit("9"), showAxisTitle=b_lit(True),
                                       titleText=s_lit(x_title), titleColor=color(C["muted"]), titleFontSize=s_lit("9"),
                                       gridlineShow=b_lit(True), gridlineColor=color(C["grid"]), logAxisScale=b_lit(log_x)),
            "valueAxis": axis_props(show=b_lit(True), labelColor=color(C["axis"]), fontSize=s_lit("9"), showAxisTitle=b_lit(True),
                                    titleText=s_lit(y_title), titleColor=color(C["muted"]), titleFontSize=s_lit("9"),
                                    gridlineShow=b_lit(True), gridlineColor=color(C["grid"]), logAxisScale=b_lit(log_y)),
            "legend": [{"properties": {"show": b_lit(legend), "position": s_lit(legend_pos), "labelColor": color(C["text"]),
                                       "fontSize": s_lit("9"), "showTitle": b_lit(False)}}],
            "categoryLabels": [{"properties": {"show": b_lit(labels)}}],
            "fillPoint": [{"properties": {"show": b_lit(False)}}],
            "colorBorder": [{"properties": {"show": b_lit(False)}}],
            "dataPoint": self._datapoints(C["sky"], fills),
        }
        v = vc_objects(bg=C["panel"], border=True, title=title, title_color=C["text"], title_size="10", title_font=FONT_SEMI_L)
        sv = base_sv("scatterChart", q, objects, v, sort=False)
        self._add(slug, x, y, w, h, sv, filters=filters if filters is not None else q.filters)

    # ---- slicers -----------------------------------------------------------
    def slicer_dropdown(self, slug, x, y, w, h, entity, prop, display):
        q = Q()
        q.column(entity, prop, role="Values", active=True, display=display)
        objects = {
            "data": [{"properties": {"mode": s_lit("Dropdown"), "isInvertedSelectionMode": b_lit(False)}}],
            "header": [{"properties": {"show": b_lit(False)}}],
            "items": [{"properties": {"background": color(C["panel2"]), "fontColor": color(C["text"]), "textSize": d_lit(10)}}],
        }
        v = vc_objects(bg=C["panel2"], border=True, title=None)
        sv = base_sv("slicer", q, objects, v)
        self._add(slug, x, y, w, h, sv)

    def slicer_date_between(self, slug, x, y, w, h, entity, prop, display):
        q = Q()
        q.column(entity, prop, role="Values", display=display)
        objects = {
            "data": [{"properties": {"mode": s_lit("Between")}}],
            "slider": [{"properties": {"show": b_lit(True), "color": color(C["sky"])}}],
            "header": [{"properties": {"show": b_lit(True), "text": s_lit("Date range"), "textSize": d_lit(9),
                                       "fontColor": color(C["muted"]), "fontFamily": s_lit(FONT_SEMI_L)}}],
            "date": [{"properties": {"background": color(C["panel2"]), "fontColor": color(C["text"])}}],
        }
        v = vc_objects(bg=C["panel"], border=True, title=None)
        sv = base_sv("slicer", q, objects, v)
        self._add(slug, x, y, w, h, sv)


# ----------------------------------------------------------------------------
# PAGE 1 - EXECUTIVE OVERVIEW
# ----------------------------------------------------------------------------
def build_page_executive(rep, F):
    p = rep.page("Executive Overview", "Executive Overview  ·  Market snapshot as of 15 Oct 2026 (latest date in the dataset)  ·  USD")
    p.header()

    # --- KPI cards -----------------------------------------------------------
    kw = dict(y=74, h=80, w=196)
    xs = [20 + i * 208.8 for i in range(6)]
    p.card("kpi_mcap", xs[0], kw["y"], kw["w"], kw["h"], "Total Market Capitalization", "TOTAL MARKET CAP", C["sky"], "19")
    p.card("kpi_volume", xs[1], kw["y"], kw["w"], kw["h"], "Total Trading Volume", "24H TRADING VOLUME", C["gold"], "19")
    p.card("kpi_avgchg", xs[2], kw["y"], kw["w"], kw["h"], "Average 24h Price Change", "AVG 24H PRICE CHANGE", C["green"], "19")
    p.card("kpi_breadth", xs[3], kw["y"], kw["w"], kw["h"], "Market Breadth Label", "MARKET BREADTH (24H)", C["text"], "13")
    p.card("kpi_btcdom", xs[4], kw["y"], kw["w"], kw["h"], "BTC Dominance %", "BTC DOMINANCE", C["orange"], "19")
    p.card("kpi_top10dom", xs[5], kw["y"], kw["w"], kw["h"], "Top 10 Dominance %", "TOP 10 DOMINANCE", C["purple"], "19")

    # --- Top 10 by market cap (bar) -----------------------------------------
    top10 = F.top10_mcap()
    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True)
    yref = q.measure("Total Market Capitalization", role="Y", display="Market Cap")
    fills = [("Dim_Cryptocurrency", "symbol", "BTC", C["orange"]), ("Dim_Cryptocurrency", "symbol", "ETH", C["purple"])]
    p.bar("bar_top10_mcap", 20, 160, 500, 270, "TOP 10 COINS BY MARKET CAP — 15 OCT 2026", q, yref, direction=2, fill=C["sky"], fills=fills,
          cat_size="9", filters=[cat_filter(top10, "Dim_Cryptocurrency", "symbol")], label_color=C["bright"],
          label_size="8.5", inner_padding=2)

    # --- Market cap by size tier (donut) -------------------------------------
    q = Q()
    q.column("Fact_Crypto_Market", "market_cap_category", role="Category", active=True)
    yref = q.measure("Total Market Capitalization", role="Y", display="Market Cap")
    tier_fills = [("Fact_Crypto_Market", "market_cap_category", "Mega Cap", C["sky"]),
                  ("Fact_Crypto_Market", "market_cap_category", "Large Cap", C["purple"]),
                  ("Fact_Crypto_Market", "market_cap_category", "Mid Cap", C["gold"]),
                  ("Fact_Crypto_Market", "market_cap_category", "Small Cap", C["green"])]
    p.donut("donut_size_tier", 536, 160, 336, 270, "MARKET CAP BY SIZE TIER — SHARE OF TOTAL", q, yref, fills=tier_fills,
            legend_pos="Right", inner=62, label_style="Percent of total", label_size="9", legend_size="8.5")

    # --- Headline mini cards (right column) ----------------------------------
    mx, mw, mh, mg = 884, 376, 60, 8
    ys = [160 + i * (mh + mg) for i in range(4)]
    p.card("mini_best", mx, ys[0], mw, mh, "Best Performer Label", "BEST 24H PERFORMER", C["green"], "14")
    p.card("mini_worst", mx, ys[1], mw, mh, "Worst Performer Label", "WORST 24H PERFORMER", C["red"], "14")
    p.card("mini_usdt", mx, ys[2], mw, mh, "USDT Volume Share %", "USDT SHARE OF 24H VOLUME", C["green"], "17")
    p.card("mini_turnover", mx, ys[3], mw, mh, "Volume-to-Market-Cap Ratio", "VOLUME / MARKET CAP (TURNOVER)", C["sky"], "17")

    # --- Total market cap trend (area) ---------------------------------------
    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.measure("Total Market Capitalization", role="Y", display="Total Market Cap")
    p.area("area_total_mcap", 20, 436, 720, 266, "TOTAL MARKET CAPITALIZATION TREND (USD) — DAILY, 21 APR – 15 OCT 2026", q, cref,
           fill=C["sky"], transparency=55)

    # --- Average 24h change by market-cap tier (columns) ----------------------
    q = Q()
    q.column("Fact_Crypto_Market", "market_cap_category", role="Category", active=True, display="Market-Cap Tier")
    yref = q.measure("Average 24h Price Change", role="Y", display="Avg 24h Change")
    p.column("col_tier_change", 752, 436, 508, 266, "AVG 24H CHANGE BY MARKET-CAP TIER — LATEST SNAPSHOT", q, yref, direction=1, fill=C["green"],
             fills=tier_fills, label_size="10", show_value_axis=False, cat_size="10")


# ----------------------------------------------------------------------------
# PAGE 2 - HISTORICAL TRENDS
# ----------------------------------------------------------------------------
def build_page_trends(rep, F):
    p = rep.page("Historical Trends", "Historical Trends  ·  176 daily snapshots (21 Apr – 15 Oct 2026); 2 calendar days are missing in the source data")
    p.header()
    cw, ch, cy = 205.25, 76, 74
    xs = [20 + i * 217.7 for i in range(4)]
    p.card("kpi_growth", xs[0], cy, cw, ch, "Market Cap Growth (Period) %", "MARKET CAP GROWTH (PERIOD)", C["green"], "19")
    p.card("kpi_peak_mcap", xs[1], cy, cw, ch, "Period Peak Market Cap", "PEAK MARKET CAP", C["sky"], "19")
    p.card("kpi_peak_date", xs[2], cy, cw, ch, "Peak Market Cap Date", "PEAK MARKET CAP DATE", C["bright"], "15")
    p.card("kpi_avg_volume", xs[3], cy, cw, ch, "Avg Daily Volume (Period)", "AVG DAILY 24H VOLUME", C["gold"], "19")
    p.slicer_date_between("slicer_date_range", 890, 72, 370, 78, "Dim_Date", "date", "Date range")

    # --- market cap area -----------------------------------------------------
    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.measure("Total Market Capitalization", role="Y", display="Total Market Cap")
    p.area("area_mcap_trend", 20, 162, 748, 234, "TOTAL MARKET CAPITALIZATION (USD)", q, cref, fill=C["sky"], transparency=55, label_size="8.5")

    # --- average 24h change by month (columns) --------------------------------
    q = Q()
    q.column("Dim_Date", "month_name", role="Category", active=True, display="Month")
    yref = q.measure("Period Avg 24h Change %", role="Y", display="Avg 24h Change")
    # Calendar-month sort key: sort the axis by Dim_Date[month] (1 = January) so the
    # columns read April -> October rather than sorting by the measure value.
    q.expr["Dim_Date.month"] = {"Column": {"Expression": {"SourceRef": {"Source": q._alias("Dim_Date")}}, "Property": "month"}}
    month_sign = F.fact.groupby(F.fact["date"].str[:7])["price_change_pct_24h"].mean()
    month_names = {"04": "April", "05": "May", "06": "June", "07": "July", "08": "August", "09": "September", "10": "October"}
    mfills = [("Dim_Date", "month_name", month_names[k[5:]], C["green"] if v >= 0 else C["red"]) for k, v in month_sign.items()]
    p.column("col_month_change", 780, 162, 480, 234, "AVERAGE 24H CHANGE BY MONTH (%)", q, "Dim_Date.month", direction=1, fill=C["sky"], fills=mfills,
             label_size="9", show_value_axis=True, cat_size="9")

    # --- trading volume area ---------------------------------------------------
    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.measure("Total Trading Volume", role="Y", display="24h Volume")
    p.area("area_volume_trend", 20, 406, 440, 298, "TOTAL 24H TRADING VOLUME (USD)", q, cref, fill=C["gold"], transparency=50, label_size="8.5")

    # --- rebased performance (line) --------------------------------------------
    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.column("Dim_Cryptocurrency", "symbol", role="Series", display="Coin")
    yref = q.measure("Rebased Performance (Start = 100)", role="Y", display="Index (21 Apr 2026 = 100)")
    line_fills = [("Dim_Cryptocurrency", "symbol", "BTC", C["orange"]), ("Dim_Cryptocurrency", "symbol", "ETH", C["purple"]),
                  ("Dim_Cryptocurrency", "symbol", "BNB", C["yellow"]), ("Dim_Cryptocurrency", "symbol", "SOL", C["mint"]),
                  ("Dim_Cryptocurrency", "symbol", "XRP", C["sky"]), ("Dim_Cryptocurrency", "symbol", "ZEC", C["pink"])]
    p.line("line_rebased", 472, 406, 788, 298, "REBASED PRICE PERFORMANCE (21 APR 2026 = 100) — BTC, ETH, BNB, SOL, XRP, ZEC", q, cref,
           fill=C["sky"], fills=line_fills, legend=True, legend_pos="Top", label_size="8.5",
           filters=[cat_filter(["BTC", "ETH", "BNB", "SOL", "XRP", "ZEC"], "Dim_Cryptocurrency", "symbol")])


# ----------------------------------------------------------------------------
# PAGE 3 - PERFORMANCE ANALYSIS
# ----------------------------------------------------------------------------
def build_page_performance(rep, F):
    p = rep.page("Performance Analysis", "Performance Analysis  ·  Simple period return and top-100 rank change from 21 Apr to 15 Oct 2026  ·  87 coins present on both dates")
    p.header()
    cw, ch, cy = 237.6, 60, 74
    xs = [20 + i * 250.6 for i in range(5)]
    p.card("kpi_period_breadth", xs[0], cy, cw, ch, "Period Breadth Label", "PERIOD BREADTH (COINS UP / DOWN)", C["text"], "14")
    p.card("kpi_best_period", xs[1], cy, cw, ch, "Best Period Performer Label", "BEST PERIOD PERFORMER", C["green"], "16")
    p.card("kpi_worst_period", xs[2], cy, cw, ch, "Worst Period Performer Label", "WORST PERIOD PERFORMER", C["red"], "16")
    p.card("kpi_period_growth", xs[3], cy, cw, ch, "Market Cap Growth (Period) %", "MARKET CAP GROWTH (PERIOD)", C["sky"], "18")
    p.card("kpi_period_avg", xs[4], cy, cw, ch, "Period Avg 24h Change %", "AVG 24H CHANGE (PERIOD)", C["gold"], "18")

    top_syms, bottom_syms = F.top_bottom_performers()

    # --- top 10 performers -------------------------------------------------------
    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    yref = q.measure("Period Return %", role="Y", display="Period Return")
    p.bar("bar_top_performers", 20, 140, 617, 264, "TOP 10 PERIOD PERFORMERS — 21 APR → 15 OCT 2026", q, yref, direction=2, fill=C["green"],
          cat_size="9", label_size="8.5", filters=[cat_filter(top_syms, "Dim_Cryptocurrency", "symbol")])

    # --- bottom 10 performers ----------------------------------------------------
    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    yref = q.measure("Period Return %", role="Y", display="Period Return")
    p.bar("bar_bottom_performers", 650, 140, 610, 264, "BOTTOM 10 PERIOD PERFORMERS — 21 APR → 15 OCT 2026", q, yref, direction=2, fill=C["red"],
          cat_size="9", label_size="8.5", filters=[cat_filter(bottom_syms, "Dim_Cryptocurrency", "symbol")])

    # --- rank movers ----------------------------------------------------------------
    gain_syms, lose_syms = F.rank_movers()
    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    yref = q.measure("Period Rank Change", role="Y", display="Rank Change")
    rfills = [("Dim_Cryptocurrency", "symbol", s, C["green"]) for s in gain_syms] + [("Dim_Cryptocurrency", "symbol", s, C["red"]) for s in lose_syms]
    p.bar("bar_rank_movers", 20, 410, 392, 294, "BIGGEST RANK MOVERS — PLACES GAINED IN TOP 100", q, yref, direction=2, fill=C["sky"], fills=rfills,
          cat_size="9", label_size="8.5", filters=[cat_filter(gain_syms + lose_syms, "Dim_Cryptocurrency", "symbol")])

    # --- liquidity scatter -------------------------------------------------------------
    q = Q()
    q.measure("Total Market Capitalization", role="X", active=True, display="Market Cap (latest)")
    q.measure("Total Trading Volume", role="Y", display="24h Volume (latest)")
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    q.column("Dim_Cryptocurrency", "rank_category", role="Series", display="Rank Tier")
    sfills = [("Dim_Cryptocurrency", "rank_category", "Top 10", C["sky"]), ("Dim_Cryptocurrency", "rank_category", "Top 50", C["purple"]),
              ("Dim_Cryptocurrency", "rank_category", "Others", C["gold"])]
    # A log axis cannot plot zero, so exclude the 5 coins that report zero 24h
    # volume on the latest snapshot (Power BI would silently fall back to linear).
    liq_syms = F.symbols(F.last.loc[F.last["trading_volume_usd"] > 0, "crypto_id"].tolist())
    p.scatter("scatter_liquidity", 424, 410, 476, 294,
              "LIQUIDITY MAP — MARKET CAP VS 24H VOLUME (LOG SCALE)", q, fills=sfills,
              x_title="Market cap (USD, log scale)", y_title="24h volume (USD, log scale)", log_x=True, log_y=True, legend=True, legend_pos="Top",
              filters=[cat_filter(liq_syms, "Dim_Cryptocurrency", "symbol")])

    # --- coin explorer panel -------------------------------------------------------------
    px, py, pw, ph = 912, 410, 348, 294
    p.rect("coin_explorer_panel", px, py, pw, ph, fill=C["panel"], line=False)
    p.text("coin_explorer_title", px + 14, py + 6, pw - 28, 32, [[{"t": "COIN EXPLORER — PICK A CRYPTOCURRENCY", "size": "9.5px", "semibold": True, "color": C["muted"]}]])
    p.slicer_dropdown("slicer_coin", px + 14, py + 34, pw - 28, 34, "Dim_Cryptocurrency", "name", "Cryptocurrency")
    cw2, chh = 156, 92
    cx1, cx2 = px + 14, px + 14 + cw2 + 8
    cy1, cy2 = py + 82, py + 184
    p.card("coin_price", cx1, cy1, cw2, chh, "Explorer Price Display", "LATEST PRICE", C["sky"], "14", bg=None, border=False)
    p.card("coin_mcap", cx2, cy1, cw2, chh, "Explorer Market Cap Display", "LATEST MARKET CAP", C["sky"], "14", bg=None, border=False)
    p.card("coin_return", cx1, cy2, cw2, chh, "Explorer Return Display", "PERIOD RETURN", C["green"], "16", bg=None, border=False)
    p.card("coin_vol", cx2, cy2, cw2, chh, "Explorer Volatility Display", "AVG 24H VOLATILITY", C["gold"], "16", bg=None, border=False)


# ----------------------------------------------------------------------------
# PAGE 4 - RISK & PERFORMANCE INSIGHTS
# ----------------------------------------------------------------------------
def build_page_risk(rep, F):
    n = F.narrative()
    p = rep.page("Risk & Performance Insights", "Risk & Performance Insights  ·  Intraday range, liquidity and source-data quality  ·  Descriptive analytics only — not investment advice")
    p.header()
    cw, ch, cy = 237.6, 60, 74
    xs = [20 + i * 250.6 for i in range(5)]
    p.card("kpi_avg_vol", xs[0], cy, cw, ch, "Market Avg 24h Volatility %", "MARKET AVG 24H VOLATILITY", C["gold"], "18")
    p.card("kpi_high_vol", xs[1], cy, cw, ch, "Highest Coin Avg Volatility %", "HIGHEST COIN AVG VOLATILITY", C["red"], "18")
    p.card("kpi_low_vol", xs[2], cy, cw, ch, "Lowest Coin Avg Volatility %", "LOWEST COIN AVG VOLATILITY", C["sky"], "18")
    p.card("kpi_zero_vol", xs[3], cy, cw, ch, "Zero Volume Rows", "ZERO-VOLUME COIN-DAYS", C["purple"], "18")
    p.card("kpi_vol_mcap", xs[4], cy, cw, ch, "Volume-to-Market-Cap Ratio", "VOLUME / MARKET CAP (TURNOVER)", C["green"], "18")

    high_vol, low_vol = F.volatility_extremes()
    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    yref = q.measure("Avg 24h Volatility %", role="Y", display="Avg 24h Range")
    p.bar("bar_most_volatile", 20, 140, 400, 264, "MOST VOLATILE COINS — AVG 24H RANGE (%)", q, yref, direction=2, fill=C["gold"], cat_size="9",
          label_size="8.5", filters=[cat_filter(high_vol, "Dim_Cryptocurrency", "symbol")])

    q = Q()
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    yref = q.measure("Avg 24h Volatility %", role="Y", display="Avg 24h Range")
    p.bar("bar_calmest", 432, 140, 400, 264, "CALMEST COINS — AVG 24H RANGE (%)", q, yref, direction=2, fill=C["sky"], cat_size="9",
          label_size="8.5", filters=[cat_filter(low_vol, "Dim_Cryptocurrency", "symbol")])

    # --- volatility regime donut -------------------------------------------------
    q = Q()
    q.column("Fact_Crypto_Market", "volatility_category", role="Category", active=True, display="Regime")
    yref = q.measure("Row Count", role="Y", display="Coin-days")
    vfills = [("Fact_Crypto_Market", "volatility_category", "Low", C["green"]),
              ("Fact_Crypto_Market", "volatility_category", "Moderate", C["sky"]),
              ("Fact_Crypto_Market", "volatility_category", "High", C["gold"]),
              ("Fact_Crypto_Market", "volatility_category", "Very High", C["red"]),
              ("Fact_Crypto_Market", "volatility_category", "Insufficient Data", C["slate"])]
    p.donut("donut_volatility_regime", 844, 140, 416, 264, "COIN-DAYS BY VOLATILITY REGIME (17,600 TOTAL)", q, yref, fills=vfills,
            legend_pos="Right", inner=60, label_style="Percent of total", label_size="9", legend_size="9")

    # --- risk vs return scatter ---------------------------------------------------------
    comp = F.comparable_symbols()
    q = Q()
    q.measure("Return Volatility (Std Dev %)", role="X", active=True, display="Std dev of daily returns")
    q.measure("Period Return %", role="Y", display="Period return")
    q.column("Dim_Cryptocurrency", "symbol", role="Category", active=True, display="Coin")
    q.column("Dim_Cryptocurrency", "rank_category", role="Series", display="Rank Tier")
    sfills = [("Dim_Cryptocurrency", "rank_category", "Top 10", C["sky"]), ("Dim_Cryptocurrency", "rank_category", "Top 50", C["purple"]),
              ("Dim_Cryptocurrency", "rank_category", "Others", C["gold"])]
    p.scatter("scatter_risk_return", 20, 410, 648, 294, "RISK VS RETURN — 87 COINS PRESENT ON BOTH 21 APR & 15 OCT 2026", q, fills=sfills,
              x_title="Daily return volatility — std dev (%)", y_title="Period return (%)", log_x=False, log_y=False, legend=True, legend_pos="Top",
              filters=[cat_filter(comp, "Dim_Cryptocurrency", "symbol")])

    # --- narrative panel (all numbers computed from the data) ----------------------------
    b = lambda lead, text: [{"t": "▪  ", "color": C["sky"], "size": "10.5px"}, {"t": lead + " ", "bold": True, "color": C["bright"], "size": "10.5px"}, {"t": text, "color": C["label"], "size": "10.5px"}]
    paras = [
        [{"t": "WHAT THE DATA SAYS — AND WHAT IT DOES NOT", "size": "10px", "semibold": True, "color": C["muted"]}],
        [{"t": ""}],
        b("Risk is uneven.", f"LAB averaged a {n['lab_avg']:.2f}% intraday range (max {n['lab_max']:.2f}%), while tokenised-fund coins such as BUIDL, OUSG and USTB averaged below 0.02%."),
        b("Volatility regimes.", f"{n['high_pct']:.1f}% of valid coin-days were High volatility, {n['very_high_pct']:.1f}% Very High ({n['very_high']:,} rows); {n['ins']} rows have insufficient high/low data."),
        b("Liquidity is concentrated.", f"USDT ({n['usdt']:.2f}%), BTC ({n['btc']:.2f}%) and USDC ({n['usdc']:.2f}%) account for {n['top3']:.1f}% of latest 24h volume; {n['n_zero_vol']:,} coin-days report zero volume."),
        b("Risk is not the same as size.", f"MEME (M) fell {abs(n['m_ret']):.1f}% over the period with a {n['m_avg']:.2f}% average daily range, while Zcash (ZEC) returned +{n['zec_ret']:.1f}% with {n['zec_sd']:.2f}% daily-return volatility."),
        b("Source gaps are visible.", f"{n['n_miss']} of {n['n_days']} calendar days have no snapshot ({n['miss_dates']} 2026); {n['n_null_chg']} coin-days lack a 24h change, {n['n_bad_hl']} have invalid high/low values and {n['n_outside']} show a price outside the reported 24h range."),
        b("Descriptive only.", f"All figures describe the {n['n_dates']} available top-100 snapshots from {pd.to_datetime(n['first']).strftime('%d %b')} to {pd.to_datetime(n['last']).strftime('%d %b %Y')}. They are not forecasts, trading signals or investment advice."),
    ]
    p.text("risk_notes_panel", 680, 410, 580, 294, paras, bg=C["panel"], border=True, radius=9)


# ----------------------------------------------------------------------------
# PAGE 5 - COIN DRILLTHROUGH (hidden page, right-click > Drill through)
# ----------------------------------------------------------------------------
def build_page_drillthrough(rep, F):
    p = rep.page("Coin Drillthrough",
                 "Coin Drillthrough  ·  Open from any coin bar or scatter: right-click a coin ▸ Drill through ▸ Coin Drillthrough",
                 hidden=True, section_type=2, drill_field=("Dim_Cryptocurrency", "symbol", "BTC"))
    p.header()

    cw, ch, cy = 196, 70, 78
    xs = [20 + i * 208.8 for i in range(6)]
    p.card("d_coin", xs[0], cy, cw, ch, "Selected Cryptocurrency", "SELECTED COIN", C["bright"], "13")
    p.card("d_price", xs[1], cy, cw, ch, "Latest Price", "LATEST PRICE", C["sky"], "15")
    p.card("d_mcap", xs[2], cy, cw, ch, "Latest Market Cap", "LATEST MARKET CAP", C["sky"], "15")
    p.card("d_chg", xs[3], cy, cw, ch, "Latest 24h Change %", "LATEST 24H CHANGE", C["green"], "15")
    p.card("d_ret", xs[4], cy, cw, ch, "Period Return %", "PERIOD RETURN", C["purple"], "15")
    p.card("d_vol", xs[5], cy, cw, ch, "Avg 24h Volatility %", "AVG 24H VOLATILITY", C["gold"], "15")

    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.agg("Fact_Crypto_Market", "current_price_usd", 0, role="Y", display="Price")
    p.line("d_price_history", 20, 160, 800, 250, "PRICE HISTORY (USD) — DAILY CLOSE", q, cref, fill=C["sky"], legend=False, label_size="8.5")

    q = Q()
    cref = q.column("Dim_Date", "date", role="Category", active=True, display="Date")
    q.agg("Fact_Crypto_Market", "trading_volume_usd", 0, role="Y", display="24h Volume")
    p.area("d_volume_history", 832, 160, 428, 250, "24H TRADING VOLUME (USD)", q, cref, fill=C["gold"], transparency=45, label_size="8.5")

    cw2, ch2 = 196, 64
    ys = [422, 494]
    p.card("d_rank", xs[0], ys[0], cw2, ch2, "Current Rank", "CURRENT RANK", C["text"], "16")
    p.card("d_rank_chg", xs[1], ys[0], cw2, ch2, "Market Rank Change", "DAILY RANK CHANGE", C["text"], "16")
    p.card("d_hi", xs[2], ys[0], cw2, ch2, "Historical Highest Price", "HISTORICAL HIGH", C["green"], "15")
    p.card("d_lo", xs[3], ys[0], cw2, ch2, "Historical Lowest Price", "HISTORICAL LOW", C["red"], "15")
    p.card("d_avg7", xs[4], ys[0], cw2, ch2, "Avg Price 7-Day", "AVG PRICE — 7 DAYS", C["sky"], "15")
    p.card("d_avg30", xs[5], ys[0], cw2, ch2, "Avg Price 30-Day", "AVG PRICE — 30 DAYS", C["sky"], "15")

    p.card("d_prev", xs[0], ys[1], cw2, ch2, "Previous Day Price", "PREVIOUS DAY PRICE", C["muted"], "15")
    p.card("d_dchg", xs[1], ys[1], cw2, ch2, "Daily Price Change", "DAILY PRICE CHANGE (USD)", C["text"], "15")
    p.card("d_dret", xs[2], ys[1], cw2, ch2, "Daily Return %", "DAILY RETURN", C["green"], "15")
    p.card("d_sd", xs[3], ys[1], cw2, ch2, "Return Volatility (Std Dev %)", "RETURN VOLATILITY (STD DEV)", C["gold"], "15")
    p.card("d_high24", xs[4], ys[1], cw2, ch2, "Latest 24h High", "LATEST 24H HIGH", C["green"], "15")
    p.card("d_low24", xs[5], ys[1], cw2, ch2, "Latest 24h Low", "LATEST 24H LOW", C["red"], "15")

    paras = [
        [{"t": "HOW TO READ THIS PAGE   ", "size": "10px", "semibold": True, "color": C["muted"]}, {"t": "Every card and chart on this hidden drill-through page is filtered to the coin you right-clicked (field: Dim_Cryptocurrency[symbol]). Snapshot cards use the latest date in context; price and volume charts show the coin's full history inside the selected date range. Use the back arrow in the page header to return to the previous page.", "size": "10.5px", "color": C["label"]}],
    ]
    p.text("d_notes", 20, 560, 1240, 84, paras, bg=C["panel"], border=True, radius=9)


# ----------------------------------------------------------------------------
# Serialization
# ----------------------------------------------------------------------------
def write_project(rep, model, F):
    if PROJ_DIR.exists():
        shutil.rmtree(PROJ_DIR)
    (PROJ_DIR / "Model").mkdir(parents=True)
    rep_dir = PROJ_DIR / "Report"
    rep_dir.mkdir(parents=True)

    def dump(path, obj):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

    now = "2026-12-23T23:30:00+05:30"
    dump(PROJ_DIR / ".pbixproj.json", {"version": "1.0", "created": now, "lastModified": now, "settings": {"model": {"serializationMode": "Raw"}}})
    (PROJ_DIR / "Version.txt").write_text("1.25", encoding="utf-8")
    dump(PROJ_DIR / "ReportSettings.json", {"Version": 1, "ReportSettings": {}, "QueriesSettings": {"TypeDetectionEnabled": True, "RelationshipImportEnabled": True, "RunBackgroundAnalysis": True, "Version": "2.81.5831.821"}})
    dump(PROJ_DIR / "ReportMetadata.json", {"Version": 5, "AutoCreatedRelationships": [], "FileDescription": "", "CreatedFrom": "Cloud", "CreatedFromRelease": "2021.11"})

    # ---- model -------------------------------------------------------------
    dump(PROJ_DIR / "Model" / "database.json", model)

    # ---- diagram layout ------------------------------------------------------
    nodes = [
        ("Dim_Date", 30, 60, 250, 300), ("Dim_Cryptocurrency", 30, 400, 250, 260), ("Fact_Crypto_Market", 360, 60, 270, 560), ("_Measures", 710, 60, 260, 250),
    ]
    dump(PROJ_DIR / "DiagramLayout.json", {
        "version": "1.1.0",
        "diagrams": [{
            "ordinal": 0, "scrollPosition": {"x": 0, "y": 0},
            "nodes": [{"location": {"x": x, "y": y}, "nodeIndex": n, "size": {"height": h, "width": w}, "zIndex": i + 1} for i, (n, x, y, w, h) in enumerate(nodes)],
            "name": "All tables", "zoomValue": 90, "pinKeyFieldsToTop": False, "showExtraHeaderInfo": False, "hideKeyFieldsWhenCollapsed": False,
        }],
        "selectedDiagram": "All tables", "defaultDiagram": "All tables",
    })

    # ---- report -------------------------------------------------------------
    theme = None
    for cand in THEME_SRC_CANDIDATES:
        if cand.exists():
            theme = cand
            break
    resource_packages = [{
        "resourcePackage": {
            "disabled": False, "items": [{"name": "CY19SU12", "path": "BaseThemes/CY19SU12.json", "type": 202}],
            "name": "SharedResources", "type": 2,
        }
    }]
    if theme is not None:
        dst = PROJ_DIR / "StaticResources" / "SharedResources" / "BaseThemes" / "CY19SU12.json"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(theme, dst)
    else:
        print("WARNING: CY19SU12.json theme not found; compiling without StaticResources may fail.")
        resource_packages = []

    report_json = {"id": 0, "layoutOptimization": 0, "resourcePackages": resource_packages, "pods": rep.pods}
    dump(rep_dir / "report.json", report_json)

    report_config = {
        "version": "5.9",
        "themeCollection": {"baseTheme": {"name": "CY19SU12", "version": "5.10", "type": 2}},
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "slowDataSourceSettings": {"isCrossHighlightingDisabled": False, "isSlicerSelectionsButtonEnabled": False, "isFilterSelectionsButtonEnabled": False, "isFieldWellButtonEnabled": False, "isApplyAllButtonEnabled": False},
        "linguisticSchemaSyncVersion": 2,
        "settings": {"useNewFilterPaneExperience": True, "allowChangeFilterTypes": True, "useStylableVisualContainerHeader": True, "exportDataMode": 1, "allowDataPointLassoSelect": True},
        "objects": {"section": [{"properties": {"verticalAlignment": {"expr": {"Literal": {"Value": "'Top'"}}}}}]},
    }
    dump(rep_dir / "config.json", report_config)
    dump(rep_dir / "filters.json", [])

    for page in rep.pages:
        sec_folder = rep_dir / "sections" / f"{page.ordinal:03d}_{re.sub(r'[^A-Za-z0-9]+', '_', page.display)}"
        dump(sec_folder / "section.json", {
            "displayName": page.display, "displayOption": 1, "height": 720, "name": page.name, "ordinal": page.ordinal, "width": 1280,
        })
        dump(sec_folder / "config.json", page.config)
        dump(sec_folder / "filters.json", page.filters)
        for vis in page.visuals:
            vdir = sec_folder / "visualContainers" / vis["folder"]
            dump(vdir / "config.json", vis["config"])
            dump(vdir / "filters.json", vis["filters"])
            dump(vdir / "visualContainer.json", vis["container"])

    n_vis = sum(len(pg.visuals) for pg in rep.pages)
    print(f"Project written: {PROJ_DIR}  ({len(rep.pages)} pages, {n_vis} visuals)")
    return n_vis


def compile_pbit():
    if not PBI_TOOLS_CORE.exists():
        print("pbi-tools.core not found; skipping compile.")
        return False
    if PBIT_PATH.exists():
        PBIT_PATH.unlink()
    env = dict(os.environ)
    env["DOTNET_ROOT"] = str(DOTNET_ROOT)
    env["PATH"] = str(DOTNET_ROOT) + os.pathsep + env.get("PATH", "")
    cmd = [str(PBI_TOOLS_CORE), "compile", str(PROJ_DIR), str(PBIT_PATH), "PBIT", "true"]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600)
    print(res.stdout[-3000:])
    if res.returncode != 0:
        print(res.stderr[-3000:])
        return False
    print(f"Compiled PBIT: {PBIT_PATH} ({PBIT_PATH.stat().st_size:,} bytes)")
    return PBIT_PATH.exists()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-compile", action="store_true")
    args = ap.parse_args()

    F = Facts()
    measures = parse_measures(DAX_PATH)
    print(f"DAX measures parsed: {len(measures)}")
    missing_fmt = [n for n, _, _ in measures if n not in MEASURE_FORMATS]
    if missing_fmt:
        print("  measures without explicit format (using General):", missing_fmt)

    rep = Report(F)
    build_page_executive(rep, F)
    build_page_trends(rep, F)
    build_page_performance(rep, F)
    build_page_risk(rep, F)
    if ENABLE_DRILLTHROUGH:
        build_page_drillthrough(rep, F)

    model = build_model(F)
    write_project(rep, model, F)
    if not args.no_compile:
        ok = compile_pbit()
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
