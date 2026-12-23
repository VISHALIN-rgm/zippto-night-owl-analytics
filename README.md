# Zippto Night Owl

**Should Zippto offer free delivery from midnight to 4 a.m.?**

Keep the ₹25 fee and test fewer overlapping store shifts in Bengaluru. Free delivery increased night orders per assigned customer by **14.85%**, but reduced contribution before staffing by **₹12.48 per customer**.

[Explore the dashboard](https://zippto-night-owl-analytics-bv7zgz5q97juzeitnkftmb.streamlit.app/) · [Read the CFO report](reports/report.pdf) · [Follow the analysis](notebooks/Night_Owl_Analysis.ipynb) · [View all 12 SQL answers](reports/answers.csv)

## Why night delivery lost money

Across four cities, Zippto delivered 29,343 night orders from 28 September to 22 November 2026. Each contributed ₹48.71 before overnight staffing. Staffing cost ₹70.23 per order, leaving a **₹6.32 lakh loss** over eight weeks.

| Launch metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Contribution per order | −₹21.52 | +₹97.17 |

## Why start in Bengaluru?

Bengaluru lost ₹1.77 per night order, the smallest loss among the four cities. In the dashboard, open **Forecast → City stress test**. With the ₹25 fee, 5% fewer orders and ₹3 extra rider cost per delivery, Bengaluru alone stays positive at a projected ₹3,256 over four weeks.

The scenario holds staffing constant. Before expanding, compare pilot areas with similar areas that keep their existing shifts. Check whether staffing savings outweigh lost orders and whether on-time delivery holds steady.

## How the analysis works

```mermaid
flowchart TD
    A[Raw transactions] --> B[Remove duplicate IDs and tests]
    B --> C[Match refunds and convert timestamps to IST]
    C --> D[316,981 deliveries over 16 weeks]
    D --> E[Eight launch weeks]
    E --> F[Store and rider costs]
    E --> G[Fee experiment]
    H[All 42,000 assigned customers] --> G
    E --> I[Demand forecasts]
    F --> J[Dashboard and CFO report]
    G --> J
    I --> J
```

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
