
# D2: AI Draft Audit

## Objective

Audit the supplied AI-generated SQL draft for calculating
category-level Diwali uplift for 2024.

The original query was executed without correcting its logic.
Six defects were identified using numerical evidence.

## 1. Original Draft Execution

SQL file: sql/04_draft_original.sql

Run command:

```powershell
python run_sql.py sql/04_draft_original.sql outputs/draft_before.csv
```

### Original Results

| Category | Diwali week units (draft label) | Baseline units | Uplift |
|---|---:|---:|---:|
| Beverages | 3415 | 3036 | 1.12 |
| Diyas & Decor | 1905 | 1280 | 1.49 |
| Dry Fruits | 1953 | 1192 | 1.64 |
| Snacks | 4829 | 3545 | 1.36 |
| Staples | 4112 | 4034 | 1.02 |
| Sweets | 2362 | 1600 | 1.48 |

These results are uncorrected and should not be used
for inventory planning.

## 2. Defect Identification and Evidence

Evidence query: sql/05_audit_checks.sql

Run command:

```powershell
python run_sql.py sql/05_audit_checks.sql outputs/audit_checks.csv
```

### Defect 1: Incorrect SKU Join

Problem:
The original query joins raw SKU IDs directly with
sku_master without standardizing spaces and letter case.

Proof:

```sql
SELECT COUNT(*)
FROM raw_daily_sales d
LEFT JOIN sku_master s
ON d.sku_id = s.sku_id
WHERE s.sku_id IS NULL;
```

Result: 2149 unmatched raw rows.

Fix:
Use weekly_demand, which contains standardized SKU IDs
from the cleaned daily sales table.

### Defect 2: Duplicate Records

Problem:
The original query does not remove exact duplicate rows.

Proof:

```sql
SELECT COUNT(*) -
    (SELECT COUNT(*) FROM
        (SELECT DISTINCT * FROM raw_daily_sales))
FROM raw_daily_sales;
```

Result: 50 duplicate rows.

Fix:
Remove exact duplicates before calculating weekly demand.

### Defect 3: Invalid Sales Quantities

Problem:
The original query does not exclude invalid daily
sales quantities above 1000 units.

Proof:

```sql
SELECT COUNT(*)
FROM raw_daily_sales
WHERE units_sold > 1000;
```

Result: 12 invalid daily quantities.

Fix:
Replace invalid quantities with missing values
during data cleaning.

### Defect 4: Incorrect Weekly Aggregation

Problem:
The original query uses SUM of raw daily units
instead of the R1 weekly demand calculation.

Proof:

```sql
SELECT COUNT(*)
FROM raw_daily_sales
WHERE units_sold IS NULL;
```

Result: 242 missing raw daily quantities.

Missing observations make a simple daily sum
inappropriate as an estimate of full-week demand.

Fix:
Apply R1 at SKU-week level:

weekly_units = 7 x AVG(non-null daily units)

Then sum the cleaned SKU-level weekly demand
to obtain category-level weekly demand.

### Defect 5: Festive Weeks Included in Baseline

Problem:
The original baseline includes festive weeks,
which violates the non-festive baseline requirement.

Proof:

```sql
SELECT COUNT(DISTINCT week_no)
FROM calendar
WHERE week_no BETWEEN 83 AND 94
AND is_festive_week = 1;
```

Result: 4 festive weeks in the original baseline window.

Fix:
Filter baseline observations using:

is_festive_week = 0

### Defect 6: Incorrect Diwali Target Week

Problem:
The original query selects week 95 instead of
the actual Diwali week in 2024.

Proof:

```sql
SELECT DISTINCT week_no
FROM calendar
WHERE festival_label = 'Diwali'
AND date LIKE '2024-%';
```

Result: Week 96.

The original query uses week 95.

Fix:
Identify the target week from the calendar table.

The correct 12-week baseline window is weeks 84 to 95,
excluding festive weeks.

## 3. Numerical Evidence Summary

| Audit check | Result |
|---|---:|
| Unmatched raw SKU rows | 2149 |
| Exact duplicate rows | 50 |
| Invalid daily units above 1000 | 12 |
| Missing raw daily units | 242 |
| Festive weeks in draft baseline | 4 |
| Actual Diwali week in 2024 | 96 |
| Original draft target week | 95 |

These counts describe the audited raw dataset and
calendar. They do not individually measure the impact
of each defect on the final uplift.

## 4. Corrected SQL Query

SQL file: sql/06_draft_corrected.sql

Run command:

```powershell
python run_sql.py sql/06_draft_corrected.sql outputs/draft_after.csv
```

The corrected query uses cleaned weekly_demand,
joins the SKU master, identifies the actual Diwali
week from the calendar and excludes festive weeks
from the preceding 12-week baseline.

Category uplift =
Diwali-week category units / average non-festive
weekly category units.

This category-level ratio answers the D2 audit question.
It is different from the R4 multiplier in Part B,
which averages individual eligible SKU-week ratios.

### Corrected Results

| Category | Diwali week units | Baseline units | Uplift |
|---|---:|---:|---:|
| Beverages | 3970.00 | 3383.26 | 1.17 |
| Diyas & Decor | 3033.17 | 941.57 | 3.22 |
| Dry Fruits | 2689.00 | 1184.00 | 2.27 |
| Snacks | 6813.17 | 3683.10 | 1.85 |
| Staples | 5162.00 | 4059.55 | 1.27 |
| Sweets | 3670.00 | 1492.60 | 2.46 |

## 5. Before-and-After Comparison

| Category | Original uplift | Corrected uplift | Difference |
|---|---:|---:|---:|
| Beverages | 1.12 | 1.17 | 0.05 |
| Diyas & Decor | 1.49 | 3.22 | 1.73 |
| Dry Fruits | 1.64 | 2.27 | 0.63 |
| Snacks | 1.36 | 1.85 | 0.49 |
| Staples | 1.02 | 1.27 | 0.25 |
| Sweets | 1.48 | 2.46 | 0.98 |

Differences are calculated from the displayed
two-decimal uplift values.

## 6. Interpretation

The corrected uplift values differ because the query
uses cleaned SKU-level weekly demand, the actual Diwali
week and a non-festive baseline instead of unclean
daily records and incorrect calendar filters.

Diyas & Decor shows the largest combined correction,
increasing from 1.49 to 3.22, a difference of 1.73.

## 7. Validation

- Original query executed successfully.
- Six defects identified with numerical evidence.
- All six defects addressed in the corrected workflow.
- Corrected query executed successfully.
- All six categories compared.
- Before-and-after values verified using pandas.
- No numerical results were invented.

## 8. Reproducible Outputs

- sql/04_draft_original.sql
- sql/05_audit_checks.sql
- sql/06_draft_corrected.sql
- outputs/draft_before.csv
- outputs/audit_checks.csv
- outputs/draft_after.csv

## Conclusion

Successful SQL execution does not guarantee analytical
correctness. AI-generated queries must be checked against
data quality rules, calendar definitions, aggregation
requirements and actual numerical evidence before use.


@'

## D3. Reusable Prompt Library Entry

### Name

Verified Festive Demand and SQL Uplift Analysis

### Use When

Use this prompt when generating or reviewing SQL
queries for festive demand forecasting, historical
festival uplift and category-level demand multipliers.

### Inputs

- {weekly_demand_table}
- {sku_master_table}
- {calendar_table}
- {table_columns_and_types}
- {forecast_origin}
- {target_year}
- {festival_label}
- {baseline_window_weeks}
- {minimum_non_festive_weeks}
- {aggregation_method}
- {required_output_columns}

### Prompt

#### Task

Generate a SQLite query to calculate festive demand
uplift using the supplied tables and business rules.

#### Context

Use {weekly_demand_table}, {sku_master_table}
and {calendar_table}.

The available schema is {table_columns_and_types}.

The forecast origin is {forecast_origin}.

The target festival is {festival_label}
in {target_year}.

Use a baseline window of {baseline_window_weeks}
weeks and require {minimum_non_festive_weeks}
valid non-festive weeks for SKU-level eligibility.

#### Constraints

1. Use only the listed tables and columns.
2. List assumptions instead of guessing.
3. Use standardized SKU identifiers.
4. Remove exact duplicates before aggregation.
5. Exclude invalid daily quantities above 1000.
6. Preserve missing quantities as missing.
7. Calculate weekly demand as seven times the
   average of non-null daily units at SKU-week level.
8. Exclude festive weeks from the baseline.
9. Identify the target festival week from the calendar.
10. Use only historical sales available at the origin.
11. Follow {aggregation_method} exactly.
12. Do not confuse category-level aggregate uplift
    with the mean of individual SKU-week ratios.
13. Do not invent numerical results.
14. Protect against division by zero.

#### Format

Return:

- Assumptions
- Executable SQLite query using CTEs
- Explanation of the query logic
- Required columns: {required_output_columns}
- Numerical validation queries
- Data quality and leakage checks

### Check Before Sending

- [ ] Verify that SKU identifiers match the SKU master.
      D2 evidence: 2149 unmatched raw rows.

- [ ] Verify that exact duplicates have been removed.
      D2 evidence: 50 duplicate rows.

- [ ] Verify that invalid daily quantities are excluded.
      D2 evidence: 12 quantities above 1000.

- [ ] Verify that missing values are not treated as zero
      and that R1 weekly aggregation is used.
      D2 evidence: 242 missing raw daily quantities.

- [ ] Verify that festive weeks are excluded
      from the baseline.
      D2 evidence: 4 festive weeks in the draft baseline.

- [ ] Verify the target festival week using the calendar.
      D2 evidence: Diwali 2024 is week 96, not week 95.

- [ ] Verify that the baseline window ends before
      the target week.

- [ ] Verify the minimum baseline eligibility rule
      when calculating SKU-level multipliers.

- [ ] Verify that no future sales observations are used.

- [ ] Verify the required aggregation method.

- [ ] Verify that every reported number is supported
      by an executed query or generated CSV.

### Last Updated

2026-12-17

### Validation Note

This reusable prompt incorporates all six defects
identified and addressed in the D2 SQL audit.

AI-generated SQL must be executed and independently
checked before its results are used for decisions.

'@ | Add-Content -Path .\ai\prompt_library.md -Encoding UTF8
