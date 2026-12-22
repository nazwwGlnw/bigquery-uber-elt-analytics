# BigQuery ELT & Data Quality Pipeline: Uber Trips Analytics

An end-to-end **ELT (Extract, Load, Transform)**, **Data Quality Auditing**, and **Mobility Analytics** project built on **Google BigQuery (Sandbox)**. This project transforms a messy raw dataset (`UberDataset.csv`) into clean, analytics-ready marts using a layered data warehouse architecture (`Raw → Staging → Mart`).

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
