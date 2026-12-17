# Zepto | SKU-Level Demand Forecasting

### Festival-Aware Demand Forecasting & Inventory Planning

**Python | Pandas | NumPy | SQLite | Statistics**

**Vishlesan i-hub, IIT Patna**

Applied AI & Data Intelligence | Batch WE-DA-EN-II-2608

---

## Executive Summary

An end-to-end demand forecasting project for a simulated
Zepto dark-store cluster in Mumbai, combining data cleaning,
SQL analytics, festive demand modelling, historical backtesting
and statistical uncertainty estimation.

> Academic project based on synthetic data, not actual Zepto sales.

## Key Performance Indicators

| Metric | Result |
|---|---:|
| Raw Sales Records | 30,374 |
| Cleaned Records | 30,324 |
| Historical Weeks | 144 |
| Total SKUs | 33 |
| Main Forecast Units | 87,707.23 |
| Main Forecast Value | INR 3.50 Crore |
| Model MAPE | 8.81% |
| No-Uplift MAPE | 16.22% |
| MAPE Reduction | 45.67% |
| Historical Band Coverage | 96.67% |
| Cold-Start Forecast Value | INR 40.44 Lakh |

## Key Business Insights

- Diwali week has the highest forecast demand.
- Diyas & Decor has the highest Diwali multiplier of 3.3498.
- Staples leads category forecast value at INR 1.21 crore.
- Festive modelling reduces error across all six categories.
- Cold-start products require additional monitoring.

## Project Workflow

Data Generation -> Data Cleaning -> SQL Aggregation
-> Demand Forecasting -> Backtesting -> Statistical Bounds
-> Business Recommendations

---

## Repository Structure

    zepto-demand-forecasting/
    |
    |-- README.md
    |-- AI_LOG.md
    |-- RUN_OUTPUTS.txt
    |-- requirements.txt
    |-- .gitignore
    |
    |-- generate_data.py
    |-- clean_data.py
    |-- run_sql.py
    |-- forecast.py
    |-- backtest.py
    |-- cold_start.py
    |-- cold_start_check.py
    |-- cold_start_intervals.py
    |
    |-- data/
    |   |-- calendar.csv
    |   |-- raw_daily_sales.csv
    |   |-- clean_daily_sales.csv
    |   |-- sku_master.csv
    |   |-- weekly_demand.csv
    |
    |-- sql/
    |   |-- 01_weekly_demand.sql
    |   |-- 02_rank_forecast.sql
    |   |-- 03_cold_start.sql
    |   |-- 04_draft_original.sql
    |   |-- 05_audit_checks.sql
    |   |-- 06_draft_corrected.sql
    |
    |-- outputs/
    |   |-- forecast_next4w.csv
    |   |-- backtest.csv
    |   |-- top3_skus_by_category.csv
    |   |-- audit_checks.csv
    |   |-- draft_before.csv
    |   |-- draft_after.csv
    |   |-- cold_start_skus.csv
    |   |-- forecast_cold_start.csv
    |   |-- cold_start_navratri_check.csv
    |   |-- cold_start_intervals.csv
    |
    |-- ai/
    |   |-- prompt_library.md
    |   |-- draft_audit.md
    |
    |-- docs/
        |-- decision_memo.md

## My Contribution

- Configured the Python development environment.
- Organized the project repository.
- Executed Python and SQL scripts.
- Verified data quality and forecasting results.
- Reviewed model accuracy and statistical bounds.
- Maintained documentation and execution evidence.
- Used AI assistance for coding and debugging.

AI usage is documented in AI_LOG.md.

---

# Detailed Project Analysis

## Project Overview

- Program: Applied AI & Data Intelligence
- Institute: Vishlesan i-hub, IIT Patna
- Batch: WE-DA-EN-II-2608
- Tools: Python, Pandas, NumPy and SQLite
- Location: Mumbai dark-store cluster
- Currency: INR

## Objective

Build a SKU-level demand forecasting model for the next
four weeks using historical sales, non-festive baselines
and festive demand multipliers.

The dataset is synthetic and does not represent actual
Zepto sales data.

## Dataset Summary

| Metric | Value |
|---|---|
| Historical weeks | 144 |
| History start | 2 January 2023 |
| History end | 5 October 2025 |
| Forecast origin | Week 144 |
| Forecast horizon | Weeks 145-148 |
| Total SKUs | 33 |
| Core SKUs | 30 |
| Cold-start SKUs | 3 |
| Raw daily rows | 30,374 |

## Part A: Data Cleaning and Weekly Demand

### A1. Data Cleaning

The clean_data.py script applies all five cleaning rules
in the required order.

Output: data/clean_daily_sales.csv

Final cleaned rows: 30,324.

### A2. Weekly Demand Table

The SQL query joins cleaned daily sales with the calendar
table using the sale date.

Weekly demand is calculated as:

Weekly units = 7 x Average non-blank daily units sold

Output: data/weekly_demand.csv

| Validation | Actual result | Status |
|---|---:|---|
| Weekly rows | 4332 | PASS |
| Distinct SKUs | 33 | PASS |
| SKU031 weeks | 4 | PASS |
| SKU032 weeks | 4 | PASS |
| SKU033 weeks | 4 | PASS |

### A3. Data Quality Log

| Rule | Cleaning action | Rows affected | Verification |
|---|---|---:|---|
| 1 | Remove exact duplicate rows | 50 | Rows reduced from 30374 to 30324 |
| 2 | Strip spaces and uppercase SKU IDs | 2143 | Distinct SKU IDs reduced from 96 to 33 |
| 3 | Convert selling price to integer INR | 30324 | 24188 formatted prices corrected; final dtype int64 |
| 4 | Set units_sold above 1000 to blank | 12 | No daily units above 1000 remain |
| 5 | Preserve missing units_sold | 254 preserved | Total missing units remain 254 |

#### Final Data Quality Checks

| Check | Result |
|---|---:|
| Raw rows | 30374 |
| Clean rows | 30324 |
| Duplicates removed | 50 |
| Remaining duplicates | 0 |
| Clean distinct SKUs | 33 |
| Entry errors blanked | 12 |
| Original missing units after deduplication | 242 |
| Total missing units after cleaning | 254 |
| Remaining daily units above 1000 | 0 |

#### Treatment of Missing Values

**1. Do we need the units_sold column?**

Yes. It is essential for calculating weekly demand,
historical baselines, festive multipliers and forecasts.

**2. What does a blank units_sold value mean?**

A blank means that the daily sales quantity is missing
or invalid. It does not mean that zero units were sold.

**3. Would filling missing values invent information?**

Yes. Replacing missing values with zero or another
unverified number would introduce unsupported sales
information and could bias the demand forecast.

Therefore, missing values are preserved and excluded
from the weekly average.

### Part A Conclusion

All numerical acceptance criteria for Part A are met.
The cleaned weekly demand table contains 4332 rows
across 33 SKUs and is ready for demand forecasting.


## Part B: Festive-Uplift Forecast

### B1. Forecast Functions

The forecast.py script implements the following rules:

- R2: Calculate the baseline using the previous 12 weeks,
  excluding festive weeks, with at least 4 valid weeks.
- R3: Calculate historical festive demand ratios.
- R4: Calculate category-level festival multipliers.
- R5: Multiply the fixed baseline by the relevant
  festival multiplier to forecast the next four weeks.

Historical sales after the forecast origin are not used.

#### Diwali Multipliers at Origin 144

| Category | Multiplier |
|---|---:|
| Beverages | 1.1920 |
| Diyas & Decor | 3.3498 |
| Dry Fruits | 2.2721 |
| Snacks | 1.7412 |
| Staples | 1.2342 |
| Sweets | 2.4461 |

Diyas & Decor has the highest Diwali multiplier,
indicating approximately 235% higher forecast demand
than its non-festive baseline.

### B2. Four-Week Demand Forecast

Forecast origin: Week 144.

Forecast period: 6 October to 2 November 2025.

| Week | Week start | Festival | Forecast units | Forecast value (INR) |
|---|---|---|---:|---:|
| 145 | 2025-10-06 | Non-festive | 17603.73 | 6908890.52 |
| 146 | 2025-10-13 | Diwali run-up | 23751.02 | 9592994.66 |
| 147 | 2025-10-20 | Diwali | 29851.68 | 12222899.36 |
| 148 | 2025-10-27 | Post-Diwali | 16500.80 | 6245978.77 |
| Total | | | 87707.23 | 34970763.31 |

#### Forecast Verification

| Check | Result |
|---|---|
| Forecast rows | 120 |
| Eligible SKUs | 30 |
| Forecast weeks | 4 |
| Diwali week | 147 |
| Cold-start SKUs | SKU031, SKU032, SKU033 |

The three cold-start SKUs are excluded because each
has only two non-festive historical weeks, below
the minimum requirement of four.

They will be handled separately in Part E3.

Output: outputs/forecast_next4w.csv

### B3. Top Three SKUs per Category

The SQL query uses CTEs, ROW_NUMBER and a window SUM
to rank SKUs by their four-week forecast value.

Category share is calculated as:

SKU forecast value / Total category forecast value x 100

The denominator includes all eligible SKUs in the
category, not just the top three.

| Category | Rank | SKU | Product | Units | Value (INR) | Category value (INR) | Share (%) |
|---|---:|---|---|---:|---:|---:|---:|
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 3881.56 | 1009204.85 | 3307173.49 | 30.52 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 2607.24 | 860388.74 | 3307173.49 | 26.02 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 4907.62 | 760680.77 | 3307173.49 | 23.00 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 2230.56 | 1070670.31 | 2884140.83 | 37.12 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 1641.46 | 878182.87 | 2884140.83 | 30.45 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 1617.23 | 363876.34 | 2884140.83 | 12.62 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1811.93 | 1938768.07 | 7915191.37 | 24.49 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1830.24 | 1894293.36 | 7915191.37 | 23.93 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1749.08 | 1609152.36 | 7915191.37 | 20.33 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 6053.98 | 1119986.19 | 3056078.65 | 36.65 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 3286.56 | 591581.14 | 3056078.65 | 19.36 |
| Snacks | 3 | SKU018 | Chakli 250g | 4530.71 | 475725.03 | 3056078.65 | 15.57 |
| Staples | 1 | SKU029 | Sugar 1kg | 5475.38 | 3449487.31 | 12136581.12 | 28.42 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 3447.44 | 2982037.91 | 12136581.12 | 24.57 |
| Staples | 3 | SKU030 | Ghee 500ml | 4818.30 | 2794611.32 | 12136581.12 | 23.03 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 2344.56 | 1582578.83 | 5671597.85 | 27.90 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 2830.27 | 1273620.09 | 5671597.85 | 22.46 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1520.09 | 1254076.05 | 5671597.85 | 22.11 |

Output: outputs/top3_skus_by_category.csv

Validation: 18 rows, 6 categories and 3 SKUs
per category.

### Part B Conclusion

The model forecasts 87707.23 units with a total value
of INR 34970763.31 across 30 eligible SKUs.

Week 147 is the peak forecast week, with 29851.68
units compared with 17603.73 units in non-festive
week 145, approximately 69.58% higher.

Staples has the highest four-week category forecast
value at INR 12136581.12.

Forecast accuracy and uncertainty will be evaluated
in Part C using historical backtesting.


## Part C: Backtesting and Accuracy Bounds

### C1. Historical Backtesting

The model was evaluated at origins 94, 113 and 134 using only historical sales available up to each origin.

| Origin | Test weeks | Rows | Model MAPE (%) | No-uplift MAPE (%) |
|---|---|---:|---:|---:|
| 94 | 95-98 | 120 | 9.7040 | 25.5515 |
| 113 | 114-117 | 120 | 8.6064 | 12.1363 |
| 134 | 135-138 | 120 | 8.1301 | 10.9804 |

Validation:

- Total backtest rows: 360
- Distinct origins: 3
- Distinct SKUs: 30
- Missing actual values: 0
- Duplicate predictions: 0

Output: outputs/backtest.csv

### C2. Accuracy Tables

MAPE means Mean Absolute Percentage Error.
Lower MAPE indicates better forecasting performance.

#### Overall Accuracy

| Model | MAPE (%) |
|---|---:|
| Festive-uplift model | 8.8135 |
| No-uplift model | 16.2227 |

The festive-uplift model reduces overall MAPE by 45.672% relative to the no-uplift model.

#### Festive vs Non-Festive Accuracy

| Week type | Model MAPE (%) | No-uplift MAPE (%) |
|---|---:|---:|
| Non-festive | 7.6862 | 7.6862 |
| Festive | 10.3917 | 28.1739 |

Both models have identical non-festive errors because the non-festive multiplier is 1. Festive multipliers substantially reduce festive-week forecasting error.

#### Category-wise Accuracy

| Category | Model MAPE (%) | No-uplift MAPE (%) |
|---|---:|---:|
| Beverages | 7.9256 | 11.0537 |
| Diyas & Decor | 10.0675 | 20.1085 |
| Dry Fruits | 10.0973 | 18.5935 |
| Snacks | 8.7044 | 16.2736 |
| Staples | 8.1656 | 9.2097 |
| Sweets | 7.9206 | 22.0975 |

The festive-uplift model performs better in all six categories, with the largest absolute MAPE reduction in Sweets.

### C3. Statistical Accuracy Band

Relative error:

e = (actual - forecast) / forecast

The mean and sample standard deviation are calculated using all 360 backtest observations.

| Statistic | Result |
|---|---:|
| Observations | 360 |
| Mean relative error (mu) | 0.019203 |
| Sample standard deviation (s) | 0.111495 |
| Within mu +/- 1s | 66.9444% |
| Empirical benchmark for 1s | 68% |
| Within mu +/- 2s | 96.9444% |
| Empirical benchmark for 2s | 95% |
| Actuals inside accuracy band | 96.6667% |
| Lower factor | 0.800672 |
| Upper factor | 1.237734 |

#### Accuracy Band Formula

Lower bound = forecast x (1 + mu - 1.96s)

Upper bound = forecast x (1 + mu + 1.96s)

The observed shares are close to the empirical-rule benchmarks. The band covers 96.6667% of historical backtest actuals. This supports its use as a planning range but does not guarantee future coverage.

#### Weekly Forecast with Bounds

| Week | Lower units | Forecast units | Upper units | Forecast value (INR) |
|---|---:|---:|---:|---:|
| 145 | 14094.82 | 17603.73 | 21788.74 | 6908890.52 |
| 146 | 19016.79 | 23751.02 | 29397.45 | 9592994.66 |
| 147 | 23901.42 | 29851.68 | 36948.45 | 12222899.36 |
| 148 | 13211.74 | 16500.80 | 20423.61 | 6245978.77 |

#### Four-Week Cluster Total

| Metric | Lower | Forecast | Upper |
|---|---:|---:|---:|
| Units | 70224.76 | 87707.23 | 108558.26 |
| Value (INR) | 28000125.88 | 34970763.31 | 43284518.58 |

Cluster bounds are sums of individual SKU-week bounds, not independently calibrated cluster-level prediction intervals.

Totals are calculated before rounding.

#### Final Verification

- Forecast rows: 120
- Missing lower bounds: 0
- Missing upper bounds: 0
- Invalid bound order: 0

Updated output: outputs/forecast_next4w.csv

The columns lower_units and upper_units have been added.

### Part C Conclusion

The festive-uplift model achieves an overall backtest MAPE of 8.8135%, compared with 16.2227% for the no-uplift model.

The historical accuracy band covers 96.6667% of backtest actuals. Future performance is not guaranteed, and the results are based on synthetic sales data.


## Part E3: Cold-start Extension

### E3(a): Cold-start SKU Identification

SQL file: sql/03_cold_start.sql

The three newly launched SKUs have only two valid
non-festive weeks in weeks 133 to 144 and therefore
do not qualify under the minimum four-week R2 rule.

| SKU | Product | Category | Non-festive weeks |
|---|---|---|---:|
| SKU031 | Dark Chocolate Gift Box | Sweets | 2 |
| SKU032 | Sugar-Free Mithai Box | Sweets | 2 |
| SKU033 | Eco Clay Diya Set | Diyas & Decor | 2 |

### E3(b): Cold-start Forecast

The forecast uses each SKU's own non-festive baseline
and the category multipliers calculated at origin 144.

Script: cold_start.py

Output: outputs/forecast_cold_start.csv

| SKU | Baseline units | Four-week forecast units | Forecast value INR |
|---|---:|---:|---:|
| SKU031 | 613.00 | 3549.78 | 2218610.74 |
| SKU032 | 505.50 | 2927.26 | 1405086.35 |
| SKU033 | 304.50 | 2270.64 | 420069.20 |
| Total | - | 8747.68 | 4043766.28 |

Totals are calculated before rounding individual rows.

Verification:

- Forecast rows: 12
- Distinct SKUs: 3
- Forecast weeks: 145 to 148
- Missing forecasts: 0
- Non-festive baseline weeks per SKU: 2

The cold-start forecast is reported separately and
is not added to the main 30-SKU cluster forecast.

### E3(c): Navratri Reality Check

Script: cold_start_check.py

Output: outputs/cold_start_navratri_check.csv

Predicted demand equals the SKU's own baseline
multiplied by its category Navratri multiplier.

| SKU | Week | Actual units | Predicted units | APE (%) |
|---|---:|---:|---:|---:|
| SKU031 | 143 | 886 | 764.7764 | 13.6821 |
| SKU031 | 144 | 718 | 764.7764 | 6.5148 |
| SKU032 | 143 | 804 | 630.6598 | 21.5597 |
| SKU032 | 144 | 791 | 630.6598 | 20.2706 |
| SKU033 | 143 | 409 | 337.3977 | 17.5067 |
| SKU033 | 144 | 370 | 337.3977 | 8.8114 |

| SKU | MAPE (%) |
|---|---:|
| SKU031 | 10.0985 |
| SKU032 | 20.9151 |
| SKU033 | 13.1591 |
| Overall | 14.7242 |

The reality check contains six observations with
no missing APE values.

The category multipliers already include Navratri
weeks 143 and 144 for the 30 main SKUs. Therefore,
this is a reality check rather than an independent
out-of-sample backtest.

### E3(d): Statistical Baseline Intervals

Script: cold_start_intervals.py

Output: outputs/cold_start_intervals.csv

Formula:

Baseline interval = baseline +/- 1.96 * (SD / sqrt(n))

Sample standard deviation is calculated with ddof=1.

| SKU | n | Baseline | Sample SD | Standard error | Lower bound | Upper bound |
|---|---:|---:|---:|---:|---:|---:|
| SKU031 | 2 | 613.00 | 59.3970 | 42.00 | 530.68 | 695.32 |
| SKU032 | 2 | 505.50 | 84.1457 | 59.50 | 388.88 | 622.12 |
| SKU033 | 2 | 304.50 | 43.1335 | 30.50 | 244.72 | 364.28 |

Normal multiplier: 1.96

t-multiplier: 12.71

Interval width ratio: 6.48

#### Interpretation

Trust these three forecasts less than the 30 main SKU
forecasts because each cold-start baseline uses only
two non-festive weeks. The intervals describe baseline
uncertainty, not future demand prediction bounds.
With n = 2, a t-multiplier of 12.71 rather than 1.96
would make each interval about 6.5 times wider,
so these intervals are optimistic.


## Model card

### E2: Forecast Scope

This model forecasts weekly demand and INR sales value
for 30 qualifying SKUs in a synthetic Zepto Mumbai
dark-store cluster for weeks 145 to 148
(6 October to 2 November 2025).

### Training Data

Historical data covers 2 January 2023 to
5 October 2025, representing 144 weeks.

The cleaned dataset contains 30,324 daily records,
4,332 weekly records and 33 distinct SKUs.
Three cold-start SKUs are handled separately.

### Forecasting Method

1. Weekly demand equals seven times average valid daily sales.
2. Baseline uses the previous 12 weeks, excluding festive weeks.
3. A minimum of four valid non-festive weeks is required.
4. Category-level festive multipliers use historical festive ratios.
5. Forecast equals baseline times multiplier; INR value equals units times price.

### Model Accuracy

- Backtest origins: 94, 113 and 134.
- Backtest observations: 360.
- Overall model MAPE: 8.8135%.
- No-uplift baseline MAPE: 16.2227%.
- Festive MAPE: 10.3917% versus 28.1739% without uplift.
- Non-festive MAPE: 7.6862% for both models.
- Mean relative error: 0.019203.
- Sample standard deviation: 0.111495.
- Within one standard deviation: 66.9444% versus 68%.
- Within two standard deviations: 96.9444% versus 95%.
- Historical accuracy-band coverage: 96.6667%.

The forecast band uses forecast multiplied by
(1 + mean relative error +/- 1.96 * standard deviation).

Historical coverage does not guarantee future coverage.

### Drift Risks and Re-fit Triggers

| Risk | Monitoring metric | Re-fit threshold |
|---|---|---|
| Demand pattern changes | Latest four-week MAPE | Above 13.22% |
| Festive behaviour changes | Observed category festive ratio | More than 20% deviation from historical multiplier |
| Systematic forecast bias | Latest four-week mean relative error | Absolute value above 10% |

These are proposed monitoring thresholds, not observed drift.
The MAPE threshold is 1.5 times the historical model MAPE.

### Limitations

1. Synthetic data may not represent real Zepto operations.
2. Each festival has only two or three historical occurrences, limiting multiplier reliability.
3. Cold-start SKUs have only two non-festive observations, making their forecasts uncertain.


## E5: Repository Quality and Reproducibility

### Environment Setup

The project uses Python 3.13, pandas, NumPy and SQLite.
All paths are relative to the project root.
No paid API or external data source is required.

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Complete Run Order

Run the following commands from the project root.

```powershell
New-Item -ItemType Directory -Force -Path data, outputs

python generate_data.py

python clean_data.py

python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv

python forecast.py

python run_sql.py sql/02_rank_forecast.sql outputs/top3_skus_by_category.csv

python backtest.py

python run_sql.py sql/04_draft_original.sql outputs/draft_before.csv

python run_sql.py sql/05_audit_checks.sql outputs/audit_checks.csv

python run_sql.py sql/06_draft_corrected.sql outputs/draft_after.csv

python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv

python cold_start.py

python cold_start_check.py

python cold_start_intervals.py
```

### Execution Notes

- generate_data.py creates the deterministic synthetic dataset.
- clean_data.py applies the five cleaning rules.
- The weekly demand SQL creates the forecasting input.
- forecast.py produces the main four-week forecast.
- The ranking SQL identifies the top three SKUs per category.
- backtest.py evaluates accuracy and adds forecast bounds.
- The audit SQL files reproduce the original and corrected results.
- Cold-start scripts produce separate forecasts and uncertainty checks.

Always run backtest.py after forecast.py because forecast.py
recreates the main forecast file without the accuracy bounds.

### Expected Verification Results

| Check | Expected result |
|---|---:|
| Raw daily records | 30374 |
| Clean daily records | 30324 |
| Distinct SKUs | 33 |
| Weekly demand records | 4332 |
| Main forecast records | 120 |
| Main forecast SKUs | 30 |
| Ranked SKU records | 18 |
| Backtest records | 360 |
| Overall model MAPE | 8.8135% |
| No-uplift MAPE | 16.2227% |
| Historical accuracy-band coverage | 96.6667% |
| Cold-start SKUs | 3 |
| Cold-start forecast records | 12 |
| Navratri reality-check records | 6 |
| Cold-start baseline intervals | 3 |

### Repository Documentation

- README.md: methods, results and reproduction instructions.
- ai/prompt_library.md: structured and reusable AI prompts.
- ai/draft_audit.md: SQL defects, evidence and corrections.
- docs/decision_memo.md: category lead decision memo.
- AI_LOG.md: AI usage, personal contribution and analysis limits.
- requirements.txt: Python dependencies.
- .gitignore: excludes environments, caches and local configuration.

All generated CSV files are retained as reproducible evidence.


### Supplied Script Exception

All 17 custom Python functions contain docstrings.
The supplied run_sql.py script has one function without
a docstring and is intentionally retained unchanged.

### Actual Pipeline Execution Output

Complete local pipeline execution output:

```text
ZEPTO DEMAND FORECASTING - FINAL RUN OUTPUT

=== python generate_data.py ===
30374 raw rows written

=== python clean_data.py ===
=== A1: DATA CLEANING ===
Raw data: Rows = 30374, Distinct SKUs = 96
Rule 1 before: Rows = 30374, Distinct SKUs = 96
Duplicates removed: 50
Rule 1 after: Rows = 30324, Distinct SKUs = 96
Rule 2 before: Rows = 30324, Distinct SKUs = 96
SKU IDs corrected: 2143
Rule 2 after: Rows = 30324, Distinct SKUs = 33
Rule 3 before: Rows = 30324, Distinct SKUs = 33
Formatted prices corrected: 24188
Prices converted: 30324
Rule 3 after: Rows = 30324, Distinct SKUs = 33
Rule 4 before: Rows = 30324, Distinct SKUs = 33
Entry errors blanked: 12
Rule 4 after: Rows = 30324, Distinct SKUs = 33
Rule 5 before: Rows = 30324, Distinct SKUs = 33
Missing units preserved: 254
Rule 5 after: Rows = 30324, Distinct SKUs = 33

=== A1: FINAL VERIFICATION ===
Clean rows: 30324
Distinct SKUs: 33
Total blank units: 254
Remaining duplicates: 0
Units above 1000: 0
Price data type: int64
Saved: data/clean_daily_sales.csv

=== python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv ===
sku_id  week_no week_start  is_festive_week   festival_label  weekly_units  price_inr
SKU001        1 2023-01-02                0             None    182.000000        560
SKU001        2 2023-01-09                0             None    157.000000        560
SKU001        3 2023-01-16                0             None    149.000000        560
SKU001        4 2023-01-23                0             None    161.000000        560
SKU001        5 2023-01-30                0             None    158.000000        560
SKU001        6 2023-02-06                0             None    171.000000        560
SKU001        7 2023-02-13                0             None    173.000000        560
SKU001        8 2023-02-20                0             None    186.000000        560
SKU001        9 2023-02-27                0             None    144.666667        560
SKU001       10 2023-03-06                1             Holi    281.000000        560
SKU001       11 2023-03-13                0             None    154.000000        560
SKU001       12 2023-03-20                0             None    157.000000        560
SKU001       13 2023-03-27                0             None    149.000000        560
SKU001       14 2023-04-03                0             None    167.000000        560
SKU001       15 2023-04-10                0             None    154.000000        560
SKU001       16 2023-04-17                0             None    186.000000        560
SKU001       17 2023-04-24                0             None    179.000000        560
SKU001       18 2023-05-01                0             None    181.000000        560
SKU001       19 2023-05-08                0             None    199.000000        560
SKU001       20 2023-05-15                0             None    169.000000        560
   ...      ...        ...              ...              ...           ...        ...
SKU030      137 2025-08-11                0             None   1207.000000        580
SKU030      138 2025-08-18                0             None   1020.000000        580
SKU030      139 2025-08-25                1 Ganesh Chaturthi   1279.833333        580
SKU030      140 2025-09-01                0             None    994.000000        580
SKU030      141 2025-09-08                0             None   1247.000000        580
SKU030      142 2025-09-15                0             None   1185.000000        580
SKU030      143 2025-09-22                1         Navratri   1906.000000        580
SKU030      144 2025-09-29                1         Navratri   1224.000000        580
SKU031      141 2025-09-08                0             None    571.000000        625
SKU031      142 2025-09-15                0             None    655.000000        625
SKU031      143 2025-09-22                1         Navratri    886.000000        625
SKU031      144 2025-09-29                1         Navratri    718.000000        625
SKU032      141 2025-09-08                0             None    565.000000        480
SKU032      142 2025-09-15                0             None    446.000000        480
SKU032      143 2025-09-22                1         Navratri    804.000000        480
SKU032      144 2025-09-29                1         Navratri    791.000000        480
SKU033      141 2025-09-08                0             None    274.000000        185
SKU033      142 2025-09-15                0             None    335.000000        185
SKU033      143 2025-09-22                1         Navratri    409.000000        185
SKU033      144 2025-09-29                1         Navratri    370.000000        185

=== python forecast.py ===
=== B1: FESTIVE MULTIPLIERS ===
     category   festival_label  multiplier
    Beverages           Diwali      1.1920
    Beverages    Diwali run-up      1.0672
    Beverages Ganesh Chaturthi      1.0039
    Beverages             Holi      1.5632
    Beverages         Navratri      0.9880
    Beverages      Post-Diwali      1.0027
    Beverages   Raksha Bandhan      1.0049
Diyas & Decor           Diwali      3.3498
Diyas & Decor    Diwali run-up      2.3675
Diyas & Decor Ganesh Chaturthi      1.4245
Diyas & Decor             Holi      1.0685
Diyas & Decor         Navratri      1.1080
Diyas & Decor      Post-Diwali      0.7396
Diyas & Decor   Raksha Bandhan      0.9681
   Dry Fruits           Diwali      2.2721
   Dry Fruits    Diwali run-up      1.7043
   Dry Fruits Ganesh Chaturthi      1.1959
   Dry Fruits             Holi      1.0187
   Dry Fruits         Navratri      1.3869
   Dry Fruits      Post-Diwali      0.8034
   Dry Fruits   Raksha Bandhan      1.4529
       Snacks           Diwali      1.7412
       Snacks    Diwali run-up      1.3821
       Snacks Ganesh Chaturthi      1.1406
       Snacks             Holi      1.6437
       Snacks         Navratri      1.2852
       Snacks      Post-Diwali      1.0019
       Snacks   Raksha Bandhan      1.3020
      Staples           Diwali      1.2342
      Staples    Diwali run-up      1.1030
      Staples Ganesh Chaturthi      1.0152
      Staples             Holi      1.0313
      Staples         Navratri      1.2869
      Staples      Post-Diwali      0.9958
      Staples   Raksha Bandhan      1.0437
       Sweets           Diwali      2.4461
       Sweets    Diwali run-up      1.6353
       Sweets Ganesh Chaturthi      1.5942
       Sweets             Holi      1.5407
       Sweets         Navratri      1.2476
       Sweets      Post-Diwali      0.7095
       Sweets   Raksha Bandhan      1.9398

=== B2: FOUR-WEEK FORECAST ===
 week_no week_start festival_label  cluster_units  cluster_value_inr
     145 2025-10-06            NaN       17603.73         6908890.52
     146 2025-10-13  Diwali run-up       23751.02         9592994.66
     147 2025-10-20         Diwali       29851.68        12222899.36
     148 2025-10-27    Post-Diwali       16500.80         6245978.77

=== FORECAST VERIFICATION ===
Forecast origin: 144
Forecast rows: 120
Forecast SKUs: 30
Excluded cold-start SKUs: ['SKU031', 'SKU032', 'SKU033']
Total forecast units: 87707.23
Total forecast value INR: 34970763.31
Saved: outputs/forecast_next4w.csv

=== python run_sql.py sql/02_rank_forecast.sql outputs/top3_skus_by_category.csv ===
     category  category_rank sku_id             sku_name  forecast_units  forecast_value_inr  category_value_inr  category_share_pct
    Beverages              1 SKU025   Rose Sharbat 750ml         3881.56          1009204.85          3307173.49               30.52
    Beverages              2 SKU024  Coconut Water 200ml         2607.24           860388.74          3307173.49               26.02
    Beverages              3 SKU022   Filter Coffee 250g         4907.62           760680.77          3307173.49               23.00
Diyas & Decor              1 SKU012   Rangoli Colour Set         2230.56          1070670.31          2884140.83               37.12
Diyas & Decor              2 SKU011 Clay Diya Pack of 12         1641.46           878182.87          2884140.83               30.45
Diyas & Decor              3 SKU015  Torana Door Hanging         1617.23           363876.34          2884140.83               12.62
   Dry Fruits              1 SKU006         Almonds 500g         1811.93          1938768.07          7915191.37               24.49
   Dry Fruits              2 SKU007         Cashews 500g         1830.24          1894293.36          7915191.37               23.93
   Dry Fruits              3 SKU008         Raisins 500g         1749.08          1609152.36          7915191.37               20.33
       Snacks              1 SKU016     Namkeen Mix 400g         6053.98          1119986.19          3056078.65               36.65
       Snacks              2 SKU020  Masala Peanuts 200g         3286.56           591581.14          3056078.65               19.36
       Snacks              3 SKU018          Chakli 250g         4530.71           475725.03          3056078.65               15.57
      Staples              1 SKU029            Sugar 1kg         5475.38          3449487.31         12136581.12               28.42
      Staples              2 SKU026     Sunflower Oil 1L         3447.44          2982037.91         12136581.12               24.57
      Staples              3 SKU030           Ghee 500ml         4818.30          2794611.32         12136581.12               23.03
       Sweets              1 SKU005     Rasgulla Tin 1kg         2344.56          1582578.83          5671597.85               27.90
       Sweets              2 SKU004 Motichoor Ladoo 500g         2830.27          1273620.09          5671597.85               22.46
       Sweets              3 SKU002      Soan Papdi 500g         1520.09          1254076.05          5671597.85               22.11

=== python backtest.py ===
=== C1: HISTORICAL BACKTESTING ===

Origin: 94
Forecast rows: 120
Distinct SKUs: 30
Model MAPE: 9.704
No-uplift MAPE: 25.5515

Origin: 113
Forecast rows: 120
Distinct SKUs: 30
Model MAPE: 8.6064
No-uplift MAPE: 12.1363

Origin: 134
Forecast rows: 120
Distinct SKUs: 30
Model MAPE: 8.1301
No-uplift MAPE: 10.9804

=== BACKTEST VERIFICATION ===
Total backtest rows: 360
Distinct origins: 3
Distinct SKUs: 30
Missing actual values: 0
Duplicate predictions: 0
Saved: outputs/backtest.csv

=== C2: OVERALL ACCURACY ===
ape_model         8.8135
ape_no_uplift    16.2227
MAPE reduction (%): 45.672

=== C2: FESTIVE VS NON-FESTIVE ===
                 ape_model  ape_no_uplift
is_festive_week                          
Non-festive         7.6862         7.6862
Festive            10.3917        28.1739

=== C2: CATEGORY-WISE ACCURACY ===
               ape_model  ape_no_uplift
category                               
Beverages         7.9256        11.0537
Diyas & Decor    10.0675        20.1085
Dry Fruits       10.0973        18.5935
Snacks            8.7044        16.2736
Staples           8.1656         9.2097
Sweets            7.9206        22.0975

=== C3: RELATIVE ERROR STATISTICS ===
Observations: 360
Mean relative error (mu): 0.019203
Standard deviation (s): 0.111495
Within mu +/- 1s (%): 66.9444
Empirical benchmark: 68%
Within mu +/- 2s (%): 96.9444
Empirical benchmark: 95%
Actuals inside accuracy band (%): 96.6667
Lower factor: 0.800672
Upper factor: 1.237734

=== C3: WEEKLY FORECAST WITH BOUNDS ===
         lower_units  forecast_units  upper_units  forecast_value_inr
week_no                                                              
145         14094.82        17603.73     21788.74          6908890.52
146         19016.79        23751.02     29397.45          9592994.66
147         23901.42        29851.68     36948.45         12222899.36
148         13211.74        16500.80     20423.61          6245978.77

=== FOUR-WEEK CLUSTER TOTAL ===
Lower units: 70224.76
Forecast units: 87707.23
Upper units: 108558.26
Lower value INR: 28000125.88
Forecast value INR: 34970763.31
Upper value INR: 43284518.58

=== FINAL BAND VERIFICATION ===
Forecast rows: 120
Missing lower bounds: 0
Missing upper bounds: 0
Invalid bound order: 0
Updated: outputs/forecast_next4w.csv

=== python run_sql.py sql/04_draft_original.sql outputs/draft_before.csv ===
     category  diwali_week_units  base_units  uplift
    Beverages             3415.0      3036.0    1.12
Diyas & Decor             1905.0      1280.0    1.49
   Dry Fruits             1953.0      1192.0    1.64
       Snacks             4829.0      3545.0    1.36
      Staples             4112.0      4034.0    1.02
       Sweets             2362.0      1600.0    1.48

=== python run_sql.py sql/05_audit_checks.sql outputs/audit_checks.csv ===
                    audit_check  result
         Unmatched raw SKU rows    2149
           Exact duplicate rows      50
 Invalid daily units above 1000      12
        Missing raw daily units     242
Festive weeks in draft baseline       4
     Actual Diwali week in 2024      96
              Draft target week      95

=== python run_sql.py sql/06_draft_corrected.sql outputs/draft_after.csv ===
     category  diwali_week_units  base_units  uplift
    Beverages            3970.00     3383.26    1.17
Diyas & Decor            3033.17      941.57    3.22
   Dry Fruits            2689.00     1184.00    2.27
       Snacks            6813.17     3683.10    1.85
      Staples            5162.00     4059.55    1.27
       Sweets            3670.00     1492.60    2.46

=== python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv ===
sku_id                sku_name      category  n_weeks
SKU031 Dark Chocolate Gift Box        Sweets        2
SKU032   Sugar-Free Mithai Box        Sweets        2
SKU033       Eco Clay Diya Set Diyas & Decor        2

=== python cold_start.py ===
=== E3(b): COLD-START FORECAST ===
sku_id  week_no festival_label  n_weeks  baseline_units  multiplier  forecast_units  price_inr  value_inr
SKU031      145            NaN        2           613.0        1.00          613.00        625  383125.00
SKU031      146  Diwali run-up        2           613.0        1.64         1002.43        625  626517.19
SKU031      147         Diwali        2           613.0        2.45         1499.44        625  937148.35
SKU031      148    Post-Diwali        2           613.0        0.71          434.91        625  271820.20
SKU032      145            NaN        2           505.5        1.00          505.50        480  242640.00
SKU032      146  Diwali run-up        2           505.5        1.64          826.63        480  396784.68
SKU032      147         Diwali        2           505.5        2.45         1236.49        480  593513.02
SKU032      148    Post-Diwali        2           505.5        0.71          358.64        480  172148.65
SKU033      145            NaN        2           304.5        1.00          304.50        185   56332.50
SKU033      146  Diwali run-up        2           304.5        2.37          720.90        185  133367.11
SKU033      147         Diwali        2           304.5        3.35         1020.02        185  188704.24
SKU033      148    Post-Diwali        2           304.5        0.74          225.22        185   41665.35

=== SKU-WISE SUMMARY ===
        total_forecast_units  total_value_inr
sku_id                                       
SKU031               3549.78       2218610.74
SKU032               2927.26       1405086.35
SKU033               2270.64        420069.20

=== COLD-START VERIFICATION ===
Forecast rows: 12
Distinct SKUs: 3
Forecast weeks: [145, 146, 147, 148]
Total forecast units: 8747.68
Total forecast value INR: 4043766.28
Missing forecasts: 0
Saved: outputs/forecast_cold_start.csv

=== python cold_start_check.py ===
=== E3(c): NAVRATRI REALITY CHECK ===
sku_id      category  week_no  n_weeks  baseline_units  multiplier  actual_units  predicted_units     ape
SKU031        Sweets      143        2           613.0      1.2476         886.0         764.7764 13.6821
SKU031        Sweets      144        2           613.0      1.2476         718.0         764.7764  6.5148
SKU032        Sweets      143        2           505.5      1.2476         804.0         630.6598 21.5597
SKU032        Sweets      144        2           505.5      1.2476         791.0         630.6598 20.2706
SKU033 Diyas & Decor      143        2           304.5      1.1080         409.0         337.3977 17.5067
SKU033 Diyas & Decor      144        2           304.5      1.1080         370.0         337.3977  8.8114

=== SKU-WISE MAPE ===
sku_id
SKU031    10.0985
SKU032    20.9151
SKU033    13.1591

=== REALITY CHECK VERIFICATION ===
Total observations: 6
Distinct SKUs: 3
Overall MAPE: 14.7242
Missing APE: 0

Interpretation:
The category multipliers already include Navratri weeks 143 and 144 for the 30 main SKUs.
Therefore, this is a reality check, not an independent out-of-sample backtest.
Saved: outputs/cold_start_navratri_check.csv

=== python cold_start_intervals.py ===
=== E3(d): BASELINE INTERVALS ===
sku_id  n_weeks  baseline_units  sample_sd  standard_error  margin  lower_baseline  upper_baseline
SKU031        2           613.0    59.3970            42.0   82.32          530.68          695.32
SKU032        2           505.5    84.1457            59.5  116.62          388.88          622.12
SKU033        2           304.5    43.1335            30.5   59.78          244.72          364.28

=== STATISTICAL VERIFICATION ===
Total SKUs: 3
Sample size per SKU: 2
Standard deviation: sample (ddof=1)
Normal multiplier: 1.96
t-multiplier: 12.71
Interval width ratio: 6.48

=== INTERPRETATION ===
Trust these three forecasts less than the 30 main SKU forecasts because each cold-start baseline uses only two non-festive weeks. The intervals describe baseline uncertainty, not future demand prediction bounds. With n = 2, a t-multiplier of 12.71 rather than 1.96 would make each interval about 6.5 times wider, so these intervals are optimistic.

Saved: outputs/cold_start_intervals.csv

```


