# BigQuery ELT & Data Quality Pipeline: Uber Trips Analytics

An end-to-end **ELT (Extract, Load, Transform)**, **Data Quality Auditing**, and **Mobility Analytics** project built on **Google BigQuery (Sandbox)**. This project transforms a messy raw dataset (`UberDataset.csv`) into clean, analytics-ready marts using a layered data warehouse architecture (`Raw → Staging → Mart`).

## BigQuery Studio — Hourly Demand & Warehouse Architecture
![BigQuery Studio — Hourly Demand & Warehouse Architecture](docs/BigQuery-Studio.png)

This screenshot captures the **BigQuery Studio** environment running an ad-hoc hourly aggregation query (`total_trips`, `avg_miles`, and `avg_duration_min` grouped by `start_hour`) directly against the cleaned staging table (`uber_stg.stg_uber_trips`):

- **Left Explorer:** Shows the full layered ELT warehouse structure (`uber_raw.uber_trips_raw` → `uber_stg.stg_uber_trips` → `uber_mart` containing `dq_summary`, `mart_trip_kpis`, and `mart_top_routes`).
- **SQL Editor:** Lightweight query processing only **27.05 KB** on demand.
- **Built-in Visualization:** Highlights peak trip volume during midday-to-evening hours alongside a notable spike in average trip duration in the early morning hours.

## Interactive Dashboard Preview

Below is a preview of the **Uber Mobility & Data Quality Telemetry** dashboard built with **Streamlit** and **Plotly**, reading exported mart snapshots (`results/*.csv`) from Google BigQuery.

### 1. Executive KPIs & Controls
![Dashboard Overview](docs/Dashboard.png)
*Dark-mode telemetry overview featuring interactive sidebar filters (`Category`, `Purpose`, metric switcher, and top-corridor slider), five headline KPIs (`1,154` clean trips, `12,194.8` filtered miles, `43.5%` missing purpose, `211` unknown locations, `0` date parse errors), and an automated key takeaway banner.*

### 2. Category Breakdown & Top Corridors
![Breakdown and Top Corridors](docs/Dashboard2.png)
*Side-by-side comparison of distance by `Purpose` and `Category` alongside the top 10 most frequent trip corridors (led by `Morrisville → Cary` and `Cary → Morrisville`).*

### 3. Speed vs. Distance Matrix (Outlier Radar)
![Outlier Radar](docs/Dashboard3.png)
*Bubble scatter plot mapping average trip distance against average speed to immediately isolate outliers such as `Personal · Commute` (`180.2` mi/trip).*

### 4. Data Quality Audit Funnel
![Data Quality Audit Funnel](docs/Dashboard4.png)
*Validation funnel comparing raw ingestion (`1,156` rows) to cleaned staging output (`1,154` rows) while flagging missing purpose (`502`), unknown locations (`211`), and invalid duration records (`4`).*

## New Dashboard 
![New Dashboard Demo](https://raw.githubusercontent.com/nazwwGlnw/bigquery-uber-elt-analytics/main/new%20dashboard.gif)

## Architecture

```text
UberDataset.csv (Raw CSV)
        │
        ▼
  uber_raw.uber_trips_raw      # Raw layer (all columns loaded as STRING)
        │
        ▼  (sql/01_stg_uber_trips.sql)
  uber_stg.stg_uber_trips      # Staging layer (cleaning, date parsing, dedup, feature engineering)
        │
        ├──▶ uber_mart.dq_summary        (sql/02_dq_summary.sql)  # Data quality audit table
        ├──▶ uber_mart.mart_trip_kpis    (sql/03_mart_views.sql)  # KPIs by category & purpose
        └──▶ uber_mart.mart_top_routes   (sql/03_mart_views.sql)  # Top 15 corridors
