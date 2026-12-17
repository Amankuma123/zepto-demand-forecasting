
import pandas as pd
import numpy as np

# Load input datasets
weekly = pd.read_csv("data/weekly_demand.csv")
master = pd.read_csv("data/sku_master.csv")
calendar = pd.read_csv("data/calendar.csv")

weekly = weekly.merge(
    master[["sku_id", "category"]],
    on="sku_id",
    how="left"
)

# One calendar record per week
week_calendar = calendar[
    ["week_no", "week_start",
     "festival_label", "is_festive_week"]
].drop_duplicates()


# B1 - R2: Baseline
def baseline(sku_id, week_no):
    """Return mean demand from the previous 12 weeks.

    Only non-festive weeks are included.
    At least four valid weeks are required.
    """

    history = weekly[
        (weekly["sku_id"] == sku_id)
        & (weekly["week_no"] >= week_no - 12)
        & (weekly["week_no"] < week_no)
        & (weekly["is_festive_week"] == 0)
    ]

    values = history["weekly_units"].dropna()

    if len(values) < 4:
        return np.nan

    return values.mean()


# B1 - R3 and R4: Festive multipliers
def festive_multipliers(origin):
    """Calculate category-level festive multipliers
    using historical observations up to the origin.
    """

    festive = weekly[
        (weekly["week_no"] <= origin)
        & (weekly["is_festive_week"] == 1)
    ]

    records = []

    for row in festive.itertuples(index=False):

        base = baseline(row.sku_id, row.week_no)

        if pd.notna(base) and base > 0:
            records.append({
                "category": row.category,
                "festival_label": row.festival_label,
                "ratio": row.weekly_units / base
            })

    ratios = pd.DataFrame(
        records,
        columns=["category", "festival_label", "ratio"]
    )

    multipliers = (
        ratios.groupby(
            ["category", "festival_label"]
        )["ratio"]
        .mean()
        .reset_index(name="multiplier")
    )

    return multipliers


# B1 - R5: Four-week forecast
def make_forecast(origin):
    """Forecast the next four weeks without using
    future sales observations.
    """

    multipliers = festive_multipliers(origin)

    lookup = multipliers.set_index(
        ["category", "festival_label"]
    )["multiplier"].to_dict()

    history = weekly[weekly["week_no"] <= origin]

    sku_info = (
        history.sort_values("week_no")
        .drop_duplicates("sku_id", keep="last")
    )

    future_weeks = week_calendar[
        week_calendar["week_no"].between(
            origin + 1, origin + 4
        )
    ].sort_values("week_no")

    if len(future_weeks) != 4:
        raise ValueError("Four forecast weeks are required.")

    records = []

    for sku in sku_info.itertuples(index=False):

        base = baseline(sku.sku_id, origin + 1)

        # Exclude cold-start SKUs
        if pd.isna(base):
            continue

        for week in future_weeks.itertuples(index=False):

            label = week.festival_label

            if week.is_festive_week == 0:
                multiplier = 1.0
            else:
                key = (sku.category, label)

                if key not in lookup:
                    raise ValueError(
                        f"Missing historical multiplier: {key}"
                    )

                multiplier = lookup[key]

            forecast_units = base * multiplier

            records.append({
                "sku_id": sku.sku_id,
                "week_no": week.week_no,
                "week_start": week.week_start,
                "festival_label": label,
                "baseline_units": base,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": sku.price_inr,
                "value_inr": forecast_units * sku.price_inr
            })

    return pd.DataFrame(records)


# B2 - Generate final forecast
def main():
    """Generate and save the origin-144 forecast."""

    origin = 144

    df = make_forecast(origin)

    df.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    print("=== B1: FESTIVE MULTIPLIERS ===")

    print(
        festive_multipliers(origin)
        .round(4)
        .to_string(index=False)
    )

    print("\n=== B2: FOUR-WEEK FORECAST ===")

    summary = df.groupby(
        ["week_no", "week_start", "festival_label"],
        dropna=False
    ).agg(
        cluster_units=("forecast_units", "sum"),
        cluster_value_inr=("value_inr", "sum")
    ).reset_index()

    print(summary.round(2).to_string(index=False))

    excluded = sorted(
        set(master["sku_id"]) - set(df["sku_id"])
    )

    print("\n=== FORECAST VERIFICATION ===")
    print("Forecast origin:", origin)
    print("Forecast rows:", len(df))
    print("Forecast SKUs:", df["sku_id"].nunique())
    print("Excluded cold-start SKUs:", excluded)

    print(
        "Total forecast units:",
        round(df["forecast_units"].sum(), 2)
    )

    print(
        "Total forecast value INR:",
        round(df["value_inr"].sum(), 2)
    )

    print("Saved: outputs/forecast_next4w.csv")


if __name__ == "__main__":
    main()
