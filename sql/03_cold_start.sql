-- E3(a): Identify cold-start SKUs

SELECT
    s.sku_id,
    s.sku_name,
    s.category,
    COUNT(DISTINCT w.week_no) AS n_weeks
FROM sku_master AS s
LEFT JOIN weekly_demand AS w
    ON s.sku_id = w.sku_id
    AND w.week_no BETWEEN 133 AND 144
    AND w.is_festive_week = 0
    AND w.weekly_units IS NOT NULL
GROUP BY
    s.sku_id,
    s.sku_name,
    s.category
HAVING COUNT(DISTINCT w.week_no) < 4
ORDER BY s.sku_id;