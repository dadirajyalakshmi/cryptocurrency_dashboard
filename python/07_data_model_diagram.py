"""
Generate screenshots/data_model_diagram.png (star-schema data model diagram).
Run: python python/07_data_model_diagram.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots" / "data_model_diagram.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY, PANEL, GRID = "#0B1220", "#111A2E", "#1F2937"
TEXT, MUTED, BLUE, GREEN, GOLD = "#E5E7EB", "#94A3B8", "#38BDF8", "#22C55E", "#F59E0B"

fig, ax = plt.subplots(figsize=(14, 8), facecolor=NAVY)
ax.set_facecolor(NAVY)
ax.set_xlim(0, 14)
ax.set_ylim(0, 8)
ax.axis("off")


def box(x, y, w, h, title, rows, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=PANEL, edgecolor=color, linewidth=2))
    ax.add_patch(FancyBboxPatch((x, y + h - 0.5), w, 0.5, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=color, edgecolor=color, linewidth=2, alpha=0.9))
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="center", color=NAVY, fontsize=12, fontweight="bold")
    for i, (name, kind) in enumerate(rows):
        yy = y + h - 0.82 - i * 0.32
        weight = "bold" if kind in ("PK", "FK") else "normal"
        ax.text(x + 0.18, yy, name, ha="left", va="center", color=TEXT, fontsize=8.5, fontweight=weight, family="DejaVu Sans Mono")
        if kind:
            tag_color = GOLD if kind == "PK" else (BLUE if kind == "FK" else MUTED)
            ax.text(x + w - 0.15, yy, kind, ha="right", va="center", color=tag_color, fontsize=7.5, fontweight="bold")


# Dim_Date
date_rows = [("date", "PK"), ("year", ""), ("quarter", ""), ("month", ""), ("month_name", ""),
             ("day", ""), ("weekday", ""), ("weekday_num", ""), ("is_weekend", ""), ("has_data", "")]
box(0.35, 2.1, 4.0, 4.25, "Dim_Date  (178 rows)", date_rows, GREEN)

# Fact
fact_rows = [("date", "FK"), ("crypto_id", "FK"), ("current_price_usd", ""), ("market_cap_usd", ""),
             ("trading_volume_usd", ""), ("high_24h_usd", ""), ("low_24h_usd", ""),
             ("price_range_24h_usd", ""), ("price_change_pct_24h", ""), ("volume_market_cap_ratio", ""),
             ("volatility_pct_24h", "measure"), ("rank", ""), ("rank_category", ""),
             ("price_change_category", ""), ("market_cap_category", ""), ("volatility_category", ""),
             ("high_low_valid", "flag"), ("price_outside_range", "flag"), ("last_updated_utc", "")]
box(5.0, 0.35, 4.15, 7.25, "Fact_Crypto_Market  (17,600 rows)", fact_rows, BLUE)

# Dim_Crypto
crypto_rows = [("crypto_id", "PK"), ("symbol", ""), ("name", ""), ("last_seen_rank", ""),
               ("rank_category", ""), ("first_seen_date", ""), ("last_seen_date", ""), ("days_present", "")]
box(9.85, 2.75, 3.8, 2.95, "Dim_Cryptocurrency  (143 rows)", crypto_rows, GOLD)

# Relationships
ax.annotate("", xy=(5.0, 4.2), xytext=(4.35, 4.2),
            arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.5))
ax.text(4.68, 4.55, "1", color=GREEN, fontsize=12, fontweight="bold", ha="center")
ax.text(4.68, 3.68, "*", color=BLUE, fontsize=13, fontweight="bold", ha="center")
ax.text(4.68, 5.05, "date\n(single direction)", color=MUTED, fontsize=7.5, ha="center")

ax.annotate("", xy=(9.85, 4.2), xytext=(9.15, 4.2),
            arrowprops=dict(arrowstyle="-|>", color=GOLD, lw=2.5))
ax.text(9.5, 4.55, "1", color=GOLD, fontsize=12, fontweight="bold", ha="center")
ax.text(9.5, 3.68, "*", color=BLUE, fontsize=13, fontweight="bold", ha="center")
ax.text(9.5, 5.05, "crypto_id\n(single direction)", color=MUTED, fontsize=7.5, ha="center")

ax.text(7.0, 7.85, "Cryptocurrency Market Intelligence — Star Schema Data Model",
        ha="center", va="center", color=TEXT, fontsize=16, fontweight="bold")
ax.text(7.0, 7.55, "Dim_Date (1) ──< (*) Fact_Crypto_Market (*) >── (1) Dim_Cryptocurrency   ·   Power BI / SQLite",
        ha="center", va="center", color=MUTED, fontsize=9.5)
ax.text(0.35, 0.28, "PK = primary key  ·  FK = foreign key  ·  Grain: one row per cryptocurrency per snapshot date  ·  No many-to-many relationships",
        ha="left", va="center", color=MUTED, fontsize=8.5)

fig.savefig(OUT, facecolor=NAVY, dpi=160, bbox_inches="tight")
print(f"Wrote {OUT.relative_to(ROOT)}")
