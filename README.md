# Zippto Night Owl

**Should Zippto keep midnight delivery and waive the delivery fee?**

[Open the live dashboard](https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/) · [Read the CFO memo and report](report.pdf) · [Review all 12 answers and SQL](answers.csv)

## Recommendation

Keep the ₹25 delivery fee and test a smaller overnight network. Start in Bengaluru, where each night order lost ₹1.77. Measure customer wait times and lost demand before reducing coverage elsewhere.

From 28 September through 22 November 2026, the night service lost **₹6,31,513 in contribution** across 29,343 deliveries. Each order earned ₹48.71 before overnight store costs. At the observed volume, those costs added ₹70.23 per order.

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average basket | ₹475.08 | ₹575.30 |
| Contribution per order | −₹21.52 | ₹97.17 |
| On time | 80.31% | 66.58% |
| Refunded share of GMV | 2.72% | 1.81% |

**Hyderabad** lost the most per night order (₹52.14). **Gurugram** had the largest total night loss (₹2,65,380).

## Did free delivery work?

Across all 42,000 assigned customers, including those with no orders, the waiver increased night orders per user from 0.650 to 0.747 **(+14.85%)**. Variable contribution fell by **₹12.48 per user**. The 95% interval for the change was −₹14.16 to −₹10.80. The order lift faded by week eight. Conversion and basket size showed no clear change.

[Experiment estimates and intervals](experiment.csv) · [City and hourly economics](economics.csv) · [Daytime order comparison](cohorts.csv)

## Explore the dashboard

1. In **Overview**, select **Night** under Period. Compare cities, then drill down by hour. Repeat rate counts buyers with at least two orders in the selected group.
2. In **Unit economics**, keep Night selected and reduce rider costs by 10%. The loss falls to ₹15.72 per order at fixed volume. The simulator holds allocated store spend constant.
3. In **Fee experiment**, compare weekly differences and 95% intervals. This view always includes the full assigned cohort.
4. In **Customers**, compare purchase frequency. Night buyers and other users placed nearly identical numbers of daytime orders. This is an observational comparison.
5. In **Forecast**, compare two four-week scenarios. Carrying forward week eight gives 14,152 orders. The recent four-week average gives 14,280. Only four one-step backtests were available.
6. In **Ask the data**, try “Which city has the highest overall net GMV?” or “What is the night repeat rate in Mumbai?” A local rule-based parser calculates supported metrics without an external model. It defaults to night orders across all cities.

## How the numbers were built

The source is the Zippto Night Owl v1.1 dataset. The full 16 weeks contain 316,981 delivered orders after cleaning. The dashboard covers the eight weeks since launch. Night means midnight up to 04:00 IST, excluding 04:00.

- Convert UTC timestamps to IST, resolve city names from stores and keep one row per order ID. Remove tests and cancellations.
- Match each negative refund to its original sale. Subtract refunds for net GMV. Use the supplied cost-sheet formula for contribution.
- Calculate revenue as 22% × (GMV − discount) + delivery fees. Deduct hourly rider cost, ₹7 packaging and ₹2,300 per enabled store-night. All 896 scheduled shifts had orders.
- Allocate each shift across its orders before applying dashboard filters. For the fee decision, compare contribution before shared store costs.

## Run locally

Use Python 3.13. Run these commands from the repository root in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app uses the included compressed order extract and summary files. No API key or original ZIP is needed. [Download the offline preview](preview.html) for a limited overview.

## Reproduce and verify

Extract the original v1.1 ZIP outside the repository. Replace the example path with the directory containing orders.csv. The build regenerates the CSVs, dashboard extract and PDF in the current directory.

```sh
python build.py "path/to/extracted-data"
python verify.py "path/to/extracted-data"
python test_dashboard.py
```

[build.py](build.py) runs the SQLite queries and experiment calculations. [report.py](report.py) renders the PDF. The memo and dashboard headlines describe this specific snapshot. Review them before reusing the code with other data.

[verify.py](verify.py) independently recalculates all 12 answers in pandas using the last duplicate instead of the first. [test_dashboard.py](test_dashboard.py) checks the six pages, filters, simulator and question responses.

## AI assistance

AI helped draft the SQL, dashboard and report. An initial whole-row deduplication missed 2,569 repeated IDs with different city labels or timestamp formats. Comparing normalized timestamps and checking the answers independently exposed and corrected that error. See page 2 of the report for the audit trail.
