
import pandas as pd

from forecast import festive_multipliers
from backtest import ape


def navratri_reality_check():
    """Compare cold-start predictions with Navratri actuals."""

    weekly = pd.read_csv("data/weekly_demand.csv")
    master = pd.read_csv("data/sku_master.csv")
    cold = pd.read_csv("outputs/forecast_cold_start.csv")

    baseline = cold[
        ["sku_id", "n_weeks", "baseline_units"]
    ].drop_duplicates()

    multipliers = festive_multipliers(144)

    navratri = multipliers[
        multipliers["festival_label"] == "Navratri"
    ][["category", "multiplier"]]

    actual = weekly[
        weekly["sku_id"].isin(baseline["sku_id"])
        & weekly["week_no"].isin([143, 144])
        & weekly["festival_label"].eq("Navratri")
    ].copy()

    actual = actual.merge(
        master[["sku_id", "category"]],
        on="sku_id"
    )

    result = actual.merge(
        baseline,
        on="sku_id"
    ).merge(
        navratri,
        on="category"
    )

    result = result.rename(
        columns={"weekly_units": "actual_units"}
    )

    result["predicted_units"] = (
        result["baseline_units"] * result["multiplier"]
    )

    result["ape"] = ape(
        result["actual_units"],
        result["predicted_units"]
    )

    result = result[[
        "sku_id",
        "category",
        "week_no",
        "n_weeks",
        "baseline_units",
        "multiplier",
        "actual_units",
        "predicted_units",
        "ape"
    ]].sort_values(["sku_id", "week_no"])

    return result


def main():
    """Save and validate the Navratri reality check."""

    result = navratri_reality_check()

    assert len(result) == 6
    assert result["sku_id"].nunique() == 3
    assert result["ape"].notna().all()

    result.to_csv(
        "outputs/cold_start_navratri_check.csv",
        index=False
    )

    print("=== E3(c): NAVRATRI REALITY CHECK ===")
    print(result.round(4).to_string(index=False))

    print("\n=== SKU-WISE MAPE ===")
    print(
        result.groupby("sku_id")["ape"]
        .mean().round(4).to_string()
    )

    print("\n=== REALITY CHECK VERIFICATION ===")
    print("Total observations:", len(result))
    print("Distinct SKUs:", result["sku_id"].nunique())
    print("Overall MAPE:", round(result["ape"].mean(), 4))
    print("Missing APE:", result["ape"].isna().sum())

    print("\nInterpretation:")
    print(
        "The category multipliers already include "
        "Navratri weeks 143 and 144 for the 30 main SKUs."
    )
    print(
        "Therefore, this is a reality check, "
        "not an independent out-of-sample backtest."
    )

    print("Saved: outputs/cold_start_navratri_check.csv")


if __name__ == "__main__":
    main()

