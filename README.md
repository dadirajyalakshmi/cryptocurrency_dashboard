# Cryptocurrency Market Intelligence & Analytics Dashboard

**🌐 Live portfolio website:** **[https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/](https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/)** — interactive gallery of all 5 dashboard pages, the 14 insights, 13 EDA charts, the rendered notebook, SQL results and direct downloads (PBIX, PBIT, PDF, DAX library, notebook, SQL scripts).

[![Live Site](https://img.shields.io/badge/Live%20Site-GitHub%20Pages-38BDF8)](https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/)
[![Power BI](https://img.shields.io/badge/Power%20BI-PBIX%20%7C%20PBIT%20%7C%20PDF-F2C811)](powerbi/)

An end-to-end, portfolio-ready analytics project built on **real** daily top-100 cryptocurrency market data (CoinGecko, via the CC BY 4.0 `UrvishAhir1/daily-crypto-tracker-dataset`): Python profiling & cleaning → SQLite star schema → 22 analytical SQL queries → executed EDA notebook → a 5-page dark-themed **Power BI** report with **78 DAX measures** → documentation, data-quality audit and 14 quantified business findings.

**Data window:** 21 Apr 2026 → 15 Oct 2026 · **176 daily snapshots** · **17,600 coin-day records** · **143 unique coins** · **latest snapshot 15 Oct 2026** · no fabricated rows — every gap and anomaly is documented.

![Executive Overview](screenshots/powerbi/page_01_executive_overview.png)

---

## Dashboard at a glance

| Page | What it answers | Preview |
|---|---|---|
| **1 · Executive Overview** | What is the market doing right now? Snapshot KPIs, top-10 market cap, size-tier mix, winners/losers, concentration, market-cap trend. | [Page 1](screenshots/powerbi/page_01_executive_overview.png) |
| **2 · Historical Trends** | How did we get here? Period growth/peak KPIs, date-range slicer, market-cap & volume trends, monthly breadth, rebased price performance. | [Page 2](screenshots/powerbi/page_02_historical_trends.png) |
| **3 · Performance Analysis** | Who won and lost over the period? Top/bottom 10 period performers, biggest rank movers, liquidity map, single-coin **Coin Explorer**. | [Page 3](screenshots/powerbi/page_03_performance_analysis.png) |
| **4 · Risk & Performance Insights** | How volatile is the market, how good is the data? Most/calmest volatile coins, volatility regimes, risk-vs-return scatter, narrative notes. | [Page 4](screenshots/powerbi/page_04_risk_performance_insights.png) |
| **5 · Coin Drillthrough** *(hidden)* | Everything about one coin. Opens via right-click → Drill through → Coin Drillthrough; 18 cards + price & volume history. | [Page 5](screenshots/powerbi/page_05_coin_drillthrough.png) |

### Page previews

| Historical Trends | Performance Analysis |
|---|---|
| ![Historical Trends](screenshots/powerbi/page_02_historical_trends.png) | ![Performance Analysis](screenshots/powerbi/page_03_performance_analysis.png) |

| Risk & Performance Insights | Coin Drillthrough (hidden, Bitcoin) |
|---|---|
| ![Risk & Performance Insights](screenshots/powerbi/page_04_risk_performance_insights.png) | ![Coin Drillthrough](screenshots/powerbi/page_05_coin_drillthrough.png) |

---

## Headline numbers (latest snapshot — 15 Oct 2026)

| Metric | Value |
|---|---|
| Total top-100 market capitalisation | **$2.80T** (`$2,798,324,382,944`) |
| Total 24h trading volume | **$185.67B** |
| Average 24h price change | **+1.42%** |
| Market breadth | **68 gainers / 30 losers / 2 unchanged** |
| Best / worst 24h performer | **AKE +17.28%** / **BTW −14.13%** |
| Bitcoin dominance | **59.13%** (ETH 10.73%; BTC+ETH 69.86%) |
| Top-10 dominance | **90.53%** |
| USDT share of 24h volume | **40.47%** |
| Turnover (volume ÷ market cap) | **6.64%** |
| Period market-cap growth (21 Apr → 15 Oct) | **+9.54%** (peak **$2.96T** on 21 Sep 2026; trough $2.07T on 30 Jun) |
| Period performers (87 coins on both endpoints) | 52 up / 33 down · **ZEC +300.53%** · **M −80.82%** |
| Largest rank movers | **QNT +30**, **ENA +30**, NEAR +28, WLD +28 / **M −37**, PI −35 |
| Return volatility (daily std dev) | BTC 2.03%, ETH 2.74%, SOL 3.17%, ZEC 7.17%, M 9.55% |
| Avg intraday range | market mean **4.71%** · highest LAB **51.09%** · lowest BUIDL **0.00%** |
| Data-quality flags | 2 missing dates · 78 null 24h changes · 93 invalid high/low · 618 price outside 24h range · 1,155 zero-volume coin-days |

> All returns and volatility figures are **descriptive summaries of historical snapshots** — not forecasts or investment advice.

---

## Key findings (14 documented insights)

Full write-up with tables and calculations: [`documentation/insights_and_findings.md`](documentation/insights_and_findings.md) · raw calculations in [`documentation/insights_calculations.txt`](documentation/insights_calculations.txt).

1. **Extreme concentration** — Bitcoin alone is 59.13% of top-100 market value; the top 10 hold 90.53%; BTC + ETH = 69.86%.
2. **+9.54% period growth with a deep mid-period drawdown** — market cap fell from $2.55T to a $2.07T trough (30 Jun), then rebounded to a $2.96T peak (21 Sep) before easing to $2.80T.
3. **Positive latest-day breadth led by small caps** — 68 gainers vs 30 losers; small caps averaged +3.48% vs +0.79% for mega caps.
4. **52 of 87 coins rose over the period** — ZEC (+300.53%), NEAR (+297.78%), QNT (+186.43%), PUMP (+153.71%), UNI (+132.81%) led.
5. **Losses were severe too** — M (−80.82%), PI (−52.44%), BCH (−36.75%), CC (−30.25%), WLFI (−27.22%).
6. **Volume is even more concentrated than market cap** — USDT alone is 40.47% of 24h volume (BTC 21.95%, USDC 12.30%; top 3 = 74.7%); 1,155 coin-days had zero volume.
7. **Volume and market cap are positively but only moderately correlated** across coins.
8. **Volatility differs by orders of magnitude** — LAB averages a 51.09% daily range vs 0.04% for USDT and 0.00% for BUIDL; 42.27% of coin-days are in the "High" volatility regime.
9. **Monthly performance peaked in September** (+0.86% average 24h change); June (−0.10%) and October (−0.28%) were negative; April −0.04%.
10. **Volume spikes coincide with sharp moves** — peak total volume $371.30B on 4 Jun 2026, near the market trough; avg daily volume $129.27B.
11. **Leaderboard churn is high** — only 9 coins stayed in the top 10 every single day.
12. **Big moves happen in small caps; the mega-cap core is steadier** — Mega Cap 0.79% average daily move vs Small Cap 3.48%.
13. **BTC and ETH rose modestly** — BTC +9.80% and ETH +7.18% over the window, both with deep mid-period drawdowns (BTC −21.8% to 30 Jun low, then +47.8% to 21 Sep high).
14. **Data quality is good overall with specific, documented gaps** — 0 duplicate keys, 0 negative prices/volumes, but 2 missing dates and several flagged source quirks.

---

## Deliverables

| Deliverable | Where |
|---|---|
| **Live portfolio website (GitHub Pages)** | **[dadirajyalakshmi.github.io/cryptocurrency_dashboard](https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/)** — source: [`docs/`](docs/), built by [`python/build_portfolio_site.py`](python/build_portfolio_site.py) |
| **Final Power BI report (PBIX)** | [`powerbi/Crypto_Market_Intelligence.pbix`](powerbi/Crypto_Market_Intelligence.pbix) |
| Power BI template (PBIT, DataFolder parameter) | [`powerbi/Crypto_Market_Intelligence.pbit`](powerbi/Crypto_Market_Intelligence.pbit) |
| PDF export (4 visible pages) | [`powerbi/Crypto_Market_Intelligence.pdf`](powerbi/Crypto_Market_Intelligence.pdf) |
| Dashboard screenshots (5 pages) | [`screenshots/powerbi/`](screenshots/powerbi/) |
| Reproducible Power BI project source (PbixProj) | [`powerbi/Crypto_Market_Intelligence/`](powerbi/Crypto_Market_Intelligence/) · builder: [`python/build_powerbi_project.py`](python/build_powerbi_project.py) |
| DAX measure library (78 measures) | [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) |
| DAX guide (beginner-friendly) | [`documentation/dax_measures_guide.md`](documentation/dax_measures_guide.md) |
| Dashboard guide (pages, interactions, rebuild) | [`documentation/powerbi_dashboard_guide.md`](documentation/powerbi_dashboard_guide.md) |
| Cleaned dataset (star schema CSVs) | [`data/cleaned/`](data/cleaned/) — `crypto_market_clean.csv`, `fact_crypto_market.csv`, `dim_cryptocurrency.csv`, `dim_date.csv` |
| SQLite database | [`data/crypto_market.db`](data/crypto_market.db) |
| SQL schema + 22 analytical queries | [`sql/01_create_schema.sql`](sql/01_create_schema.sql), [`sql/02_analytical_queries.sql`](sql/02_analytical_queries.sql) |
| SQL query results | [`documentation/sql_query_results.md`](documentation/sql_query_results.md) |
| Python EDA notebook (executed) + 13 charts | [`python/crypto_market_eda.ipynb`](python/crypto_market_eda.ipynb), [`screenshots/eda/`](screenshots/eda/) |
| Data dictionary | [`documentation/data_dictionary.md`](documentation/data_dictionary.md) |
| Data model & star-schema diagram | [`documentation/data_model.md`](documentation/data_model.md), [`screenshots/data_model_diagram.png`](screenshots/data_model_diagram.png) |
| Data quality & validation report | [`documentation/data_quality_report.md`](documentation/data_quality_report.md) |
| Business insights (14 findings) | [`documentation/insights_and_findings.md`](documentation/insights_and_findings.md) |
| Power Query M cleaning reference | [`powerbi/power_query_crypto_cleaning.m`](powerbi/power_query_crypto_cleaning.m) |
| Resume / portfolio description | [`documentation/resume_project_description.md`](documentation/resume_project_description.md) |

---

## Dataset & provenance

- **Source:** `top_100_cryptocurrency_market_historical.csv` from the public GitHub repository **`UrvishAhir1/daily-crypto-tracker-dataset`**, collected from the **CoinGecko** public API.
- **Licence:** **CC BY 4.0** (attribution included on every dashboard page header and in [`data/raw/LICENSE`](data/raw/LICENSE)).
- **Downloaded:** 2026-12-23 · **Raw rows:** 17,600 · **Columns:** 11 (`id`, `symbol`, `name`, `current_price`, `market_cap`, `market_cap_rank`, `total_volume`, `high_24h`, `low_24h`, `price_change_percentage_24h`, `last_updated`).
- **Coverage:** 176 daily snapshots from 2026-04-21 to 2026-10-15 (top 100 by market cap each day), 178 calendar days (`Dim_Date`), 2 days missing in the source (2026-08-27, 2026-09-29).
- **Coins:** 143 unique `id`s, 100 per day; 80 coins appear on all 176 dates, 43 are listed later in the window.
- The raw files included in [`data/raw/`](data/raw/) are the historical CSV (`top_100_cryptocurrency_market_historical.csv`, 2.63 MB), the latest-snapshot CSV, the upstream `SOURCE_README.md` and the CC BY 4.0 `LICENSE`. Re-run the Python pipeline to regenerate all cleaned outputs deterministically.

---

## Data quality & cleaning summary

| Check | Result |
|---|---|
| Raw → clean rows | 17,600 → 17,600 (no rows dropped, 0 duplicate `(date, crypto_id)` keys) |
| Unique coins / renames | 143 `id`s (144 symbols / 145 names in raw due to 2 mid-period renames); latest name/symbol applied per `id` |
| Missing dates | 2 (2026-08-27, 2026-09-29) kept as calendar rows with `has_data = FALSE` |
| Missing 24h change | 78 rows (USYC 50, JTRSY 16, FIGR_HELOC 12) → kept as NULL |
| Invalid high/low (zero) | 93 rows — all tokenised funds (USYC 66, JTRSY 16, EUTBL 6, FIGR_HELOC 4, EURSAFO 1) → flagged |
| Price outside reported 24h range | 618 rows (109 coins) → kept and flagged `price_outside_range = TRUE` |
| Zero trading volume | 1,155 rows across 9 coins — real zeros → kept at 0 |
| Negative prices / market caps / volumes | 0 |

Full checklist, transformation log and validation output: [`documentation/data_quality_report.md`](documentation/data_quality_report.md), [`documentation/stage2_cleaning_summary.txt`](documentation/stage2_cleaning_summary.txt), [`documentation/stage2_validation.txt`](documentation/stage2_validation.txt).

---

## Data model (star schema)

```
                 Dim_Date (178 rows)                Dim_Cryptocurrency (143 rows)
                 ───────────────────                ────────────────────────────
                 date  (PK)                         crypto_id (PK)
                 year, quarter, month, ...          name, symbol, first_seen, ...
                        │ 1                                   │ 1
                        │                                     │
                        └──────────────┬──────────────────────┘
                                       │ *
                            Fact_Crypto_Market (17,600 rows)
                            ─────────────────────────────────
                            date, crypto_id  (composite key)
                            current_price_usd, market_cap_usd, rank,
                            trading_volume_usd, high_24h_usd, low_24h_usd,
                            price_change_pct_24h, volatility_pct_24h,
                            volatility_regime, market_cap_category,
                            price_outside_range, last_updated_utc, ...
```

- Grain: **one row per cryptocurrency per snapshot date**.
- `Fact_Crypto_Market` is filtered by both dimensions (one-to-many, single direction).
- All 78 DAX measures live in a dedicated `_Measures` table.
- Diagram: [`screenshots/data_model_diagram.png`](screenshots/data_model_diagram.png) · details: [`documentation/data_model.md`](documentation/data_model.md).

---

## Repository structure

```text
cryptocurrency_dashboard/
├── data/
│   ├── raw/                       source historical + latest CSVs, licence, source README
│   ├── cleaned/                   cleaned star-schema CSVs (fact + dimensions + flat clean file)
│   └── crypto_market.db           SQLite database (schema + data)
├── python/
│   ├── 01_data_profiling.py       raw data audit → stage1_data_profile.txt
│   ├── 02_clean_data.py           cleaning, validation, star schema CSVs
│   ├── 03_load_database.py        loads SQLite schema + tables
│   ├── 04_run_sql_queries.py      executes 22 SQL queries → sql_query_results.md
│   ├── 05_business_insights.py    computes the 14 findings → insights_calculations.txt
│   ├── 07_data_model_diagram.py   renders the star-schema diagram
│   ├── build_eda_notebook.py      authors the notebook → crypto_market_eda.ipynb (+ execution)
│   ├── crypto_market_eda.ipynb    executed EDA notebook with 13 charts
│   ├── build_powerbi_project.py   generates PbixProj + compiles PBIT
│   └── build_portfolio_site.py    generates the static website in docs/
├── docs/                          GitHub Pages site (index.html, eda.html, sql.html, assets/, files/)
├── sql/
│   ├── 01_create_schema.sql       tables, keys, indexes
│   └── 02_analytical_queries.sql  22 analytical queries (CTEs, window functions, ranking)
├── powerbi/
│   ├── Crypto_Market_Intelligence.pbix   final report
│   ├── Crypto_Market_Intelligence.pbit   template
│   ├── Crypto_Market_Intelligence.pdf    PDF export (4 pages)
│   ├── Crypto_Market_Intelligence/       PbixProj source (JSON)
│   ├── dax_measures.dax                  78 measures
│   └── power_query_crypto_cleaning.m     Power Query M reference
├── documentation/
│   ├── dax_measures_guide.md      DAX library, explanations, validation
│   ├── powerbi_dashboard_guide.md page-by-page guide, interactions, build pipeline
│   ├── insights_and_findings.md   14 computed business insights
│   ├── insights_calculations.txt  raw calculation output
│   ├── sql_query_results.md       results of all 22 SQL queries
│   ├── data_quality_report.md     quality checklist & issues
│   ├── data_dictionary.md         every column defined
│   ├── data_model.md              star schema rationale & relationships
│   ├── resume_project_description.md
│   └── stage1_data_profile.txt, stage2_cleaning_summary.txt, stage2_validation.txt
├── screenshots/
│   ├── powerbi/                   5 dashboard page renders
│   ├── eda/                       13 EDA charts
│   └── data_model_diagram.png
├── README.md
└── .gitignore
```

---

## Tools & workflow

| Stage | Tools |
|---|---|
| Profiling & cleaning | Python 3.13 (pandas, NumPy), custom validation assertions |
| Storage & SQL analytics | SQLite (`sqlite3`), CTEs, window functions (`RANK`, `LAG`, `SUM OVER`) |
| EDA | Jupyter notebook (`nbformat`/`nbconvert`), Matplotlib, Seaborn, 13 exported PNGs |
| BI modelling & visuals | Power BI Desktop, PbixProj JSON, `pbi-tools` core 1.2.0 (.NET 9) compile, 78 DAX measures, custom dark theme |
| QA & exports | PDF export verification (PyMuPDF), high-DPI page renders (Pillow), in-app validation screenshots |
| Version control | Git + GitHub (private repository) |

**Reproduce the analysis**

```powershell
python python/01_data_profiling.py
python python/02_clean_data.py
python python/03_load_database.py
python python/04_run_sql_queries.py
python python/05_business_insights.py
python python/07_data_model_diagram.py
jupyter nbconvert --to notebook --execute python/crypto_market_eda.ipynb --inplace
# rebuild the Power BI project + compile PBIT (requires pbi-tools core + .NET 9)
python python/build_powerbi_project.py
# regenerate the static portfolio website in docs/ (GitHub Pages source; needs nbconvert + markdown)
python python/build_portfolio_site.py
```

Then open `powerbi/Crypto_Market_Intelligence.pbix` directly, or open the `.pbit` and point the `DataFolder` parameter to `data/cleaned`.

---

## How to use the Power BI report

1. Open **`powerbi/Crypto_Market_Intelligence.pbix`** in Power BI Desktop (data is embedded — no refresh or credentials needed).
2. If the page is clipped on a small screen, use **Fit to page** (bottom-right zoom control) or 83% zoom.
3. **Pages 1–4** are visible as tabs; **page 5 "Coin Drillthrough" is hidden** — open it by right-clicking a coin in any bar/scatter visual → **Drill through → Coin Drillthrough**, or Ctrl+click its hidden tab.
4. On **page 2**, drag the date-range slicer to explore any sub-period.
5. On **page 3**, pick a coin in the **Coin Explorer** dropdown to populate the four cards (default: *"Pick a coin"*); choose *All* to reset.
6. For a different data folder or refreshed CSVs, open the **`.pbit`** template and set **DataFolder** to your local `data/cleaned` directory.

Step-by-step visual walkthrough: [`documentation/powerbi_dashboard_guide.md`](documentation/powerbi_dashboard_guide.md). Measure-by-measure reference: [`documentation/dax_measures_guide.md`](documentation/dax_measures_guide.md).

---

## Validation highlights

- **DAX ↔ Python/SQL reconciliation:** latest snapshot totals, breadth, dominance, USDT share, period growth/breadth, ZEC/M period returns, BTC moving averages, BTC daily change (+$639.00) and return volatility std dev (BTC 2.03%, ETH 2.74%, SOL 3.17%, ZEC 7.17%, M 9.55%) all match between DAX, SQL and pandas.
- **Coin Drillthrough check (BTC):** price $82,325; previous day $81,686; +$639; +0.78%; period return +9.80%; avg 24h volatility 2.75%; std dev 2.03%; high/low $86,651 / $58,640.
- **Coin Explorer check (Aave):** $157.01 · $2.42B · +73.63% · **5.87%** — verified live in the saved PBIX (guards "Pick a coin" when slicer = All).
- **PDF export QA:** 4 clean pages, no hidden page, no clipped text or scrollbar artefacts; screenshots are rendered directly from the report.

---

## Limitations & honest notes

- **Historical window only:** the findings describe 21 Apr – 15 Oct 2026 (176 daily snapshots of the top 100 by market cap). Coins outside the top 100 on a given day are not in the data, and late-listed coins have shorter histories.
- **Source gaps:** 2 missing dates (27 Aug, 29 Sep 2026) — never interpolated; previous-day measures step back to the previous *available* snapshot; some 30-day windows contain 29 rows.
- **Reported vs computed 24h change:** `price_change_pct_24h` comes from the source and can differ slightly from our computed close-to-close `Daily Return %` (e.g., BTC +0.73% vs +0.78% on 15 Oct). Both are labelled and shown where relevant.
- **Volatility is descriptive:** intraday range and return standard deviation summarise what already happened; they are not risk ratings, forecasts or trading signals.
- **Not investment advice.**
- **Data attribution:** CoinGecko via `UrvishAhir1/daily-crypto-tracker-dataset`, CC BY 4.0. See [`data/raw/SOURCE_README.md`](data/raw/SOURCE_README.md) and [`data/raw/LICENSE`](data/raw/LICENSE).

---

## Documentation index

- [`documentation/powerbi_dashboard_guide.md`](documentation/powerbi_dashboard_guide.md) — dashboard pages, interactions, build pipeline, validation, limitations
- [`documentation/dax_measures_guide.md`](documentation/dax_measures_guide.md) — 78 DAX measures explained for beginners with validation values and formatting conventions
- [`documentation/insights_and_findings.md`](documentation/insights_and_findings.md) — 14 computed business insights
- [`documentation/data_quality_report.md`](documentation/data_quality_report.md) — quality checklist, issues and resolutions
- [`documentation/data_dictionary.md`](documentation/data_dictionary.md) — column definitions and derivations
- [`documentation/data_model.md`](documentation/data_model.md) — star schema design
- [`documentation/sql_query_results.md`](documentation/sql_query_results.md) — results for all 22 SQL queries
- [`documentation/resume_project_description.md`](documentation/resume_project_description.md) — resume bullets, LinkedIn copy, STAR story
