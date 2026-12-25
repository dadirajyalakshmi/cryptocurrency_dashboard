# LinkedIn Post Copy — Crypto Market Intelligence Dashboard

**Live site:** https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/
**Repository:** https://github.com/dadirajyalakshmi/cryptocurrency_dashboard

> Suggested image for the post: `screenshots/powerbi/page_01_executive_overview.png` (hero), or a 2–3 image carousel using `page_02_historical_trends.png`, `page_03_performance_analysis.png`, and `page_04_risk_performance_insights.png`. Upload directly — LinkedIn's crawler will pull a preview card from any link in the post.

---

## 1. Main post (copy-paste ready)

From a raw CSV to a live analytics dashboard — with every number traceable. 📊

I just wrapped up my latest end-to-end project: a Cryptocurrency Market Intelligence & Analytics Dashboard built on real daily top-100 market data (CoinGecko, CC BY 4.0) — 176 daily snapshots from 21 Apr to 15 Oct 2026, 17,600 coin-day records and 143 cryptocurrencies.

🔗 Live site: https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/
💻 GitHub: https://github.com/dadirajyalakshmi/cryptocurrency_dashboard

What went into it:
🔹 Python profiling & cleaning — resolved coin renames and flagged anomalies instead of hiding them: 2 missing dates, 78 null 24h changes, 93 invalid high/low rows, 618 price-outside-range flags.
🔹 Star-schema model (fact + date + coin dimension) in SQLite, with 22 analytical SQL queries using CTEs and window functions.
🔹 Executed Jupyter EDA notebook with 13 charts covering trends, concentration, correlations, volatility and performance.
🔹 5-page Power BI dashboard with 78 documented DAX measures, a dark navy theme, date-range slicer, single-coin Coin Explorer and a hidden per-coin drill-through page.
🔹 Portfolio site on GitHub Pages with a gallery of every dashboard page, the rendered notebook, SQL results and downloadable PBIX, PDF and notebook.

What the data showed:
• Bitcoin alone is 59.13% of the top-100 market cap; the top 10 hold 90.53%.
• Total market cap grew +9.54% over the window — from $2.55T to a $2.07T trough in June, then a $2.96T peak in September.
• 52 of 87 comparable coins rose: ZEC +300.53% and NEAR +297.78% led, while M fell −80.82%.
• USDT accounted for 40.47% of 24h trading volume.
• Average 24h intraday range was 4.71% — from 0.00% (BUIDL) to 51.09% (LAB).

The biggest lesson: a dashboard is only as good as the questions you ask of the data before you chart it. Snapshot data isn't additive, missing dates must be handled honestly, and every KPI should reconcile back to code.

All figures are descriptive summaries of historical data, not financial advice.

#DataAnalytics #PowerBI #DAX #SQL #Python #DataVisualization #BusinessIntelligence #PortfolioProject #GitHubPages

---

## 2. Short version (fits a quick share)

New portfolio project: a Cryptocurrency Market Intelligence & Analytics Dashboard built on real CoinGecko top-100 data — 17,600 coin-day records, 176 daily snapshots and 143 coins (21 Apr – 15 Oct 2026).

🔗 Live site: https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/

It covers the full pipeline: Python cleaning & validation → SQLite star schema + 22 SQL queries → Jupyter EDA notebook with 13 charts → 5-page Power BI report with 78 DAX measures and a per-coin drill-through → static GitHub Pages showcase with downloadable PBIX/PDF.

Highlights: BTC = 59.13% of top-100 market cap, top 10 = 90.53%, market cap +9.54% over the period (with a $2.07T trough and $2.96T peak), ZEC +300.53% vs M −80.82%, USDT = 40.47% of 24h volume.

Descriptive historical analysis, not financial advice. 💻 https://github.com/dadirajyalakshmi/cryptocurrency_dashboard

#PowerBI #DataAnalytics #SQL #Python #DAX #DataVisualization #PortfolioProject

---

## 3. First comment (optional — paste under your post)

Ask me anything about the build 👇
• Live site: https://dadirajyalakshmi.github.io/cryptocurrency_dashboard/
• Source code: https://github.com/dadirajyalakshmi/cryptocurrency_dashboard
• Stack: Python (pandas, Matplotlib, Seaborn) · SQLite / SQL · Power BI + 78 DAX measures · GitHub Pages

Data attribution: CoinGecko via UrvishAhir1/daily-crypto-tracker-dataset (CC BY 4.0).

---

## 4. Posting checklist

1. Copy the main post (or short version) into LinkedIn → **Start a post**.
2. Upload one dashboard screenshot (e.g. `screenshots/powerbi/page_01_executive_overview.png`) or a small image carousel of pages 1–4.
3. Paste the live site link in the post body; optionally delete the manual URL if LinkedIn already generated a rich preview card and you prefer a clean card.
4. Add the first comment with the GitHub link and an invitation for questions.
5. Post around mid-morning on a weekday and reply to comments — early engagement helps reach.

*Note: LinkedIn does not reliably preview dynamically-rendered pages, but the GitHub Pages site is static HTML with proper meta title/description, so the link card should show "Cryptocurrency Market Intelligence & Analytics Dashboard".*
