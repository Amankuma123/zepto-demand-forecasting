# E4: AI Usage and Verification Log

## Project: Zepto SKU-Level Demand Forecasting

**AI tool:** OpenAI ChatGPT

**Purpose:** Assistance with Python, SQL, statistical analysis, debugging, documentation and repository preparation.

AI-generated suggestions were checked against the assignment rules and local execution results.

## Task-wise AI Usage

| Task | AI Tool | What I Asked | What I Checked | What I Changed |
|---|---|---|---|---|
| Data generation | ChatGPT | Explain the supplied generator and execution steps | 30,374 raw rows generated | No intentional changes to supplied generator |
| A1 | ChatGPT | Write the data cleaning script | 50 duplicates, 12 invalid quantities, 254 blanks, 33 clean SKUs | Applied ordered cleaning rules and preserved missing values |
| A2 | ChatGPT | Write weekly demand SQL | 4,332 weekly records | Used seven times average non-null daily sales |
| A3 | ChatGPT | Prepare cleaning documentation | Reconciled row counts and missing values | Documented why missing sales must remain blank |
| B1 | ChatGPT | Implement baseline and festive multipliers | Minimum history and historical origin restrictions | Excluded festive weeks from baselines |
| B2 | ChatGPT | Generate four-week forecasts | 120 rows, 30 SKUs and weeks 145–148 | Excluded three cold-start SKUs |
| B3 | ChatGPT | Rank SKUs using SQL window functions | 18 rows across six categories | Included category value shares |
| C1 | ChatGPT | Implement historical backtesting | 360 observations and three origins | Removed accidentally duplicated Python code |
| C2 | ChatGPT | Calculate and interpret MAPE | Model MAPE 8.8135% versus 16.2227% without uplift | Separated festive, non-festive and category results |
| C3 | ChatGPT | Calculate statistical accuracy bounds | Relative error statistics and 96.6667% historical coverage | Used sample standard deviation and avoided guaranteed coverage claims |
| D1 | ChatGPT | Create a structured SQL-generation prompt | Schema, constraints and forecast rules | Added explicit assumptions and historical data restrictions |
| D2 | ChatGPT | Audit the supplied incorrect SQL draft | Six defects supported by SQL results | Corrected joins, duplicates, invalid quantities, weekly aggregation, festive baseline filtering and target week |
| D3 | ChatGPT | Create a reusable prompt entry | Required fields and defect checklist | Added checks covering all six identified defects |
| E1 | ChatGPT | Draft the decision memo | Top five SKUs, historical forecast totals, 270 words and four headings | Kept cold-start value separate and used a demand-band planning ceiling |
| E2 | ChatGPT | Prepare the model card | 334 words, accuracy figures, three risks and three limitations | Labelled monitoring thresholds as proposed |
| E3(a) | ChatGPT | Identify cold-start SKUs using SQL | Three SKUs with two non-festive weeks each | Applied the fewer-than-four-weeks rule |
| E3(b) | ChatGPT | Generate cold-start forecasts | 12 rows and INR 4,043,766.28 total value | Used separate baselines and category multipliers |
| E3(c) | ChatGPT | Perform the Navratri reality check | Six observations and 14.7242% MAPE | Clarified that the check is not independent backtesting |
| E3(d) | ChatGPT | Calculate baseline uncertainty intervals | Sample SD, n = 2 and interval width ratio of 6.48 | Explained why normal-based intervals are optimistic |
| E4 | ChatGPT | Prepare the AI usage log | Compared entries with completed project tasks | Documented AI assistance, checks and corrections |
| E5 | ChatGPT | Assist with reproducibility and repository preparation | Verified 15 CSV row counts, forecast totals, pipeline execution and 17 custom function docstrings | Added run order, requirements, gitignore and actual execution output; retained supplied scripts unchanged |

## My Contribution

I set up the project environment, organized the repository structure and executed Python scripts and SQL queries locally.

I used AI assistance for coding, debugging and documentation. I verified row counts, forecast results and statistical calculations against assignment requirements and applied necessary corrections.

I maintained project files, checked documentation word limits and prepared the repository for submission.

AI provided guidance, while I performed local execution and output verification.

## Verification Approach

- Executed Python scripts and SQL queries locally.
- Compared terminal results with assignment acceptance criteria.
- Checked row counts, distinct SKUs and missing values.
- Used generated CSV results rather than unverified AI estimates.
- Recorded corrections and statistical limitations.

## Analysis Limits

- The dataset is synthetic and cannot establish actual Zepto operational performance.
- Each festival has limited historical observations.
- Cold-start SKUs have only two non-festive baseline weeks.
- Historical accuracy does not guarantee future forecast performance.
- The Navratri reality check is not an independent out-of-sample backtest.
- The data cannot establish the causal effects of promotions, stockouts, competitor activity or operational constraints.
- Forecast sales value is not profit because cost and margin information are unavailable.

