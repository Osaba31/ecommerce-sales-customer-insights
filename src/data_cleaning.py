"""Load and clean the UCI Online Retail dataset.

Cleaning philosophy
-------------------
The raw file is never edited.  Every exclusion is counted and returned in a
report dictionary so the notebook/README can state exactly what was removed
and why.  The main analysis frame (`sales`) contains *valid product sales*:

* exact duplicate rows removed (keep first);
* cancellations removed (InvoiceNo starting with "C") -- they are analysed
  separately instead of being silently netted against sales;
* Quantity > 0 and UnitPrice > 0 (returns/adjustments/free lines excluded);
* non-product stock codes removed (postage, carriage, bank charges, Amazon
  fees, discounts, samples, manual adjustments, gift vouchers).

Rows with a missing CustomerID are KEPT for revenue/product/country analysis
(the sale still happened) and excluded only from customer-level analysis.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# Stock codes that are charges/adjustments, not sellable products.
NON_PRODUCT_CODES = {
    "POST",         # postage
    "DOT",          # dotcom postage
    "C2",           # carriage
    "M",            # manual adjustment
    "BANK CHARGES",
    "AMAZONFEE",
    "CRUK",         # commission
    "D",            # discount
    "S",            # samples
    "B",            # adjust bad debt
}


def load_data(path: str | Path) -> pd.DataFrame:
    """Read the raw Excel file, forcing ID columns to text.

    InvoiceNo/StockCode must stay strings: cancellations start with "C" and
    some stock codes contain letters, so numeric parsing would corrupt them.
    """
    df = pd.read_excel(path, dtype={"InvoiceNo": str, "StockCode": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Description"] = df["Description"].astype("string").str.strip()
    return df


def add_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with line revenue = Quantity x UnitPrice (GBP)."""
    out = df.copy()
    out["Revenue"] = out["Quantity"] * out["UnitPrice"]
    return out


def is_cancellation(df: pd.DataFrame) -> pd.Series:
    return df["InvoiceNo"].str.startswith("C", na=False)


def is_non_product(df: pd.DataFrame) -> pd.Series:
    code = df["StockCode"].str.upper()
    return code.isin(NON_PRODUCT_CODES) | df["StockCode"].str.startswith(
        "gift_", na=False
    )


def clean_sales_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Apply the documented cleaning steps; return (sales_df, report)."""
    report: dict = {"raw_rows": int(len(df))}

    deduped = df.drop_duplicates(keep="first").copy()
    report["exact_duplicates_removed"] = int(len(df) - len(deduped))

    cancelled = is_cancellation(deduped)
    report["cancellation_rows_removed"] = int(cancelled.sum())
    report["cancellation_invoices"] = int(deduped.loc[cancelled, "InvoiceNo"].nunique())
    work = deduped.loc[~cancelled].copy()

    bad_qty = work["Quantity"] <= 0
    report["non_positive_quantity_removed"] = int(bad_qty.sum())
    work = work.loc[~bad_qty].copy()

    bad_price = work["UnitPrice"] <= 0
    report["non_positive_price_removed"] = int(bad_price.sum())
    work = work.loc[~bad_price].copy()

    non_product = is_non_product(work)
    report["non_product_rows_removed"] = int(non_product.sum())
    report["non_product_revenue_removed_gbp"] = float(
        (work.loc[non_product, "Quantity"] * work.loc[non_product, "UnitPrice"]).sum()
    )
    work = work.loc[~non_product].copy()

    work = add_revenue(work)
    work["Month"] = work["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    report["clean_rows"] = int(len(work))
    report["clean_revenue_gbp"] = float(work["Revenue"].sum())
    report["rows_missing_customer_id"] = int(work["CustomerID"].isna().sum())
    return work, report
