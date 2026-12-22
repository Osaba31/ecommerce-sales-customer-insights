"""RFM (Recency, Frequency, Monetary) customer segmentation.

Scoring note (important for learning): the textbook `pd.qcut(..., 5)` on raw
Frequency fails or misleads here because 35% of customers bought exactly
once -- quintile edges collide, and the common `rank(method="first")` fix
gives *identical* customers different scores.  Instead, scores are assigned
from quintile cut-points with `numpy.searchsorted`, so equal values always
receive equal scores.  The trade-off is unequal group sizes, which is honest
for tied data and is reported in the segment summary.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def build_rfm(sales: pd.DataFrame, snapshot_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Aggregate identified customers into Recency/Frequency/Monetary.

    snapshot_date defaults to the day after the last transaction, the
    standard convention so the most recent buyer has Recency >= 1 day... in
    practice we use (max date + 1 day) and measure whole days.
    """
    customers = sales.dropna(subset=["CustomerID"]).copy()
    if snapshot_date is None:
        snapshot_date = customers["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = customers.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda s: (snapshot_date - s.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("Revenue", "sum"),
        FirstPurchase=("InvoiceDate", "min"),
        LastPurchase=("InvoiceDate", "max"),
        Country=("Country", lambda s: s.mode().iat[0]),
    )
    return rfm.reset_index()


def _quintile_scores(values: pd.Series, higher_is_better: bool) -> pd.Series:
    """Score 1-5 from quintile cut-points; ties always share a score."""
    cuts = np.unique(np.quantile(values, [0.2, 0.4, 0.6, 0.8]))
    # searchsorted gives 0..len(cuts); +1 -> 1..5 (fewer if ties collapse cuts)
    raw = np.searchsorted(cuts, values, side="left") + 1
    if higher_is_better:
        return pd.Series(raw, index=values.index)
    return pd.Series(6 - raw, index=values.index)  # low recency = high score


def assign_segment(row: pd.Series) -> str:
    """Map R/F(/M) scores to an actionable segment (checked in priority order)."""
    r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
    if r >= 4 and f >= 4:
        return "Champions"
    if r <= 2 and f >= 4 and m >= 4:
        return "Can't Lose Them"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 4 and f == 1:
        return "New Customers"
    if r >= 4 and f == 2:
        return "Potential Loyalists"
    if r == 3 and f <= 2:
        return "Promising"
    if r <= 2 and f >= 3:
        return "At Risk"
    return "Hibernating"


def score_rfm(rfm: pd.DataFrame) -> pd.DataFrame:
    """Add R/F/M scores and the segment label to an RFM frame."""
    out = rfm.copy()
    out["R_Score"] = _quintile_scores(out["Recency"], higher_is_better=False)
    out["F_Score"] = _quintile_scores(out["Frequency"], higher_is_better=True)
    out["M_Score"] = _quintile_scores(out["Monetary"], higher_is_better=True)
    out["Segment"] = out.apply(assign_segment, axis=1)
    return out


def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    """Customers, revenue share and median R/F/M per segment."""
    summary = rfm.groupby("Segment").agg(
        Customers=("CustomerID", "count"),
        Revenue=("Monetary", "sum"),
        MedianRecency=("Recency", "median"),
        MedianFrequency=("Frequency", "median"),
        MedianMonetary=("Monetary", "median"),
    )
    summary["CustomerShare_%"] = summary["Customers"] / summary["Customers"].sum() * 100
    summary["RevenueShare_%"] = summary["Revenue"] / summary["Revenue"].sum() * 100
    return summary.sort_values("Revenue", ascending=False)
