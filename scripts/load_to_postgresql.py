import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CLEAN_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "earthquakes_cleaned.csv"
)

load_dotenv(PROJECT_ROOT / ".env")


# ============================================================
# Missing-value conversion helpers
# ============================================================

def safe_value(value: Any) -> Any:
    """Convert Pandas NaN, NaT and pd.NA values to Python None."""

    if value is None or pd.isna(value):
        return None

    return value


def safe_text(value: Any) -> str | None:
    """Return a clean string or None when the value is missing."""

    if value is None or pd.isna(value):
        return None

    text_value = str(value).strip()

    if not text_value:
        return None

    return text_value


def safe_integer(value: Any) -> int | None:
    """Convert a value to an integer or return None."""

    if value is None or pd.isna(value):
        return None

    return int(value)


def safe_float(value: Any) -> float | None:
    """Convert a value to a float or return None."""

    if value is None or pd.isna(value):
        return None

    return float(value)


def safe_boolean(value: Any) -> bool | None:
    """Convert a value to a Boolean or return None."""

    if value is None or pd.isna(value):
        return None

    if isinstance(value, str):
        normalized_value = value.strip().lower()

        if normalized_value in {"true", "1", "yes", "y"}:
            return True

        if normalized_value in {"false", "0", "no", "n"}:
            return False

    return bool(value)


def safe_datetime(value: Any):
    """Convert a valid Pandas timestamp to Python datetime."""

    if value is None or pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    return value


def safe_date(value: Any):
    """Convert a timestamp to a Python date or return None."""

    if value is None or pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.date()

    if isinstance(value, datetime):
        return value.date()

    return value


# ============================================================
# PostgreSQL connection
# ============================================================

def create_database_engine():
    """Create the SQLAlchemy PostgreSQL engine."""

    required_variables = [
        "DB_HOST",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            "Missing database variables in .env: "
            + ", ".join(missing_variables)
        )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
    )


# ============================================================
# Read and prepare cleaned earthquake data
# ============================================================

def prepare_dataframe() -> pd.DataFrame:
    """Read and prepare the cleaned earthquake CSV."""

    if not CLEAN_FILE.exists():
        raise FileNotFoundError(
            "Cleaned earthquake file does not exist.\n"
            f"Expected file: {CLEAN_FILE}"
        )

    dataframe = pd.read_csv(CLEAN_FILE)

    if dataframe.empty:
        raise ValueError(
            "The cleaned earthquake file contains no records."
        )

    required_columns = [
        "earthquake_id",
        "region_name",
        "place_description",
        "magnitude",
        "magnitude_type",
        "magnitude_category",
        "longitude",
        "latitude",
        "depth_km",
        "depth_category",
        "event_time_utc",
        "updated_time_utc",
        "event_date",
        "event_hour",
        "felt_reports",
        "cdi",
        "mmi",
        "alert_level",
        "tsunami_indicator",
        "significance",
        "status",
        "event_type",
        "network",
        "location_source",
        "magnitude_source",
        "snapshot_date",
        "collected_at",
        "emergency_attention_score",
        "emergency_attention_level",
        "is_shallow",
        "is_high_magnitude",
        "requires_priority_review",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            "The cleaned CSV is missing these columns: "
            + ", ".join(missing_columns)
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

    date_columns = [
        "event_date",
        "snapshot_date",
    ]

    for column in date_columns:
        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce",
        )

    numeric_columns = [
        "magnitude",
        "longitude",
        "latitude",
        "depth_km",
        "event_hour",
        "felt_reports",
        "cdi",
        "mmi",
        "tsunami_indicator",
        "significance",
        "emergency_attention_score",
    ]

    for column in numeric_columns:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

    dataframe = dataframe.dropna(
        subset=[
            "earthquake_id",
            "region_name",
            "magnitude",
            "longitude",
            "latitude",
            "depth_km",
            "event_time_utc",
            "snapshot_date",
        ]
    ).copy()

    dataframe = dataframe.drop_duplicates(
        subset=["earthquake_id"],
        keep="last",
    ).copy()

    if dataframe.empty:
        raise ValueError(
            "No valid earthquake records remain after preparation."
        )

    return dataframe


# ============================================================
# Convert DataFrame rows into PostgreSQL-safe dictionaries
# ============================================================

def build_event_record(row: dict[str, Any]) -> dict[str, Any]:
    """Build a PostgreSQL-safe earthquake-event record."""

    return {
        "earthquake_id": safe_text(
            row.get("earthquake_id")
        ),
        "region_key": safe_integer(
            row.get("region_key")
        ),
        "place_description": safe_text(
            row.get("place_description")
        ),
        "magnitude": safe_float(
            row.get("magnitude")
        ),
        "magnitude_type": safe_text(
            row.get("magnitude_type")
        ),
        "magnitude_category": safe_text(
            row.get("magnitude_category")
        ),
        "longitude": safe_float(
            row.get("longitude")
        ),
        "latitude": safe_float(
            row.get("latitude")
        ),
        "depth_km": safe_float(
            row.get("depth_km")
        ),
        "depth_category": safe_text(
            row.get("depth_category")
        ),
        "event_time_utc": safe_datetime(
            row.get("event_time_utc")
        ),
        "updated_time_utc": safe_datetime(
            row.get("updated_time_utc")
        ),
        "event_date": safe_date(
            row.get("event_date")
        ),
        "event_hour": safe_integer(
            row.get("event_hour")
        ),
        "felt_reports": safe_integer(
            row.get("felt_reports")
        ),
        "cdi": safe_float(
            row.get("cdi")
        ),
        "mmi": safe_float(
            row.get("mmi")
        ),
        "alert_level": safe_text(
            row.get("alert_level")
        ),
        "tsunami_indicator": safe_integer(
            row.get("tsunami_indicator")
        ),
        "significance": safe_integer(
            row.get("significance")
        ),
        "status": safe_text(
            row.get("status")
        ),
        "event_type": safe_text(
            row.get("event_type")
        ),
        "network": safe_text(
            row.get("network")
        ),
        "location_source": safe_text(
            row.get("location_source")
        ),
        "magnitude_source": safe_text(
            row.get("magnitude_source")
        ),
        "snapshot_date": safe_date(
            row.get("snapshot_date")
        ),
        "collected_at": safe_datetime(
            row.get("collected_at")
        ),
    }


def build_risk_record(row: dict[str, Any]) -> dict[str, Any]:
    """Build a PostgreSQL-safe emergency-risk record."""

    return {
        "earthquake_key": safe_integer(
            row.get("earthquake_key")
        ),
        "emergency_attention_score": safe_float(
            row.get("emergency_attention_score")
        ),
        "emergency_attention_level": safe_text(
            row.get("emergency_attention_level")
        ),
        "is_shallow": safe_boolean(
            row.get("is_shallow")
        ),
        "is_high_magnitude": safe_boolean(
            row.get("is_high_magnitude")
        ),
        "requires_priority_review": safe_boolean(
            row.get("requires_priority_review")
        ),
        "tsunami_indicator": safe_integer(
            row.get("tsunami_indicator")
        ),
        "snapshot_date": safe_date(
            row.get("snapshot_date")
        ),
        "created_at": safe_datetime(
            row.get("collected_at")
        ),
    }


# ============================================================
# Main loading process
# ============================================================

def load_to_postgresql() -> None:
    """Load earthquake data into PostgreSQL."""

    dataframe = prepare_dataframe()
    engine = create_database_engine()

    print(f"Cleaned records available: {len(dataframe)}")
    print("Connecting to PostgreSQL...")

    try:
        with engine.begin() as connection:
            connection.execute(text("SELECT 1"))

            print("PostgreSQL connection successful.")

            # ------------------------------------------------
            # Load region dimension
            # ------------------------------------------------

            region_rows = (
                dataframe[["region_name"]]
                .drop_duplicates()
                .copy()
            )

            print("Loading region dimension...")

            region_query = text(
                """
                INSERT INTO region_dimension (
                    region_name,
                    last_updated
                )
                VALUES (
                    :region_name,
                    :last_updated
                )
                ON CONFLICT (region_name)
                DO UPDATE SET
                    last_updated = EXCLUDED.last_updated;
                """
            )

            region_records = [
                {
                    "region_name": safe_text(
                        row["region_name"]
                    ),
                    "last_updated": datetime.now(),
                }
                for row in region_rows.to_dict("records")
            ]

            connection.execute(
                region_query,
                region_records,
            )

            region_lookup = pd.read_sql(
                """
                SELECT
                    region_key,
                    region_name
                FROM region_dimension;
                """,
                connection,
            )

            dataframe = dataframe.merge(
                region_lookup,
                on="region_name",
                how="left",
                validate="many_to_one",
            )

            missing_region_keys = (
                dataframe["region_key"].isna().sum()
            )

            if missing_region_keys:
                raise ValueError(
                    f"{missing_region_keys} records could not "
                    "be matched to region_dimension."
                )

            # ------------------------------------------------
            # Load earthquake events
            # ------------------------------------------------

            print("Loading earthquake events...")

            event_query = text(
                """
                INSERT INTO earthquake_events (
                    earthquake_id,
                    region_key,
                    place_description,
                    magnitude,
                    magnitude_type,
                    magnitude_category,
                    longitude,
                    latitude,
                    depth_km,
                    depth_category,
                    event_time_utc,
                    updated_time_utc,
                    event_date,
                    event_hour,
                    felt_reports,
                    cdi,
                    mmi,
                    alert_level,
                    tsunami_indicator,
                    significance,
                    status,
                    event_type,
                    network,
                    location_source,
                    magnitude_source,
                    snapshot_date,
                    collected_at
                )
                VALUES (
                    :earthquake_id,
                    :region_key,
                    :place_description,
                    :magnitude,
                    :magnitude_type,
                    :magnitude_category,
                    :longitude,
                    :latitude,
                    :depth_km,
                    :depth_category,
                    :event_time_utc,
                    :updated_time_utc,
                    :event_date,
                    :event_hour,
                    :felt_reports,
                    :cdi,
                    :mmi,
                    :alert_level,
                    :tsunami_indicator,
                    :significance,
                    :status,
                    :event_type,
                    :network,
                    :location_source,
                    :magnitude_source,
                    :snapshot_date,
                    :collected_at
                )
                ON CONFLICT (earthquake_id)
                DO UPDATE SET
                    region_key = EXCLUDED.region_key,
                    place_description =
                        EXCLUDED.place_description,
                    magnitude = EXCLUDED.magnitude,
                    magnitude_type =
                        EXCLUDED.magnitude_type,
                    magnitude_category =
                        EXCLUDED.magnitude_category,
                    longitude = EXCLUDED.longitude,
                    latitude = EXCLUDED.latitude,
                    depth_km = EXCLUDED.depth_km,
                    depth_category =
                        EXCLUDED.depth_category,
                    event_time_utc =
                        EXCLUDED.event_time_utc,
                    updated_time_utc =
                        EXCLUDED.updated_time_utc,
                    event_date = EXCLUDED.event_date,
                    event_hour = EXCLUDED.event_hour,
                    felt_reports = EXCLUDED.felt_reports,
                    cdi = EXCLUDED.cdi,
                    mmi = EXCLUDED.mmi,
                    alert_level = EXCLUDED.alert_level,
                    tsunami_indicator =
                        EXCLUDED.tsunami_indicator,
                    significance = EXCLUDED.significance,
                    status = EXCLUDED.status,
                    event_type = EXCLUDED.event_type,
                    network = EXCLUDED.network,
                    location_source =
                        EXCLUDED.location_source,
                    magnitude_source =
                        EXCLUDED.magnitude_source,
                    snapshot_date =
                        EXCLUDED.snapshot_date,
                    collected_at =
                        EXCLUDED.collected_at;
                """
            )

            event_records = [
                build_event_record(row)
                for row in dataframe.to_dict("records")
            ]

            connection.execute(
                event_query,
                event_records,
            )

            earthquake_lookup = pd.read_sql(
                """
                SELECT
                    earthquake_key,
                    earthquake_id
                FROM earthquake_events;
                """,
                connection,
            )

            dataframe = dataframe.merge(
                earthquake_lookup,
                on="earthquake_id",
                how="left",
                validate="many_to_one",
            )

            missing_earthquake_keys = (
                dataframe["earthquake_key"].isna().sum()
            )

            if missing_earthquake_keys:
                raise ValueError(
                    f"{missing_earthquake_keys} records could not "
                    "be matched to earthquake_events."
                )

            # ------------------------------------------------
            # Load emergency-risk summary
            # ------------------------------------------------

            print("Loading emergency-risk summary...")

            risk_query = text(
                """
                INSERT INTO emergency_risk_summary (
                    earthquake_key,
                    emergency_attention_score,
                    emergency_attention_level,
                    is_shallow,
                    is_high_magnitude,
                    requires_priority_review,
                    tsunami_indicator,
                    snapshot_date,
                    created_at
                )
                VALUES (
                    :earthquake_key,
                    :emergency_attention_score,
                    :emergency_attention_level,
                    :is_shallow,
                    :is_high_magnitude,
                    :requires_priority_review,
                    :tsunami_indicator,
                    :snapshot_date,
                    :created_at
                )
                ON CONFLICT (
                    earthquake_key,
                    snapshot_date
                )
                DO UPDATE SET
                    emergency_attention_score =
                        EXCLUDED.emergency_attention_score,
                    emergency_attention_level =
                        EXCLUDED.emergency_attention_level,
                    is_shallow =
                        EXCLUDED.is_shallow,
                    is_high_magnitude =
                        EXCLUDED.is_high_magnitude,
                    requires_priority_review =
                        EXCLUDED.requires_priority_review,
                    tsunami_indicator =
                        EXCLUDED.tsunami_indicator,
                    created_at =
                        EXCLUDED.created_at;
                """
            )

            risk_records = [
                build_risk_record(row)
                for row in dataframe.to_dict("records")
            ]

            connection.execute(
                risk_query,
                risk_records,
            )

        print("\nPostgreSQL loading completed successfully.")
        print(f"Regions processed: {len(region_records)}")
        print(f"Earthquake events processed: {len(event_records)}")
        print(f"Risk records processed: {len(risk_records)}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        load_to_postgresql()

    except FileNotFoundError as error:
        print(f"\nFile error: {error}")
        sys.exit(1)

    except ValueError as error:
        print(f"\nData or configuration error: {error}")
        sys.exit(1)

    except Exception as error:
        print(f"\nDatabase loading failed: {error}")
        sys.exit(1)