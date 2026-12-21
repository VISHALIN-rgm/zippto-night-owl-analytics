# Zippto Night Owl

Read report.pdf for the CFO memo, reconciliation, economics, randomized trial and twelve answers. The source is Zippto v1.1. No raw files are included.

## Reproduce

From this directory run `python build.py PATH_TO_EXTRACTED_DATA` with Python 3.11+ and the original CSV and JSON files in that directory. SQLite runs in memory. build.py contains the transformation SQL, numbered queries and user-level tests. report.py builds the six-page report. answers.csv gives the same SQL against the in-memory tables. economics.csv gives the hourly city bridge. The flat forecast and memo are written for this snapshot.

## Explore

The six-page dashboard runs in Streamlit. The HTML file is a limited overview only. Open preview.html in recent Chrome or Edge for the self-contained snapshot. For Streamlit run `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`. To deploy, use app.py as the entry point with requirements.txt and dashboard.csv.gz at repository root. The compressed extract uses surrogate buyer numbers for repeat calculations. Both dashboard formats contain order-level metrics. Check redistribution rights before sharing.

## Submission draft

The dashboard compares night and day demand, service and contribution across four cities.  
Python and SQLite reconcile timestamps, refunds and store costs and measure the waiver across 42,000 assigned users.  
Next, test paid delivery with fewer overlapping stores and track service quality and incremental contribution.

Review the AI-assisted work and contest eligibility before certifying. Publish only authorized files, use genuine commits and verify the report and deployed app in a signed-out window.

## Independent checks

Use Python 3.13 with the pinned dependencies. From this directory run `python verify.py PATH_TO_EXTRACTED_DATA` for a pandas cross-check of all 12 SQLite answers using the last duplicate instead of the first. Run `python test_dashboard.py` for the local Streamlit smoke test. These tests do not verify a public deployment.

## Dashboard walkthrough

Run from the extracted project directory with Python 3.13.

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

1. Select Night on Overview and compare total losses with losses per order. Gurugram loses the most in total. Hyderabad loses the most per order.
2. Keep Night selected in Unit economics. Reduce rider costs by 10%. The loss shrinks to INR 15.72 per order at constant volume.
3. Compare experiment confidence intervals and the weekly decline. This page includes all assigned users regardless of order filters.
4. Explore customer segments. The daytime comparison uses the complete cohort.
5. Compare the four-week average with the previous-week forecast. The previous week wins on one-step error in the four available trials.
6. Ask the data uses local rules and calculations. Try the suggested questions or ask for one metric in one city. It defaults to nights. Check the scope shown with the result. There is no LLM or external API.

The public app needs app.py, questions.py, requirements.txt, dashboard.csv.gz, experiment.csv, cohorts.csv, answers.csv and report.pdf together. The report, headline text and forecast dates describe the original launch snapshot.
