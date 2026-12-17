
-- B3: Top 3 SKUs per category by four-week forecast value

WITH sku_totals AS (

    SELECT
        m.category,
        f.sku_id,
        m.sku_name,
        SUM(f.forecast_units) AS total_forecast_units,
        SUM(f.value_inr) AS total_value_inr

    FROM forecast_next4w AS f

    INNER JOIN sku_master AS m
        ON f.sku_id = m.sku_id

    GROUP BY
        m.category,
        f.sku_id,
        m.sku_name
),

ranked AS (

    SELECT
        category,
        sku_id,
        sku_name,
        total_forecast_units,
        total_value_inr,

        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY total_value_inr DESC, sku_id
        ) AS category_rank,

        SUM(total_value_inr) OVER (
            PARTITION BY category
        ) AS category_total_value

    FROM sku_totals
)

SELECT
    category,
    category_rank,
    sku_id,
    sku_name,
    ROUND(total_forecast_units, 2) AS forecast_units,
    ROUND(total_value_inr, 2) AS forecast_value_inr,
    ROUND(category_total_value, 2) AS category_value_inr,

    ROUND(
        100.0 * total_value_inr /
        NULLIF(category_total_value, 0),
        2
    ) AS category_share_pct

FROM ranked

WHERE category_rank <= 3

ORDER BY
    category,
    category_rank;
