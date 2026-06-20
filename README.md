# Earthquake Risk and Emergency Monitoring Dashboard

## Student

**Varshitha**

---

## Project Overview

This project develops an end-to-end Business Intelligence pipeline for monitoring recent global earthquake activity and supporting emergency-planning decisions.

The system collects earthquake data from the USGS Earthquake Catalog API, stores the raw response, cleans and transforms the event data using Python, loads the processed information into PostgreSQL, performs analytical exploration in Jupyter Notebook, and presents the results through an interactive Power BI dashboard.

The project focuses on earthquake magnitude, depth, location, event significance, tsunami indicators, alert levels, and emergency-priority monitoring.

---

## Business Problem

Emergency-management teams need timely, structured, and understandable information about earthquake activity.

Raw earthquake feeds contain technical fields such as coordinates, magnitude type, event depth, significance score, alert level, tsunami indicators, event timestamps, and felt reports. These fields are difficult to interpret when they are viewed only as raw API records.

This project converts raw earthquake data into a structured Business Intelligence solution that helps users:

* Monitor recent earthquake activity
* Compare earthquake magnitude and depth
* Identify regions with higher event activity
* Detect shallow and high-magnitude earthquakes
* Review tsunami-flagged events
* Identify events requiring priority attention
* Support emergency-planning and monitoring decisions

---

## Data Source

The project uses the **USGS Earthquake Catalog API**.

The API returns earthquake data in GeoJSON format and supports configurable filters such as:

* Start date
* End date
* Minimum magnitude
* Maximum magnitude
* Event type
* Result limit
* Sort order

The extracted data includes:

* Earthquake ID
* Place description
* Magnitude
* Magnitude type
* Longitude
* Latitude
* Depth
* Event time
* Updated time
* Felt reports
* CDI
* MMI
* Alert level
* Tsunami indicator
* Significance score
* Event status
* Network
* Location source
* Magnitude source

---

## Tools and Technologies

* Python
* Pandas
* Requests
* USGS Earthquake Catalog API
* PostgreSQL
* pgAdmin 4
* SQLAlchemy
* Psycopg2
* VS Code
* Jupyter Notebook
* Power BI Desktop
* Windows Task Scheduler
* Git
* GitHub

---

## ETL Pipeline

The project follows an Extract, Transform, and Load process.

### 1. Extract

The extraction script connects to the USGS Earthquake Catalog API and collects recent earthquake events based on the selected date and magnitude filters.

The raw API response is saved as:

* GeoJSON
* CSV

### 2. Transform

The cleaning script prepares the raw earthquake data by:

* Removing duplicate records
* Converting numeric fields
* Converting date and time fields
* Handling missing values
* Standardising text values
* Creating magnitude categories
* Creating depth categories
* Creating event-date and event-hour fields
* Creating emergency-attention indicators
* Creating priority-review flags

### 3. Load

The processed data is loaded into PostgreSQL using SQLAlchemy and Psycopg2.

The loader uses upsert logic to:

* Insert new earthquake records
* Update existing records
* Prevent duplicate earthquake events
* Maintain region and risk-summary tables

### 4. Analyse

A Jupyter Notebook connects directly to PostgreSQL and performs:

* Data-quality checks
* Descriptive statistics
* Main KPI calculations
* Regional analysis
* Magnitude analysis
* Depth analysis
* Emergency-risk analysis
* Visual analysis
* Business insight development

### 5. Visualise

Power BI connects to PostgreSQL and presents the findings through three interactive dashboard pages.

### 6. Automate

Windows Task Scheduler runs the complete pipeline automatically through a batch file.

---

## Methodology Note

The **Emergency Attention Score** is a project-specific Business Intelligence indicator.

It combines selected earthquake characteristics such as:

* Magnitude
* Depth
* Significance score
* Tsunami indicator
* Alert level
* Felt reports

The score is intended to support analytical prioritisation inside this student project.

It is **not** an official USGS warning, government emergency classification, evacuation order, or scientific hazard forecast.

---

## Database Structure

The PostgreSQL database contains three main tables.

### `region_dimension`

Stores region information.

Main fields include:

* `region_key`
* `region_name`
* `last_updated`

### `earthquake_events`

Stores detailed earthquake-event records.

Main fields include:

* `earthquake_key`
* `earthquake_id`
* `region_key`
* `place_description`
* `magnitude`
* `magnitude_type`
* `magnitude_category`
* `longitude`
* `latitude`
* `depth_km`
* `depth_category`
* `event_time_utc`
* `updated_time_utc`
* `event_date`
* `event_hour`
* `felt_reports`
* `cdi`
* `mmi`
* `alert_level`
* `tsunami_indicator`
* `significance`
* `status`
* `event_type`
* `network`
* `location_source`
* `magnitude_source`
* `snapshot_date`
* `collected_at`

### `emergency_risk_summary`

Stores emergency-priority and attention indicators.

Main fields include:

* `risk_key`
* `earthquake_key`
* `emergency_attention_score`
* `emergency_attention_level`
* `is_shallow`
* `is_high_magnitude`
* `requires_priority_review`
* `tsunami_indicator`
* `snapshot_date`
* `created_at`

---

## Database Relationships

The Power BI model uses the following relationships:

```text
region_dimension[region_key]
1 → *
earthquake_events[region_key]
```

```text
earthquake_events[earthquake_key]
1 → *
emergency_risk_summary[earthquake_key]
```

The relationships use:

* One-to-many cardinality
* Single cross-filter direction
* Active relationship status

---

## Main Business KPIs

The dashboard includes the following KPIs:

* Total Earthquakes
* Average Magnitude
* Maximum Magnitude
* Average Depth KM
* High-Magnitude Events
* Priority Review Events
* Tsunami-Flagged Events
* Shallow Earthquakes
* Average Attention Score

---

## Earthquake Classification Logic

### Magnitude Categories

Earthquakes are grouped into categories such as:

* Micro
* Minor
* Light
* Moderate
* Strong
* Major
* Great

### Depth Categories

Earthquake depth is grouped into categories such as:

* Shallow
* Intermediate
* Deep

### Emergency Attention Levels

The project classifies emergency attention into levels such as:

* Low
* Moderate
* High
* Very High

The exact classification is based on the project-specific Emergency Attention Score.

---

## Dashboard Pages

### 1. Global Earthquake Overview

This page provides a high-level view of recent global earthquake activity.

It includes:

* Total earthquake count
* Average magnitude
* Maximum magnitude
* Average depth
* High-magnitude events
* Global earthquake map
* Magnitude-category distribution
* Earthquake activity trend
* Event-date slicer

![Global Earthquake Overview](images/01_earthquake_overview.png)

### 2. Magnitude and Depth Analysis

This page compares earthquake magnitude, depth, region, and category information.

It includes:

* Magnitude versus depth scatter chart
* Earthquake count by region
* Depth-category distribution
* Detailed earthquake-event table
* Magnitude-category slicer
* Depth-category slicer
* Region slicer

![Magnitude and Depth Analysis](images/02_magnitude_depth_analysis.png)

### 3. Emergency Decision Support

This page supports emergency-priority monitoring.

It includes:

* Priority review events
* Tsunami-flagged events
* Shallow earthquakes
* Average attention score
* Top events by emergency-attention score
* Emergency-attention distribution
* Priority monitoring table
* Attention-level slicer
* Tsunami-indicator slicer
* Priority-review slicer
* Region slicer

![Emergency Decision Support](images/03_emergency_decision_support.png)

---

## Project Structure

```text
earthquake-risk-emergency-monitoring
│
├── dashboard
│   └── earthquake_risk_emergency_monitoring_dashboard.pbix
│
├── data
│   ├── raw
│   │   ├── earthquakes_latest.csv
│   │   └── earthquake_raw_YYYYMMDD_HHMMSS.geojson
│   │
│   └── processed
│       └── earthquakes_cleaned.csv
│
├── images
│   ├── 01_earthquake_overview.png
│   ├── 02_magnitude_depth_analysis.png
│   └── 03_emergency_decision_support.png
│
├── logs
│
├── notebooks
│   └── earthquake_analysis.ipynb
│
├── scripts
│   ├── test_usgs_api.py
│   ├── extract_earthquakes.py
│   ├── clean_earthquakes.py
│   ├── load_to_postgresql.py
│   ├── verify_database.py
│   └── run_pipeline.py
│
├── slides
│   └── earthquake_pipeline_architecture.pptx
│
├── sql
│   └── create_database.sql
│
├── .env
├── .gitignore
├── README.md
├── requirements.txt
└── run_pipeline.bat
```

Some filenames may differ slightly depending on the final project folder structure.

---

## How to Run the Project

### 1. Open the project folder

Open the main project folder in VS Code.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

For PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### 4. Install the required packages

```bash
python -m pip install -r requirements.txt
```

### 5. Create the `.env` file

Create a file named:

```text
.env
```

inside the main project folder.

Add the PostgreSQL settings:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=earthquake_risk_bi
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
```

Do not upload the `.env` file to GitHub.

### 6. Create the PostgreSQL database

Open pgAdmin 4 and run:

```text
sql/create_database.sql
```

### 7. Test the USGS API

```bash
python scripts/test_usgs_api.py
```

### 8. Extract earthquake data

```bash
python scripts/extract_earthquakes.py
```

### 9. Clean and transform the data

```bash
python scripts/clean_earthquakes.py
```

### 10. Load the data into PostgreSQL

```bash
python scripts/load_to_postgresql.py
```

### 11. Verify the database

```bash
python scripts/verify_database.py
```

### 12. Run the complete ETL pipeline

```bash
python scripts/run_pipeline.py
```

Alternatively, run the batch file:

```powershell
.\run_pipeline.bat
```

### 13. Open the Jupyter analysis

Open:

```text
notebooks/earthquake_analysis.ipynb
```

Select the project `.venv` kernel and run all cells.

### 14. Open the Power BI dashboard

Open:

```text
dashboard/earthquake_risk_emergency_monitoring_dashboard.pbix
```

Then select:

```text
Home → Refresh
```

---

## Pipeline Automation

Windows Task Scheduler is used to run the pipeline automatically.

The scheduled task runs:

```text
run_pipeline.bat
```

The batch file starts:

```text
scripts/run_pipeline.py
```

The pipeline then runs:

1. `extract_earthquakes.py`
2. `clean_earthquakes.py`
3. `load_to_postgresql.py`

Pipeline logs are stored inside:

```text
logs/
```

---

## Data Security

Sensitive information is stored only in the local `.env` file.

The following items must never be uploaded to GitHub:

* PostgreSQL password
* `.env`
* Virtual environment files
* Log files containing sensitive information
* Personal credentials

The `.gitignore` file should include:

```gitignore
.env
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
logs/
*.log
data/raw/*.geojson
Thumbs.db
.DS_Store
```

---

## Data-Quality Controls

The project includes the following data-quality checks:

* Duplicate earthquake ID detection
* Missing-coordinate checks
* Missing-magnitude checks
* Invalid timestamp conversion
* Negative-depth review
* Missing-region handling
* Missing alert-level handling
* Conversion of Pandas `NaT` and `NaN` values to PostgreSQL `NULL`
* Unique earthquake-event constraints
* Foreign-key validation
* Table row-count verification

---

## Current Limitations

* The dashboard depends on the latest data available from the USGS API.
* Some events may have missing alert, CDI, MMI, felt-report, or updated-time values.
* Regional classification is derived from the available place description.
* The Emergency Attention Score is a project-specific analytical measure.
* The dashboard does not predict future earthquakes.
* The dashboard should not replace official emergency-management guidance.

---

## Future Improvements

* Add historical earthquake trend analysis
* Compare earthquake activity by month and year
* Add tectonic-plate information
* Integrate population and city exposure data
* Include distance from major cities
* Add automated high-risk alerts
* Add email or dashboard notifications
* Include official hazard and vulnerability datasets
* Develop earthquake clustering analysis
* Deploy the pipeline using Docker
* Use Apache Airflow for orchestration
* Publish the report to Power BI Service

---

## Project Outcome

The project provides an automated earthquake-monitoring and emergency-priority Business Intelligence system.

It demonstrates the complete flow from:

```text
USGS API
→ Python Extraction
→ Pandas Cleaning
→ PostgreSQL Storage
→ Jupyter Analysis
→ Power BI Dashboard
→ Emergency Decision Support
```

The final dashboard helps users understand earthquake activity, compare magnitude and depth patterns, identify high-attention events, and support structured emergency-monitoring decisions.

---

## Disclaimer

This project is created for academic and analytical purposes.

It is not an official earthquake warning system, emergency alert service, scientific forecasting model or government decision-support platform.

Users should always follow official information and guidance issued by organisations such as the USGS and relevant local emergency-management authorities.