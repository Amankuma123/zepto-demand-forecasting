
import pandas as pd
import numpy as np


def calculate_intervals():
    """Calculate baseline intervals for cold-start SKUs."""

    weekly = pd.read_csv("data/weekly_demand.csv")

    cold = pd.read_csv("outputs/cold_start_skus.csv")

    history = weekly[
        weekly["sku_id"].isin(cold["sku_id"])
        & weekly["week_no"].between(133, 144)
        & weekly["is_festive_week"].eq(0)
    ]

    records = []

    for sku_id in cold["sku_id"]:

        values = history.loc[
            history["sku_id"] == sku_id,
            "weekly_units"
        ].dropna()

        n = len(values)

        assert n == 2

        baseline = values.mean()

        # Sample standard deviation
        sd = values.std(ddof=1)

        standard_error = sd / np.sqrt(n)

        margin = 1.96 * standard_error

        lower = baseline - margin
        upper = baseline + margin

        records.append({
            "sku_id": sku_id,
            "n_weeks": n,
            "baseline_units": baseline,
            "sample_sd": sd,
            "standard_error": standard_error,
            "margin": margin,
            "lower_baseline": lower,
            "upper_baseline": upper
        })

    return pd.DataFrame(records)


def main():
    """Save baseline intervals and report limitations."""

    result = calculate_intervals()

    assert len(result) == 3
    assert result["n_weeks"].eq(2).all()
    assert result.isna().sum().sum() == 0

    result.to_csv(
        "outputs/cold_start_intervals.csv",
        index=False
    )

    print("=== E3(d): BASELINE INTERVALS ===")
    print(result.round(4).to_string(index=False))

    print("\n=== STATISTICAL VERIFICATION ===")
    print("Total SKUs:", len(result))
    print("Sample size per SKU: 2")
    print("Standard deviation: sample (ddof=1)")
    print("Normal multiplier: 1.96")
    print("t-multiplier: 12.71")
    print("Interval width ratio:", round(12.71 / 1.96, 2))

    print("\n=== INTERPRETATION ===")

    print(
        "Trust these three forecasts less than the "
        "30 main SKU forecasts because each cold-start "
        "baseline uses only two non-festive weeks. "
        "The intervals describe baseline uncertainty, "
        "not future demand prediction bounds. "
        "With n = 2, a t-multiplier of 12.71 rather "
        "than 1.96 would make each interval about "
        "6.5 times wider, so these intervals are optimistic."
    )

    print("\nSaved: outputs/cold_start_intervals.csv")


if __name__ == "__main__":
    main()
