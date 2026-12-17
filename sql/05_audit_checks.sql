-- D2: Numerical evidence for draft defects

SELECT
    'Unmatched raw SKU rows' AS audit_check,
    COUNT(*) AS result
FROM raw_daily_sales d
LEFT JOIN sku_master s
    ON d.sku_id = s.sku_id
WHERE s.sku_id IS NULL

UNION ALL

SELECT
    'Exact duplicate rows',
    COUNT(*) - (
        SELECT COUNT(*)
        FROM (
            SELECT DISTINCT *
            FROM raw_daily_sales
        )
    )
FROM raw_daily_sales

UNION ALL

SELECT
    'Invalid daily units above 1000',
    COUNT(*)
FROM raw_daily_sales
WHERE units_sold > 1000

UNION ALL

SELECT
    'Missing raw daily units',
    COUNT(*)
FROM raw_daily_sales
WHERE units_sold IS NULL

UNION ALL

SELECT
    'Festive weeks in draft baseline',
    COUNT(DISTINCT week_no)
FROM calendar
WHERE week_no BETWEEN 83 AND 94
    AND is_festive_week = 1

UNION ALL

SELECT
    'Actual Diwali week in 2024',
    MIN(week_no)
FROM calendar
WHERE festival_label = 'Diwali'
    AND date LIKE '2024-%'

UNION ALL

SELECT
    'Draft target week',
    95;