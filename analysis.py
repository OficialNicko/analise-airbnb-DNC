from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"


def read_inputs() -> pd.DataFrame:
    listings = pd.read_csv(DATA / "listings_cleaned.csv")
    reviews = pd.read_csv(DATA / "reviews.csv")
    if "id" not in listings or "id" not in reviews:
        raise ValueError("Both files must include the listing key 'id'.")
    if listings["id"].duplicated().any() or reviews["id"].duplicated().any():
        raise ValueError("Duplicate listing IDs found; resolve join cardinality before analysis.")
    return listings.merge(reviews, on="id", how="left", validate="one_to_one")


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    required = {"price", "neighbourhood_cleansed", "room_type", "accommodates"}
    absent = required - set(df.columns)
    if absent:
        raise ValueError(f"Missing columns: {', '.join(sorted(absent))}")
    df = df.copy()
    for col in ["price", "accommodates", "bedrooms", "bathrooms", "beds", "number_of_reviews", "review_scores_rating"]:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["price", "neighbourhood_cleansed", "room_type"])
    # Price <= 0 is not a usable nightly listing price. Keep valid high prices in main data.
    df = df[df["price"] > 0].copy()
    return df


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = prepare(read_inputs())
    q1, q3 = df["price"].quantile([.25, .75])
    upper = q3 + 1.5 * (q3 - q1)
    df["price_outlier_iqr"] = df["price"] > upper
    # Report robust medians, with and without the IQR flag, instead of silently discarding extremes.
    by_type = df.groupby("room_type").agg(
        listings=("id", "nunique"), median_price_all=("price", "median"),
        median_price_without_iqr=("price", lambda x: x[x <= upper].median()),
        median_capacity=("accommodates", "median"),
    ).sort_values("median_price_all", ascending=False)
    by_neighbourhood = df.groupby("neighbourhood_cleansed").agg(
        listings=("id", "nunique"), median_price=("price", "median"),
        median_capacity=("accommodates", "median"),
        median_rating=("review_scores_rating", "median"),
    ).query("listings >= 10").sort_values("median_price", ascending=False)
    by_type.to_csv(OUT / "prices_by_room_type.csv")
    by_neighbourhood.to_csv(OUT / "prices_by_neighbourhood.csv")
    pd.DataFrame([{
        "listings_analyzed": len(df), "neighbourhoods": df["neighbourhood_cleansed"].nunique(),
        "price_median": df["price"].median(), "price_q1": q1, "price_q3": q3,
        "iqr_upper_bound": upper, "above_iqr_count": int(df["price_outlier_iqr"].sum()),
        "above_iqr_share": float(df["price_outlier_iqr"].mean()),
    }]).to_csv(OUT / "data_quality_summary.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5))
    order = df.groupby("room_type")["price"].median().sort_values(ascending=False).index
    data = [df.loc[df["room_type"] == kind, "price"].clip(upper=upper) for kind in order]
    ax.boxplot(data, labels=order, showfliers=False)
    ax.set(title="Nightly listing price by room type", ylabel="Price (dataset currency)", xlabel="Room type")
    ax.text(.99, .98, "Values above IQR threshold clipped for display only", transform=ax.transAxes,
            ha="right", va="top", fontsize=8, color="#68758a")
    fig.tight_layout()
    fig.savefig(OUT / "price_by_room_type.png", dpi=160)
    print(f"Listings analyzed: {len(df):,}")
    print(f"IQR flagged: {df['price_outlier_iqr'].sum():,} ({df['price_outlier_iqr'].mean():.1%})")
    print("Median price by room type:")
    print(by_type.to_string())

if __name__ == "__main__":
    main()

