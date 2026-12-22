"""Professional, consistent charts for the e-commerce analysis.

Design choices: one muted palette, value labels on bars, GBP formatting,
a source footnote on every figure, and annotations that state the caveat
(e.g. December 2011 is a partial month) directly on the chart so a screenshot
shared on LinkedIn cannot be misread.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

matplotlib.use("Agg")

NAVY = "#1F3A5F"
TEAL = "#0F766E"
AMBER = "#D97706"
CORAL = "#C2410C"
SLATE = "#64748B"
LIGHT = "#E2E8F0"
SOURCE = "Source: UCI Online Retail dataset (Chen, 2015), Dec 2010–Dec 2011. Valid product sales only."


def apply_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.figsize": (10, 5.6),
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "axes.edgecolor": SLATE,
        }
    )


def _finish(fig: plt.Figure, path: Path) -> Path:
    fig.text(0.01, -0.01, SOURCE, fontsize=8, color=SLATE, ha="left")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def _gbp(x: float, _pos=None) -> str:
    if abs(x) >= 1_000_000:
        return f"£{x / 1e6:.1f}m"
    if abs(x) >= 1_000:
        return f"£{x / 1e3:.0f}k"
    return f"£{x:.0f}"


def monthly_revenue(monthly: pd.DataFrame, path: Path) -> Path:
    """Line chart of monthly revenue; partial Dec 2011 is marked, not hidden."""
    apply_style()
    fig, ax = plt.subplots()
    labels = monthly["Month"].dt.strftime("%b %y")
    ax.plot(labels, monthly["Revenue"], color=TEAL, lw=2.5, marker="o", ms=5)
    ax.fill_between(range(len(monthly)), monthly["Revenue"], color=TEAL, alpha=0.12)
    peak = monthly["Revenue"].idxmax()
    peak_pos = monthly.index.get_loc(peak)
    ax.annotate(
        f"Peak: {labels.iloc[peak_pos]} £{monthly.loc[peak, 'Revenue']:,.0f}",
        xy=(peak_pos, monthly.loc[peak, "Revenue"]),
        xytext=(peak_pos - 3.2, monthly.loc[peak, "Revenue"] * 1.02),
        arrowprops=dict(arrowstyle="->", color=NAVY),
        color=NAVY, fontweight="bold",
    )
    ax.annotate(
        "Dec 11: only 9 days\n(partial month)",
        xy=(len(monthly) - 1, monthly["Revenue"].iloc[-1]),
        xytext=(len(monthly) - 3.4, monthly["Revenue"].iloc[-1] * 0.55),
        arrowprops=dict(arrowstyle="->", color=CORAL), color=CORAL, fontsize=10,
    )
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_gbp))
    ax.set_title("Monthly revenue rises into the autumn peak")
    ax.set_ylabel("Revenue (GBP)")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    return _finish(fig, path)


def top_products(top10: pd.DataFrame, path: Path) -> Path:
    apply_style()
    data = top10.sort_values("Revenue")
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [CORAL if inv == 1 else TEAL for inv in data["Invoices"]]
    ax.barh(data["Description"].str.title(), data["Revenue"], color=colors)
    for i, (rev, inv) in enumerate(zip(data["Revenue"], data["Invoices"])):
        label = "invoice" if inv == 1 else "invoices"
        ax.text(rev * 1.01, i, f"£{rev:,.0f}  ({inv:,} {label})", va="center", fontsize=9)
    ax.set_xlim(0, data["Revenue"].max() * 1.42)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(_gbp))
    ax.set_title("Top 10 products by revenue — one is a single wholesale order")
    ax.set_xlabel("Revenue (GBP), Dec 2010–Dec 2011")
    ax.text(0.99, 0.02, "Orange = revenue from just 1 invoice (outlier, see README)",
            transform=ax.transAxes, ha="right", fontsize=9, color=CORAL)
    return _finish(fig, path)


def country_revenue(country: pd.DataFrame, path: Path) -> Path:
    """Top non-UK countries; the UK bar would flatten everything else."""
    apply_style()
    uk = country.loc[country["Country"] == "United Kingdom"].iloc[0]
    data = country[country["Country"] != "United Kingdom"].head(10).sort_values("Revenue")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(data["Country"], data["Revenue"], color=NAVY)
    for i, (rev, share) in enumerate(zip(data["Revenue"], data["RevenueShare_%"])):
        ax.text(rev * 1.01, i, f"£{rev:,.0f} ({share:.1f}%)", va="center", fontsize=9)
    ax.set_xlim(0, data["Revenue"].max() * 1.32)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(_gbp))
    ax.set_title("Revenue by country (excluding the UK)")
    ax.set_xlabel("Revenue (GBP)")
    ax.text(0.99, 0.02,
            f"United Kingdom: £{uk['Revenue']:,.0f} ({uk['RevenueShare_%']:.1f}% of all revenue) — excluded so other markets are visible",
            transform=ax.transAxes, ha="right", fontsize=9, color=SLATE)
    return _finish(fig, path)


def customer_segments(summary: pd.DataFrame, path: Path) -> Path:
    """Customers vs revenue share per RFM segment (the concentration story)."""
    apply_style()
    data = summary.sort_values("RevenueShare_%", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(data))
    ax.barh(y - 0.2, data["CustomerShare_%"], height=0.4, color=SLATE, label="% of customers")
    ax.barh(y + 0.2, data["RevenueShare_%"], height=0.4, color=TEAL, label="% of identified-customer revenue")
    ax.set_yticks(y, data.index)
    for i, (c, r) in enumerate(zip(data["CustomerShare_%"], data["RevenueShare_%"])):
        ax.text(c + 0.6, i - 0.2, f"{c:.1f}%", va="center", fontsize=9)
        ax.text(r + 0.6, i + 0.2, f"{r:.1f}%", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, max(data["CustomerShare_%"].max(), data["RevenueShare_%"].max()) * 1.18)
    ax.set_xlabel("Share (%)")
    ax.set_title("RFM segments: a small group of customers drives most revenue")
    ax.legend(frameon=False, loc="lower right")
    return _finish(fig, path)


def invoice_distribution(invoice_values: pd.Series, path: Path) -> Path:
    """Histogram of invoice values (clipped) with mean vs median — skew lesson."""
    apply_style()
    cap = 2000
    clipped = invoice_values[invoice_values <= cap]
    fig, ax = plt.subplots()
    sns.histplot(clipped, bins=50, color=TEAL, edgecolor="white", ax=ax)
    median, mean = invoice_values.median(), invoice_values.mean()
    ax.axvline(median, color=NAVY, lw=2, label=f"Median invoice £{median:,.0f}")
    ax.axvline(mean, color=CORAL, lw=2, ls="--", label=f"Mean invoice £{mean:,.0f}")
    ax.set_title("Most invoices are modest; a long wholesale tail pulls the mean up")
    ax.set_xlabel(f"Invoice value (GBP), shown up to £{cap:,}")
    ax.set_ylabel("Number of invoices")
    ax.legend(frameon=False)
    ax.text(0.99, 0.72,
            f"{(invoice_values > cap).mean() * 100:.1f}% of invoices exceed £{cap:,}\n(max £{invoice_values.max():,.0f})",
            transform=ax.transAxes, ha="right", fontsize=10, color=SLATE)
    return _finish(fig, path)


def product_performance(products: pd.DataFrame, path: Path) -> Path:
    """Units sold vs revenue per product (log-log), top products labelled."""
    apply_style()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(products["Quantity"], products["Revenue"], s=14, color=TEAL, alpha=0.45, edgecolors="none")
    top = products.nlargest(3, "Revenue")
    ax.scatter(top["Quantity"], top["Revenue"], s=70, color=CORAL, zorder=5)
    offsets = [(-185, 30), (-165, 10), (-245, -24)]
    for (_, row), offset in zip(top.iterrows(), offsets):
        ax.annotate(row["Description"].title()[:34],
                    (row["Quantity"], row["Revenue"]),
                    xytext=offset, textcoords="offset points", fontsize=8.5,
                    arrowprops=dict(arrowstyle="-", color=SLATE, lw=0.8))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 500_000)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_gbp))
    ax.set_xlabel("Units sold (log scale)")
    ax.set_ylabel("Revenue (GBP, log scale)")
    ax.set_title("Product performance: volume and revenue do not always move together")
    return _finish(fig, path)
