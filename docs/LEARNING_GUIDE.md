# Learning Guide — E-Commerce Sales Analysis

How to use this: work through the notebook section by section. For each step,
read *what* the code does, *why* the technique is used, and the *key
functions*. Try the "Check your understanding" questions in the notebook
before reading the answer key at the end of this guide. Your QA background is
an advantage here: treat every dataset like a system under test — inspect it,
find its defects, document them, and never trust a headline number you have
not verified.

---

## Step-by-step concepts

### 1. Setup and paths
- **What:** imports, plot style, project paths, dataset download.
- **Why:** `pathlib.Path` avoids Windows/macOS path bugs; downloading in code
  makes the project reproducible on any machine.
- **Key functions:** `Path.cwd()`, `Path.exists()`, `urllib.request.urlopen`,
  `zipfile.ZipFile.extract`.

### 2. Loading and inspection
- **What:** `pd.read_excel(...)`, shape, dtypes, unique counts.
- **Why:** you must know the **grain** of the data (one row = one invoice
  *line*) before aggregating. IDs (`InvoiceNo`, `StockCode`) are forced to
  `str` because cancellations start with `C` and codes contain letters —
  numeric parsing would corrupt them.
- **Key functions:** `read_excel(dtype=...)`, `.shape`, `.dtypes`, `.head()`,
  `.nunique()`, `pd.to_datetime`.

### 3. Data-quality audit
- **What:** missing values, duplicates, cancellations, non-positive
  quantity/price, extreme lines.
- **Why:** cleaning rules must be *justified by counts*, not habits. A 24.9%
  missing rate for `CustomerID` means "drop missing rows" would delete a
  quarter of the business.
- **Key functions:** `.isna().sum()`, `.duplicated()`, `.str.startswith()`,
  boolean masks (`&`, `|`, `~`), `.nlargest()`.
- **Statistics:** missingness rate; an outlier is not automatically an
  error — in wholesale data, a £168k single-line order can be real. Flag it,
  test sensitivity, delete only with evidence.

### 4. Cleaning with a paper trail
- **What:** sequential, counted exclusions producing "valid product sales".
- **Why:** revenue must mean one thing consistently. Postage/fees/discounts
  are accounting lines, not product sales. Cancellations are analysed
  separately rather than silently netted.
- **Key functions:** `.drop_duplicates()`, `.isin()`, `.str.upper()`,
  `.copy()`, derived column `Revenue = Quantity * UnitPrice`,
  `.dt.to_period("M")` for calendar months.

### 5. Descriptive statistics and skew
- **What:** `.describe()` on quantity/price/line revenue; invoice-value
  median vs mean.
- **Why:** right-skewed data (long wholesale tail) makes the mean describe
  nobody. Median invoice £302 vs mean £518.
- **Statistics:** median vs mean under skew; percentiles (p90, p99);
  interquartile range is more robust than standard deviation when outliers
  dominate.

### 6. Time aggregation and seasonality
- **What:** monthly revenue/invoices/customers; month-on-month change.
- **Why:** planning stock/staffing around the Sep–Nov peak.
- **Key functions:** `.groupby("Month").agg(...)` with named aggregations,
  `.pct_change()`.
- **Trap:** partial periods. Dec 2011 has 9 days; 2010 has one month. Any
  "growth" claim across those boundaries is invalid — always check period
  completeness before comparing.

### 7. Product ranking and concentration
- **What:** revenue, units, invoice penetration per product; top-10/top-100
  revenue share.
- **Why:** revenue alone crowns one-off wholesale orders. Penetration
  (in how many invoices?) separates proven demand from mirages.
- **Statistics:** Pareto/long-tail concentration; share-of-total.

### 8. Country analysis
- **What:** revenue + customers + invoices + average invoice value by country.
- **Why:** identical revenue can hide opposite risk (3 customers vs 94).
  Always pair a money metric with a base-size metric.

### 9. Customer behaviour
- **What:** repeat rate, top-decile concentration, weekday/hour patterns.
- **Key functions:** `.groupby("CustomerID")`, `.dt.day_name()`, `.dt.hour`,
  `.mean()` on a boolean series = proportion.
- **Caveat:** state your denominator. Customer results cover identified
  customers = 85.3% of valid revenue.

### 10. RFM segmentation
- **What:** Recency/Frequency/Monetary per customer, 1–5 scores, named
  segments, segment playbook.
- **Why:** actionable customer groups without machine learning.
- **Key functions:** `.groupby().agg()` with a lambda, `np.quantile`,
  `np.searchsorted`, `.apply(assign_segment, axis=1)`.
- **Statistics — ties:** `pd.qcut(Frequency, 5)` fails/misleads when 34.7%
  of values are identical (Frequency = 1). Scoring from quintile
  *cut-points* guarantees equal values get equal scores.
- **Limitation:** RFM is a snapshot (here, just after the seasonal peak);
  segments drift and describe behaviour without proving causation.

### 11. Distributions, log scales, sensitivity
- **What:** invoice-value histogram; units-vs-revenue log–log scatter;
  cancellation total; revenue with/without the two largest lines.
- **Statistics:** histograms show shape (skew, spikes); log scales compare
  orders of magnitude (equal distance = equal ratio); sensitivity analysis
  asks "does my conclusion survive removing the extreme points?"

### 12. Communicating insights
- Every insight follows: **finding → evidence (number) → why it matters →
  decision**. If a chart could be screenshotted out of context, put the
  caveat *on the chart* (e.g. "Dec 11: only 9 days").

---

## Answer key (notebook "Check your understanding")

**§2** Rows are invoice lines; one invoice has many lines (median 15).
Order count = `InvoiceNo.nunique()`.

**§3** Dropping missing-`CustomerID` rows would lose ~14.7% of valid revenue
(identified rows cover 85.3%), and 24.9% of raw rows — a biased revenue total.

**§5** £350 is *above* the median invoice (£302). The mean (£518) is inflated
by the wholesale tail, so "below average" does not mean "unusually small".

**§6/§7** Reorder the Regency Cakestand: £174k across 1,988 invoices is
repeatable demand. Paper Craft's £168k came from one invoice; you would want
repeat orders, the customer context, and margin data before reordering.

**§8** Netherlands revenue (£284k) depends on 9 identified customers
(avg invoice £3,053); losing one wholesaler could remove a large share.
Germany (£205k, 94 customers, 443 invoices) is diversified.

**§9** Retention first: repeat customers produce 92.8% of identified revenue.
Test a second-purchase incentive for New/Potential Loyalists and measure
conversion to a second invoice against a control group.

**§10** `qcut` needs distinct quintile edges; with 34.7% of customers at
Frequency = 1 the edges collide (error or arbitrary splits). Cut-point
scoring with `searchsorted` guarantees identical Frequency → identical score.

**Final check**
1. Cancellations start with `C` and stock codes contain letters; numeric
   parsing would corrupt IDs.
2. Invoices = `InvoiceNo.nunique()`; invoice value = groupby InvoiceNo sum
   of Revenue; lines per invoice = groupby size.
3. Median when data is right-skewed: median invoice £302 vs mean £518.
4. Dec 2011 contains only 9 days (and one £168k line); state both facts.
5. Germany: £205k from 94 customers vs Netherlands £284k from 9.
6. See §10 answer above.
7. "Identified-customer revenue" — RFM excludes missing-CustomerID rows,
   which are 14.7% of valid revenue.
8. Example: profitability (needs cost/margin data), or year-on-year growth
   (needs complete years), or campaign causality (needs an experiment).

---

## Practice exercises (do these yourself, then compare)

1. **Germany deep-dive:** monthly revenue and top 5 products for Germany only.
   *Hint:* filter `sales[sales["Country"] == "Germany"]`, reuse §6–§7 code.
2. **Penetration ranking:** rank products by number of invoices instead of
   revenue. Which products enter/leave the top 10, and what does that teach?
3. **Snapshot sensitivity:** rebuild RFM with a 1 Sep 2011 snapshot (use only
   data before that date). How do Champions/Hibernating sizes change? Why?
4. **Cancellation profile:** cancellation value by country and by month.
   Is the 4.6% rate stable, or concentrated?
5. **Basket analysis starter:** for the Regency Cakestand, find the 10
   products most often on the same invoice. *Hint:* invoices containing the
   stock code → all lines on those invoices → count other descriptions.
6. **QA-style validation:** write three assertions that must always hold
   (e.g. clean revenue + removed revenue reconciles; segment customer counts
   sum to 4,334; monthly revenue sums to total revenue) and run them.

## Glossary

- **Grain:** what one row represents.
- **Skew:** asymmetry of a distribution; right skew = long high-value tail.
- **Percentile:** value below which a given % of observations fall.
- **Penetration:** share/count of invoices containing a product.
- **Concentration:** share of a total held by the top X% (customers/products).
- **RFM:** Recency, Frequency, Monetary customer scoring.
- **Snapshot date:** the "today" against which Recency is measured.
- **Sensitivity analysis:** re-checking conclusions after removing/altering
  extreme observations.
