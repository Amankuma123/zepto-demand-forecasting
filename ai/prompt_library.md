
# AI Prompt Library

## D1. Structured Prompt for Festive Multipliers

### Task

Write a SQLite query to calculate category-level festive
demand multipliers for the Zepto SKU-level demand
forecasting model using rules R2, R3 and R4.

The forecast origin is week 144.

### Context

The dataset represents synthetic weekly SKU-level demand
for a Mumbai dark-store cluster.

The daily sales data has already been cleaned and
converted into weekly demand using rule R1.

Use the following tables:

Table: weekly_demand

| Column | Data type |
|---|---|
| sku_id | TEXT |
| week_no | INTEGER |
| week_start | TEXT |
| is_festive_week | INTEGER |
| festival_label | TEXT, nullable |
| weekly_units | REAL |
| price_inr | INTEGER |

Table: sku_master

| Column | Data type |
|---|---|
| sku_id | TEXT |
| sku_name | TEXT |
| category | TEXT |
| launch_date | TEXT |

Join weekly_demand and sku_master using sku_id.

### Constraints

1. Use only the columns listed above.

2. List assumptions instead of guessing.

3. Use cleaned weekly_demand, not raw_daily_sales.

4. R2 - Non-festive baseline:

   For each SKU and target week W, calculate the mean
   weekly_units from weeks W-12 through W-1.

   Include only rows where is_festive_week = 0.

   Require at least four valid non-festive weeks
   with non-null weekly_units.

   If fewer than four valid weeks exist, the SKU
   is not eligible for that target week's baseline.

5. R3 - Festive demand ratio:

   For each eligible SKU in a festive week W,
   calculate:

   festive_ratio = weekly_units / baseline_units

   Include only rows where is_festive_week = 1.

   Exclude missing or non-positive baselines
   to avoid invalid division.

6. R4 - Category-level festive multiplier:

   Group eligible festive ratios by category
   and festival_label.

   Calculate the arithmetic mean of the individual
   SKU-week festive ratios for each group.

   Include only festive observations with
   week_no <= 144.

7. Prevent data leakage. Do not use sales observations
   after the forecast origin or after the baseline
   reference week.

8. Do not treat missing demand as zero.

9. Do not hard-code festival multipliers.

10. Do not calculate the multiplier as a ratio of
    aggregated category demand. Use the mean of
    individual eligible SKU-week ratios.

11. Preserve full numerical precision during
    intermediate calculations.

12. Use SQLite-compatible SQL and readable CTEs.

### Format

Return the following:

1. A short list of assumptions.
2. One executable SQLite query using CTEs.
3. A brief explanation of each CTE.
4. A validation checklist covering baseline eligibility,
   festive filtering, joins and data leakage.

The final SQL result must contain:

| Column | Data type |
|---|---|
| category | TEXT |
| festival_label | TEXT |
| multiplier | REAL |

Return one row per category and festival_label.

Sort the output by category and festival_label.

Do not invent numerical results. Actual multiplier
values must be obtained by executing the query
against the supplied data.

## D3. Reusable Prompt Library Entry

### Name

Verified Festive Demand and SQL Uplift Analysis

### Use When

Generating or reviewing SQL queries for festive demand
forecasting and historical festival uplift.

### Inputs

- {table_names}
- {table_columns_and_types}
- {forecast_origin}
- {target_year}
- {festival_label}
- {baseline_window_weeks}
- {minimum_non_festive_weeks}
- {aggregation_method}
- {required_output_columns}

### Prompt

Task:
Generate an executable SQLite query to calculate
festive demand uplift.

Context:
Use {table_names} with {table_columns_and_types}.
The forecast origin is {forecast_origin}.
The target festival is {festival_label} in {target_year}.
Use {baseline_window_weeks} preceding weeks and
{minimum_non_festive_weeks} valid non-festive weeks
for SKU-level eligibility.

Constraints:

1. Use only the supplied tables and columns.
2. List assumptions instead of guessing.
3. Standardize SKU identifiers before joining.
4. Remove exact duplicate records.
5. Exclude invalid daily quantities above 1000.
6. Preserve missing quantities as missing.
7. Calculate weekly demand using 7 times the average
   of non-null daily units at SKU-week level.
8. Exclude festive weeks from the baseline.
9. Identify the target festival week from the calendar.
10. Do not use sales after the forecast origin.
11. Follow {aggregation_method} exactly.
12. Protect against division by zero.
13. Do not invent numerical results.

Format:

- Assumptions
- Executable SQLite query using CTEs
- Explanation of query logic
- Columns: {required_output_columns}
- Numerical validation queries

### Check Before Sending

- [ ] Verify standardized SKU identifiers.
      D2 evidence: 2149 unmatched raw rows.
- [ ] Verify duplicate removal.
      D2 evidence: 50 duplicate rows.
- [ ] Verify invalid quantity handling.
      D2 evidence: 12 quantities above 1000.
- [ ] Verify missing values and R1 aggregation.
      D2 evidence: 242 missing raw daily quantities.
- [ ] Exclude festive weeks from the baseline.
      D2 evidence: 4 festive baseline weeks.
- [ ] Verify the actual festival week.
      D2 evidence: Diwali 2024 is week 96, not 95.
- [ ] Verify baseline eligibility and date window.
- [ ] Verify that no future sales data is used.
- [ ] Verify the required aggregation method.
- [ ] Validate numerical results by executing SQL.

### Last Updated

2026-12-17

### Validation Note

This reusable prompt addresses all six defects
identified in the D2 SQL audit.

AI-generated SQL must be independently verified
before its results are used for business decisions.

