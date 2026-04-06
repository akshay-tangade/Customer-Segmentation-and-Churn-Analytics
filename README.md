# Customer Segmentation and Churn Pattern Analytics in European Banking

This project came out of a need to understand not just how many customers are leaving a bank, but who exactly is leaving, from where, and what their financial profile looks like. The dataset covers 10,000 customers across France, Germany, and Spain, and the goal was to build something that could actually be handed to a decision-maker and used — not just a notebook with a few charts.

The work was done under the guidance of the European Central Bank.

---

## What this project does

At its core, this is a customer churn analysis. But rather than stopping at an overall churn rate, the project slices the data across five dimensions — geography, age group, credit score band, tenure, and account balance — to find where churn is actually concentrated. That segmentation drives everything: the charts, the KPIs, the dashboard filters, and the Excel report.

The full pipeline runs from a single script. Running `eda.py` reads the raw CSV, validates and cleans it, computes all the analysis, saves nine chart images, and writes a dated Excel report. The Streamlit dashboard (`app.py`) pulls from the same data engine and lets you apply filters that update everything on screen in real time.

---

## Project structure

```
bank_churn/
    European_Bank.csv          raw dataset, never modified by any script
    data_processor.py          shared data engine imported by eda.py and app.py
    eda.py                     full analysis pipeline, run this first
    app.py                     interactive Streamlit dashboard
    requirements.txt           all Python dependencies

    outputs/
        charts/                nine PNG charts saved by eda.py
        reports/               dated Excel workbook saved by eda.py
```

The reason `data_processor.py` exists as a separate file is that both the EDA script and the dashboard need to do the same cleaning and segmentation. Keeping that logic in one place means the numbers in the dashboard always match the numbers in the report.

---

## Getting started

You will need Python 3.8 or higher. Clone or download the project, place `European_Bank.csv` in the root folder alongside the scripts, then install the dependencies:

```
pip install -r requirements.txt
```

To run the full analysis and generate all outputs:

```
python eda.py
```

This will print the validation report, segmentation overview, and KPI summary to your terminal, and write everything to the `outputs/` folder. It takes about 30 seconds to run.

To launch the dashboard:

```
streamlit run app.py
```

The dashboard opens at `http://localhost:8501` in your browser.

---

## The data

The dataset has 10,000 rows and 14 columns. The key ones are:

- `Geography` — France, Germany, or Spain
- `Age` and `Tenure` — used to build age groups and tenure bands
- `Balance` and `EstimatedSalary` — financial profile
- `CreditScore` — binned into Low, Medium, High
- `IsActiveMember` — whether the customer is actively using the bank
- `Exited` — the target variable, 1 means the customer left

Three columns (`Surname`, `CustomerId`, `Year`) are dropped immediately as they have no analytical value. Five new columns are derived during cleaning — `AgeGroup`, `CreditBand`, `TenureGroup`, `BalanceSegment`, and `IsHighValue` — and these are what the segmentation analysis runs on.

Nothing is written back to the original CSV at any point. All transformations happen in memory.

---

## What the analysis found

The overall churn rate is 20.37%, which is higher than typical European retail banking benchmarks. But the aggregate number is almost beside the point once you look at the segments.

The 46 to 60 age group churns at 51.1%. That is not a rounding quirk — it is genuinely more than half of customers in that cohort leaving. Germany churns at 32.4%, nearly double France and Spain. When you combine those two factors, German customers aged 46 to 60 churn at 67.3%.

High-value customers, defined as those in the top 25% by account balance (above GBP 127,644), churn at 23.68%. That puts GBP 88.65 million of account balance at risk from churn among that segment alone.

Inactive members churn at 26.85% versus 14.27% for active members. That 12.6 percentage point gap is one of the more actionable findings in the whole analysis, since engagement is something banks can influence directly.

---

## The dashboard

The dashboard has four modules. The sidebar filters — geography, gender, age group, and member activity — apply globally, so every chart and every KPI card reflects the filtered population.

Module 01 covers the overall summary: eight KPI cards, a churn versus retained donut chart, and the engagement comparison bar chart.

Module 02 is the geographic breakdown: churn rate by country, total churned by country, and a heatmap of churn rate across the geography by age group grid.

Module 03 covers age, tenure, gender, and credit score comparisons.

Module 04 is the high-value customer explorer. There is a slider that lets you redefine the balance threshold for what counts as a high-value customer, and all four KPI cards below it update dynamically. At the bottom is a drill-down table showing individual customer records for the filtered high-value churned population.

---

## The Excel report

The report is saved to `outputs/reports/` with the date in the filename, so re-running the script does not overwrite previous versions. It has five sheets:

- **KPI Summary** — the headline numbers with colour coding, intended for senior stakeholders
- **Segmentation** — churn rates across all five dimensions in one table, colour coded by severity
- **Demographics** — gender breakdown, geography by age group, and credit band analysis
- **High-Value Analysis** — the high-value customer metrics and revenue at risk by country
- **Raw Segments** — the full 10,000-row processed dataset with all derived columns included

The raw segments sheet has a frozen header row and is sorted to make filtering straightforward in Excel.

---

## Dependencies

```
pandas >= 2.0.0
matplotlib >= 3.7.0
seaborn >= 0.12.0
plotly >= 5.15.0
streamlit >= 1.28.0
numpy >= 1.24.0
openpyxl >= 3.1.0
```

All of these are standard packages and install without any system dependencies on Windows, Mac, and Linux.

---

## Research paper

A full research paper covering the methodology, findings, and strategic recommendations is included in the repository as both a Word document and a PDF. It contains 14 figures drawn from the dashboard and EDA outputs, a KPI table, segmentation findings, and six concrete retention recommendations grounded in the data.

---

## A note on the data

The CSV file is not included in the repository due to data sharing constraints. If you have access to the European Bank customer dataset, place it in the project root as `European_Bank.csv` and everything will run as described. The column structure expected is documented in the research paper and in `data_processor.py`.
