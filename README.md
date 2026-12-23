# Zippto Night Owl

**Should Zippto keep midnight delivery and waive the ₹25 fee?**

Keep the fee and test whether Bengaluru can stay profitable with fewer overlapping shifts. Across four cities, night deliveries generated **₹14.29 lakh before overnight staffing**. Staffing cost ₹20.61 lakh, leaving a **₹6.32 lakh contribution loss**. Free delivery increased orders but reduced contribution per assigned customer.

[Explore the dashboard](https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/) · [Follow the notebook](notebooks/Night_Owl_Analysis.ipynb) · [Read the CFO memo](report.pdf) · [Review 12 answers and SQL](answers.csv)

## Why start in Bengaluru?

The network average hides two different decisions. Bengaluru could cover existing shifts with the ₹25 fee. Mumbai has much less room for error. Hyderabad and Gurugram would need large increases in paid demand to cover current staffing.

| City | ₹25 fee | Free delivery | ₹25 fee under stress |
|---|---:|---:|---:|
| Bengaluru | +₹31,296 | −₹72,322 | **+₹3,256** |
| Mumbai | +₹7,366 | −₹85,305 | −₹17,719 |
| Hyderabad | −₹1,01,111 | −₹1,62,281 | −₹1,15,893 |
| Gurugram | −₹1,10,362 | −₹1,58,599 | −₹1,24,561 |

These are four-week contribution scenarios after staffing. The stress case assumes 5% fewer paid orders and ₹3 more rider cost per remaining delivery. At unchanged cost per delivery, Bengaluru can absorb a 10.8% decline in projected paid orders before breaking even. Mumbai can absorb only 2.8%.

**Try it in the dashboard.** Open **Forecast → City stress test**. Set demand to −5% and extra rider cost to ₹3, then reset both to zero. Each city uses the same network assignment weights as the network total, with delivery location defined by store city. These estimates assume the recent customer mix persists. They do not establish how many orders a store closure would lose.

## What the analysis covers

Zippto tested overnight delivery in Bengaluru, Mumbai, Gurugram and Hyderabad. The source contains 16 weeks of transactions. The operating comparison covers the eight weeks from **28 September to 22 November 2026**. Night starts at midnight and ends just before 04:00 IST.

| Launch metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Refunded share of GMV | 2.72% | 1.81% |
| Contribution per order | −₹21.52 | +₹97.17 |

Night orders arrived on time more often, but smaller baskets and overnight staffing reduced contribution. At the observed mix, each store needs **47.2 orders per night** to cover costs. The network averaged **32.7**. A 44.18% increase would close that gap only if unit economics and staffing stayed constant.

## How the data flows

```mermaid
flowchart TD
    A[340,249 raw order rows] --> B[Keep one row per order ID]
    B --> C[Exclude tests and cancellations]
    C --> D[Link refunds and convert UTC to IST]
    S[Store directory] --> D
    D --> E[316,981 deliveries across 16 weeks]
    E --> F[173,726 deliveries since launch]
    K[Hourly rider rates and cost sheet] --> G[Contribution per order]
    H[16 stores x 56 nights] --> G
    F --> G
    F --> I[29,343 night deliveries]
    I --> J[Join orders to all assigned users]
    U[42,000 experiment assignments] --> J
    J --> L[Fee impact and uncertainty]
    I --> M[Weekly demand and backtests]
    G --> N[Dashboard and CFO decision]
    L --> N
    M --> N
```

## What changed when delivery was free?

| Outcome | ₹25 fee | Free | Difference and 95% interval |
|---|---:|---:|---|
| Assigned customers | 20,902 | 21,098 | All assigned users included |
| Night orders per user | 0.650 | 0.747 | +0.097 [0.067, 0.126] |
| Conversion | 21.18% | 21.53% | +0.35 percentage points [−0.43, 1.14] |
| Variable contribution per user | ₹40.30 | ₹27.82 | −₹12.48 [−14.16, −10.80] |

Orders per user rose **14.85%** across eight weeks. The estimated lift was near zero by week eight. The fee comparison excludes shared store costs because reallocating the same staffing expense across more orders can distort the difference between groups.

## What to do next

```mermaid
flowchart LR
    A[Week 1 • Match Bengaluru areas] --> B[Week 2 • Reduce overlapping shifts]
    B --> C[Week 3 • Track lost demand and rider cost]
    C --> D{Week 4 • Positive contribution and on-time target met?}
    D -->|Yes| E[Expand in comparable areas]
    D -->|No| F[Review staffing and restore coverage where needed]
```

Bengaluru was closest to break-even at a ₹1.77 loss per night order. Hyderabad had the largest loss per order at ₹52.14, while Gurugram had the largest total loss at ₹2,65,380. Track the local on-time baseline and confirm that staffing costs can actually be avoided before reducing coverage.

## Repository guide

| File | What to look for |
|---|---|
| [Notebook](notebooks/Night_Owl_Analysis.ipynb) | Executable cleaning steps, SQL, financial reconciliation, experiments and scenario analysis |
| [CFO report](report.pdf) | Seven pages covering the decision, data quality, economics, experiment, SQL and pilot |
| [Answer table](answers.csv) | Question, formatted result, SQLite query and raw result for verification |
| [Data build](build.py) and [report generator](report.py) | Source transformations, cost allocation and PDF generation |
| [Dashboard](app.py) and [question matching](questions.py) | Six interactive views, filters, downloads and supported plain-language queries |
| [Order extract](dashboard.csv.gz) and [economics](economics.csv) | Launch orders with numeric buyer IDs and city-hour summaries |
| [Experiment](experiment.csv) and [cohorts](cohorts.csv) | Assigned-user comparisons, weekly intervals and daytime demand |
| [Planning](planning.py) | Rolling forecast errors and paid versus free scenarios |
| [Independent checks](verify.py) and [app tests](test_dashboard.py) | Pandas reconciliation, interactive filters, simulator and question responses |

## Four-week outlook

The two baselines project **14,152 to 14,280 night orders** with unchanged coverage and the experimental fee mix. The previous-week baseline had a lower mean absolute error, 55 versus 89 orders, across just four one-week tests.

### One price for all 42,000 users

| Four-week scenario | Night orders | Contribution after store costs |
|---|---:|---:|
| ₹25 fee | 13,764 | −₹172,811 |
| Free delivery | 14,791 | −₹478,507 |

Run `python planning.py` to reproduce these estimates. Each scenario scales weeks 5–8 by the ratio of all users to assigned users in that arm. Both include ₹1,030,400 for 448 shifts. The waiver effect faded, and congestion could change at full rollout. Use these as planning assumptions.

At the trial mix, volume must rise **44.18%** to cover store costs at unchanged unit economics. See page 7 of the report for the four-week Bengaluru pilot and expansion criteria.

## Explore the dashboard

1. In **Overview**, select **Night** under Period. Compare cities, then drill down by hour. Repeat rate counts buyers with at least two orders in the selected group.
2. In **Unit economics**, keep Night selected and reduce rider costs by 10%. The loss falls to ₹15.72 per order at fixed volume. The simulator holds allocated store spend constant.
3. In **Fee experiment**, compare weekly differences and 95% intervals. This view always includes the full assigned cohort.
4. In **Customers**, compare purchase frequency. Night buyers and other users placed nearly identical numbers of daytime orders. This is an observational comparison.
5. In **Forecast**, compare two four-week scenarios. Carrying forward week eight gives 14,152 orders. The recent four-week average gives 14,280. Only four one-step backtests were available.
6. In **Ask the data**, try “Which city has the highest overall net GMV?” or “What is the night repeat rate in Mumbai?” A local rule-based parser calculates supported metrics without an external model. It defaults to night orders across all cities.

## How the numbers were built

[Read the executed notebook](notebooks/Night_Owl_Analysis.ipynb) for the calculations, SQL, figures and backtests. Use the following commands from the project root after installing the requirements. Select **Run All**. For the raw SQL path, put the original files in `data/` or set `NIGHT_OWL_DATA` to their directory. Without them, the notebook uses the launch extract and labels saved results.

```sh
python -m pip install jupyterlab
python -m jupyterlab notebooks/Night_Owl_Analysis.ipynb
```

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
