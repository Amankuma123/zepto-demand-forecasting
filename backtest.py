import pandas as pd
import numpy as np

from forecast import make_forecast


# Supplied assignment helper
def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


# C1: Historical backtesting
def run_backtest():
    """Evaluate forecasts at three historical origins."""

    weekly = pd.read_csv("data/weekly_demand.csv")
    master = pd.read_csv("data/sku_master.csv")

    origins = [94, 113, 134]
    results = []

    for origin in origins:

        predicted = make_forecast(origin)

        actual = weekly[
            weekly["week_no"].between(
                origin + 1, origin + 4
            )
        ][
            ["sku_id", "week_no",
             "weekly_units", "is_festive_week"]
        ].rename(
            columns={"weekly_units": "actual_units"}
        )

        result = predicted.merge(
            actual,
            on=["sku_id", "week_no"],
            how="left",
            validate="one_to_one"
        )

        result = result.merge(
            master[["sku_id", "category"]],
            on="sku_id",
            how="left"
        )

        result["origin"] = origin

        result["no_uplift_forecast"] = (
            result["baseline_units"]
        )

        if (
            result["actual_units"].isna().any()
            or (result["actual_units"] <= 0).any()
        ):
            raise ValueError(
                "Missing or non-positive actual demand."
            )

        result["ape_model"] = ape(
            result["actual_units"],
            result["forecast_units"]
        )

        result["ape_no_uplift"] = ape(
            result["actual_units"],
            result["no_uplift_forecast"]
        )

        result["relative_error"] = (
            result["actual_units"]
            - result["forecast_units"]
        ) / result["forecast_units"]

        results.append(result)

        print(f"\nOrigin: {origin}")
        print("Forecast rows:", len(result))
        print("Distinct SKUs:", result["sku_id"].nunique())
        print("Model MAPE:", round(result["ape_model"].mean(), 4))
        print("No-uplift MAPE:", round(result["ape_no_uplift"].mean(), 4))

    return pd.concat(results, ignore_index=True)


# C2: Accuracy tables
def accuracy_tables(backtest):
    """Report overall, festive and category-wise MAPE."""

    columns = ["ape_model", "ape_no_uplift"]

    print("\n=== C2: OVERALL ACCURACY ===")

    overall = backtest[columns].mean()

    print(overall.round(4).to_string())

    reduction = (
        1 - overall["ape_model"]
        / overall["ape_no_uplift"]
    ) * 100

    print("MAPE reduction (%):", round(reduction, 4))

    print("\n=== C2: FESTIVE VS NON-FESTIVE ===")

    festive = backtest.groupby(
        "is_festive_week"
    )[columns].mean()

    festive = festive.rename(
        index={
            0: "Non-festive",
            1: "Festive"
        }
    )

    print(festive.round(4).to_string())

    print("\n=== C2: CATEGORY-WISE ACCURACY ===")

    category = backtest.groupby(
        "category"
    )[columns].mean()

    print(category.round(4).to_string())


# C3: Statistical accuracy band
def accuracy_band(backtest):
    """Calculate relative-error statistics and forecast bounds."""

    errors = backtest["relative_error"]

    mu = errors.mean()

    # Sample standard deviation
    s = errors.std(ddof=1)

    within_1s = (
        (errors >= mu - s)
        & (errors <= mu + s)
    ).mean() * 100

    within_2s = (
        (errors >= mu - 2 * s)
        & (errors <= mu + 2 * s)
    ).mean() * 100

    lower_factor = 1 + mu - 1.96 * s
    upper_factor = 1 + mu + 1.96 * s

    lower = (
        backtest["forecast_units"] * lower_factor
    )

    upper = (
        backtest["forecast_units"] * upper_factor
    )

    coverage = (
        (backtest["actual_units"] >= lower)
        & (backtest["actual_units"] <= upper)
    ).mean() * 100

    print("\n=== C3: RELATIVE ERROR STATISTICS ===")

    print("Observations:", len(errors))
    print("Mean relative error (mu):", round(mu, 6))
    print("Standard deviation (s):", round(s, 6))

    print(
        "Within mu +/- 1s (%):",
        round(within_1s, 4)
    )

    print("Empirical benchmark: 68%")

    print(
        "Within mu +/- 2s (%):",
        round(within_2s, 4)
    )

    print("Empirical benchmark: 95%")

    print(
        "Actuals inside accuracy band (%):",
        round(coverage, 4)
    )

    print("Lower factor:", round(lower_factor, 6))
    print("Upper factor:", round(upper_factor, 6))

    # Add accuracy bounds to the final forecast
    forecast = pd.read_csv(
        "outputs/forecast_next4w.csv"
    )

    forecast["lower_units"] = (
        forecast["forecast_units"] * lower_factor
    )

    forecast["upper_units"] = (
        forecast["forecast_units"] * upper_factor
    )

    forecast.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    print("\n=== C3: WEEKLY FORECAST WITH BOUNDS ===")

    summary = forecast.groupby("week_no").agg(
        lower_units=("lower_units", "sum"),
        forecast_units=("forecast_units", "sum"),
        upper_units=("upper_units", "sum"),
        forecast_value_inr=("value_inr", "sum")
    )

    print(summary.round(2).to_string())

    print("\n=== FOUR-WEEK CLUSTER TOTAL ===")

    print(
        "Lower units:",
        round(forecast["lower_units"].sum(), 2)
    )

    print(
        "Forecast units:",
        round(forecast["forecast_units"].sum(), 2)
    )

    print(
        "Upper units:",
        round(forecast["upper_units"].sum(), 2)
    )

    print(
        "Lower value INR:",
        round(
            (
                forecast["lower_units"]
                * forecast["price_inr"]
            ).sum(), 2
        )
    )

    print(
        "Forecast value INR:",
        round(forecast["value_inr"].sum(), 2)
    )

    print(
        "Upper value INR:",
        round(
            (
                forecast["upper_units"]
                * forecast["price_inr"]
            ).sum(), 2
        )
    )

    print("\n=== FINAL BAND VERIFICATION ===")

    print("Forecast rows:", len(forecast))

    print(
        "Missing lower bounds:",
        forecast["lower_units"].isna().sum()
    )

    print(
        "Missing upper bounds:",
        forecast["upper_units"].isna().sum()
    )

    print(
        "Invalid bound order:",
        (
            forecast["lower_units"]
            > forecast["upper_units"]
        ).sum()
    )

    print(
        "Updated: outputs/forecast_next4w.csv"
    )


def main():
    """Run backtesting, accuracy tables and bounds."""

    print("=== C1: HISTORICAL BACKTESTING ===")

    backtest = run_backtest()

    backtest.to_csv(
        "outputs/backtest.csv",
        index=False
    )

    print("\n=== BACKTEST VERIFICATION ===")

    print("Total backtest rows:", len(backtest))
    print("Distinct origins:", backtest["origin"].nunique())
    print("Distinct SKUs:", backtest["sku_id"].nunique())

    print(
        "Missing actual values:",
        backtest["actual_units"].isna().sum()
    )

    print(
        "Duplicate predictions:",
        backtest.duplicated(
            ["origin", "sku_id", "week_no"]
        ).sum()
    )

    print("Saved: outputs/backtest.csv")

    accuracy_tables(backtest)

    accuracy_band(backtest)


if __name__ == "__main__":
    main()
