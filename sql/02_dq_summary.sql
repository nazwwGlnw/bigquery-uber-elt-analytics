CREATE OR REPLACE TABLE `my-project-bigquery-518506.uber_mart.dq_summary` AS
SELECT
  (SELECT COUNT(*) FROM `my-project-bigquery-518506.uber_raw.uber_trips_raw`) AS raw_rows,
  COUNT(*) AS clean_rows,
  COUNTIF(is_purpose_missing) AS missing_purpose_rows,
  ROUND(SAFE_DIVIDE(COUNTIF(is_purpose_missing), COUNT(*)) * 100, 2) AS missing_purpose_pct,
  COUNTIF(has_unknown_location) AS unknown_location_rows,
  COUNTIF(duration_minutes <= 0) AS invalid_duration_rows,
  COUNTIF(start_ts IS NULL OR end_ts IS NULL) AS failed_date_parse_rows
FROM `my-project-bigquery-518506.uber_stg.stg_uber_trips`;