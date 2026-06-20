import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(connection_url)


queries = {
    "Regions": """
        SELECT COUNT(*) AS total
        FROM region_dimension
    """,
    "Earthquake events": """
        SELECT COUNT(*) AS total
        FROM earthquake_events
    """,
    "Risk records": """
        SELECT COUNT(*) AS total
        FROM emergency_risk_summary
    """,
}

for label, query in queries.items():
    result = pd.read_sql(query, engine)
    print(
        f"{label}: {result.iloc[0]['total']}"
    )


comparison_query = """
SELECT
    e.earthquake_id,
    r.region_name,
    e.place_description,
    e.magnitude,
    e.depth_km,
    e.depth_category,
    e.event_time_utc,
    e.tsunami_indicator,
    k.emergency_attention_score,
    k.emergency_attention_level,
    k.requires_priority_review
FROM earthquake_events e
JOIN region_dimension r
    ON e.region_key = r.region_key
JOIN emergency_risk_summary k
    ON e.earthquake_key = k.earthquake_key
ORDER BY
    k.emergency_attention_score DESC,
    e.magnitude DESC
LIMIT 25
"""

comparison = pd.read_sql(
    comparison_query,
    engine,
)

print("\nHighest-priority events:")
print(comparison.to_string(index=False))