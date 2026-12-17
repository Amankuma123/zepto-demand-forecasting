
import pandas as pd


def report(stage, df):
    """Print row count and distinct SKU count."""
    print(
        f"{stage}: Rows = {len(df)}, "
        f"Distinct SKUs = {df['sku_id'].nunique()}"
    )


def clean_data():
    """Clean raw daily sales using assignment rules."""

    df = pd.read_csv("data/raw_daily_sales.csv")

    print("=== A1: DATA CLEANING ===")
    report("Raw data", df)

    # Rule 1: Remove exact duplicates
    report("Rule 1 before", df)

    before = len(df)
    df = df.drop_duplicates().copy()

    print("Duplicates removed:", before - len(df))
    report("Rule 1 after", df)

    # Rule 2: Standardize SKU IDs
    report("Rule 2 before", df)

    cleaned_ids = df["sku_id"].str.strip().str.upper()
    changed_ids = (df["sku_id"] != cleaned_ids).sum()
    df["sku_id"] = cleaned_ids

    print("SKU IDs corrected:", changed_ids)
    report("Rule 2 after", df)

    # Rule 3: Convert selling price into integers
    report("Rule 3 before", df)

    formatted_prices = (
        df["selling_price"].astype(str)
        .str.contains(r"[^0-9]", regex=True).sum()
    )

    df["price_inr"] = (
        df["selling_price"]
        .astype(str)
        .str.replace(r"[^0-9]", "", regex=True)
        .astype(int)
    )

    print("Formatted prices corrected:", formatted_prices)
    print("Prices converted:", len(df))
    report("Rule 3 after", df)

    # Rule 4: Set entry errors above 1000 to blank
    report("Rule 4 before", df)

    error_mask = df["units_sold"] > 1000
    error_count = error_mask.sum()

    df.loc[error_mask, "units_sold"] = float("nan")

    print("Entry errors blanked:", error_count)
    report("Rule 4 after", df)

    # Rule 5: Preserve missing values
    report("Rule 5 before", df)

    print("Missing units preserved:", df["units_sold"].isna().sum())

    report("Rule 5 after", df)

    # Select required columns
    df = df[
        ["sale_date", "sku_id", "units_sold", "price_inr"]
    ]

    # Save cleaned data
    df.to_csv("data/clean_daily_sales.csv", index=False)

    # Final verification
    print("\n=== A1: FINAL VERIFICATION ===")
    print("Clean rows:", len(df))
    print("Distinct SKUs:", df["sku_id"].nunique())
    print("Total blank units:", df["units_sold"].isna().sum())
    print("Remaining duplicates:", df.duplicated().sum())
    print("Units above 1000:", (df["units_sold"] > 1000).sum())
    print("Price data type:", df["price_inr"].dtype)
    print("Saved: data/clean_daily_sales.csv")

    return df


if __name__ == "__main__":
    clean_data()
