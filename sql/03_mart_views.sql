CREATE OR REPLACE VIEW `my-project-bigquery-518506.uber_mart.mart_trip_kpis` AS
SELECT
  category,
  purpose,
  COUNT(*) AS total_trips,
  ROUND(SUM(miles), 2) AS total_miles,
  ROUND(AVG(miles), 2) AS avg_miles,
  ROUND(AVG(duration_minutes), 1) AS avg_duration_min,
  ROUND(AVG(avg_speed_mph), 1) AS avg_speed_mph
FROM `my-project-bigquery-518506.uber_stg.stg_uber_trips`
GROUP BY category, purpose
ORDER BY total_trips DESC;

CREATE OR REPLACE VIEW `my-project-bigquery-518506.uber_mart.mart_top_routes` AS
SELECT
  start_location,
  stop_location,
  COUNT(*) AS trip_count,
  ROUND(SUM(miles), 2) AS total_miles,
  ROUND(AVG(duration_minutes), 1) AS avg_duration_min
FROM `my-project-bigquery-518506.uber_stg.stg_uber_trips`
WHERE NOT has_unknown_location
GROUP BY start_location, stop_location
ORDER BY trip_count DESC
LIMIT 15;