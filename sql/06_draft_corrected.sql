
-- D2: Corrected category-level Diwali uplift for 2024

WITH target AS (
    SELECT DISTINCT week_no
    FROM calendar
    WHERE festival_label = 'Diwali'
        AND date LIKE '2024-%'
),
wk AS (
    SELECT
        s.category,
        d.week_no,
        d.is_festive_week,
        SUM(d.weekly_units) AS units
    FROM weekly_demand d
    INNER JOIN sku_master s
        ON d.sku_id = s.sku_id
    GROUP BY
        s.category,
        d.week_no,
        d.is_festive_week
),
base AS (
    SELECT
        w.category,
        AVG(w.units) AS base_units
    FROM wk w
    CROSS JOIN target t
    WHERE w.week_no BETWEEN
        t.week_no - 12 AND t.week_no - 1
        AND w.is_festive_week = 0
    GROUP BY w.category
)
SELECT
    w.category,
    ROUND(w.units, 2) AS diwali_week_units,
    ROUND(b.base_units, 2) AS base_units,
    ROUND(
        w.units / NULLIF(b.base_units, 0),
        2
    ) AS uplift
FROM wk w
INNER JOIN base b
    ON w.category = b.category
INNER JOIN target t
    ON w.week_no = t.week_no
ORDER BY w.category;
