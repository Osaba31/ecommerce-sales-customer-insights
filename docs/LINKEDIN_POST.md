# LinkedIn post — DRAFT (do not publish without Osaba's approval)

## Suggested post text

📊 I analysed 541,909 real e-commerce transactions — and the most important
lesson was not a chart. It was learning which numbers *not* to trust.

As part of my MSc in Data Science at Arden University Berlin, I built a
complete portfolio project using the UCI Online Retail dataset: one year of
transactions from a UK-based online gift retailer (Dec 2010 – Dec 2011).

Using Python (Pandas, NumPy, Matplotlib, Seaborn) in a Jupyter Notebook, I
cleaned the data, explored sales trends, and segmented customers with RFM
analysis.

🔍 What the data showed:

• Seasonality is everything: revenue peaked in November (£1.45m), and
  Sep–Nov produced ~35% of annual revenue.
• Champions drive the business: 23.8% of identified customers generated
  65.3% of identified revenue.
• Repeat customers produced 92.8% of identified revenue — retention beats
  acquisition here.
• The UK was 85.1% of revenue. Germany had a broader customer base
  (94 customers) than the Netherlands (9), making it the safer growth market.
• The #2 "best-selling" product earned £168k from a single invoice — a
  reminder that revenue rankings without context can mislead.

🧪 Coming from a Software QA background, I treated the dataset like a system
under test: 24.9% of rows were missing a CustomerID, there were 5,268 exact
duplicates, and cancellations totalled £476k. Documenting those issues —
instead of hiding them — made every conclusion more honest.

The full project (executed notebook, reusable Python scripts, charts and a
learning guide) is on my GitHub: [add repository link after publishing]

Next, I want to extend this with cohort retention and market-basket analysis.

#DataScience #Python #Pandas #DataAnalysis #CustomerAnalytics #RFM
#MachineLearning #Berlin #WomenInTech #LearningInPublic

## Before posting — checklist

- [ ] Publish the GitHub repository first, then paste its link into the post.
- [ ] Read the post aloud; adjust anything that does not sound like you.
- [ ] Confirm every number against the README (they match the executed
      notebook as of this draft).
- [ ] Attach the screenshots below in order; add alt text.

## Screenshots to attach (in this order)

1. **`visuals/01_monthly_revenue_trend.png`** — the seasonality story; the
   partial-December caveat is already annotated on the chart.
   Alt text: "Line chart of monthly revenue rising to a November 2011 peak
   of £1.45 million, with December 2011 marked as a partial month."
2. **`visuals/04_rfm_customer_segments.png`** — customer share vs revenue
   share per segment; supports the Champions insight.
   Alt text: "Bar chart showing Champions are 23.8% of customers but 65.3%
   of identified-customer revenue."
3. **`visuals/02_top10_products_by_revenue.png`** — includes the orange
   single-invoice outlier; supports the "numbers not to trust" hook.
   Alt text: "Top 10 products by revenue, with Paper Craft highlighted as
   revenue from a single invoice."
4. Optional 4th: a screenshot of the notebook's cleaning table or the GitHub
   README header, to show the reproducible project structure.

Tip: LinkedIn crops images in the feed — these charts are 2000×1120-ish with
large titles, so the key message survives cropping. Post on a weekday
morning (Berlin time) and reply to comments with one extra detail each
(e.g. the Germany vs Netherlands customer-base point).
