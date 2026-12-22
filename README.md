# E-Commerce Sales Data Analysis and Customer Insights

A complete, reproducible data analysis of one year of real transactions from a UK-based online gift retailer — seasonality, product and country performance, customer behaviour, and RFM customer segmentation, with every cleaning decision documented and every headline number stress-tested.

**Author:** Osaba · MSc Data Science student, Arden University Berlin · Background in Software Quality Assurance Engineering · [GitHub](https://github.com/Osaba31)

![Monthly revenue trend](visuals/01_monthly_revenue_trend.png)

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **Autumn is the season.** Revenue climbs Sep (£1.03m) → Oct (£1.10m) → Nov (£1.45m peak); Sep–Nov ≈ **35% of annual revenue**. December 2011 is only 9 days of data, so its "drop" is an artefact. | `visuals/01_monthly_revenue_trend.png` |
| 2 | **Champions drive the business.** 23.8% of identified customers generate **65.3% of identified revenue**; the top 10% of customers generate 61.4%. | `visuals/04_rfm_customer_segments.png` |
| 3 | **Repeat buying is everything.** 34.7% of identified customers bought once, but repeat customers produce **92.8% of identified revenue**. | Notebook §9 |
| 4 | **The UK dominates; export quality varies.** UK = **85.1%** of revenue. Netherlands (£284k) rests on 9 identified customers and EIRE (£271k) on 3, while Germany (£205k, 94 customers) and France (£184k, 87) have broader, safer bases. | `visuals/03_country_revenue_excluding_uk.png` |
| 5 | **Product revenue is diversified — with one mirage.** Top 10 products = 9.4% of revenue. Regency Cakestand 3 Tier (£174k, 1,988 invoices) is the proven best seller; "Paper Craft, Little Birdie" ranks #2 from a **single £168k invoice**. | `visuals/02_top10_products_by_revenue.png` |
| 6 | **Typical ≠ average.** Median invoice £302 vs mean £518; median basket 15 lines / 152 units — a wholesale operation. There are zero Saturday invoices; ordering peaks at midday. | `visuals/05_invoice_value_distribution.png` |
| 7 | **Data quality is a business issue.** 24.9% of raw rows lack a CustomerID (identified rows cover 85.3% of revenue), and product cancellations total **−£475,901 (4.6% of gross valid sales)**. | Notebook §3, §11 |

![RFM customer segments](visuals/04_rfm_customer_segments.png)

## Objectives

1. Quantify when revenue is earned (monthly seasonality) without being fooled by partial months.
2. Identify best-selling products by revenue *and* by breadth of demand (invoice penetration), and measure revenue concentration.
3. Compare country markets by revenue, customer base and average invoice value.
4. Describe customer purchasing behaviour: repeat rate, spend concentration, ordering patterns.
5. Segment identified customers with RFM and turn segments into concrete actions.
6. Document data-quality problems (missing IDs, duplicates, cancellations, outliers) and their impact on every conclusion.

## Dataset

- **Source:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [doi:10.24432/C5BW33](https://doi.org/10.24432/C5BW33) — licence **CC BY 4.0**.
- **Coverage:** all transactions of a UK-based, non-store online retailer selling unique all-occasion gifts, **1 Dec 2010 – 9 Dec 2011**. Many customers are wholesalers.
- **Size:** 541,909 invoice lines × 8 columns (`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice` in GBP, `CustomerID`, `Country`).
- **Grain:** one row = one **invoice line** (a product within an invoice), not one order.
- The raw file is **not** committed to this repository; it is downloaded from UCI by the notebook / `src/download_data.py` (see `data/README.md`).

## Methodology

**Cleaning (each step counted, raw data never edited)** — "valid product sales" means:

| Step | Rows removed |
|---|---:|
| Raw rows | 541,909 |
| Exact duplicates | −5,268 |
| Cancellations (`InvoiceNo` starts with `C`; analysed separately) | −9,251 |
| `Quantity ≤ 0` | −1,336 |
| `UnitPrice ≤ 0` | −1,176 |
| Non-product codes (postage, carriage, fees, discounts, manual adjustments, gift vouchers) | −2,338 |
| **Clean analysis rows** | **522,540** |

Rows with missing `CustomerID` are kept for revenue/product/country analysis and excluded only from customer-level analysis. Line revenue = `Quantity × UnitPrice`. Result: **£10,247,219** valid product revenue, 19,773 invoices, 4,334 identified customers, 3,908 stock codes, 5,561,387 units.

**RFM scoring:** Recency (days since last purchase at the 10 Dec 2011 snapshot), Frequency (invoice count) and Monetary (total spend) are scored 1–5 from quintile **cut-points** (`numpy.searchsorted`), so tied values always share a score. This avoids the classic `pd.qcut` failure on Frequency, where 34.7% of customers bought exactly once. Segments (Champions, Loyal, Potential Loyalists, New, Promising, At Risk, Can't Lose Them, Hibernating) are assigned from R/F/M scores with documented rules in `src/rfm.py`.

**Sensitivity:** the two largest invoice lines (£168k + £77k = 2.4% of annual revenue) are kept — there is no evidence they are errors — but flagged wherever they affect a ranking.

## Visualizations

| Chart | What it shows |
|---|---|
| `01_monthly_revenue_trend.png` | Monthly revenue with the November peak and the partial-December caveat annotated on-chart |
| `02_top10_products_by_revenue.png` | Top 10 products; the single-invoice outlier is coloured and labelled |
| `03_country_revenue_excluding_uk.png` | Export markets (UK excluded so they are visible; UK total stated on-chart) |
| `04_rfm_customer_segments.png` | Customer share vs revenue share per RFM segment |
| `05_invoice_value_distribution.png` | Invoice-value histogram: median £302 vs mean £518 (right skew) |
| `06_product_performance.png` | Units vs revenue per product on log–log scales |

![Top 10 products by revenue](visuals/02_top10_products_by_revenue.png)

## Technologies

Python 3.12 · Pandas · NumPy · Matplotlib · Seaborn · Jupyter Notebook · openpyxl

## Project structure

```text
ecommerce-sales-customer-insights/
├── data/
│   ├── README.md                  # dataset source + download instructions
│   ├── raw/                       # downloaded UCI file (git-ignored)
│   └── processed/                 # generated summary tables + metrics.json
├── notebooks/
│   └── 01_ecommerce_sales_analysis.ipynb   # executed, fully explained analysis
├── src/
│   ├── download_data.py           # fetch the dataset from UCI
│   ├── data_cleaning.py           # load + documented cleaning rules
│   ├── rfm.py                     # RFM build, scoring, segments
│   ├── visualization.py           # reusable chart functions
│   └── analysis.py                # one-command pipeline -> tables + charts
├── visuals/                       # exported charts (PNG, 200 dpi)
├── docs/
│   ├── LEARNING_GUIDE.md          # concepts, function glossary, answer key
│   ├── LINKEDIN_POST.md           # ready-to-review post draft + screenshot plan
│   └── PORTFOLIO_SUMMARY.md       # short portfolio/CV summary
├── README.md
└── requirements.txt
```

## Installation and how to run

```bash
git clone https://github.com/Osaba31/ecommerce-sales-customer-insights.git
cd ecommerce-sales-customer-insights
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Option A — notebook (recommended):**

```bash
jupyter notebook notebooks/01_ecommerce_sales_analysis.ipynb
```

Run all cells top to bottom. The first code cell downloads the dataset from UCI into `data/raw/` if it is missing, and charts are saved to `visuals/`.

**Option B — one-command pipeline:**

```bash
python src/analysis.py
```

This regenerates every table in `data/processed/` and every chart in `visuals/`, and prints the full metrics JSON.

## Limitations

- One retailer, one year (Dec 2010–Dec 2011), largely wholesale: do not generalise to today's consumer e-commerce.
- No cost/margin/marketing data — these are revenue insights, not profit insights.
- December 2011 is partial (9 days) and 2010 is a single month: no valid year-on-year growth claim.
- Customer/RFM results cover identified customers only (85.3% of valid revenue).
- RFM is a snapshot taken just after the seasonal peak; segments drift over time and describe behaviour without proving causation.

## Future work

Cohort retention analysis · market-basket (cross-sell) analysis · revenue forecasting with a proper train/test split · churn-risk modelling for high-value segments · an interactive dashboard over `data/processed/`.

## Licence and attribution

Code and analysis: free to reuse with attribution. Dataset: Chen, D. (2015), *Online Retail*, UCI Machine Learning Repository, DOI 10.24432/C5BW33, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
