# BigQuery ELT & Data Quality Pipeline: Uber Trips Analytics

An end-to-end **ELT (Extract, Load, Transform)**, **Data Quality Auditing**, and **Mobility Analytics** project built on **Google BigQuery (Sandbox)**. This project transforms a messy raw dataset (`UberDataset.csv`) into clean, analytics-ready marts using a layered data warehouse architecture (`Raw → Staging → Mart`).

## BigQuery Studio — Hourly Demand & Warehouse Architecture
![BigQuery Studio — Hourly Demand & Warehouse Architecture](docs/BigQuery-Studio.png)

This screenshot captures the **BigQuery Studio** environment running an ad-hoc hourly aggregation query (`total_trips`, `avg_miles`, and `avg_duration_min` grouped by `start_hour`) directly against the cleaned staging table (`uber_stg.stg_uber_trips`):

- **Left Explorer:** Shows the full layered ELT warehouse structure (`uber_raw.uber_trips_raw` → `uber_stg.stg_uber_trips` → `uber_mart` containing `dq_summary`, `mart_trip_kpis`, and `mart_top_routes`).
- **SQL Editor:** Lightweight query processing only **27.05 KB** on demand.
- **Built-in Visualization:** Highlights peak trip volume during midday-to-evening hours alongside a notable spike in average trip duration in the early morning hours.



### Architecture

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
