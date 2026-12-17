
# Zepto - SKU-Level Demand-Forecasting Model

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

The following output was captured from the local
execution of the complete forecasting pipeline.

```text
ZEPTO DEMAND FORECASTING - FINAL RUN OUTPUT

 = = =   p y t h o n   g e n e r a t e _ d a t a . p y   = = = 
 
 3 0 3 7 4   r a w   r o w s   w r i t t e n 
 
 
 = = =   p y t h o n   c l e a n _ d a t a . p y   = = = 
 
 = = =   A 1 :   D A T A   C L E A N I N G   = = = 
 
 R a w   d a t a :   R o w s   =   3 0 3 7 4 ,   D i s t i n c t   S K U s   =   9 6 
 
 R u l e   1   b e f o r e :   R o w s   =   3 0 3 7 4 ,   D i s t i n c t   S K U s   =   9 6 
 
 D u p l i c a t e s   r e m o v e d :   5 0 
 
 R u l e   1   a f t e r :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   9 6 
 
 R u l e   2   b e f o r e :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   9 6 
 
 S K U   I D s   c o r r e c t e d :   2 1 4 3 
 
 R u l e   2   a f t e r :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 R u l e   3   b e f o r e :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 F o r m a t t e d   p r i c e s   c o r r e c t e d :   2 4 1 8 8 
 
 P r i c e s   c o n v e r t e d :   3 0 3 2 4 
 
 R u l e   3   a f t e r :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 R u l e   4   b e f o r e :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 E n t r y   e r r o r s   b l a n k e d :   1 2 
 
 R u l e   4   a f t e r :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 R u l e   5   b e f o r e :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 M i s s i n g   u n i t s   p r e s e r v e d :   2 5 4 
 
 R u l e   5   a f t e r :   R o w s   =   3 0 3 2 4 ,   D i s t i n c t   S K U s   =   3 3 
 
 
 
 = = =   A 1 :   F I N A L   V E R I F I C A T I O N   = = = 
 
 C l e a n   r o w s :   3 0 3 2 4 
 
 D i s t i n c t   S K U s :   3 3 
 
 T o t a l   b l a n k   u n i t s :   2 5 4 
 
 R e m a i n i n g   d u p l i c a t e s :   0 
 
 U n i t s   a b o v e   1 0 0 0 :   0 
 
 P r i c e   d a t a   t y p e :   i n t 6 4 
 
 S a v e d :   d a t a / c l e a n _ d a i l y _ s a l e s . c s v 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 1 _ w e e k l y _ d e m a n d . s q l   d a t a / w e e k l y _ d e m a n d . c s v   = = = 
 
 s k u _ i d     w e e k _ n o   w e e k _ s t a r t     i s _ f e s t i v e _ w e e k       f e s t i v a l _ l a b e l     w e e k l y _ u n i t s     p r i c e _ i n r 
 
 S K U 0 0 1                 1   2 0 2 3 - 0 1 - 0 2                                 0                           N o n e         1 8 2 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 2   2 0 2 3 - 0 1 - 0 9                                 0                           N o n e         1 5 7 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 3   2 0 2 3 - 0 1 - 1 6                                 0                           N o n e         1 4 9 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 4   2 0 2 3 - 0 1 - 2 3                                 0                           N o n e         1 6 1 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 5   2 0 2 3 - 0 1 - 3 0                                 0                           N o n e         1 5 8 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 6   2 0 2 3 - 0 2 - 0 6                                 0                           N o n e         1 7 1 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 7   2 0 2 3 - 0 2 - 1 3                                 0                           N o n e         1 7 3 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 8   2 0 2 3 - 0 2 - 2 0                                 0                           N o n e         1 8 6 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1                 9   2 0 2 3 - 0 2 - 2 7                                 0                           N o n e         1 4 4 . 6 6 6 6 6 7                 5 6 0 
 
 S K U 0 0 1               1 0   2 0 2 3 - 0 3 - 0 6                                 1                           H o l i         2 8 1 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 1   2 0 2 3 - 0 3 - 1 3                                 0                           N o n e         1 5 4 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 2   2 0 2 3 - 0 3 - 2 0                                 0                           N o n e         1 5 7 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 3   2 0 2 3 - 0 3 - 2 7                                 0                           N o n e         1 4 9 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 4   2 0 2 3 - 0 4 - 0 3                                 0                           N o n e         1 6 7 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 5   2 0 2 3 - 0 4 - 1 0                                 0                           N o n e         1 5 4 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 6   2 0 2 3 - 0 4 - 1 7                                 0                           N o n e         1 8 6 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 7   2 0 2 3 - 0 4 - 2 4                                 0                           N o n e         1 7 9 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 8   2 0 2 3 - 0 5 - 0 1                                 0                           N o n e         1 8 1 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               1 9   2 0 2 3 - 0 5 - 0 8                                 0                           N o n e         1 9 9 . 0 0 0 0 0 0                 5 6 0 
 
 S K U 0 0 1               2 0   2 0 2 3 - 0 5 - 1 5                                 0                           N o n e         1 6 9 . 0 0 0 0 0 0                 5 6 0 
 
       . . .             . . .                 . . .                             . . .                             . . .                       . . .                 . . . 
 
 S K U 0 3 0             1 3 7   2 0 2 5 - 0 8 - 1 1                                 0                           N o n e       1 2 0 7 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 3 8   2 0 2 5 - 0 8 - 1 8                                 0                           N o n e       1 0 2 0 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 3 9   2 0 2 5 - 0 8 - 2 5                                 1   G a n e s h   C h a t u r t h i       1 2 7 9 . 8 3 3 3 3 3                 5 8 0 
 
 S K U 0 3 0             1 4 0   2 0 2 5 - 0 9 - 0 1                                 0                           N o n e         9 9 4 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 4 1   2 0 2 5 - 0 9 - 0 8                                 0                           N o n e       1 2 4 7 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 4 2   2 0 2 5 - 0 9 - 1 5                                 0                           N o n e       1 1 8 5 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 4 3   2 0 2 5 - 0 9 - 2 2                                 1                   N a v r a t r i       1 9 0 6 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 0             1 4 4   2 0 2 5 - 0 9 - 2 9                                 1                   N a v r a t r i       1 2 2 4 . 0 0 0 0 0 0                 5 8 0 
 
 S K U 0 3 1             1 4 1   2 0 2 5 - 0 9 - 0 8                                 0                           N o n e         5 7 1 . 0 0 0 0 0 0                 6 2 5 
 
 S K U 0 3 1             1 4 2   2 0 2 5 - 0 9 - 1 5                                 0                           N o n e         6 5 5 . 0 0 0 0 0 0                 6 2 5 
 
 S K U 0 3 1             1 4 3   2 0 2 5 - 0 9 - 2 2                                 1                   N a v r a t r i         8 8 6 . 0 0 0 0 0 0                 6 2 5 
 
 S K U 0 3 1             1 4 4   2 0 2 5 - 0 9 - 2 9                                 1                   N a v r a t r i         7 1 8 . 0 0 0 0 0 0                 6 2 5 
 
 S K U 0 3 2             1 4 1   2 0 2 5 - 0 9 - 0 8                                 0                           N o n e         5 6 5 . 0 0 0 0 0 0                 4 8 0 
 
 S K U 0 3 2             1 4 2   2 0 2 5 - 0 9 - 1 5                                 0                           N o n e         4 4 6 . 0 0 0 0 0 0                 4 8 0 
 
 S K U 0 3 2             1 4 3   2 0 2 5 - 0 9 - 2 2                                 1                   N a v r a t r i         8 0 4 . 0 0 0 0 0 0                 4 8 0 
 
 S K U 0 3 2             1 4 4   2 0 2 5 - 0 9 - 2 9                                 1                   N a v r a t r i         7 9 1 . 0 0 0 0 0 0                 4 8 0 
 
 S K U 0 3 3             1 4 1   2 0 2 5 - 0 9 - 0 8                                 0                           N o n e         2 7 4 . 0 0 0 0 0 0                 1 8 5 
 
 S K U 0 3 3             1 4 2   2 0 2 5 - 0 9 - 1 5                                 0                           N o n e         3 3 5 . 0 0 0 0 0 0                 1 8 5 
 
 S K U 0 3 3             1 4 3   2 0 2 5 - 0 9 - 2 2                                 1                   N a v r a t r i         4 0 9 . 0 0 0 0 0 0                 1 8 5 
 
 S K U 0 3 3             1 4 4   2 0 2 5 - 0 9 - 2 9                                 1                   N a v r a t r i         3 7 0 . 0 0 0 0 0 0                 1 8 5 
 
 
 = = =   p y t h o n   f o r e c a s t . p y   = = = 
 
 = = =   B 1 :   F E S T I V E   M U L T I P L I E R S   = = = 
 
           c a t e g o r y       f e s t i v a l _ l a b e l     m u l t i p l i e r 
 
         B e v e r a g e s                       D i w a l i             1 . 1 9 2 0 
 
         B e v e r a g e s         D i w a l i   r u n - u p             1 . 0 6 7 2 
 
         B e v e r a g e s   G a n e s h   C h a t u r t h i             1 . 0 0 3 9 
 
         B e v e r a g e s                           H o l i             1 . 5 6 3 2 
 
         B e v e r a g e s                   N a v r a t r i             0 . 9 8 8 0 
 
         B e v e r a g e s             P o s t - D i w a l i             1 . 0 0 2 7 
 
         B e v e r a g e s       R a k s h a   B a n d h a n             1 . 0 0 4 9 
 
 D i y a s   &   D e c o r                       D i w a l i             3 . 3 4 9 8 
 
 D i y a s   &   D e c o r         D i w a l i   r u n - u p             2 . 3 6 7 5 
 
 D i y a s   &   D e c o r   G a n e s h   C h a t u r t h i             1 . 4 2 4 5 
 
 D i y a s   &   D e c o r                           H o l i             1 . 0 6 8 5 
 
 D i y a s   &   D e c o r                   N a v r a t r i             1 . 1 0 8 0 
 
 D i y a s   &   D e c o r             P o s t - D i w a l i             0 . 7 3 9 6 
 
 D i y a s   &   D e c o r       R a k s h a   B a n d h a n             0 . 9 6 8 1 
 
       D r y   F r u i t s                       D i w a l i             2 . 2 7 2 1 
 
       D r y   F r u i t s         D i w a l i   r u n - u p             1 . 7 0 4 3 
 
       D r y   F r u i t s   G a n e s h   C h a t u r t h i             1 . 1 9 5 9 
 
       D r y   F r u i t s                           H o l i             1 . 0 1 8 7 
 
       D r y   F r u i t s                   N a v r a t r i             1 . 3 8 6 9 
 
       D r y   F r u i t s             P o s t - D i w a l i             0 . 8 0 3 4 
 
       D r y   F r u i t s       R a k s h a   B a n d h a n             1 . 4 5 2 9 
 
               S n a c k s                       D i w a l i             1 . 7 4 1 2 
 
               S n a c k s         D i w a l i   r u n - u p             1 . 3 8 2 1 
 
               S n a c k s   G a n e s h   C h a t u r t h i             1 . 1 4 0 6 
 
               S n a c k s                           H o l i             1 . 6 4 3 7 
 
               S n a c k s                   N a v r a t r i             1 . 2 8 5 2 
 
               S n a c k s             P o s t - D i w a l i             1 . 0 0 1 9 
 
               S n a c k s       R a k s h a   B a n d h a n             1 . 3 0 2 0 
 
             S t a p l e s                       D i w a l i             1 . 2 3 4 2 
 
             S t a p l e s         D i w a l i   r u n - u p             1 . 1 0 3 0 
 
             S t a p l e s   G a n e s h   C h a t u r t h i             1 . 0 1 5 2 
 
             S t a p l e s                           H o l i             1 . 0 3 1 3 
 
             S t a p l e s                   N a v r a t r i             1 . 2 8 6 9 
 
             S t a p l e s             P o s t - D i w a l i             0 . 9 9 5 8 
 
             S t a p l e s       R a k s h a   B a n d h a n             1 . 0 4 3 7 
 
               S w e e t s                       D i w a l i             2 . 4 4 6 1 
 
               S w e e t s         D i w a l i   r u n - u p             1 . 6 3 5 3 
 
               S w e e t s   G a n e s h   C h a t u r t h i             1 . 5 9 4 2 
 
               S w e e t s                           H o l i             1 . 5 4 0 7 
 
               S w e e t s                   N a v r a t r i             1 . 2 4 7 6 
 
               S w e e t s             P o s t - D i w a l i             0 . 7 0 9 5 
 
               S w e e t s       R a k s h a   B a n d h a n             1 . 9 3 9 8 
 
 
 
 = = =   B 2 :   F O U R - W E E K   F O R E C A S T   = = = 
 
   w e e k _ n o   w e e k _ s t a r t   f e s t i v a l _ l a b e l     c l u s t e r _ u n i t s     c l u s t e r _ v a l u e _ i n r 
 
           1 4 5   2 0 2 5 - 1 0 - 0 6                         N a N               1 7 6 0 3 . 7 3                   6 9 0 8 8 9 0 . 5 2 
 
           1 4 6   2 0 2 5 - 1 0 - 1 3     D i w a l i   r u n - u p               2 3 7 5 1 . 0 2                   9 5 9 2 9 9 4 . 6 6 
 
           1 4 7   2 0 2 5 - 1 0 - 2 0                   D i w a l i               2 9 8 5 1 . 6 8                 1 2 2 2 2 8 9 9 . 3 6 
 
           1 4 8   2 0 2 5 - 1 0 - 2 7         P o s t - D i w a l i               1 6 5 0 0 . 8 0                   6 2 4 5 9 7 8 . 7 7 
 
 
 
 = = =   F O R E C A S T   V E R I F I C A T I O N   = = = 
 
 F o r e c a s t   o r i g i n :   1 4 4 
 
 F o r e c a s t   r o w s :   1 2 0 
 
 F o r e c a s t   S K U s :   3 0 
 
 E x c l u d e d   c o l d - s t a r t   S K U s :   [ ' S K U 0 3 1 ' ,   ' S K U 0 3 2 ' ,   ' S K U 0 3 3 ' ] 
 
 T o t a l   f o r e c a s t   u n i t s :   8 7 7 0 7 . 2 3 
 
 T o t a l   f o r e c a s t   v a l u e   I N R :   3 4 9 7 0 7 6 3 . 3 1 
 
 S a v e d :   o u t p u t s / f o r e c a s t _ n e x t 4 w . c s v 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 2 _ r a n k _ f o r e c a s t . s q l   o u t p u t s / t o p 3 _ s k u s _ b y _ c a t e g o r y . c s v   = = = 
 
           c a t e g o r y     c a t e g o r y _ r a n k   s k u _ i d                           s k u _ n a m e     f o r e c a s t _ u n i t s     f o r e c a s t _ v a l u e _ i n r     c a t e g o r y _ v a l u e _ i n r     c a t e g o r y _ s h a r e _ p c t 
 
         B e v e r a g e s                             1   S K U 0 2 5       R o s e   S h a r b a t   7 5 0 m l                   3 8 8 1 . 5 6                     1 0 0 9 2 0 4 . 8 5                     3 3 0 7 1 7 3 . 4 9                               3 0 . 5 2 
 
         B e v e r a g e s                             2   S K U 0 2 4     C o c o n u t   W a t e r   2 0 0 m l                   2 6 0 7 . 2 4                       8 6 0 3 8 8 . 7 4                     3 3 0 7 1 7 3 . 4 9                               2 6 . 0 2 
 
         B e v e r a g e s                             3   S K U 0 2 2       F i l t e r   C o f f e e   2 5 0 g                   4 9 0 7 . 6 2                       7 6 0 6 8 0 . 7 7                     3 3 0 7 1 7 3 . 4 9                               2 3 . 0 0 
 
 D i y a s   &   D e c o r                             1   S K U 0 1 2       R a n g o l i   C o l o u r   S e t                   2 2 3 0 . 5 6                     1 0 7 0 6 7 0 . 3 1                     2 8 8 4 1 4 0 . 8 3                               3 7 . 1 2 
 
 D i y a s   &   D e c o r                             2   S K U 0 1 1   C l a y   D i y a   P a c k   o f   1 2                   1 6 4 1 . 4 6                       8 7 8 1 8 2 . 8 7                     2 8 8 4 1 4 0 . 8 3                               3 0 . 4 5 
 
 D i y a s   &   D e c o r                             3   S K U 0 1 5     T o r a n a   D o o r   H a n g i n g                   1 6 1 7 . 2 3                       3 6 3 8 7 6 . 3 4                     2 8 8 4 1 4 0 . 8 3                               1 2 . 6 2 
 
       D r y   F r u i t s                             1   S K U 0 0 6                   A l m o n d s   5 0 0 g                   1 8 1 1 . 9 3                     1 9 3 8 7 6 8 . 0 7                     7 9 1 5 1 9 1 . 3 7                               2 4 . 4 9 
 
       D r y   F r u i t s                             2   S K U 0 0 7                   C a s h e w s   5 0 0 g                   1 8 3 0 . 2 4                     1 8 9 4 2 9 3 . 3 6                     7 9 1 5 1 9 1 . 3 7                               2 3 . 9 3 
 
       D r y   F r u i t s                             3   S K U 0 0 8                   R a i s i n s   5 0 0 g                   1 7 4 9 . 0 8                     1 6 0 9 1 5 2 . 3 6                     7 9 1 5 1 9 1 . 3 7                               2 0 . 3 3 
 
               S n a c k s                             1   S K U 0 1 6           N a m k e e n   M i x   4 0 0 g                   6 0 5 3 . 9 8                     1 1 1 9 9 8 6 . 1 9                     3 0 5 6 0 7 8 . 6 5                               3 6 . 6 5 
 
               S n a c k s                             2   S K U 0 2 0     M a s a l a   P e a n u t s   2 0 0 g                   3 2 8 6 . 5 6                       5 9 1 5 8 1 . 1 4                     3 0 5 6 0 7 8 . 6 5                               1 9 . 3 6 
 
               S n a c k s                             3   S K U 0 1 8                     C h a k l i   2 5 0 g                   4 5 3 0 . 7 1                       4 7 5 7 2 5 . 0 3                     3 0 5 6 0 7 8 . 6 5                               1 5 . 5 7 
 
             S t a p l e s                             1   S K U 0 2 9                         S u g a r   1 k g                   5 4 7 5 . 3 8                     3 4 4 9 4 8 7 . 3 1                   1 2 1 3 6 5 8 1 . 1 2                               2 8 . 4 2 
 
             S t a p l e s                             2   S K U 0 2 6           S u n f l o w e r   O i l   1 L                   3 4 4 7 . 4 4                     2 9 8 2 0 3 7 . 9 1                   1 2 1 3 6 5 8 1 . 1 2                               2 4 . 5 7 
 
             S t a p l e s                             3   S K U 0 3 0                       G h e e   5 0 0 m l                   4 8 1 8 . 3 0                     2 7 9 4 6 1 1 . 3 2                   1 2 1 3 6 5 8 1 . 1 2                               2 3 . 0 3 
 
               S w e e t s                             1   S K U 0 0 5           R a s g u l l a   T i n   1 k g                   2 3 4 4 . 5 6                     1 5 8 2 5 7 8 . 8 3                     5 6 7 1 5 9 7 . 8 5                               2 7 . 9 0 
 
               S w e e t s                             2   S K U 0 0 4   M o t i c h o o r   L a d o o   5 0 0 g                   2 8 3 0 . 2 7                     1 2 7 3 6 2 0 . 0 9                     5 6 7 1 5 9 7 . 8 5                               2 2 . 4 6 
 
               S w e e t s                             3   S K U 0 0 2             S o a n   P a p d i   5 0 0 g                   1 5 2 0 . 0 9                     1 2 5 4 0 7 6 . 0 5                     5 6 7 1 5 9 7 . 8 5                               2 2 . 1 1 
 
 
 = = =   p y t h o n   b a c k t e s t . p y   = = = 
 
 = = =   C 1 :   H I S T O R I C A L   B A C K T E S T I N G   = = = 
 
 
 
 O r i g i n :   9 4 
 
 F o r e c a s t   r o w s :   1 2 0 
 
 D i s t i n c t   S K U s :   3 0 
 
 M o d e l   M A P E :   9 . 7 0 4 
 
 N o - u p l i f t   M A P E :   2 5 . 5 5 1 5 
 
 
 
 O r i g i n :   1 1 3 
 
 F o r e c a s t   r o w s :   1 2 0 
 
 D i s t i n c t   S K U s :   3 0 
 
 M o d e l   M A P E :   8 . 6 0 6 4 
 
 N o - u p l i f t   M A P E :   1 2 . 1 3 6 3 
 
 
 
 O r i g i n :   1 3 4 
 
 F o r e c a s t   r o w s :   1 2 0 
 
 D i s t i n c t   S K U s :   3 0 
 
 M o d e l   M A P E :   8 . 1 3 0 1 
 
 N o - u p l i f t   M A P E :   1 0 . 9 8 0 4 
 
 
 
 = = =   B A C K T E S T   V E R I F I C A T I O N   = = = 
 
 T o t a l   b a c k t e s t   r o w s :   3 6 0 
 
 D i s t i n c t   o r i g i n s :   3 
 
 D i s t i n c t   S K U s :   3 0 
 
 M i s s i n g   a c t u a l   v a l u e s :   0 
 
 D u p l i c a t e   p r e d i c t i o n s :   0 
 
 S a v e d :   o u t p u t s / b a c k t e s t . c s v 
 
 
 
 = = =   C 2 :   O V E R A L L   A C C U R A C Y   = = = 
 
 a p e _ m o d e l                   8 . 8 1 3 5 
 
 a p e _ n o _ u p l i f t         1 6 . 2 2 2 7 
 
 M A P E   r e d u c t i o n   ( % ) :   4 5 . 6 7 2 
 
 
 
 = = =   C 2 :   F E S T I V E   V S   N O N - F E S T I V E   = = = 
 
                                   a p e _ m o d e l     a p e _ n o _ u p l i f t 
 
 i s _ f e s t i v e _ w e e k                                                     
 
 N o n - f e s t i v e                   7 . 6 8 6 2                   7 . 6 8 6 2 
 
 F e s t i v e                         1 0 . 3 9 1 7                 2 8 . 1 7 3 9 
 
 
 
 = = =   C 2 :   C A T E G O R Y - W I S E   A C C U R A C Y   = = = 
 
                               a p e _ m o d e l     a p e _ n o _ u p l i f t 
 
 c a t e g o r y                                                               
 
 B e v e r a g e s                   7 . 9 2 5 6                 1 1 . 0 5 3 7 
 
 D i y a s   &   D e c o r         1 0 . 0 6 7 5                 2 0 . 1 0 8 5 
 
 D r y   F r u i t s               1 0 . 0 9 7 3                 1 8 . 5 9 3 5 
 
 S n a c k s                         8 . 7 0 4 4                 1 6 . 2 7 3 6 
 
 S t a p l e s                       8 . 1 6 5 6                   9 . 2 0 9 7 
 
 S w e e t s                         7 . 9 2 0 6                 2 2 . 0 9 7 5 
 
 
 
 = = =   C 3 :   R E L A T I V E   E R R O R   S T A T I S T I C S   = = = 
 
 O b s e r v a t i o n s :   3 6 0 
 
 M e a n   r e l a t i v e   e r r o r   ( m u ) :   0 . 0 1 9 2 0 3 
 
 S t a n d a r d   d e v i a t i o n   ( s ) :   0 . 1 1 1 4 9 5 
 
 W i t h i n   m u   + / -   1 s   ( % ) :   6 6 . 9 4 4 4 
 
 E m p i r i c a l   b e n c h m a r k :   6 8 % 
 
 W i t h i n   m u   + / -   2 s   ( % ) :   9 6 . 9 4 4 4 
 
 E m p i r i c a l   b e n c h m a r k :   9 5 % 
 
 A c t u a l s   i n s i d e   a c c u r a c y   b a n d   ( % ) :   9 6 . 6 6 6 7 
 
 L o w e r   f a c t o r :   0 . 8 0 0 6 7 2 
 
 U p p e r   f a c t o r :   1 . 2 3 7 7 3 4 
 
 
 
 = = =   C 3 :   W E E K L Y   F O R E C A S T   W I T H   B O U N D S   = = = 
 
                   l o w e r _ u n i t s     f o r e c a s t _ u n i t s     u p p e r _ u n i t s     f o r e c a s t _ v a l u e _ i n r 
 
 w e e k _ n o                                                                                                                             
 
 1 4 5                   1 4 0 9 4 . 8 2                 1 7 6 0 3 . 7 3           2 1 7 8 8 . 7 4                     6 9 0 8 8 9 0 . 5 2 
 
 1 4 6                   1 9 0 1 6 . 7 9                 2 3 7 5 1 . 0 2           2 9 3 9 7 . 4 5                     9 5 9 2 9 9 4 . 6 6 
 
 1 4 7                   2 3 9 0 1 . 4 2                 2 9 8 5 1 . 6 8           3 6 9 4 8 . 4 5                   1 2 2 2 2 8 9 9 . 3 6 
 
 1 4 8                   1 3 2 1 1 . 7 4                 1 6 5 0 0 . 8 0           2 0 4 2 3 . 6 1                     6 2 4 5 9 7 8 . 7 7 
 
 
 
 = = =   F O U R - W E E K   C L U S T E R   T O T A L   = = = 
 
 L o w e r   u n i t s :   7 0 2 2 4 . 7 6 
 
 F o r e c a s t   u n i t s :   8 7 7 0 7 . 2 3 
 
 U p p e r   u n i t s :   1 0 8 5 5 8 . 2 6 
 
 L o w e r   v a l u e   I N R :   2 8 0 0 0 1 2 5 . 8 8 
 
 F o r e c a s t   v a l u e   I N R :   3 4 9 7 0 7 6 3 . 3 1 
 
 U p p e r   v a l u e   I N R :   4 3 2 8 4 5 1 8 . 5 8 
 
 
 
 = = =   F I N A L   B A N D   V E R I F I C A T I O N   = = = 
 
 F o r e c a s t   r o w s :   1 2 0 
 
 M i s s i n g   l o w e r   b o u n d s :   0 
 
 M i s s i n g   u p p e r   b o u n d s :   0 
 
 I n v a l i d   b o u n d   o r d e r :   0 
 
 U p d a t e d :   o u t p u t s / f o r e c a s t _ n e x t 4 w . c s v 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 4 _ d r a f t _ o r i g i n a l . s q l   o u t p u t s / d r a f t _ b e f o r e . c s v   = = = 
 
           c a t e g o r y     d i w a l i _ w e e k _ u n i t s     b a s e _ u n i t s     u p l i f t 
 
         B e v e r a g e s                           3 4 1 5 . 0             3 0 3 6 . 0         1 . 1 2 
 
 D i y a s   &   D e c o r                           1 9 0 5 . 0             1 2 8 0 . 0         1 . 4 9 
 
       D r y   F r u i t s                           1 9 5 3 . 0             1 1 9 2 . 0         1 . 6 4 
 
               S n a c k s                           4 8 2 9 . 0             3 5 4 5 . 0         1 . 3 6 
 
             S t a p l e s                           4 1 1 2 . 0             4 0 3 4 . 0         1 . 0 2 
 
               S w e e t s                           2 3 6 2 . 0             1 6 0 0 . 0         1 . 4 8 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 5 _ a u d i t _ c h e c k s . s q l   o u t p u t s / a u d i t _ c h e c k s . c s v   = = = 
 
                                         a u d i t _ c h e c k     r e s u l t 
 
                   U n m a t c h e d   r a w   S K U   r o w s         2 1 4 9 
 
                       E x a c t   d u p l i c a t e   r o w s             5 0 
 
   I n v a l i d   d a i l y   u n i t s   a b o v e   1 0 0 0             1 2 
 
                 M i s s i n g   r a w   d a i l y   u n i t s           2 4 2 
 
 F e s t i v e   w e e k s   i n   d r a f t   b a s e l i n e               4 
 
           A c t u a l   D i w a l i   w e e k   i n   2 0 2 4             9 6 
 
                             D r a f t   t a r g e t   w e e k             9 5 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 6 _ d r a f t _ c o r r e c t e d . s q l   o u t p u t s / d r a f t _ a f t e r . c s v   = = = 
 
           c a t e g o r y     d i w a l i _ w e e k _ u n i t s     b a s e _ u n i t s     u p l i f t 
 
         B e v e r a g e s                         3 9 7 0 . 0 0           3 3 8 3 . 2 6         1 . 1 7 
 
 D i y a s   &   D e c o r                         3 0 3 3 . 1 7             9 4 1 . 5 7         3 . 2 2 
 
       D r y   F r u i t s                         2 6 8 9 . 0 0           1 1 8 4 . 0 0         2 . 2 7 
 
               S n a c k s                         6 8 1 3 . 1 7           3 6 8 3 . 1 0         1 . 8 5 
 
             S t a p l e s                         5 1 6 2 . 0 0           4 0 5 9 . 5 5         1 . 2 7 
 
               S w e e t s                         3 6 7 0 . 0 0           1 4 9 2 . 6 0         2 . 4 6 
 
 
 = = =   p y t h o n   r u n _ s q l . p y   s q l / 0 3 _ c o l d _ s t a r t . s q l   o u t p u t s / c o l d _ s t a r t _ s k u s . c s v   = = = 
 
 s k u _ i d                                 s k u _ n a m e             c a t e g o r y     n _ w e e k s 
 
 S K U 0 3 1   D a r k   C h o c o l a t e   G i f t   B o x                 S w e e t s                 2 
 
 S K U 0 3 2       S u g a r - F r e e   M i t h a i   B o x                 S w e e t s                 2 
 
 S K U 0 3 3               E c o   C l a y   D i y a   S e t   D i y a s   &   D e c o r                 2 
 
 
 = = =   p y t h o n   c o l d _ s t a r t . p y   = = = 
 
 = = =   E 3 ( b ) :   C O L D - S T A R T   F O R E C A S T   = = = 
 
 s k u _ i d     w e e k _ n o   f e s t i v a l _ l a b e l     n _ w e e k s     b a s e l i n e _ u n i t s     m u l t i p l i e r     f o r e c a s t _ u n i t s     p r i c e _ i n r     v a l u e _ i n r 
 
 S K U 0 3 1             1 4 5                         N a N                 2                       6 1 3 . 0                 1 . 0 0                     6 1 3 . 0 0                 6 2 5     3 8 3 1 2 5 . 0 0 
 
 S K U 0 3 1             1 4 6     D i w a l i   r u n - u p                 2                       6 1 3 . 0                 1 . 6 4                   1 0 0 2 . 4 3                 6 2 5     6 2 6 5 1 7 . 1 9 
 
 S K U 0 3 1             1 4 7                   D i w a l i                 2                       6 1 3 . 0                 2 . 4 5                   1 4 9 9 . 4 4                 6 2 5     9 3 7 1 4 8 . 3 5 
 
 S K U 0 3 1             1 4 8         P o s t - D i w a l i                 2                       6 1 3 . 0                 0 . 7 1                     4 3 4 . 9 1                 6 2 5     2 7 1 8 2 0 . 2 0 
 
 S K U 0 3 2             1 4 5                         N a N                 2                       5 0 5 . 5                 1 . 0 0                     5 0 5 . 5 0                 4 8 0     2 4 2 6 4 0 . 0 0 
 
 S K U 0 3 2             1 4 6     D i w a l i   r u n - u p                 2                       5 0 5 . 5                 1 . 6 4                     8 2 6 . 6 3                 4 8 0     3 9 6 7 8 4 . 6 8 
 
 S K U 0 3 2             1 4 7                   D i w a l i                 2                       5 0 5 . 5                 2 . 4 5                   1 2 3 6 . 4 9                 4 8 0     5 9 3 5 1 3 . 0 2 
 
 S K U 0 3 2             1 4 8         P o s t - D i w a l i                 2                       5 0 5 . 5                 0 . 7 1                     3 5 8 . 6 4                 4 8 0     1 7 2 1 4 8 . 6 5 
 
 S K U 0 3 3             1 4 5                         N a N                 2                       3 0 4 . 5                 1 . 0 0                     3 0 4 . 5 0                 1 8 5       5 6 3 3 2 . 5 0 
 
 S K U 0 3 3             1 4 6     D i w a l i   r u n - u p                 2                       3 0 4 . 5                 2 . 3 7                     7 2 0 . 9 0                 1 8 5     1 3 3 3 6 7 . 1 1 
 
 S K U 0 3 3             1 4 7                   D i w a l i                 2                       3 0 4 . 5                 3 . 3 5                   1 0 2 0 . 0 2                 1 8 5     1 8 8 7 0 4 . 2 4 
 
 S K U 0 3 3             1 4 8         P o s t - D i w a l i                 2                       3 0 4 . 5                 0 . 7 4                     2 2 5 . 2 2                 1 8 5       4 1 6 6 5 . 3 5 
 
 
 
 = = =   S K U - W I S E   S U M M A R Y   = = = 
 
                 t o t a l _ f o r e c a s t _ u n i t s     t o t a l _ v a l u e _ i n r 
 
 s k u _ i d                                                                               
 
 S K U 0 3 1                               3 5 4 9 . 7 8               2 2 1 8 6 1 0 . 7 4 
 
 S K U 0 3 2                               2 9 2 7 . 2 6               1 4 0 5 0 8 6 . 3 5 
 
 S K U 0 3 3                               2 2 7 0 . 6 4                 4 2 0 0 6 9 . 2 0 
 
 
 
 = = =   C O L D - S T A R T   V E R I F I C A T I O N   = = = 
 
 F o r e c a s t   r o w s :   1 2 
 
 D i s t i n c t   S K U s :   3 
 
 F o r e c a s t   w e e k s :   [ 1 4 5 ,   1 4 6 ,   1 4 7 ,   1 4 8 ] 
 
 T o t a l   f o r e c a s t   u n i t s :   8 7 4 7 . 6 8 
 
 T o t a l   f o r e c a s t   v a l u e   I N R :   4 0 4 3 7 6 6 . 2 8 
 
 M i s s i n g   f o r e c a s t s :   0 
 
 S a v e d :   o u t p u t s / f o r e c a s t _ c o l d _ s t a r t . c s v 
 
 
 = = =   p y t h o n   c o l d _ s t a r t _ c h e c k . p y   = = = 
 
 = = =   E 3 ( c ) :   N A V R A T R I   R E A L I T Y   C H E C K   = = = 
 
 s k u _ i d             c a t e g o r y     w e e k _ n o     n _ w e e k s     b a s e l i n e _ u n i t s     m u l t i p l i e r     a c t u a l _ u n i t s     p r e d i c t e d _ u n i t s           a p e 
 
 S K U 0 3 1                 S w e e t s             1 4 3                 2                       6 1 3 . 0             1 . 2 4 7 6                   8 8 6 . 0                   7 6 4 . 7 7 6 4   1 3 . 6 8 2 1 
 
 S K U 0 3 1                 S w e e t s             1 4 4                 2                       6 1 3 . 0             1 . 2 4 7 6                   7 1 8 . 0                   7 6 4 . 7 7 6 4     6 . 5 1 4 8 
 
 S K U 0 3 2                 S w e e t s             1 4 3                 2                       5 0 5 . 5             1 . 2 4 7 6                   8 0 4 . 0                   6 3 0 . 6 5 9 8   2 1 . 5 5 9 7 
 
 S K U 0 3 2                 S w e e t s             1 4 4                 2                       5 0 5 . 5             1 . 2 4 7 6                   7 9 1 . 0                   6 3 0 . 6 5 9 8   2 0 . 2 7 0 6 
 
 S K U 0 3 3   D i y a s   &   D e c o r             1 4 3                 2                       3 0 4 . 5             1 . 1 0 8 0                   4 0 9 . 0                   3 3 7 . 3 9 7 7   1 7 . 5 0 6 7 
 
 S K U 0 3 3   D i y a s   &   D e c o r             1 4 4                 2                       3 0 4 . 5             1 . 1 0 8 0                   3 7 0 . 0                   3 3 7 . 3 9 7 7     8 . 8 1 1 4 
 
 
 
 = = =   S K U - W I S E   M A P E   = = = 
 
 s k u _ i d 
 
 S K U 0 3 1         1 0 . 0 9 8 5 
 
 S K U 0 3 2         2 0 . 9 1 5 1 
 
 S K U 0 3 3         1 3 . 1 5 9 1 
 
 
 
 = = =   R E A L I T Y   C H E C K   V E R I F I C A T I O N   = = = 
 
 T o t a l   o b s e r v a t i o n s :   6 
 
 D i s t i n c t   S K U s :   3 
 
 O v e r a l l   M A P E :   1 4 . 7 2 4 2 
 
 M i s s i n g   A P E :   0 
 
 
 
 I n t e r p r e t a t i o n : 
 
 T h e   c a t e g o r y   m u l t i p l i e r s   a l r e a d y   i n c l u d e   N a v r a t r i   w e e k s   1 4 3   a n d   1 4 4   f o r   t h e   3 0   m a i n   S K U s . 
 
 T h e r e f o r e ,   t h i s   i s   a   r e a l i t y   c h e c k ,   n o t   a n   i n d e p e n d e n t   o u t - o f - s a m p l e   b a c k t e s t . 
 
 S a v e d :   o u t p u t s / c o l d _ s t a r t _ n a v r a t r i _ c h e c k . c s v 
 
 
 = = =   p y t h o n   c o l d _ s t a r t _ i n t e r v a l s . p y   = = = 
 
 = = =   E 3 ( d ) :   B A S E L I N E   I N T E R V A L S   = = = 
 
 s k u _ i d     n _ w e e k s     b a s e l i n e _ u n i t s     s a m p l e _ s d     s t a n d a r d _ e r r o r     m a r g i n     l o w e r _ b a s e l i n e     u p p e r _ b a s e l i n e 
 
 S K U 0 3 1                 2                       6 1 3 . 0         5 9 . 3 9 7 0                         4 2 . 0       8 2 . 3 2                     5 3 0 . 6 8                     6 9 5 . 3 2 
 
 S K U 0 3 2                 2                       5 0 5 . 5         8 4 . 1 4 5 7                         5 9 . 5     1 1 6 . 6 2                     3 8 8 . 8 8                     6 2 2 . 1 2 
 
 S K U 0 3 3                 2                       3 0 4 . 5         4 3 . 1 3 3 5                         3 0 . 5       5 9 . 7 8                     2 4 4 . 7 2                     3 6 4 . 2 8 
 
 
 
 = = =   S T A T I S T I C A L   V E R I F I C A T I O N   = = = 
 
 T o t a l   S K U s :   3 
 
 S a m p l e   s i z e   p e r   S K U :   2 
 
 S t a n d a r d   d e v i a t i o n :   s a m p l e   ( d d o f = 1 ) 
 
 N o r m a l   m u l t i p l i e r :   1 . 9 6 
 
 t - m u l t i p l i e r :   1 2 . 7 1 
 
 I n t e r v a l   w i d t h   r a t i o :   6 . 4 8 
 
 
 
 = = =   I N T E R P R E T A T I O N   = = = 
 
 T r u s t   t h e s e   t h r e e   f o r e c a s t s   l e s s   t h a n   t h e   3 0   m a i n   S K U   f o r e c a s t s   b e c a u s e   e a c h   c o l d - s t a r t   b a s e l i n e   u s e s   o n l y   t w o   n o n - f e s t i v e   w e e k s .   T h e   i n t e r v a l s   d e s c r i b e   b a s e l i n e   u n c e r t a i n t y ,   n o t   f u t u r e   d e m a n d   p r e d i c t i o n   b o u n d s .   W i t h   n   =   2 ,   a   t - m u l t i p l i e r   o f   1 2 . 7 1   r a t h e r   t h a n   1 . 9 6   w o u l d   m a k e   e a c h   i n t e r v a l   a b o u t   6 . 5   t i m e s   w i d e r ,   s o   t h e s e   i n t e r v a l s   a r e   o p t i m i s t i c . 
 
 
 
 S a v e d :   o u t p u t s / c o l d _ s t a r t _ i n t e r v a l s . c s v 
 
 
```
