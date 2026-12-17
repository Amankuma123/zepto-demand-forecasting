
import pandas as pd

from forecast import festive_multipliers


def make_cold_start_forecast(origin=144):
    """Forecast SKUs with insufficient non-festive history."""

    weekly = pd.read_csv("data/weekly_demand.csv")
    master = pd.read_csv("data/sku_master.csv")
    calendar = pd.read_csv("data/calendar.csv")
    cold_skus = pd.read_csv("outputs/cold_start_skus.csv")

    multipliers = festive_multipliers(origin)

    lookup = multipliers.set_index(
        ["category", "festival_label"]
    )["multiplier"].to_dict()

    future_weeks = calendar[
        calendar["week_no"].between(origin + 1, origin + 4)
    ][
        ["week_no", "festival_label", "is_festive_week"]
    ].drop_duplicates().sort_values("week_no")

    records = []

    for sku_id in cold_skus["sku_id"]:

        history = weekly[
            (weekly["sku_id"] == sku_id)
            & (weekly["week_no"].between(origin - 11, origin))
            & (weekly["is_festive_week"] == 0)
        ].sort_values("week_no")

        values = history["weekly_units"].dropna()

        n_weeks = len(values)

        if n_weeks == 0:
            raise ValueError(f"No baseline history: {sku_id}")

        baseline_units = values.mean()

        category = master.loc[
            master["sku_id"] == sku_id, "category"
        ].iloc[0]

        price_inr = history["price_inr"].iloc[-1]

        for week in future_weeks.itertuples(index=False):

            if week.is_festive_week == 0:
                multiplier = 1.0
            else:
                multiplier = lookup[
                    (category, week.festival_label)
                ]

            forecast_units = baseline_units * multiplier

            records.append({
                "sku_id": sku_id,
                "week_no": week.week_no,
                "festival_label": week.festival_label,
                "n_weeks": n_weeks,
                "baseline_units": baseline_units,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": price_inr,
                "value_inr": forecast_units * price_inr
            })

    return pd.DataFrame(records)


def main():
    """Generate and validate the cold-start forecast."""

    df = make_cold_start_forecast(144)

    assert len(df) == 12
    assert df["sku_id"].nunique() == 3
    assert df["n_weeks"].eq(2).all()
    assert df["forecast_units"].notna().all()
    assert not df.duplicated(["sku_id", "week_no"]).any()

    df.to_csv(
        "outputs/forecast_cold_start.csv",
        index=False
    )

    print("=== E3(b): COLD-START FORECAST ===")
    print(df.round(2).to_string(index=False))

    summary = df.groupby("sku_id").agg(
        total_forecast_units=("forecast_units", "sum"),
        total_value_inr=("value_inr", "sum")
    )

    print("\n=== SKU-WISE SUMMARY ===")
    print(summary.round(2).to_string())

    print("\n=== COLD-START VERIFICATION ===")
    print("Forecast rows:", len(df))
    print("Distinct SKUs:", df["sku_id"].nunique())
    print("Forecast weeks:", sorted(df["week_no"].unique().tolist()))
    print("Total forecast units:", round(df["forecast_units"].sum(), 2))
    print("Total forecast value INR:", round(df["value_inr"].sum(), 2))
    print("Missing forecasts:", df["forecast_units"].isna().sum())
    print("Saved: outputs/forecast_cold_start.csv")


if __name__ == "__main__":
    main()
