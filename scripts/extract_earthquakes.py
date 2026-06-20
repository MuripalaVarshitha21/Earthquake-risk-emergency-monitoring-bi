import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FOLDER = PROJECT_ROOT / "data" / "raw"

RAW_FOLDER.mkdir(parents=True, exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")

LOOKBACK_DAYS = int(
    os.getenv("EARTHQUAKE_LOOKBACK_DAYS", "30")
)

MIN_MAGNITUDE = float(
    os.getenv("EARTHQUAKE_MIN_MAGNITUDE", "2.5")
)

API_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def parse_event(feature: dict) -> dict:
    properties = feature.get("properties", {})
    geometry = feature.get("geometry", {})
    coordinates = geometry.get("coordinates", [None, None, None])

    event_time_ms = properties.get("time")
    updated_time_ms = properties.get("updated")

    event_time = (
        pd.to_datetime(event_time_ms, unit="ms", utc=True)
        if event_time_ms is not None
        else pd.NaT
    )

    updated_time = (
        pd.to_datetime(updated_time_ms, unit="ms", utc=True)
        if updated_time_ms is not None
        else pd.NaT
    )

    return {
        "earthquake_id": feature.get("id"),
        "magnitude": properties.get("mag"),
        "magnitude_type": properties.get("magType"),
        "place_description": properties.get("place"),
        "event_time_utc": event_time,
        "updated_time_utc": updated_time,
        "longitude": coordinates[0] if len(coordinates) > 0 else None,
        "latitude": coordinates[1] if len(coordinates) > 1 else None,
        "depth_km": coordinates[2] if len(coordinates) > 2 else None,
        "felt_reports": properties.get("felt"),
        "cdi": properties.get("cdi"),
        "mmi": properties.get("mmi"),
        "alert_level": properties.get("alert"),
        "status": properties.get("status"),
        "tsunami_indicator": properties.get("tsunami"),
        "significance": properties.get("sig"),
        "network": properties.get("net"),
        "event_code": properties.get("code"),
        "event_type": properties.get("type"),
        "location_source": properties.get("locationSource"),
        "magnitude_source": properties.get("magSource"),
        "detail_url": properties.get("detail"),
        "information_url": properties.get("url"),
        "collected_at": datetime.now(timezone.utc),
    }


def extract_earthquakes() -> pd.DataFrame:
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=LOOKBACK_DAYS)

    parameters = {
        "format": "geojson",
        "starttime": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "endtime": end_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "minmagnitude": MIN_MAGNITUDE,
        "orderby": "time",
    }

    print("Requesting USGS earthquake data...")
    print("Start:", start_time)
    print("End:", end_time)
    print("Minimum magnitude:", MIN_MAGNITUDE)

    response = requests.get(
        API_URL,
        params=parameters,
        timeout=60,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"USGS request failed with status "
            f"{response.status_code}: {response.text}"
        )

    response_data = response.json()
    features = response_data.get("features", [])

    if not features:
        raise RuntimeError(
            "No earthquake records were returned. "
            "Try increasing the lookback period or lowering the magnitude."
        )

    dataframe = pd.DataFrame(
        [parse_event(feature) for feature in features]
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    geojson_path = (
        RAW_FOLDER
        / f"usgs_earthquakes_{timestamp}.geojson"
    )

    csv_path = RAW_FOLDER / "earthquakes_latest.csv"

    with geojson_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            response_data,
            file,
            indent=2,
            ensure_ascii=False,
            default=str,
        )

    dataframe.to_csv(
        csv_path,
        index=False,
    )

    print(
        f"Extraction completed: {len(dataframe)} events."
    )
    print(f"Raw CSV saved to: {csv_path}")
    print(f"Raw GeoJSON saved to: {geojson_path}")

    return dataframe


if __name__ == "__main__":
    try:
        extract_earthquakes()
    except Exception as error:
        print(f"\nExtraction failed: {error}")
        sys.exit(1)