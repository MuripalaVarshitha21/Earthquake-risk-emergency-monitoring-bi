CREATE TABLE IF NOT EXISTS region_dimension (
    region_key SERIAL PRIMARY KEY,
    region_name VARCHAR(255) NOT NULL UNIQUE,
    last_updated TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS earthquake_events (
    earthquake_key BIGSERIAL PRIMARY KEY,
    earthquake_id VARCHAR(100) NOT NULL UNIQUE,
    region_key INTEGER
        REFERENCES region_dimension(region_key),
    place_description VARCHAR(500),
    magnitude NUMERIC(6, 2) NOT NULL,
    magnitude_type VARCHAR(50),
    magnitude_category VARCHAR(50),
    longitude NUMERIC(11, 6) NOT NULL,
    latitude NUMERIC(10, 6) NOT NULL,
    depth_km NUMERIC(10, 2) NOT NULL,
    depth_category VARCHAR(50),
    event_time_utc TIMESTAMP NOT NULL,
    updated_time_utc TIMESTAMP,
    event_date DATE NOT NULL,
    event_hour INTEGER,
    felt_reports INTEGER,
    cdi NUMERIC(8, 2),
    mmi NUMERIC(8, 2),
    alert_level VARCHAR(50),
    tsunami_indicator INTEGER,
    significance INTEGER,
    status VARCHAR(50),
    event_type VARCHAR(100),
    network VARCHAR(50),
    location_source VARCHAR(100),
    magnitude_source VARCHAR(100),
    snapshot_date DATE NOT NULL,
    collected_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS emergency_risk_summary (
    risk_key BIGSERIAL PRIMARY KEY,
    earthquake_key BIGINT NOT NULL
        REFERENCES earthquake_events(earthquake_key),
    emergency_attention_score NUMERIC(10, 2),
    emergency_attention_level VARCHAR(50),
    is_shallow BOOLEAN,
    is_high_magnitude BOOLEAN,
    requires_priority_review BOOLEAN,
    tsunami_indicator INTEGER,
    snapshot_date DATE NOT NULL,
    created_at TIMESTAMP NOT NULL,
    UNIQUE (
        earthquake_key,
        snapshot_date
    )
);

select table_name
from information_schema.tables
where table_schema = 'public';