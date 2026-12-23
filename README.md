# Zippto Night Owl

**Can midnight delivery cover its costs, and would waiving the ₹25 fee help?**

## Summary

Keep the ₹25 fee and test fewer overlapping store shifts in Bengaluru. Free delivery increased night orders per assigned customer by **14.85%**, but reduced contribution before staffing by **₹12.48 per customer**.

[Explore the dashboard](https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/) · [Read the CFO report](reports/report.pdf) · [Follow the analysis](notebooks/Night_Owl_Analysis.ipynb) · [View all 12 SQL answers](reports/answers.csv)

![Night delivery lost ₹21.52 per order. Bengaluru had the smallest loss at ₹1.77.](assets/night-economics.png)

**Read the chart from left to right.** Shorter city bars mean smaller losses. The right panel compares actual orders with the volume needed to pay for a shift. Open the [live Streamlit dashboard](https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/) to change the filters without installing software.

## Business problem

Zippto launched delivery from midnight to 4 a.m. IST in Bengaluru, Mumbai, Hyderabad and Gurugram. Each open store cost ₹2,300 per night regardless of demand. Management needed to decide whether to keep overnight coverage, where to adjust staffing and whether extra orders could pay for free delivery.

## How the analysis works

```mermaid
flowchart TD
 A[340,249 transaction rows] --> B[Clean IDs, cities, timestamps and refunds]
 B --> C[316,981 deliveries over 16 weeks]
 C --> D[173,726 deliveries since launch]
 D --> E[29,343 night orders]
 D --> F[144,383 daytime orders]
 E --> G[Can overnight shifts pay for themselves?]
 H[896 store shifts] --> G
 E --> I[Does free delivery pay for itself?]
 J[42,000 assigned customers] --> I
 F --> K[Compare daytime and night service]
 E --> K
```

The three branches answer different questions. **Store shifts** determine whether delivery volume covers staffing. **Assigned customers** measure the effect of the fee waiver, including people who placed no orders. **Delivered orders** let us compare basket size, speed and contribution across periods.

<details>
<summary>Five analysis steps and validation checks</summary>


1. **Clean the transactions.** Remove 3,702 duplicate rows by order ID, exclude tests and cancellations, match refunds to sales and convert UTC timestamps to IST. This leaves 316,981 deliveries across 16 weeks.
2. **Compare day and night.** Use the eight weeks after launch to compare basket size, on-time delivery, refunds and repeat purchases by city and hour.
3. **Calculate contribution.** Apply the supplied 22% goods margin to sales after discounts, add delivery fees and subtract rider costs, packaging and each order’s share of overnight staffing. Account for all 896 scheduled shifts.
4. **Test the fee waiver.** Compare all 42,000 randomly assigned customers, including those who placed no orders. Measure the change in orders and contribution per customer before shared staffing costs.
5. **Test the recommendation.** Compare two demand forecasts against weeks 5–8, then vary demand and rider costs by city. Independently verify all 12 SQLite answers with pandas.

</details>

## What the data showed

Across four cities, Zippto delivered 29,343 night orders from 28 September to 22 November 2026. Each contributed ₹48.71 before overnight staffing. Staffing cost ₹70.23 per order, leaving a **₹6.32 lakh loss** over eight weeks.

| Launch metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Contribution per order | −₹21.52 | +₹97.17 |

At the observed mix of orders and fees, stores averaged **32.7 orders per night** and needed **47.2** to break even. The extra orders from free delivery did not cover the forgone fees. The estimated decline in contribution per assigned customer was ₹10.80 to ₹14.16 at 95% confidence.

## Did free delivery change customer behaviour?

![Weekly free-delivery effect with 95% intervals, falling from 29 extra orders per 1,000 customers to approximately zero](assets/fee-experiment.svg)

**How to read the chart.** Each dot compares the free and paid groups for one week. The vertical bars show 95% confidence intervals. The waiver generated about 29 extra orders per 1,000 assigned customers in week one. By week eight, the estimated difference was close to zero.

The top row summarizes all eight weeks. Repeat rate counts night buyers with at least two orders. The last two figures compare free delivery with paid delivery per assigned customer, before shared staffing costs.

## Recommended four-week pilot for Zippto’s operations team

**Keep the fee and run a four-week Bengaluru pilot.**

Bengaluru lost ₹1.77 per night order, the smallest loss among the four cities. In the dashboard, open **Forecast → City stress test**. With the ₹25 fee, 5% fewer orders and ₹3 extra rider cost per delivery, Bengaluru alone stays positive at a projected ₹3,256 over four weeks.

The scenario holds staffing constant. It cannot tell us how much demand would disappear if a store closed overnight. The pilot would measure that directly.

| Timing | Action |
|---|---|
| Week 1 | Match similar service areas and record paid orders, rider costs and on-time rates. |
| Weeks 2–3 | Reduce overlapping shifts in pilot areas only. Track lost orders, staffing savings and delivery times against comparison areas. |
| Week 4 | Expand only if contribution after staffing is positive and on-time delivery meets the local baseline. Restore coverage if service deteriorates. |

## Explore the dashboard

| Question | Open this view |
|---|---|
| Where are losses concentrated? | **Overview** → select Night and drill into a city by hour. |
| How would lower rider costs affect the result? | **Unit economics** → adjust the rider cost slider. |
| Did the waiver attract new buyers? | **Fee experiment** → compare conversion and the weekly intervals. |
| Do night buyers also shop more during the day? | **Customers** → compare daytime order frequency. |
| Which cities could withstand higher costs? | **Forecast** → change demand and rider costs. |
| Which city loses the most per night order? | **Ask the data** → enter this question. |

## Run locally

Use Python 3.13 from the repository root. The dashboard runs on the included [processed data](data/) without the original challenge files.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

<details>
<summary>Reproduce the analysis and run the tests</summary>

The [Python source](src/) contains the SQLite build, report generator, forecasting logic and dashboard question matching. The [tests](tests/) independently check the SQL answers and exercise all six dashboard pages.

Install JupyterLab to run the notebook. Without the original files it uses the processed extract and identifies saved SQL answers.

```sh
python -m pip install jupyterlab
python -m jupyterlab notebooks/Night_Owl_Analysis.ipynb
python -m src.planning
python -m tests.test_dashboard
```

For a full rebuild, place the original Zippto Night Owl v1.1 files directly in the ignored `raw/` directory. These commands regenerate the processed data and reports, then compare all 12 answers with independent pandas calculations.

```sh
python -m src.build raw
python -m tests.verify raw
```

</details>

## AI assistance

AI helped draft the SQL, dashboard and report. An early check missed 2,569 repeated order IDs because city labels or timestamp formats differed. Comparing normalized timestamps and verifying by order ID exposed the error. Page 2 of the report documents the correction.
