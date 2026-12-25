# Resume & Portfolio Description

Copy-ready descriptions for the **Cryptocurrency Market Intelligence & Analytics Dashboard** project. All figures are computed from the real cleaned dataset (176 daily top-100 snapshots, 21 Apr → 15 Oct 2026, 17,600 coin-day rows, 143 coins; source CoinGecko via the CC BY 4.0 `UrvishAhir1/daily-crypto-tracker-dataset`).

---

## 1. Resume entry (compact — 3 bullets)

**Cryptocurrency Market Intelligence & Analytics Dashboard** — Power BI · SQL · Python · Data Modelling
- Built a 5-page interactive Power BI report (4 visible pages + hidden coin drill-through) over **17,600 cleaned coin-day records** (143 coins, 176 daily snapshots), surfacing snapshot KPIs, period performance, liquidity and risk insights with a custom dark navy/green-red theme.
- Designed a star-schema model (`Fact_Crypto_Market` → `Dim_Date`, `Dim_Cryptocurrency`), wrote **78 documented DAX measures** (snapshot KPIs, dominance, period returns, rank change, volatility, guarded single-coin "Coin Explorer" cards) and cross-validated them against Python/SQL calculations.
- Automated the data pipeline in Python (profiling, cleaning, validation, SQLite loading), authored **22 analytical SQL queries**, an executed EDA notebook with 13 charts, a data-quality report and **14 computed business findings**; packaged the report as PBIX, PBIT, PDF and reproducible PbixProj build scripts.

---

## 2. Resume entry (detailed — for analytics/Power BI roles)

**Cryptocurrency Market Intelligence & Analytics Dashboard** | *Power BI, DAX, SQL (SQLite), Python (pandas, NumPy, Matplotlib), Power Query M, Git/GitHub*

- **Data engineering & quality:** Profiled and cleaned a 17,600-row, 176-date cryptocurrency dataset (top 100 by market cap per day); handled coin renames via stable IDs, 78 null 24h changes, 93 invalid high/low rows, 618 price-outside-range flags, 1,155 zero-volume rows and 2 missing source dates; produced a star schema (fact + 2 dimensions), data-quality checklist and validation logs.
- **Dashboard development:** Designed and built a portfolio-grade Power BI report (dark navy theme, 1280×720 pages, 5 pages incl. hidden drill-through) with KPI cards, bar/column/area/donut/scatter visuals, a date-range slicer and a single-coin Coin Explorer with guarded DAX display measures; verified rendering via PDF export and live in-app validation.
- **DAX & modelling:** Authored 78 beginner-documented DAX measures covering snapshot-safe aggregation (`CALCULATE` + latest date), dominance/volume share (`ALL` semantics), period return/rank change (`REMOVEFILTERS`, endpoint guards), moving averages, drawdown-free daily-change handling across calendar gaps, `STDEVX.S` return volatility and `HASONEVALUE` guards; reconciled outputs against pandas (`std(ddof=1)`, returns, totals).
- **Analytics & storytelling:** Wrote 22 SQL queries (window functions, CTEs, ranking, volatility regimes, correlation) and a Python EDA notebook (13 charts); distilled 14 quantified insights — e.g. BTC 59.13% dominance, top-10 90.53% of market cap, +9.54% period market-cap growth, ZEC +300.53% vs M −80.82% (of 87 coins on both endpoints), USDT 40.47% of volume, 1,155 zero-volume coin-days, volatility from 0.00% (BUIDL) to 51.09% (LAB).
- **Delivery & reproducibility:** Generated the Power BI project from code (`build_powerbi_project.py` → PbixProj → compile PBIT → PBIX/PDF), exported clean 180-dpi page renders and published the complete project with documentation, data dictionary, model diagram and README to GitHub.

---

## 3. LinkedIn "Projects" section

**Cryptocurrency Market Intelligence & Analytics Dashboard**
*Power BI · SQL · Python · Data Modelling · Data Quality*

End-to-end analytics project on real daily top-100 cryptocurrency snapshots (176 days, 17,600 records, 143 coins; CoinGecko data via CC BY 4.0 dataset). I cleaned and validated the raw data, modelled a star schema, wrote 22 SQL analytical queries and a Python EDA notebook, built a dark-themed 5-page Power BI dashboard with 78 DAX measures and a hidden per-coin drill-through, and documented 14 data-driven findings plus design decisions and limitations. Highlights: BTC dominance 59.13%, top-10 share 90.53%, market cap +9.54% over the period with a peak of $2.96T on 21 Sep 2026, ZEC +300.53% vs M −80.82%, USDT 40.47% of 24h volume, and a volatility range from 0.00% to 51.09%.

*Note: all statistics describe the historical window 21 Apr – 15 Oct 2026 and are not investment advice.*

---

## 4. Interview STAR story

**Situation:** A raw public crypto dataset (daily top-100 snapshots from CoinGecko, CC BY 4.0) needed to become a trustworthy analytics product rather than a pile of CSVs.

**Task:** Clean and validate the data, model it for BI, answer meaningful market questions with SQL/Python, and deliver a polished Power BI dashboard plus documentation.

**Action:**
- Profiled the raw file, identified missing dates, renamed coins, nulls and inconsistencies, and wrote a reproducible Python cleaning pipeline with explicit flags (e.g., `price_outside_range`, `volatility_regime`) instead of silently dropping rows.
- Designed a star schema and dedicated measure table; wrote 78 DAX measures emphasising snapshot-safe aggregation, honest handling of missing days and guarded single-coin cards.
- Built the report programmatically (PbixProj → PBIT → PBIX) with a consistent dark theme; validated visuals with PDF exports and cross-checked every KPI against Python/SQL.
- Wrote 22 SQL queries, an EDA notebook, a data dictionary, data-quality report, DAX guide, dashboard guide and 14 quantified insights.

**Result:** A portfolio-ready repository containing the PBIX/PBIT/PDF report, five dashboard screenshots, 13 EDA charts, SQL results, and complete documentation — with a single source of truth for every number.

**Likely follow-up questions (and short answers):**
- *Why not sum market cap over time?* Market cap and volume are snapshots; summing across 176 dates would count each coin 176 times. Measures reduce to the latest date in context first.
- *How did you handle the two missing dates?* They are kept as calendar rows with `has_data = FALSE`; Previous Day measures look back to the last available snapshot; moving averages naturally contain fewer rows; no rows are interpolated.
- *Why do only 87 coins have period returns?* Only 87 coins are present on both 21 Apr and 15 Oct; late listings return BLANK because a partial-period return would be misleading.
- *What was the trickiest bug?* Scale mismatch between fractions and percentage points in DAX formatting — e.g. `FORMAT(5.87, "0.00%")` gives "587.00%"; fixed with a literal `%` and tested with a selected coin (Aave → 5.87%). Also corrected `Return Volatility` to multiply the fraction-based `STDEVX.S` result by 100 so it matches pandas (BTC 2.03%).
- *How do you know the dashboard is correct?* Every KPI and the drill-through cards were reconciled against pandas/SQL (BTC price, previous day, +$639 daily change, 2.03% std dev, dominance, breadth, period returns) and the saved PBIX was re-tested live.

---

## 5. Skills demonstrated

| Category | Skills |
|---|---|
| BI & visualisation | Power BI Desktop, Power BI Project (PbixProj), PBIT/PBIX, report theming, drill-through, slicers, scatter/log axes, PDF export, screenshot QA |
| DAX | Context transition, `CALCULATE`, `ALL` / `ALLSELECTED` / `REMOVEFILTERS`, `DATESINPERIOD`, `STDEVX.S`, `HASONEVALUE`, `TOPN`, `ADDCOLUMNS`, dynamic labels, time-intelligence with gaps |
| SQL | SQLite schema design, CTEs, window functions (`RANK`, `LAG`), conditional aggregation, views-style analysis queries |
| Python | pandas cleaning/validation, NumPy, Matplotlib/Seaborn EDA, Jupyter/nbconvert, SQLite (`sqlite3`), image/PDF inspection (Pillow, PyMuPDF), build automation |
| Data modelling | Star schema, grain definition, dimension design, data dictionary, quality checklist, validation reconciliation |
| Communication | Insight write-ups, beginner-friendly DAX guide, dashboard guide, README, data limitations and disclaimers |

---

## 6. Portfolio links / where to find everything

| Artifact | Path |
|---|---|
| Final Power BI report | `powerbi/Crypto_Market_Intelligence.pbix` |
| Reusable template | `powerbi/Crypto_Market_Intelligence.pbit` |
| PDF export (4 pages) | `powerbi/Crypto_Market_Intelligence.pdf` |
| Dashboard screenshots (5 pages) | `screenshots/powerbi/` |
| DAX library | `powerbi/dax_measures.dax` |
| DAX guide (beginner-friendly) | `documentation/dax_measures_guide.md` |
| Dashboard guide | `documentation/powerbi_dashboard_guide.md` |
| SQL schema + 22 queries | `sql/01_create_schema.sql`, `sql/02_analytical_queries.sql`, results in `documentation/sql_query_results.md` |
| Python EDA notebook + charts | `python/crypto_market_eda.ipynb`, `screenshots/eda/` |
| Business insights (14 findings) | `documentation/insights_and_findings.md` |
| Data quality report | `documentation/data_quality_report.md` |
| Data dictionary / model | `documentation/data_dictionary.md`, `documentation/data_model.md`, `screenshots/data_model_diagram.png` |
| Project README | `README.md` |

**Attribution:** Data from CoinGecko via GitHub repository `UrvishAhir1/daily-crypto-tracker-dataset`, licensed **CC BY 4.0**. Downloaded 2026-12-23.
