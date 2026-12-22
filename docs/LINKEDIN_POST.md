# LinkedIn post — FINAL, ready for Osaba's approval to post

(Published and verified 22 Dec 2026; every statistic below re-verified
against the executed notebook and `data/processed/metrics.json`. The post
contains exactly one direct repository URL.)

## Post text (copy-paste ready)

📊 I analysed 541,909 transaction records — and one of the most valuable lessons was learning which numbers need context before they can be trusted.

As part of my MSc in Data Science at Arden University Berlin, I completed a portfolio project using the UCI Online Retail dataset, which contains one year of transactions from a UK-based online gift retailer (December 2010 – December 2011).

Using Python (Pandas, NumPy, Matplotlib and Seaborn) in a Jupyter Notebook, I cleaned and explored the data, analysed sales patterns, and segmented customers using RFM analysis.

🔍 Key findings from the data:

• Revenue was strongly seasonal: it peaked in November 2011 at £1.45m, and September–November contributed approximately 35% of total revenue for the period analysed.
• In the RFM segmentation, "Champions" represented 23.8% of identified customers and generated 65.3% of identified-customer revenue.
• Repeat customers contributed 92.8% of identified revenue, highlighting the importance of customer retention for this business.
• The United Kingdom accounted for 85.1% of revenue. Germany showed a broader identified customer base (94 customers) than the Netherlands (9), highlighting an opportunity for further market analysis.
• The second-highest product by revenue generated £168k from a single invoice — a useful reminder that revenue rankings need context before they are used for business decisions.

🧪 With my previous experience as a Software QA Engineer, I approached the dataset with a strong focus on data quality. I found that 24.9% of rows were missing a CustomerID. I also identified 5,268 exact duplicate rows and cancellation invoice lines representing approximately £475.9k in recorded transaction value. Documenting these issues, rather than hiding them, helped me produce more reliable and transparent conclusions.

The complete project, including the executed notebook, reusable Python scripts, charts and learning guide, is available on GitHub:
https://github.com/Osaba31/ecommerce-sales-customer-insights

As a next step, I would like to extend the project with cohort retention and market-basket analysis. I would welcome feedback from data professionals and anyone working in customer analytics.

#DataScience #Python #Pandas #DataAnalysis #CustomerAnalytics #RFMAnalysis #Berlin #LearningInPublic

## Statistic verification (against the executed notebook)

| Claim in post | Verified value | Source |
|---|---|---|
| Transactions analysed | 541,909 invoice lines | Raw UCI file shape, notebook §2 |
| November 2011 peak | £1,452,116 (≈ £1.45m) | Monthly summary, notebook §6 |
| Sep–Nov share | 35.0% of £10,247,219 valid revenue | Monthly summary, notebook §6 |
| Champions | 23.8% of identified customers, 65.3% of identified revenue | RFM segment summary, notebook §10 |
| Repeat customers | 92.8% of identified revenue | Customer behaviour, notebook §9 |
| UK share | 85.1% of revenue | Country summary, notebook §8 |
| Germany / Netherlands customers | 94 / 9 identified customers | Country summary, notebook §8 |
| #2 product | Paper Craft, Little Birdie — £168,470 from 1 invoice | Product summary, notebook §7/§11 |
| Missing CustomerID | 24.9% of raw rows (135,080) | Data-quality audit, notebook §3 |
| Exact duplicates | 5,268 rows | Data-quality audit, notebook §3 |
| Product cancellations | £475,901 (≈ £476k), 4.6% of gross valid sales | Notebook §11 |

Note on denominators: customer percentages refer to *identified* customers
(rows with a CustomerID), which cover 85.3% of valid revenue. The post says
"identified" wherever this matters.

## Images to attach (recommended order)

All three charts are suitable for LinkedIn: large bold titles, value labels,
GBP formatting, a source footnote, and caveats annotated on the chart itself
so they survive feed cropping and resharing.

1. **`visuals/01_monthly_revenue_trend.png`** — opens with the seasonality
   story; the partial-December caveat is annotated on the chart.
   Alt text: "Line chart of monthly revenue from December 2010 to December
   2011, rising to a peak of £1.45 million in November 2011. December 2011
   is marked as a partial month with only nine days of data."
2. **`visuals/04_rfm_customer_segments.png`** — supports the Champions and
   retention findings.
   Alt text: "Bar chart comparing each RFM customer segment's share of
   customers with its share of identified-customer revenue. Champions are
   23.8% of customers but generate 65.3% of identified revenue, while
   Hibernating customers are 30.7% of customers and 7.7% of revenue."
3. **`visuals/02_top10_products_by_revenue.png`** — supports the
   "numbers need context" message; the single-invoice product is
   highlighted in orange.
   Alt text: "Horizontal bar chart of the top 10 products by revenue.
   Regency Cakestand 3 Tier leads with £174,157 across 1,988 invoices,
   while Paper Craft, Little Birdie is second with £168,470 from a single
   invoice and is highlighted in orange."

## Before posting — checklist

- [x] GitHub repository published; clickable URL inserted and verified live.
- [x] Every statistic verified against the executed notebook (table above).
- [x] Hashtags limited to 8 relevant tags.
- [ ] Read the post aloud; adjust anything that does not sound like you.
- [ ] Attach the three images in the order above; add the alt text.
- [ ] Post on a weekday morning (Berlin time); reply to comments with one
      extra detail each (e.g. Germany vs Netherlands customer base).
