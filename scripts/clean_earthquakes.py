import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "earthquakes_latest.csv"
)

PROCESSED_FOLDER = PROJECT_ROOT / "data" / "processed"
PROCESSED_FILE = (
    PROCESSED_FOLDER
    / "earthquakes_cleaned.csv"
)

PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)


def extract_region(place_description: str) -> str:
    if not isinstance(place_description, str):
        return "Unknown"

    if " of " in place_description:
        return place_description.split(" of ", 1)[-1].strip()

    parts = place_description.split(",")

    if len(parts) > 1:
        return parts[-1].strip()

    return place_description.strip()


def classify_depth(depth_km: float) -> str:
    if depth_km < 70:
        return "Shallow"
    if depth_km <= 300:
        return "Intermediate"
    return "Deep"


def classify_magnitude(magnitude: float) -> str:
    if magnitude < 3:
        return "Minor"
    if magnitude < 4:
        return "Light"
    if magnitude < 5:
        return "Moderate"
    if magnitude < 6:
        return "Strong"
    if magnitude < 7:
        return "Major"
    return "Great"


def calculate_attention_score(row) -> float:
    score = 0.0

    magnitude = row["magnitude"]
    depth = row["depth_km"]
    significance = row["significance"]
    felt_reports = row["felt_reports"]
    alert_level = row["alert_level"]
    tsunami_indicator = row["tsunami_indicator"]

    score += min(max(magnitude, 0) / 8 * 50, 50)

    if depth < 30:
        score += 15
    elif depth < 70:
        score += 10
    elif depth <= 300:
        score += 5

    score += min(max(significance, 0) / 1000 * 15, 15)

    if felt_reports > 0:
        score += min(np.log1p(felt_reports) * 2, 8)

    alert_scores = {
        "green": 2,
        "yellow": 6,
        "orange": 9,
        "red": 12,
    }

    score += alert_scores.get(
        str(alert_level).lower(),
        0,
    )

    if tsunami_indicator == 1:
        score += 10

    return round(min(score, 100), 2)


def classify_attention_level(score: float) -> str:
    if score < 25:
        return "Low Attention"
    if score < 50:
        return "Moderate Attention"
    if score < 75:
        return "High Attention"
    return "Critical Attention"


def clean_earthquakes() -> pd.DataFrame:
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            "Raw earthquake CSV not found. "
            "Run extract_earthquakes.py first."
        )

    print("Reading raw earthquake data...")

    dataframe = pd.read_csv(RAW_FILE)

    print("Raw records:", len(dataframe))

    dataframe = dataframe.drop_duplicates(
        subset=["earthquake_id"],
        keep="last",
    ).copy()

    text_columns = [
        "earthquake_id",
        "magnitude_type",
        "place_description",
        "alert_level",
        "status",
        "network",
        "event_type",
        "location_source",
        "magnitude_source",
    ]

    for column in text_columns:
        if column in dataframe.columns:
            dataframe[column] = (
                dataframe[column]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
            )

    numeric_columns = [
        "magnitude",
        "longitude",
        "latitude",
        "depth_km",
        "felt_reports",
        "cdi",
        "mmi",
        "tsunami_indicator",
        "significance",
    ]

    for column in numeric_columns:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

    datetime_columns = [
        "event_time_utc",
        "updated_time_utc",
        "collected_at",
    ]

    for column in datetime_columns:
        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce",
            utc=True,
        )

    dataframe["felt_reports"] = (
        dataframe["felt_reports"].fillna(0)
    )

    dataframe["significance"] = (
        dataframe["significance"].fillna(0)
    )

    dataframe["tsunami_indicator"] = (
        dataframe["tsunami_indicator"]
        .fillna(0)
        .astype(int)
    )

    dataframe = dataframe.dropna(
        subset=[
            "earthquake_id",
            "magnitude",
            "longitude",
            "latitude",
            "depth_km",
            "event_time_utc",
            "collected_at",
        ]
    ).copy()

    dataframe = dataframe[
        (dataframe["magnitude"] >= 0)
        & (dataframe["depth_km"] >= 0)
    ].copy()

    if dataframe.empty:
        raise ValueError(
            "No valid earthquake records remain."
        )

    dataframe["region_name"] = (
        dataframe["place_description"]
        .apply(extract_region)
    )

    dataframe["depth_category"] = (
        dataframe["depth_km"]
        .apply(classify_depth)
    )

    dataframe["magnitude_category"] = (
        dataframe["magnitude"]
        .apply(classify_magnitude)
    )

    dataframe["emergency_attention_score"] = (
        dataframe.apply(
            calculate_attention_score,
            axis=1,
        )
    )

    dataframe["emergency_attention_level"] = (
        dataframe["emergency_attention_score"]
        .apply(classify_attention_level)
    )

    dataframe["event_date"] = (
        dataframe["event_time_utc"].dt.date
    )

    dataframe["event_hour"] = (
        dataframe["event_time_utc"].dt.hour
    )

    dataframe["event_year"] = (
        dataframe["event_time_utc"].dt.year
    )

    dataframe["event_month"] = (
        dataframe["event_time_utc"].dt.month
    )

    dataframe["snapshot_date"] = (
        dataframe["collected_at"].dt.date
    )

    dataframe["is_shallow"] = (
        dataframe["depth_km"] < 70
    )

    dataframe["is_high_magnitude"] = (
        dataframe["magnitude"] >= 5
    )

    dataframe["requires_priority_review"] = (
        (
            dataframe["emergency_attention_score"]
            >= 50
        )
        | (dataframe["magnitude"] >= 6)
        | (dataframe["tsunami_indicator"] == 1)
    )

    dataframe = dataframe.sort_values(
        by=[
            "emergency_attention_score",
            "magnitude",
        ],
        ascending=False,
    )

    dataframe.to_csv(
        PROCESSED_FILE,
        index=False,
    )

    print("Clean records:", len(dataframe))
    print(
        "Highest magnitude:",
        dataframe["magnitude"].max(),
    )
    print(
        "Priority-review events:",
        dataframe["requires_priority_review"].sum(),
    )
    print("Processed file:", PROCESSED_FILE)

    return dataframe


if __name__ == "__main__":
    try:
        clean_earthquakes()
    except Exception as error:
        print(f"\nCleaning failed: {error}")
        sys.exit(1)