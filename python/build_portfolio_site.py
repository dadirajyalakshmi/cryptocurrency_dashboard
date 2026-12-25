#!/usr/bin/env python3
"""
Build the static portfolio website into docs/ for GitHub Pages.

Outputs (all under docs/):
  index.html                     landing page (dashboard gallery, findings, EDA, data quality, deliverables)
  eda.html                       executed EDA notebook rendered to HTML (nbconvert)
  sql.html                       SQL query results rendered to HTML
  assets/powerbi/*.png           dashboard page screenshots
  assets/eda/*.png               EDA charts
  assets/data_model_diagram.png  star schema diagram
  files/                         downloadable deliverables (PBIX, PBIT, PDF, DAX, SQL, notebook)
  .nojekyll                      serve files as-is (no Jekyll processing)

Run:  python python/build_portfolio_site.py
"""
from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE_URL = "https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/"
REPO_URL = "https://github.com/dadirajyalakshmi/cryptocurrency_dashboard"
BLOB = f"{REPO_URL}/blob/main/"

FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%230B1220'/%3E"
    "%3Cpath d='M14 42 L26 30 L36 36 L50 20' fill='none' stroke='%2338BDF8' stroke-width='5' "
    "stroke-linecap='round' stroke-linejoin='round'/%3E"
    "%3Ccircle cx='50' cy='20' r='4.5' fill='%2322C55E'/%3E%3C/svg%3E"
)

LOGO_SVG = (
    "<svg width='30' height='30' viewBox='0 0 64 64' aria-hidden='true'>"
    "<rect width='64' height='64' rx='14' fill='#0F1B30' stroke='#1E2A44' stroke-width='2'/>"
    "<path d='M14 42 L26 30 L36 36 L50 20' fill='none' stroke='#38BDF8' stroke-width='5' "
    "stroke-linecap='round' stroke-linejoin='round'/>"
    "<circle cx='50' cy='20' r='4.5' fill='#22C55E'/></svg>"
)

# --------------------------------------------------------------------------------------
# Content
# --------------------------------------------------------------------------------------

KPIS = [
    ("$2.80T", "Total market cap", "15 Oct 2026 · top 100", "#38BDF8", ""),
    ("$185.67B", "24h trading volume", "single-day total", "#F59E0B", ""),
    ("+1.42%", "Avg 24h price change", "100 coins", "#22C55E", "hl"),
    ("68 / 30", "Gainers / losers", "2 unchanged", "#22C55E", "hl"),
    ("59.13%", "Bitcoin dominance", "ETH 10.73% · BTC+ETH 69.86%", "#F59E0B", "hl"),
    ("90.53%", "Top-10 dominance", "top 3 = 76.43%", "#A78BFA", "hl"),
]

TICKER = [
    ("17,600", "coin-day records"),
    ("176", "daily snapshots"),
    ("143", "unique coins"),
    ("5", "report pages"),
    ("78", "DAX measures"),
    ("22", "SQL queries"),
    ("13", "EDA charts"),
    ("14", "computed insights"),
]

PAGES = [
    (
        "page_01_executive_overview.png",
        "Executive Overview",
        "Latest-snapshot KPIs",
        "Snapshot KPIs, Top 10 market cap, size-tier mix, best & worst performers, USDT volume share, turnover, daily market-cap trend and average 24h change by market-cap tier.",
    ),
    (
        "page_02_historical_trends.png",
        "Historical Trends",
        "Period performance",
        "A date-range slicer drives period growth (+9.54%), peak market cap ($2.96T on 21 Sep 2026), average daily volume, market-cap and volume trends, monthly breadth and rebased price performance.",
    ),
    (
        "page_03_performance_analysis.png",
        "Performance Analysis",
        "Winners, losers & explorer",
        "Period breadth (52 up / 33 down), best & worst period performers, Top/Bottom 10, biggest rank movers, a log-scale liquidity map and the single-coin Coin Explorer (guarded so it shows “Pick a coin” until a coin is selected).",
    ),
    (
        "page_04_risk_performance_insights.png",
        "Risk & Performance Insights",
        "Volatility & data quality",
        "Volatility cards, most and calmest volatile coins, volatility-regime donut, risk-vs-return scatter for the 87 comparable coins, and a narrative panel on what the data says — and what it does not.",
    ),
    (
        "page_05_coin_drillthrough.png",
        "Coin Drillthrough",
        "Hidden per-coin page",
        "Opened via right-click → Drill through → Coin Drillthrough. The Bitcoin example shows 18 validated cards (price, market cap, rank, 7/30-day averages, daily change, return volatility, 24h high/low) plus price and volume history.",
    ),
]

FINDINGS = [
    ("Concentration", "t-sky", "59.13%", "c-sky", "Bitcoin dominates a top-heavy market",
     "BTC is 59.13% of top-100 market capitalisation and BTC + ETH are 69.86%. The top 10 coins hold 90.53%, while ranks 51–100 hold just 2.11%. Market HHI: 3,692 on a 0–10,000 scale."),
    ("Market trend", "t-violet", "+9.54%", "c-green", "Growth hid a deep mid-period drawdown",
     "Total market cap went $2.55T → $2.07T trough (30 Jun) → $2.96T peak (21 Sep) → $2.80T on 15 Oct. The trough-to-peak recovery was roughly +43%."),
    ("Breadth", "t-green", "68 / 30", "c-green", "Positive latest-day breadth, led by small caps",
     "On 15 Oct 2026 there were 68 gainers, 30 losers and 2 unchanged coins; the average change was +1.42%. Small caps averaged +3.48% vs +0.79% for mega caps. Best: AKE +17.28%; worst: BTW −14.13%."),
    ("Performance", "t-green", "+300.53%", "c-green", "52 of 87 comparable coins rose over the period",
     "Among coins present on both 21 Apr and 15 Oct: ZEC +300.53%, NEAR +297.78%, QNT +186.43%, PUMP +153.71%, UNI +132.81%. The other 33 declined and 2 were flat."),
    ("Risk", "t-red", "−80.82%", "c-red", "Losses were severe among previously hyped tokens",
     "Worst period returns: M −80.82%, PI −52.44%, BCH −36.75%, CC −30.25%, WLFI −27.22%. MemeCore (M) also logged a single-day intraday range of 442.02%."),
    ("Liquidity", "t-gold", "40.47%", "c-gold", "Volume is even more concentrated than market cap",
     "USDT alone was 40.47% ($75.13B) of $185.67B 24h volume; USDT + BTC + USDC made up 74.7%. 1,155 coin-days across 9 coins had zero trading volume."),
    ("Correlation", "t-gold", "r = 0.54", "c-gold", "Volume and market cap are only moderately correlated",
     "Pearson r between volume and market cap is 0.537 across all 17,600 coin-days and 0.566 on the latest snapshot. Turnover varies widely and peaks at 0.684 for STRK."),
    ("Volatility", "t-red", "51.09% vs 0.00%", "c-red", "Volatility separates speculative tokens from stablecoins by orders of magnitude",
     "Mean 24h intraday range is 4.71% (median 3.19%). Highest: LAB 51.09% (max 328.43%), BEAT 30.60%, BTW 26.76%. Lowest: BUIDL 0.000%, USDT 0.04%."),
    ("Seasonality", "t-violet", "+0.86%", "c-green", "September was the strongest month; June and October were negative",
     "Average 24h change by month: Sep +0.86%, Aug +0.42%, Jul +0.22%, May +0.27%, Apr −0.04%, Jun −0.10%, Oct −0.28%. April and October are partial months."),
    ("Volume", "t-gold", "$371.3B", "c-gold", "Volume spikes coincide with stress and recovery days",
     "Peak total volume was $371.3B on 4 Jun (avg −2.91%); 5 Jun saw avg −7.65% on $280.3B. Rally days 20–21 Aug averaged +5.16% / +4.99%; 21 Sep (+3.79%) marked the market-cap peak. Period average: $129.27B/day."),
    ("Ranking", "t-sky", "9 coins", "c-sky", "Leaderboard churn is high",
     "Only BTC, ETH, USDT, USDC, BNB, XRP, SOL, TRX and FIGR_HELOC stayed in the top 10 every day. 77 of 87 comparable coins changed rank: QNT +30, ENA +30, NEAR +28, WLD +28; M −37, PI −35."),
    ("Risk", "t-red", "−67.8% to +363.1%", "c-gold", "Large moves happen in small caps; the mega-cap core is steadier",
     "Mega caps hold 76.43% of market value but moved only +0.79% on average on 15 Oct, vs +3.48% for small caps. Extreme daily moves reached +363.1% (BCAP, 23 Jul) and −67.8% (LAB, 7 Jul)."),
    ("Performance", "t-green", "+9.80% / +7.18%", "c-green", "BTC and ETH rose modestly through a volatile path",
     "BTC: $74,976 → $82,325 (+9.80%), with a −21.8% drawdown to $58,640 on 30 Jun and a +47.8% rally to $86,651 on 21 Sep. ETH +7.18%; SOL +25.28%; BNB +16.76%; XRP −5.63%."),
    ("Data quality", "t-teal", "0 dups", "c-sky", "Good data with specific, documented gaps",
     "0 duplicate (date, coin) keys and 0 negative prices/market caps/volumes. Also: 2 missing dates, 78 null 24h changes, 93 invalid high/low rows, 618 price-outside-range flags and 1,155 zero-volume rows — preserved or flagged, never fabricated."),
]

EDA_CHARTS = [
    ("01_missing_values.png", "Missing values by column", "Null 24h price changes and invalid high/low coverage."),
    ("02_total_market_cap_trend.png", "Total market cap trend", "21 Apr → 15 Oct 2026, with the June trough and September peak."),
    ("03_total_volume_trend.png", "Total 24h volume trend", "Peak of $371.3B on 4 Jun 2026; period average $129.27B."),
    ("04_top10_market_cap.png", "Top 10 coins by market cap", "Latest snapshot (15 Oct 2026)."),
    ("05_concentration_curve.png", "Market concentration curve", "Cumulative share of the top 100 — BTC alone is 59.13%."),
    ("06_price_distribution.png", "Price distribution", "Spread of unit prices across coins (log scale)."),
    ("07_correlation_heatmap.png", "Correlation heatmap", "Relationships between price, market cap, volume, rank and change."),
    ("08_volume_vs_market_cap.png", "Volume vs market cap", "Log-log scatter; r = 0.642 on positive-volume coin-days."),
    ("09_volatility_extremes.png", "Volatility extremes", "Highest and lowest average 24h ranges (≥ 30 valid days)."),
    ("10_monthly_avg_change.png", "Average 24h change by month", "September strongest at +0.86%; June −0.10% and October −0.28%."),
    ("11_gainers_losers_latest.png", "Gainers and losers — latest snapshot", "AKE +17.28% led; BTW −14.13% lagged."),
    ("12_historical_performance_rebased.png", "Rebased historical performance", "21 Apr 2026 = 100 for selected major coins."),
    ("13_best_worst_performers.png", "Best and worst period performers", "87 coins present on both endpoints: ZEC +300.53% vs M −80.82%."),
]

QUALITY_ROWS = [
    ("Raw rows → clean rows", "<b>17,600 → 17,600</b> · no rows dropped", "ok", "Pass"),
    ("Duplicate (date, coin) keys", "<b>0</b> duplicates in raw or clean", "ok", "Pass"),
    ("Negative prices / market caps / volumes", "<b>0</b>", "ok", "Pass"),
    ("Rows per snapshot · rank integrity", "<b>100</b> rows and ranks <b>1–100</b> on every date", "ok", "Pass"),
    ("Missing snapshot dates", "<b>2</b> — 27 Aug &amp; 29 Sep 2026 kept as calendar rows, no fabrication", "note", "Documented"),
    ("Missing 24h price change", "<b>78</b> rows (USYC 50, JTRSY 16, FIGR_HELOC 12) kept as NULL", "note", "Handled"),
    ("Invalid 24h high/low (zero)", "<b>93</b> coin-days — flagged “Insufficient Data”", "note", "Flagged"),
    ("Price outside reported 24h range", "<b>618</b> rows across 109 coins — kept &amp; flagged", "flag", "Flagged"),
    ("Zero trading volume", "<b>1,155</b> rows across 9 tokenised funds — real zeros, kept", "note", "Kept"),
]

STEPS = [
    ("01", "Source", "Real top-100 daily snapshots from the CC BY 4.0 <em>UrvishAhir1/daily-crypto-tracker-dataset</em> (CoinGecko API): 11 raw columns, 176 dates, 21 Apr – 15 Oct 2026.",
     ["CoinGecko API", "CC BY 4.0", "2.63 MB CSV"]),
    ("02", "Profile &amp; clean", "Python audits the raw file, reconciles coin renames by stable ID, flags anomalies without dropping or inventing rows, and writes a full validation report.",
     ["pandas", "NumPy", "assertions"]),
    ("03", "Model &amp; store", "A star schema — fact table plus date and coin dimensions — is written to CSVs and loaded into SQLite with keys, indexes and referential integrity.",
     ["SQLite", "star schema", "CSVs"]),
    ("04", "SQL analytics", "22 queries answer market, dominance, trend, volatility, ranking and data-quality questions using CTEs, window functions and conditional aggregation.",
     ["SQLite", "CTEs", "window functions"]),
    ("05", "EDA &amp; insights", "An executed Jupyter notebook explores distributions, correlations and performance and exports 13 charts; 14 quantified findings are written up with calculations.",
     ["Jupyter", "Matplotlib", "Seaborn"]),
    ("06", "Power BI &amp; web", "A code-generated Power BI project (78 DAX measures, 5 pages, dark theme) is compiled to PBIX/PBIT, exported to PDF and published as this static site.",
     ["Power BI", "DAX", "pbi-tools", "GitHub Pages"]),
]

DELIVERABLES = [
    ("ic-gold", "PBIX", "Power BI Report", "Complete 5-page report with embedded cleaned data, star schema and 78 DAX measures. Opens straight in Power BI Desktop.",
     [("files/Crypto_Market_Intelligence.pbix", "↓ Download", "1.9 MB", True),
      (BLOB + "powerbi/Crypto_Market_Intelligence.pbix", "GitHub ↗", "", False)]),
    ("ic-sky", "PBIT", "Power BI Template", "Portable template with a DataFolder parameter — point it at data/cleaned to rebuild or refresh the report.",
     [("files/Crypto_Market_Intelligence.pbit", "↓ Download", "37 KB", True),
      (BLOB + "powerbi/Crypto_Market_Intelligence.pbit", "GitHub ↗", "", False)]),
    ("ic-red", "PDF", "PDF Export", "Clean export of the four visible dashboard pages (the hidden drill-through page is excluded by design).",
     [("files/Crypto_Market_Intelligence.pdf", "↓ Download", "523 KB", True),
      ("files/Crypto_Market_Intelligence.pdf", "Open PDF ↗", "", False)]),
    ("ic-violet", "DAX", "DAX Measure Library", "78 documented measures: snapshot KPIs, dominance, period returns, rank change, volatility and Coin Explorer guards.",
     [("files/dax_measures.dax", "↓ Download .dax", "26 KB", True),
      (BLOB + "documentation/dax_measures_guide.md", "Guide ↗", "", False)]),
    ("ic-green", "IPYNB", "Python EDA Notebook", "Executed notebook: coverage, market trends, concentration, correlation, volatility and performance — with 13 exported charts.",
     [("eda.html", "Open rendered ↗", "", False),
      ("files/crypto_market_eda.ipynb", "↓ Notebook", "1.4 MB", True)]),
    ("ic-sky", "SQL", "SQL Analysis", "SQLite schema plus 22 analytical queries using CTEs, window functions and ranking, with all results.",
     [("sql.html", "View results ↗", "", False),
      ("files/01_create_schema.sql", "schema.sql", "", True),
      ("files/02_analytical_queries.sql", "queries.sql", "", True)]),
    ("ic-teal", "CSV", "Cleaned Data &amp; Database", "Star-schema CSVs (fact, two dimensions, flat clean file), SQLite database, Power Query M and the Python pipeline scripts.",
     [(BLOB + "data/cleaned", "data/cleaned ↗", "", False),
      (REPO_URL, "Source code ↗", "", False)]),
    ("ic-gold", "DOC", "Guides &amp; Documentation", "Data dictionary, data-quality report, data model, dashboard guide, DAX guide, 14 findings and a resume-ready project write-up.",
     [(BLOB + "README.md", "README ↗", "", False),
      (BLOB + "documentation", "All docs ↗", "", False)]),
]

DOC_LINKS = [
    ("README", "MD", BLOB + "README.md"),
    ("Dashboard guide", "MD", BLOB + "documentation/powerbi_dashboard_guide.md"),
    ("DAX measures guide", "MD", BLOB + "documentation/dax_measures_guide.md"),
    ("Insights &amp; findings (14)", "MD", BLOB + "documentation/insights_and_findings.md"),
    ("Data quality report", "MD", BLOB + "documentation/data_quality_report.md"),
    ("Data dictionary", "MD", BLOB + "documentation/data_dictionary.md"),
    ("Data model", "MD", BLOB + "documentation/data_model.md"),
    ("SQL query results", "MD", BLOB + "documentation/sql_query_results.md"),
    ("Resume &amp; portfolio copy", "MD", BLOB + "documentation/resume_project_description.md"),
]

# --------------------------------------------------------------------------------------
# Shared document-page CSS (SQL + notebook wrappers)
# --------------------------------------------------------------------------------------

DOC_CSS = r"""
:root{--bg:#0B1220;--panel:#111B2E;--border:#1E2A44;--text:#E8EEF9;--muted:#8EA0BD;--sky:#38BDF8;--green:#22C55E;--gold:#F59E0B}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:'Segoe UI',system-ui,-apple-system,'Inter',Roboto,Helvetica,Arial,sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--sky);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
.site-topbar{position:sticky;top:0;z-index:60;background:rgba(11,18,32,.9);backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}
.site-topbar .wrap{max-width:1240px;display:flex;align-items:center;gap:16px;height:60px}
.site-topbar .brand{display:inline-flex;align-items:center;gap:10px;font-weight:700;color:var(--text);font-size:.95rem;white-space:nowrap}
.site-topbar .brand:hover{text-decoration:none}
.site-topbar .links{display:flex;align-items:center;gap:4px;margin-left:auto;flex-wrap:nowrap}
.site-topbar .links a{color:var(--muted);font-size:.86rem;font-weight:500;padding:7px 11px;border-radius:8px;white-space:nowrap}
.site-topbar .links a:hover{color:#fff;background:rgba(255,255,255,.06);text-decoration:none}
.site-topbar .links a.on{color:#fff;background:rgba(56,189,248,.14)}
.site-topbar .links a.gh{border:1px solid var(--border);color:var(--text);margin-left:6px}
.site-topbar .links a.gh:hover{border-color:var(--sky)}
@media(max-width:760px){.site-topbar .wrap{height:auto;padding-top:10px;padding-bottom:10px;flex-wrap:wrap}.site-topbar .links{margin-left:0;overflow-x:auto;max-width:100%}}
main.docmain{padding:34px 0 80px}
.doc-tools{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 22px}
.doc-tools a{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--border);background:rgba(17,27,46,.7);color:#D6E0EF;font-size:.84rem;font-weight:600;padding:8px 14px;border-radius:10px}
.doc-tools a:hover{border-color:var(--sky);color:#fff;text-decoration:none}
/* markdown-rendered (SQL results) */
.md{background:#0F192B;border:1px solid var(--border);border-radius:18px;padding:28px 34px 34px}
.md h1{font-size:2rem;letter-spacing:-.02em;margin:0 0 8px;color:#fff}
.md h2{font-size:1.2rem;margin:38px 0 10px;padding-top:22px;border-top:1px solid rgba(30,42,68,.8);color:#fff;letter-spacing:-.01em;font-family:'Cascadia Code',Consolas,monospace;font-weight:600;word-break:break-word}
.md h3{font-size:1.02rem;color:#fff;margin:24px 0 8px}
.md p{color:#B6C4DA;font-size:.93rem;margin:8px 0}
.md strong{color:#fff}
.md code{font-family:'Cascadia Code',Consolas,monospace;background:#0B1220;border:1px solid var(--border);border-radius:6px;padding:1px 6px;font-size:.84em;color:#BAE6FD}
.md pre{background:#0B1220;border:1px solid var(--border);border-radius:12px;padding:14px 16px;overflow:auto}
.md pre code{border:0;background:transparent;padding:0}
.md table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-size:.85rem;display:block;overflow-x:auto}
.md thead th{text-align:left;font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:600;padding:9px 14px;border-bottom:1px solid var(--border);background:rgba(9,15,28,.55);white-space:nowrap}
.md tbody td{padding:9px 14px;border-bottom:1px solid rgba(30,42,68,.6);color:#C7D3E6;white-space:nowrap}
.md tbody tr:hover td{background:rgba(56,189,248,.04)}
.md hr{border:0;border-top:1px solid var(--border);margin:22px 0}
.md blockquote{margin:14px 0;padding:10px 16px;border-left:3px solid var(--gold);background:rgba(245,158,11,.06);border-radius:0 10px 10px 0}
.md blockquote p{margin:0}
/* notebook page overrides (rendered by nbconvert) */
body.jp-Notebook{background:var(--bg) !important;color:var(--text) !important;padding:0 !important;margin:0 !important;min-width:0 !important;overflow-x:hidden}
body.jp-Notebook main{max-width:1180px;margin:0 auto;padding:30px 24px 70px;display:block;width:auto}
body.jp-Notebook .jp-Cell{background:#0F192B;border:1px solid var(--border);border-radius:14px;padding:16px 22px;margin:14px 0;box-shadow:none}
body.jp-Notebook .jp-Cell:hover{box-shadow:none;border-color:#2A3A5C}
body.jp-Notebook .jp-InputPrompt,body.jp-Notebook .jp-OutputPrompt{display:none !important}
body.jp-Notebook .jp-InputArea,body.jp-Notebook .jp-OutputArea{width:100% !important}
body.jp-Notebook .jp-RenderedHTMLCommon,body.jp-Notebook .jp-RenderedHTMLCommon p,body.jp-Notebook .jp-RenderedHTMLCommon li,body.jp-Notebook .jp-RenderedText{color:#C7D3E6 !important}
body.jp-Notebook .jp-RenderedHTMLCommon h1,body.jp-Notebook .jp-RenderedHTMLCommon h2,body.jp-Notebook .jp-RenderedHTMLCommon h3,body.jp-Notebook .jp-RenderedHTMLCommon h4{color:#fff !important;border-color:var(--border) !important;font-weight:700}
body.jp-Notebook .jp-RenderedHTMLCommon h1{font-size:1.85rem;letter-spacing:-.02em}
body.jp-Notebook .jp-RenderedHTMLCommon h2{font-size:1.3rem;margin-top:10px}
body.jp-Notebook .jp-RenderedHTMLCommon h3{font-size:1.08rem}
body.jp-Notebook .jp-RenderedHTMLCommon strong{color:#fff !important}
body.jp-Notebook .jp-RenderedHTMLCommon a{color:var(--sky) !important}
body.jp-Notebook .jp-RenderedHTMLCommon code,body.jp-Notebook .jp-OutputArea pre{font-family:'Cascadia Code',Consolas,monospace !important;color:#BAE6FD !important;background:#0B1220 !important;border-color:var(--border) !important;font-size:.82rem;line-height:1.55}
body.jp-Notebook .jp-OutputArea pre{padding:12px 14px;border:1px solid var(--border);border-radius:10px;overflow-x:auto;white-space:pre}
body.jp-Notebook .jp-RenderedHTMLCommon table{display:block;overflow-x:auto;border-collapse:collapse;font-size:.84rem;margin:10px 0}
body.jp-Notebook .jp-RenderedHTMLCommon th{background:rgba(9,15,28,.6) !important;color:var(--muted) !important;border-color:var(--border) !important;padding:7px 12px !important;text-align:left;font-size:.72rem;text-transform:uppercase;letter-spacing:.07em}
body.jp-Notebook .jp-RenderedHTMLCommon td{color:#C7D3E6 !important;border-color:rgba(30,42,68,.7) !important;padding:7px 12px !important}
body.jp-Notebook .jp-RenderedHTMLCommon tr:nth-child(even){background:rgba(9,15,28,.35) !important}
body.jp-Notebook .jp-OutputArea-child{margin:8px 0}
body.jp-Notebook .jp-RenderedImage img,body.jp-Notebook .jp-OutputArea img{max-width:100%;height:auto;border-radius:10px;border:1px solid rgba(30,42,68,.8);background:#0B1220}
body.jp-Notebook .jp-Collapser,body.jp-Notebook .anchor-link{display:none !important}
body.jp-Notebook .jp-Cell-outputWrapper{margin-top:8px}
body.jp-Notebook .jp-InputArea-editor{background:#0B1220 !important;border:1px solid var(--border) !important;border-radius:10px}
body.jp-Notebook .jp-InputArea pre,body.jp-Notebook .cm-editor,body.jp-Notebook .highlight{background:#0B1220 !important;color:#D6E0EF !important}
/* nbconvert 7 uses highlighted code blocks */
body.jp-Notebook .jp-InputArea .highlight pre{background:#0B1220 !important;border:1px solid var(--border);border-radius:10px;padding:12px 14px;color:#D6E0EF !important}
body.jp-Notebook .jp-InputArea .highlight span{color:inherit}
"""

TOPBAR_TMPL = """
<header class="site-topbar">
  <div class="wrap">
    <a class="brand" href="index.html">{logo} Crypto Market Intelligence</a>
    <nav class="links">
      <a href="index.html">← Dashboard</a>
      <a href="index.html#dashboard">Report pages</a>
      <a href="eda.html" class="{eda_on}">EDA Notebook</a>
      <a href="sql.html" class="{sql_on}">SQL Results</a>
      <a class="gh" href="{repo}">GitHub ↗</a>
    </nav>
  </div>
</header>
"""


def doc_page(title: str, body: str, extra_css: str = "", active: str = "") -> str:
    topbar = TOPBAR_TMPL.format(
        logo=LOGO_SVG, repo=REPO_URL,
        eda_on="on" if active == "eda" else "",
        sql_on="on" if active == "sql" else "",
    )
    return (
        "<!doctype html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"<title>{html.escape(title)}</title>\n"
        f"<link rel='icon' href=\"{FAVICON}\">\n"
        f"<style>{DOC_CSS}{extra_css}</style>\n</head>\n"
        f"<body>\n{topbar}\n{body}\n</body>\n</html>\n"
    )


# --------------------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------------------

INDEX_CSS = r"""
:root{
  --bg:#0B1220; --bg2:#070D18; --panel:#111B2E; --panel2:#0E1728; --border:#1E2A44;
  --border2:#2E4066; --text:#E8EEF9; --muted:#8EA0BD; --green:#22C55E; --red:#EF4444;
  --sky:#38BDF8; --gold:#F59E0B; --violet:#A78BFA; --teal:#2DD4BF;
  --mono:'Cascadia Code','JetBrains Mono',Consolas,'SF Mono',monospace;
  --maxw:1180px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:'Segoe UI',system-ui,-apple-system,'Inter',Roboto,Helvetica,Arial,sans-serif;line-height:1.6;-webkit-font-smoothing:antialiased;overflow-x:hidden}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:
  radial-gradient(900px 520px at 12% -6%, rgba(56,189,248,.15), transparent 62%),
  radial-gradient(820px 520px at 92% -2%, rgba(167,139,250,.13), transparent 62%),
  radial-gradient(760px 520px at 50% 104%, rgba(34,197,94,.07), transparent 62%)}
a{color:var(--sky);text-decoration:none}
img{max-width:100%}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 24px}
/* Nav */
.nav{position:sticky;top:0;z-index:50;background:rgba(11,18,32,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid rgba(30,42,68,.8)}
.nav-inner{display:flex;align-items:center;gap:16px;height:64px}
.brand{display:inline-flex;align-items:center;gap:10px;font-weight:700;color:var(--text);font-size:.97rem;letter-spacing:-.01em;white-space:nowrap}
.brand:hover{color:#fff}
.nav-links{display:flex;align-items:center;gap:2px;margin-left:auto}
.nav-links a{color:var(--muted);font-size:.89rem;font-weight:500;padding:8px 11px;border-radius:9px;transition:.15s}
.nav-links a:hover{color:var(--text);background:rgba(255,255,255,.05)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:11px 18px;border-radius:12px;font-weight:600;font-size:.92rem;border:1px solid transparent;cursor:pointer;transition:.18s;white-space:nowrap;line-height:1.2}
.btn-primary{background:linear-gradient(135deg,#38BDF8,#818CF8);color:#06101F;box-shadow:0 8px 24px rgba(56,189,248,.22)}
.btn-primary:hover{transform:translateY(-1px);box-shadow:0 10px 28px rgba(56,189,248,.34)}
.btn-ghost{background:rgba(17,27,46,.8);border-color:var(--border);color:var(--text)}
.btn-ghost:hover{border-color:var(--sky);color:#fff}
.btn-sm{padding:8px 13px;font-size:.84rem;border-radius:10px}
.nav .btn{margin-left:4px}

/* Hero */
.hero{padding:86px 0 34px;text-align:center;position:relative}
.hero-badge{display:inline-flex;align-items:center;gap:9px;padding:6px 14px;border-radius:999px;border:1px solid rgba(56,189,248,.35);background:rgba(56,189,248,.08);color:#7DD3FC;font-size:.74rem;font-weight:700;letter-spacing:.09em;text-transform:uppercase}
.hero-badge .dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 0 4px rgba(34,197,94,.18)}
.hero h1{margin:22px auto 18px;max-width:1060px;font-size:clamp(2.3rem,5.2vw,4.05rem);line-height:1.07;letter-spacing:-.03em;font-weight:800;background:linear-gradient(118deg,#FFFFFF 22%,#BAE6FD 56%,#A5B4FC 92%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero .lead{max-width:820px;margin:0 auto;color:#A9B8D0;font-size:1.07rem;line-height:1.75}
.hero .lead strong{color:var(--text);font-weight:600}
.cta-row{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:28px}
.hero-meta{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:20px}
.chip{font-size:.77rem;color:var(--muted);border:1px solid var(--border);background:rgba(17,27,46,.6);padding:5px 11px;border-radius:999px}

/* KPI cards */
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;margin-top:44px;text-align:left}
.kpi{background:linear-gradient(180deg,rgba(23,36,60,.95),rgba(14,23,40,.95));border:1px solid var(--border);border-radius:16px;padding:19px 16px 16px;position:relative;overflow:hidden;transition:.2s}
.kpi::after{content:"";position:absolute;left:16px;right:16px;top:0;height:2px;border-radius:2px;background:var(--accent,var(--sky));opacity:.9}
.kpi:hover{transform:translateY(-2px);border-color:var(--border2)}
.kpi .k-label{font-size:.67rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);font-weight:700}
.kpi .k-val{font-size:1.52rem;font-weight:800;letter-spacing:-.02em;margin-top:7px;line-height:1.15;color:#fff;font-variant-numeric:tabular-nums}
.kpi .k-val.hl{color:var(--accent)}
.kpi .k-sub{font-size:.75rem;color:var(--muted);margin-top:5px;line-height:1.45}

/* Ticker */
.ticker{display:grid;grid-template-columns:repeat(8,1fr);gap:1px;background:rgba(30,42,68,.75);border:1px solid var(--border);border-radius:16px;overflow:hidden;margin-top:26px}
.tick{background:rgba(13,22,38,.97);padding:17px 10px;text-align:center}
.tick b{display:block;font-size:1.26rem;font-weight:800;letter-spacing:-.02em;color:#fff;font-variant-numeric:tabular-nums}
.tick span{font-size:.68rem;color:var(--muted);text-transform:uppercase;letter-spacing:.07em;font-weight:600}

/* Sections */
.section{padding:84px 0;scroll-margin-top:60px}
.section.alt{background:linear-gradient(180deg,rgba(7,13,24,0),rgba(7,13,24,.6) 18%,rgba(7,13,24,.6) 82%,rgba(7,13,24,0))}
.eyebrow{color:var(--sky);font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:.73rem;margin-bottom:12px;display:flex;align-items:center;gap:9px}
.eyebrow::before{content:"";width:22px;height:2px;background:linear-gradient(90deg,var(--sky),transparent);border-radius:2px}
.center{text-align:center}
.center .eyebrow{justify-content:center}
.center .sec-lead{margin-left:auto;margin-right:auto}
h2.sec-title{font-size:clamp(1.62rem,3vw,2.4rem);line-height:1.15;letter-spacing:-.025em;margin:0 0 14px;font-weight:800}
.sec-lead{color:#A9B8D0;max-width:800px;margin:0;font-size:1rem;line-height:1.72}

/* Dashboard gallery */
.tabs{display:flex;flex-wrap:wrap;gap:8px;margin:28px 0 16px}
.tab{appearance:none;border:1px solid var(--border);background:rgba(17,27,46,.75);color:#A9B8D0;border-radius:11px;padding:10px 15px;font:inherit;font-size:.87rem;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:8px;transition:.16s}
.tab .num{font-family:var(--mono);font-size:.76rem;color:var(--sky);opacity:.9}
.tab:hover{border-color:var(--border2);color:#fff}
.tab.active{background:rgba(56,189,248,.13);border-color:rgba(56,189,248,.65);color:#fff;box-shadow:0 0 0 3px rgba(56,189,248,.08)}
.stage{background:#060B14;border:1px solid var(--border);border-radius:20px;padding:12px;box-shadow:0 24px 60px rgba(0,0,0,.45)}
.shot{display:none;margin:0}
.shot.active{display:block}
.shot img{display:block;width:100%;height:auto;border-radius:10px;cursor:zoom-in;border:1px solid rgba(30,42,68,.7)}
.shot-cap{display:flex;flex-wrap:wrap;gap:4px 18px;justify-content:space-between;align-items:baseline;padding:13px 8px 4px}
.shot-cap b{font-size:.94rem;color:#fff;white-space:nowrap}
.shot-cap span{font-size:.86rem;color:var(--muted);flex:1;min-width:280px}
.shots-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.hint{font-size:.8rem;color:var(--muted);margin-top:14px;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.hint kbd{font-family:var(--mono);font-size:.7rem;border:1px solid var(--border);background:var(--panel);border-radius:5px;padding:1px 6px;color:#CBD5E1}

/* Findings */
.grid-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:34px}
.f-card{background:linear-gradient(180deg,rgba(19,31,54,.9),rgba(14,23,40,.92));border:1px solid var(--border);border-radius:16px;padding:19px 20px 18px;display:flex;flex-direction:column;transition:.18s}
.f-card:hover{transform:translateY(-3px);border-color:var(--border2);box-shadow:0 16px 36px rgba(0,0,0,.28)}
.f-top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px}
.f-num{font-family:var(--mono);font-size:.76rem;color:var(--muted);letter-spacing:.04em}
.tag{font-size:.66rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase;padding:4px 9px;border-radius:999px;border:1px solid transparent}
.t-sky{color:#7DD3FC;background:rgba(56,189,248,.1);border-color:rgba(56,189,248,.25)}
.t-violet{color:#C4B5FD;background:rgba(167,139,250,.1);border-color:rgba(167,139,250,.25)}
.t-green{color:#86EFAC;background:rgba(34,197,94,.1);border-color:rgba(34,197,94,.25)}
.t-red{color:#FCA5A5;background:rgba(239,68,68,.1);border-color:rgba(239,68,68,.25)}
.t-gold{color:#FCD34D;background:rgba(245,158,11,.1);border-color:rgba(245,158,11,.28)}
.t-teal{color:#5EEAD4;background:rgba(45,212,191,.1);border-color:rgba(45,212,191,.25)}
.f-metric{font-size:1.55rem;font-weight:800;letter-spacing:-.025em;line-height:1.15;font-variant-numeric:tabular-nums}
.c-green{color:var(--green)}
.c-red{color:#F87171}
.c-sky{color:var(--sky)}
.c-gold{color:var(--gold)}
.c-violet{color:var(--violet)}
.f-title{font-size:.99rem;font-weight:700;line-height:1.38;margin:8px 0 8px;color:#fff}
.f-desc{font-size:.86rem;color:#9FB0C9;line-height:1.66;margin:0}

/* EDA gallery */
.grid-eda{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:34px}
.eda-card{margin:0;background:#0B1322;border:1px solid var(--border);border-radius:16px;overflow:hidden;transition:.18s;cursor:zoom-in}
.eda-card:hover{transform:translateY(-3px);border-color:var(--border2);box-shadow:0 14px 34px rgba(0,0,0,.25)}
.eda-card img{display:block;width:100%;height:212px;object-fit:contain;background:#0B1220}
.eda-card figcaption{padding:12px 15px 14px;font-size:.84rem;color:#A9B8D0;line-height:1.5;border-top:1px solid rgba(30,42,68,.7)}
.eda-card figcaption b{display:block;color:#fff;font-size:.9rem;margin-bottom:2px}

/* Data quality + model */
.split{display:grid;grid-template-columns:1.06fr .94fr;gap:22px;margin-top:34px;align-items:start}
.panel{background:rgba(17,27,46,.72);border:1px solid var(--border);border-radius:16px;overflow:hidden}
.panel-title{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:15px 20px;border-bottom:1px solid var(--border);font-weight:700;font-size:.94rem}
.panel-title span{font-size:.75rem;color:var(--muted);font-weight:500}
table.q{width:100%;border-collapse:collapse;font-size:.85rem}
table.q th{text-align:left;font-size:.67rem;letter-spacing:.09em;text-transform:uppercase;color:var(--muted);font-weight:700;padding:10px 18px;border-bottom:1px solid var(--border);background:rgba(9,15,28,.45)}
table.q td{padding:11px 18px;border-bottom:1px solid rgba(30,42,68,.65);color:#C7D3E6;vertical-align:top;line-height:1.5}
table.q tr:last-child td{border-bottom:0}
table.q td b{color:#fff;font-weight:600}
.pill{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.05em;padding:3px 8px;border-radius:999px;white-space:nowrap;text-transform:uppercase}
.p-ok{color:#86EFAC;background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.25)}
.p-note{color:#FCD34D;background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.28)}
.p-flag{color:#FCA5A5;background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.25)}
.model-fig{padding:14px;background:#0B1220}
.model-fig img{display:block;width:100%;border-radius:10px;border:1px solid rgba(30,42,68,.6)}
.legend{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:14px 16px;border-top:1px solid var(--border)}
.legend div{background:rgba(9,15,28,.55);border:1px solid rgba(30,42,68,.7);border-radius:10px;padding:10px 12px}
.legend b{display:block;font-family:var(--mono);font-size:.75rem;color:#fff;word-break:break-word}
.legend span{font-size:.74rem;color:var(--muted)}

/* Pipeline */
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:34px}
.step{background:rgba(17,27,46,.62);border:1px solid var(--border);border-radius:16px;padding:20px}
.step .s-top{display:flex;align-items:center;gap:10px;margin-bottom:10px}
.step .s-num{font-family:var(--mono);font-size:.74rem;color:var(--sky);border:1px solid rgba(56,189,248,.35);background:rgba(56,189,248,.08);padding:2px 8px;border-radius:7px}
.step h3{margin:0;font-size:.97rem;font-weight:700;color:#fff}
.step p{margin:0 0 12px;font-size:.86rem;color:#9FB0C9;line-height:1.64}
.step p em{color:#C7D3E6;font-style:normal}
.tools{display:flex;flex-wrap:wrap;gap:6px}
.tools span{font-size:.69rem;font-family:var(--mono);color:#B6C4DA;background:rgba(9,15,28,.7);border:1px solid rgba(30,42,68,.9);padding:2px 8px;border-radius:6px}

/* Deliverables */
.grid-4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:34px}
.d-card{background:linear-gradient(180deg,rgba(19,31,54,.9),rgba(14,23,40,.92));border:1px solid var(--border);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:7px;transition:.18s}
.d-card:hover{transform:translateY(-3px);border-color:var(--border2);box-shadow:0 14px 32px rgba(0,0,0,.24)}
.d-ico{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;font-family:var(--mono);font-size:.7rem;font-weight:700;border:1px solid transparent;margin-bottom:4px}
.ic-gold{color:#FCD34D;background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.3)}
.ic-sky{color:#7DD3FC;background:rgba(56,189,248,.12);border-color:rgba(56,189,248,.3)}
.ic-red{color:#FCA5A5;background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.3)}
.ic-violet{color:#C4B5FD;background:rgba(167,139,250,.12);border-color:rgba(167,139,250,.3)}
.ic-green{color:#86EFAC;background:rgba(34,197,94,.12);border-color:rgba(34,197,94,.3)}
.ic-teal{color:#5EEAD4;background:rgba(45,212,191,.12);border-color:rgba(45,212,191,.3)}
.d-card h3{margin:0;font-size:.95rem;font-weight:700;color:#fff}
.d-card p{margin:0;font-size:.82rem;color:#9FB0C9;line-height:1.56;flex:1}
.d-links{display:flex;flex-wrap:wrap;align-items:center;gap:6px 13px;margin-top:8px;font-size:.81rem;font-weight:600}
.d-links a{display:inline-flex;align-items:center;gap:5px}
.d-links a:hover{text-decoration:underline}
.d-meta{font-size:.7rem;color:var(--muted);font-family:var(--mono);font-weight:400}
.doc-links{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px}
.doc-links a{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 15px;border-radius:12px;border:1px solid var(--border);background:rgba(17,27,46,.6);color:#D6E0EF;font-size:.85rem;font-weight:500;transition:.15s}
.doc-links a:hover{border-color:var(--sky);color:#fff;background:rgba(56,189,248,.07);text-decoration:none}
.doc-links a small{color:var(--muted);font-family:var(--mono);font-size:.7rem}

/* Footer */
footer{border-top:1px solid var(--border);padding:42px 0 28px;background:rgba(7,13,24,.72)}
.foot{display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:28px}
.foot h4{margin:0 0 11px;font-size:.73rem;letter-spacing:.11em;text-transform:uppercase;color:var(--muted);font-weight:700}
.foot p{margin:0;font-size:.84rem;color:#8EA0BD;line-height:1.68;max-width:430px}
.foot ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:.85rem}
.foot ul a{color:#B6C4DA}
.foot ul a:hover{color:#fff}
.foot-bottom{margin-top:30px;padding-top:18px;border-top:1px solid rgba(30,42,68,.6);display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;font-size:.77rem;color:var(--muted)}

/* Lightbox */
.lb{position:fixed;inset:0;z-index:100;background:rgba(4,8,16,.93);backdrop-filter:blur(8px);display:none;align-items:center;justify-content:center;padding:28px}
.lb.open{display:flex}
.lb-img{max-width:calc(100vw - 140px);max-height:calc(100vh - 120px);border-radius:12px;box-shadow:0 30px 80px rgba(0,0,0,.65);border:1px solid var(--border);background:#060B14}
.lb-cap{position:absolute;left:50%;bottom:20px;transform:translateX(-50%);max-width:82vw;text-align:center;font-size:.85rem;color:#CBD5E1;background:rgba(11,18,32,.88);border:1px solid var(--border);padding:8px 16px;border-radius:14px}
.lb button{position:absolute;background:rgba(17,27,46,.92);border:1px solid var(--border);color:#fff;width:44px;height:44px;border-radius:50%;font-size:1.55rem;line-height:1;cursor:pointer;display:grid;place-items:center;transition:.15s;font-family:inherit}
.lb button:hover{border-color:var(--sky);color:var(--sky)}
.lb-close{top:22px;right:24px}
.lb-close:hover{border-color:var(--red) !important;color:#F87171 !important}
.lb-prev{left:22px;top:50%;transform:translateY(-50%)}
.lb-next{right:22px;top:50%;transform:translateY(-50%)}

/* Responsive */
@media(max-width:1100px){
  .kpis{grid-template-columns:repeat(3,minmax(0,1fr))}
  .ticker{grid-template-columns:repeat(4,1fr)}
  .grid-3,.grid-eda,.steps{grid-template-columns:repeat(2,minmax(0,1fr))}
  .grid-4{grid-template-columns:repeat(2,minmax(0,1fr))}
  .doc-links{grid-template-columns:repeat(2,1fr)}
  .split{grid-template-columns:1fr}
}
@media(max-width:1020px){
  .nav-links{display:none}
  .nav .btn{margin-left:auto}
}
@media(max-width:720px){
  .wrap{padding:0 18px}
  .hero{padding:56px 0 22px}
  .section{padding:60px 0}
  .kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .kpi .k-val{font-size:1.35rem}
  .ticker{grid-template-columns:repeat(2,1fr)}
  .grid-3,.grid-eda,.steps,.grid-4,.doc-links{grid-template-columns:1fr}
  .foot{grid-template-columns:1fr}
  .legend{grid-template-columns:1fr}
  .brand{font-size:.9rem}
  .lb-img{max-width:92vw;max-height:74vh}
  .lb-prev{left:8px}
  .lb-next{right:8px}
  .lb button{width:38px;height:38px}
  .lb-close{top:12px;right:12px}
  .lb-cap{bottom:12px;font-size:.78rem}
  table.q th,table.q td{padding:9px 12px}
}
"""

INDEX_JS = r"""
(function () {
  // Dashboard page tabs
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  var shots = Array.prototype.slice.call(document.querySelectorAll('.shot'));
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var id = tab.getAttribute('data-target');
      tabs.forEach(function (t) {
        var on = t === tab;
        t.classList.toggle('active', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      shots.forEach(function (s) { s.classList.toggle('active', s.id === id); });
    });
  });

  // Lightbox
  var lb = document.getElementById('lb');
  var lbImg = document.getElementById('lb-img');
  var lbCap = document.getElementById('lb-cap');
  var items = [];
  var idx = 0;

  function imgOf(el) { return el.tagName === 'IMG' ? el : el.querySelector('img'); }

  function collect(group) {
    items = Array.prototype.slice.call(document.querySelectorAll('[data-group="' + group + '"]')).map(function (el) {
      var img = imgOf(el);
      return {
        src: img.getAttribute('src'),
        alt: img.getAttribute('alt') || '',
        cap: el.getAttribute('data-cap') || img.getAttribute('alt') || ''
      };
    });
  }

  function show(i) {
    if (!items.length) return;
    idx = ((i % items.length) + items.length) % items.length;
    lbImg.src = items[idx].src;
    lbImg.alt = items[idx].alt;
    lbCap.textContent = items[idx].cap;
  }

  function openLb(group, el) {
    collect(group);
    var src = imgOf(el).getAttribute('src');
    var found = 0;
    for (var i = 0; i < items.length; i++) { if (items[i].src === src) { found = i; break; } }
    show(found);
    lb.classList.add('open');
    lb.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function closeLb() {
    lb.classList.remove('open');
    lb.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  Array.prototype.slice.call(document.querySelectorAll('[data-group]')).forEach(function (el) {
    el.addEventListener('click', function (ev) {
      ev.preventDefault();
      openLb(el.getAttribute('data-group'), el);
    });
  });

  document.getElementById('lb-close').addEventListener('click', closeLb);
  document.getElementById('lb-prev').addEventListener('click', function (ev) { ev.stopPropagation(); show(idx - 1); });
  document.getElementById('lb-next').addEventListener('click', function (ev) { ev.stopPropagation(); show(idx + 1); });
  lb.addEventListener('click', function (ev) { if (ev.target === lb) closeLb(); });

  document.addEventListener('keydown', function (ev) {
    if (lb.classList.contains('open')) {
      if (ev.key === 'Escape') closeLb();
      else if (ev.key === 'ArrowLeft') show(idx - 1);
      else if (ev.key === 'ArrowRight') show(idx + 1);
      return;
    }
    // Arrow keys switch report tabs when a tab has focus
    var active = document.activeElement;
    if (active && active.classList && active.classList.contains('tab')) {
      var i = tabs.indexOf(active);
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault();
        var next = tabs[(i + (ev.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        next.focus();
        next.click();
      }
    }
  });
})();
"""


def build_index() -> str:
    # --- hero KPI cards
    kpi_cards = []
    for val, label, sub, accent, hl in KPIS:
        kpi_cards.append(
            f"<div class='kpi' style='--accent:{accent}'>"
            f"<div class='k-label'>{label}</div>"
            f"<div class='k-val {hl}'>{val}</div>"
            f"<div class='k-sub'>{sub}</div></div>"
        )
    ticker = "".join(f"<div class='tick'><b>{v}</b><span>{l}</span></div>" for v, l in TICKER)

    # --- dashboard tabs + panels
    tabs_html = []
    shots_html = []
    for i, (fn, name, kind, desc) in enumerate(PAGES, 1):
        active = " active" if i == 1 else ""
        cap = f"{name} — {desc}"
        tabs_html.append(
            f"<button class='tab{active}' role='tab' aria-selected='{'true' if i == 1 else 'false'}' "
            f"data-target='shot-{i}' type='button'><span class='num'>0{i}</span>{name}</button>"
        )
        shots_html.append(
            f"<figure class='shot{active}' id='shot-{i}'>"
            f"<img src='assets/powerbi/{fn}' alt='{html.escape(name)} dashboard page' "
            f"data-group='dash' data-cap='{html.escape(cap)}' loading='{'eager' if i == 1 else 'lazy'}'>"
            f"<figcaption class='shot-cap'><b>{name}</b><span>{desc}</span></figcaption></figure>"
        )

    # --- findings
    findings_html = []
    for i, (tag, tcls, metric, ccls, title, desc) in enumerate(FINDINGS, 1):
        findings_html.append(
            "<article class='f-card reveal'>"
            f"<div class='f-top'><span class='f-num'>FINDING {i:02d}</span><span class='tag {tcls}'>{tag}</span></div>"
            f"<div class='f-metric {ccls}'>{metric}</div>"
            f"<h3 class='f-title'>{title}</h3>"
            f"<p class='f-desc'>{desc}</p></article>"
        )

    # --- EDA cards
    eda_html = []
    for fn, title, desc in EDA_CHARTS:
        cap = f"{title} — {desc}"
        eda_html.append(
            f"<figure class='eda-card' data-group='eda' data-cap='{html.escape(cap)}'>"
            f"<img src='assets/eda/{fn}' alt='{html.escape(title)}' loading='lazy'>"
            f"<figcaption><b>{title}</b>{desc}</figcaption></figure>"
        )

    # --- quality table
    q_rows = []
    for check, result, pill_cls, pill_txt in QUALITY_ROWS:
        q_rows.append(
            f"<tr><td>{check}</td><td>{result}</td><td><span class='pill p-{pill_cls}'>{pill_txt}</span></td></tr>"
        )

    # --- pipeline steps
    steps_html = []
    for num, title, desc, tools in STEPS:
        chips = "".join(f"<span>{t}</span>" for t in tools)
        steps_html.append(
            "<div class='step reveal'>"
            f"<div class='s-top'><span class='s-num'>{num}</span><h3>{title}</h3></div>"
            f"<p>{desc}</p><div class='tools'>{chips}</div></div>"
        )

    # --- deliverables cards
    cards_html = []
    for icon_cls, icon_txt, title, desc, links in DELIVERABLES:
        link_parts = []
        for href, label, meta, is_download in links:
            meta_html = f" <span class='d-meta'>{meta}</span>" if meta else ""
            # external = starts with http
            extra = ""
            if href.startswith("http"):
                extra = " target='_blank' rel='noopener'"
            dl = " download" if is_download else ""
            link_parts.append(f"<a href='{href}'{dl}{extra}>{label}{meta_html}</a>")
        cards_html.append(
            "<article class='d-card reveal'>"
            f"<div class='d-ico {icon_cls}'>{icon_txt}</div>"
            f"<h3>{title}</h3><p>{desc}</p>"
            f"<div class='d-links'>{''.join(link_parts)}</div></article>"
        )

    doc_links = "".join(
        f"<a href='{href}' target='_blank' rel='noopener'><span>{name}</span><small>{kind} ↗</small></a>"
        for name, kind, href in DOC_LINKS
    )

    body = f"""
<header class="nav">
  <div class="wrap nav-inner">
    <a class="brand" href="#top">{LOGO_SVG}<span>Crypto Market Intelligence</span></a>
    <nav class="nav-links">
      <a href="#dashboard">Dashboard</a>
      <a href="#findings">Findings</a>
      <a href="#eda">EDA Charts</a>
      <a href="#data">Data &amp; Quality</a>
      <a href="#deliverables">Deliverables</a>
      <a href="#docs">Docs</a>
    </nav>
    <a class="btn btn-ghost btn-sm" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
  </div>
</header>

<main id="top">
  <section class="hero">
    <div class="wrap">
      <span class="hero-badge"><span class="dot"></span>Real data only · 21 Apr – 15 Oct 2026</span>
      <h1>Cryptocurrency Market Intelligence &amp; Analytics Dashboard</h1>
      <p class="lead">A complete analytics product built on <strong>real CoinGecko top-100 data</strong> — cleaned in Python, modelled and queried in SQL, explored in a Jupyter notebook, and delivered as an interactive <strong>Power BI</strong> dashboard with <strong>78 DAX measures</strong>, from market-wide concentration to a single-coin drill-through.</p>
      <div class="cta-row">
        <a class="btn btn-primary" href="#dashboard">Explore the dashboard ↓</a>
        <a class="btn btn-ghost" href="files/Crypto_Market_Intelligence.pbix" download>↓ Download PBIX <span class="d-meta">1.9 MB</span></a>
        <a class="btn btn-ghost" href="files/Crypto_Market_Intelligence.pdf" target="_blank" rel="noopener">Open PDF ↗</a>
        <a class="btn btn-ghost" href="{REPO_URL}" target="_blank" rel="noopener">View source ↗</a>
      </div>
      <div class="hero-meta">
        <span class="chip">176 daily snapshots</span>
        <span class="chip">17,600 coin-day records</span>
        <span class="chip">143 unique coins</span>
        <span class="chip">5 report pages · 22 SQL queries · 13 EDA charts</span>
        <span class="chip">CC BY 4.0 data</span>
      </div>
    </div>
  </section>

  <section class="wrap" aria-label="Latest snapshot KPIs">
    <div class="kpis reveal">{''.join(kpi_cards)}</div>
    <div class="ticker reveal">{ticker}</div>
    <p class="hint" style="justify-content:center;margin-top:14px">Latest snapshot: <strong style="color:#CBD5E1;font-weight:600">15 Oct 2026</strong> · 100 coins · figures computed from the cleaned dataset</p>
  </section>

  <section class="section" id="dashboard">
    <div class="wrap">
      <div class="eyebrow">Power BI Report</div>
      <h2 class="sec-title">Five pages, from market pulse to single-coin drill-through</h2>
      <p class="sec-lead">A dark navy report with a consistent design system and semantic green/red colouring. Every KPI is a snapshot of the latest date in context — never a careless sum across history. Select a page, click any screenshot to zoom, or download the report and open it in Power BI Desktop.</p>
      <div class="tabs reveal" role="tablist" aria-label="Dashboard pages">{''.join(tabs_html)}</div>
      <div class="stage reveal">{''.join(shots_html)}</div>
      <div class="hint"><kbd>←</kbd><kbd>→</kbd> switch pages when a tab is focused · <kbd>Esc</kbd> closes the zoom view · Page 5 opens via <strong style="color:#CBD5E1">right-click a coin → Drill through → Coin Drillthrough</strong></div>
      <div class="shots-actions">
        <a class="btn btn-primary btn-sm" href="files/Crypto_Market_Intelligence.pbix" download>↓ Download PBIX report <span class="d-meta" style="color:#0B2A44">1.9 MB</span></a>
        <a class="btn btn-ghost btn-sm" href="files/Crypto_Market_Intelligence.pdf" target="_blank" rel="noopener">Open 4-page PDF ↗</a>
        <a class="btn btn-ghost btn-sm" href="files/Crypto_Market_Intelligence.pbit" download>↓ PBIT template <span class="d-meta">37 KB</span></a>
        <a class="btn btn-ghost btn-sm" href="{BLOB}documentation/powerbi_dashboard_guide.md" target="_blank" rel="noopener">Dashboard guide ↗</a>
      </div>
    </div>
  </section>

  <section class="section alt" id="findings">
    <div class="wrap">
      <div class="center">
        <div class="eyebrow">What the data says</div>
        <h2 class="sec-title">14 computed business insights</h2>
        <p class="sec-lead">Every figure is calculated directly from the cleaned dataset — no estimates, no invented records. Full write-up with tables and calculation logs: <a href="{BLOB}documentation/insights_and_findings.md" target="_blank" rel="noopener">insights_and_findings.md ↗</a></p>
      </div>
      <div class="grid-3">{''.join(findings_html)}</div>
    </div>
  </section>

  <section class="section" id="eda">
    <div class="wrap">
      <div class="eyebrow">Exploratory Data Analysis</div>
      <h2 class="sec-title">13 charts from the executed Python notebook</h2>
      <p class="sec-lead">Coverage checks, market trends, concentration, correlations, volatility and performance — produced with pandas, Matplotlib and Seaborn and exported directly from <code style="font-family:var(--mono);font-size:.86em;color:#BAE6FD">python/crypto_market_eda.ipynb</code>. Click any chart to zoom.</p>
      <div class="grid-eda">{''.join(eda_html)}</div>
      <div class="shots-actions">
        <a class="btn btn-primary btn-sm" href="eda.html">Open rendered notebook ↗</a>
        <a class="btn btn-ghost btn-sm" href="files/crypto_market_eda.ipynb" download>↓ Download .ipynb <span class="d-meta">1.4 MB</span></a>
        <a class="btn btn-ghost btn-sm" href="sql.html">View 22 SQL query results ↗</a>
      </div>
    </div>
  </section>

  <section class="section alt" id="data">
    <div class="wrap">
      <div class="eyebrow">Data Model &amp; Quality</div>
      <h2 class="sec-title">A star schema, audited — gaps documented, nothing fabricated</h2>
      <p class="sec-lead">The raw file has 17,600 rows (100 coins × 176 snapshot dates). Cleaning retains every row, resolves coin renames through stable IDs, and flags source quirks instead of hiding them. The model is a star schema with a dedicated <code style="font-family:var(--mono);font-size:.86em;color:#BAE6FD">_Measures</code> table holding all 78 DAX measures.</p>
      <div class="split">
        <div class="panel reveal">
          <div class="panel-title">Data-quality checklist <span>raw → cleaned</span></div>
          <table class="q">
            <thead><tr><th>Check</th><th>Result</th><th>Status</th></tr></thead>
            <tbody>{''.join(q_rows)}</tbody>
          </table>
        </div>
        <div class="panel reveal">
          <div class="panel-title">Star schema <span>17,600 fact rows · 176 snapshot days</span></div>
          <div class="model-fig"><img src="assets/data_model_diagram.png" alt="Star schema data model diagram: Fact_Crypto_Market connected to Dim_Date and Dim_Cryptocurrency" data-group="dash" data-cap="Star schema: Fact_Crypto_Market (17,600 rows) related to Dim_Date (178 rows) and Dim_Cryptocurrency (143 rows)" loading="lazy" style="cursor:zoom-in"></div>
          <div class="legend">
            <div><b>Fact_Crypto_Market</b><span>17,600 rows · one per coin per day</span></div>
            <div><b>Dim_Date</b><span>178 calendar days · 2 missing flagged</span></div>
            <div><b>Dim_Cryptocurrency</b><span>143 coins · stable IDs, latest names</span></div>
          </div>
        </div>
      </div>
      <div class="shots-actions" style="margin-top:22px">
        <a class="btn btn-ghost btn-sm" href="{BLOB}documentation/data_quality_report.md" target="_blank" rel="noopener">Full data-quality report ↗</a>
        <a class="btn btn-ghost btn-sm" href="{BLOB}documentation/data_dictionary.md" target="_blank" rel="noopener">Data dictionary ↗</a>
        <a class="btn btn-ghost btn-sm" href="{BLOB}documentation/data_model.md" target="_blank" rel="noopener">Data model notes ↗</a>
      </div>
    </div>
  </section>

  <section class="section" id="pipeline">
    <div class="wrap">
      <div class="eyebrow">How it was built</div>
      <h2 class="sec-title">A reproducible pipeline from raw CSV to this page</h2>
      <p class="sec-lead">Every artifact is regenerated from code: cleaning and validation scripts, SQL queries, the notebook, the Power BI project builder and the site generator itself. Source: <a href="{REPO_URL}" target="_blank" rel="noopener">github.com/dadirajyalakshmi/cryptocurrency_dashboard ↗</a></p>
      <div class="steps">{''.join(steps_html)}</div>
    </div>
  </section>

  <section class="section alt" id="deliverables">
    <div class="wrap">
      <div class="eyebrow">Deliverables</div>
      <h2 class="sec-title">Everything is downloadable — report, code, data and docs</h2>
      <p class="sec-lead">Open the report directly, browse the rendered notebook and SQL results, or grab the raw files. Everything on this site is served from the project repository via GitHub Pages.</p>
      <div class="grid-4">{''.join(cards_html)}</div>
      <h3 style="margin:40px 0 0;font-size:1.05rem;letter-spacing:-.01em" id="docs">Documentation &amp; guides <span style="font-weight:400;color:var(--muted);font-size:.85rem"> — on GitHub</span></h3>
      <div class="doc-links">{doc_links}</div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <div class="foot">
      <div>
        <a class="brand" href="#top" style="margin-bottom:12px">{LOGO_SVG}<span>Crypto Market Intelligence</span></a>
        <p>An end-to-end analytics portfolio project on real daily top-100 cryptocurrency snapshots: Python cleaning, SQLite + 22 SQL queries, an executed EDA notebook, a 5-page Power BI dashboard with 78 DAX measures, and 14 documented findings.</p>
      </div>
      <div>
        <h4>Explore</h4>
        <ul>
          <li><a href="#dashboard">Dashboard pages</a></li>
          <li><a href="#findings">14 business insights</a></li>
          <li><a href="#eda">EDA charts</a></li>
          <li><a href="eda.html">Rendered notebook</a></li>
          <li><a href="sql.html">SQL query results</a></li>
          <li><a href="#deliverables">Deliverables</a></li>
        </ul>
      </div>
      <div>
        <h4>Project</h4>
        <ul>
          <li><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub repository ↗</a></li>
          <li><a href="{BLOB}documentation/dax_measures_guide.md" target="_blank" rel="noopener">DAX measures guide ↗</a></li>
          <li><a href="{BLOB}documentation/powerbi_dashboard_guide.md" target="_blank" rel="noopener">Dashboard guide ↗</a></li>
          <li><a href="{BLOB}documentation/resume_project_description.md" target="_blank" rel="noopener">Resume &amp; portfolio copy ↗</a></li>
          <li><a href="{BLOB}data/raw/SOURCE_README.md" target="_blank" rel="noopener">Upstream dataset README ↗</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>Data: CoinGecko via <a href="https://github.com/UrvishAhir1/daily-crypto-tracker-dataset" target="_blank" rel="noopener">UrvishAhir1/daily-crypto-tracker-dataset</a> · CC BY 4.0 · downloaded 2026-12-23</span>
      <span>Descriptive statistics of 21 Apr – 15 Oct 2026 · not forecasts or investment advice</span>
    </div>
  </div>
</footer>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Image viewer" aria-hidden="true">
  <button class="lb-close" id="lb-close" type="button" aria-label="Close">×</button>
  <button class="lb-prev" id="lb-prev" type="button" aria-label="Previous image">‹</button>
  <img class="lb-img" id="lb-img" src="" alt="">
  <button class="lb-next" id="lb-next" type="button" aria-label="Next image">›</button>
  <div class="lb-cap" id="lb-cap"></div>
</div>
"""
    head = (
        "<!doctype html>\n<html lang='en'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        "<title>Crypto Market Intelligence &amp; Analytics Dashboard · Power BI, SQL &amp; Python</title>\n"
        "<meta name='description' content='Portfolio-ready cryptocurrency market intelligence dashboard built on real CoinGecko top-100 data: Power BI (78 DAX measures), 22 SQL queries, Python EDA notebook, data quality audit and 14 quantified findings.'>\n"
        f"<meta property='og:title' content='Cryptocurrency Market Intelligence &amp; Analytics Dashboard'>\n"
        "<meta property='og:description' content='Real top-100 crypto data · Power BI report, SQL, Python EDA and 14 computed insights.'>\n"
        f"<meta property='og:url' content='{SITE_URL}'>\n"
        "<meta property='og:type' content='website'>\n"
        f"<link rel='icon' href=\"{FAVICON}\">\n"
        f"<style>{INDEX_CSS}</style>\n</head>\n<body>\n{body}\n<script>{INDEX_JS}</script>\n</body>\n</html>\n"
    )
    return head


def build_eda_html() -> str:
    from nbconvert import HTMLExporter

    exporter = HTMLExporter()
    notebook_html, _ = exporter.from_filename(str(ROOT / "python" / "crypto_market_eda.ipynb"))

    # Remove CDN scripts (require.js / MathJax) — the notebook has no widgets or maths.
    notebook_html = re.sub(
        r"<script[^>]*src=['\"]https://cdnjs\.cloudflare\.com/[^'\"]+['\"][^>]*>\s*</script>", "", notebook_html
    )
    notebook_html = re.sub(r"<script type=['\"]text/x-mathjax-config['\"]>.*?</script>", "", notebook_html, flags=re.S)
    notebook_html = re.sub(r"<script[^>]*src=['\"]https?://[^'\"]+['\"][^>]*>\s*</script>", "", notebook_html)

    notebook_html = notebook_html.replace(
        "<title>crypto_market_eda</title>",
        "<title>EDA Notebook · Crypto Market Intelligence</title>\n"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"<link rel='icon' href=\"{FAVICON}\">",
    )
    # Inject doc CSS right before </head>
    notebook_html = notebook_html.replace("</head>", f"<style>{DOC_CSS}</style>\n</head>", 1)

    topbar = TOPBAR_TMPL.format(logo=LOGO_SVG, repo=REPO_URL, eda_on="on", sql_on="")
    m = re.search(r"<body[^>]*>", notebook_html)
    if m:
        notebook_html = notebook_html[: m.end()] + "\n" + topbar + notebook_html[m.end():]
    else:  # pragma: no cover
        notebook_html = topbar + notebook_html

    tools = (
        "<div class='wrap'><div class='doc-tools' style='margin-top:22px'>"
        "<a href='index.html'>← Back to dashboard</a>"
        "<a href='files/crypto_market_eda.ipynb' download>↓ Download .ipynb</a>"
        "<a href='sql.html'>SQL query results →</a>"
        "</div></div>"
    )
    notebook_html = notebook_html.replace(topbar, topbar + "\n" + tools, 1)
    return notebook_html


def build_sql_html() -> str:
    import markdown as md_lib

    src = (ROOT / "documentation" / "sql_query_results.md").read_text(encoding="utf-8")
    body_md = md_lib.markdown(src, extensions=["tables", "fenced_code", "sane_lists", "attr_list"])
    body = (
        "<main class='docmain'><div class='wrap'>"
        "<div class='doc-tools'>"
        "<a href='index.html'>← Back to dashboard</a>"
        "<a href='files/01_create_schema.sql' download>↓ schema.sql</a>"
        "<a href='files/02_analytical_queries.sql' download>↓ analytical_queries.sql</a>"
        "<a href='eda.html'>EDA notebook →</a>"
        "</div>"
        f"<article class='md'>{body_md}</article>"
        "</div></main>"
    )
    return doc_page("SQL Query Results · Crypto Market Intelligence", body, active="sql")


# --------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------

def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def clear_dir(folder: Path) -> None:
    """Remove everything inside folder but keep the folder itself (safe while a server's CWD is there)."""
    for child in folder.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    clear_dir(DOCS)

    # assets
    for f in sorted((ROOT / "screenshots" / "powerbi").glob("*.png")):
        copy_file(f, DOCS / "assets" / "powerbi" / f.name)
    for f in sorted((ROOT / "screenshots" / "eda").glob("*.png")):
        copy_file(f, DOCS / "assets" / "eda" / f.name)
    copy_file(ROOT / "screenshots" / "data_model_diagram.png", DOCS / "assets" / "data_model_diagram.png")

    # downloadable deliverables
    files = {
        "powerbi/Crypto_Market_Intelligence.pbix": "Crypto_Market_Intelligence.pbix",
        "powerbi/Crypto_Market_Intelligence.pbit": "Crypto_Market_Intelligence.pbit",
        "powerbi/Crypto_Market_Intelligence.pdf": "Crypto_Market_Intelligence.pdf",
        "powerbi/dax_measures.dax": "dax_measures.dax",
        "sql/01_create_schema.sql": "01_create_schema.sql",
        "sql/02_analytical_queries.sql": "02_analytical_queries.sql",
        "python/crypto_market_eda.ipynb": "crypto_market_eda.ipynb",
    }
    for src, name in files.items():
        copy_file(ROOT / src, DOCS / "files" / name)

    # pages
    (DOCS / "index.html").write_text(build_index(), encoding="utf-8")
    (DOCS / "eda.html").write_text(build_eda_html(), encoding="utf-8")
    (DOCS / "sql.html").write_text(build_sql_html(), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    # summary
    total = sum(p.stat().st_size for p in DOCS.rglob("*") if p.is_file())
    n = sum(1 for p in DOCS.rglob("*") if p.is_file())
    print(f"Built site in {DOCS} — {n} files, {total / 1024 / 1024:.2f} MB")
    for p in sorted(DOCS.iterdir()):
        if p.is_file():
            print(f"  {p.name:<12} {p.stat().st_size / 1024:>8.1f} KB")


if __name__ == "__main__":
    main()
