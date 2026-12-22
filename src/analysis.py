"""End-to-end analysis pipeline.

Run from the project root:  python src/analysis.py
Outputs: data/processed/*.csv, data/processed/metrics.json, visuals/*.png
The notebook explains the same steps interactively; this script is the
reproducible, one-command version.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from data_cleaning import clean_sales_data, is_cancellation, is_non_product, load_data
from download_data import download
from rfm import build_rfm, score_rfm, segment_summary
import visualization as viz

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "Online Retail.xlsx"
PROCESSED = ROOT / "data" / "processed"
VISUALS = ROOT / "visuals"


def monthly_summary(sales: pd.DataFrame) -> pd.DataFrame:
    monthly = sales.groupby("Month").agg(
        Revenue=("Revenue", "sum"),
        Invoices=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
        Units=("Quantity", "sum"),
    ).reset_index()
    monthly["AvgInvoiceValue"] = monthly["Revenue"] / monthly["Invoices"]
    monthly["RevenueMoM_%"] = monthly["Revenue"].pct_change() * 100
    return monthly


def product_summary(sales: pd.DataFrame) -> pd.DataFrame:
    products = sales.groupby(["StockCode", "Description"], dropna=False).agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Invoices=("InvoiceNo", "nunique"),
        MedianUnitPrice=("UnitPrice", "median"),
    ).reset_index()
    products["RevenueShare_%"] = products["Revenue"] / products["Revenue"].sum() * 100
    return products.sort_values("Revenue", ascending=False)


def country_summary(sales: pd.DataFrame) -> pd.DataFrame:
    country = sales.groupby("Country").agg(
        Revenue=("Revenue", "sum"),
        Invoices=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
        Units=("Quantity", "sum"),
    ).reset_index()
    country["RevenueShare_%"] = country["Revenue"] / country["Revenue"].sum() * 100
    country["AvgInvoiceValue"] = country["Revenue"] / country["Invoices"]
    return country.sort_values("Revenue", ascending=False)


def customer_behaviour(sales: pd.DataFrame, rfm: pd.DataFrame) -> dict:
    invoices = sales.groupby("InvoiceNo").agg(
        Value=("Revenue", "sum"), Lines=("StockCode", "count"), Units=("Quantity", "sum")
    )
    identified_revenue = sales.loc[sales["CustomerID"].notna(), "Revenue"].sum()
    repeat = rfm[rfm["Frequency"] > 1]
    top_decile = rfm["Monetary"].nlargest(max(1, int(len(rfm) * 0.1))).sum()
    return {
        "identified_customers": int(len(rfm)),
        "revenue_with_customer_id_gbp": float(identified_revenue),
        "revenue_with_customer_id_share_%": float(identified_revenue / sales["Revenue"].sum() * 100),
        "one_time_customers": int((rfm["Frequency"] == 1).sum()),
        "one_time_customer_share_%": float((rfm["Frequency"] == 1).mean() * 100),
        "repeat_customer_revenue_share_%": float(repeat["Monetary"].sum() / rfm["Monetary"].sum() * 100),
        "top_10pct_customer_revenue_share_%": float(top_decile / rfm["Monetary"].sum() * 100),
        "median_invoices_per_customer": float(rfm["Frequency"].median()),
        "mean_invoices_per_customer": float(rfm["Frequency"].mean()),
        "median_customer_spend_gbp": float(rfm["Monetary"].median()),
        "mean_customer_spend_gbp": float(rfm["Monetary"].mean()),
        "median_invoice_value_gbp": float(invoices["Value"].median()),
        "mean_invoice_value_gbp": float(invoices["Value"].mean()),
        "median_lines_per_invoice": float(invoices["Lines"].median()),
        "median_units_per_invoice": float(invoices["Units"].median()),
    }


def main() -> None:
    download(RAW)
    raw = load_data(RAW)
    sales, report = clean_sales_data(raw)

    monthly = monthly_summary(sales)
    products = product_summary(sales)
    country = country_summary(sales)
    rfm = score_rfm(build_rfm(sales))
    segments = segment_summary(rfm)
    behaviour = customer_behaviour(sales, rfm)

    # Cancellation context (excluded from sales, reported honestly)
    deduped = raw.drop_duplicates()
    canc = deduped[is_cancellation(deduped)].copy()
    canc["Revenue"] = canc["Quantity"] * canc["UnitPrice"]
    canc_products = canc[~is_non_product(canc)]

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday = (
        sales.groupby(sales["InvoiceDate"].dt.day_name())
        .agg(Revenue=("Revenue", "sum"), Invoices=("InvoiceNo", "nunique"))
        .reindex(weekday_order)
    )
    hourly = sales.groupby(sales["InvoiceDate"].dt.hour).agg(
        Revenue=("Revenue", "sum"), Invoices=("InvoiceNo", "nunique")
    )

    metrics = {
        "cleaning_report": report,
        "raw": {
            "rows": int(len(raw)),
            "columns": list(raw.columns),
            "date_min": str(raw["InvoiceDate"].min()),
            "date_max": str(raw["InvoiceDate"].max()),
            "missing_customer_id": int(raw["CustomerID"].isna().sum()),
            "missing_customer_id_%": float(raw["CustomerID"].isna().mean() * 100),
            "missing_description": int(raw["Description"].isna().sum()),
            "countries": int(raw["Country"].nunique()),
        },
        "sales": {
            "revenue_gbp": float(sales["Revenue"].sum()),
            "invoices": int(sales["InvoiceNo"].nunique()),
            "customers_identified": int(sales["CustomerID"].nunique()),
            "products": int(sales["StockCode"].nunique()),
            "units_sold": int(sales["Quantity"].sum()),
            "peak_month": str(monthly.loc[monthly["Revenue"].idxmax(), "Month"].date()),
            "peak_month_revenue_gbp": float(monthly["Revenue"].max()),
            "top10_product_revenue_share_%": float(products.head(10)["Revenue"].sum() / products["Revenue"].sum() * 100),
            "top100_product_revenue_share_%": float(products.head(100)["Revenue"].sum() / products["Revenue"].sum() * 100),
            "uk_revenue_share_%": float(country.loc[country["Country"] == "United Kingdom", "RevenueShare_%"].iloc[0]),
            "non_uk_countries": int(len(country) - 1),
            "saturday_invoices": int(weekday.loc["Saturday", "Invoices"]) if pd.notna(weekday.loc["Saturday", "Invoices"]) else 0,
            "peak_hour": int(hourly["Invoices"].idxmax()),
        },
        "cancellations": {
            "lines": int(len(canc)),
            "invoices": int(canc["InvoiceNo"].nunique()),
            "product_cancellation_value_gbp": float(canc_products["Revenue"].sum()),
            "product_cancellation_vs_gross_sales_%": float(abs(canc_products["Revenue"].sum()) / sales["Revenue"].sum() * 100),
        },
        "customer_behaviour": behaviour,
        "rfm_segments": segments.reset_index().to_dict(orient="records"),
    }

    PROCESSED.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(PROCESSED / "monthly_summary.csv", index=False)
    products.to_csv(PROCESSED / "product_summary.csv", index=False)
    country.to_csv(PROCESSED / "country_summary.csv", index=False)
    rfm.to_csv(PROCESSED / "rfm_segments.csv", index=False)
    segments.to_csv(PROCESSED / "rfm_segment_summary.csv")
    weekday.to_csv(PROCESSED / "weekday_summary.csv")
    hourly.to_csv(PROCESSED / "hourly_summary.csv")
    (PROCESSED / "metrics.json").write_text(json.dumps(metrics, indent=2, default=str))

    invoice_values = sales.groupby("InvoiceNo")["Revenue"].sum()
    viz.monthly_revenue(monthly, VISUALS / "01_monthly_revenue_trend.png")
    viz.top_products(products.head(10), VISUALS / "02_top10_products_by_revenue.png")
    viz.country_revenue(country, VISUALS / "03_country_revenue_excluding_uk.png")
    viz.customer_segments(segments, VISUALS / "04_rfm_customer_segments.png")
    viz.invoice_distribution(invoice_values, VISUALS / "05_invoice_value_distribution.png")
    viz.product_performance(products, VISUALS / "06_product_performance.png")

    print(json.dumps(metrics, indent=2, default=str))
    print("\nTop 10 products:\n", products.head(10).to_string(index=False))
    print("\nSegments:\n", segments.round(1).to_string())


if __name__ == "__main__":
    main()
