CREATE OR REPLACE TABLE `my-project-bigquery-518506.uber_stg.stg_uber_trips` AS
WITH cleaned AS (
  SELECT
    COALESCE(
      SAFE.PARSE_TIMESTAMP('%m-%d-%Y %H:%M', TRIM(START_DATE)),
      SAFE.PARSE_TIMESTAMP('%m/%d/%Y %H:%M', TRIM(START_DATE))
    ) AS start_ts,
    COALESCE(
      SAFE.PARSE_TIMESTAMP('%m-%d-%Y %H:%M', TRIM(END_DATE)),
      SAFE.PARSE_TIMESTAMP('%m/%d/%Y %H:%M', TRIM(END_DATE))
    ) AS end_ts,
    TRIM(CATEGORY) AS category,
    CASE
      WHEN TRIM(START) = 'Kar?chi' THEN 'Karachi'
      WHEN TRIM(START) = 'R?walpindi' THEN 'Rawalpindi'
      ELSE TRIM(START)
    END AS start_location,
    CASE
      WHEN TRIM(STOP) = 'Kar?chi' THEN 'Karachi'
      WHEN TRIM(STOP) = 'R?walpindi' THEN 'Rawalpindi'
      ELSE TRIM(STOP)
    END AS stop_location,
    SAFE_CAST(MILES AS FLOAT64) AS miles,
    COALESCE(NULLIF(TRIM(PURPOSE), ''), 'Unspecified') AS purpose,
    (TRIM(PURPOSE) IS NULL OR TRIM(PURPOSE) = '') AS is_purpose_missing,
    (TRIM(START) = 'Unknown Location' OR TRIM(STOP) = 'Unknown Location') AS has_unknown_location
  FROM `my-project-bigquery-518506.uber_raw.uber_trips_raw`
  WHERE UPPER(TRIM(START_DATE)) != 'TOTALS'
    AND END_DATE IS NOT NULL
),
dedup AS (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY
        start_ts,
        end_ts,
        category,
        start_location,
        stop_location,
        CAST(miles AS STRING),
        purpose
      ORDER BY start_ts
    ) AS rn
  FROM cleaned
)
SELECT
  start_ts,
  end_ts,
  DATE(start_ts) AS trip_date,
  EXTRACT(HOUR FROM start_ts) AS start_hour,
  FORMAT_TIMESTAMP('%A', start_ts) AS day_of_week,
  category,
  start_location,
  stop_location,
  (start_location = stop_location) AS is_round_trip,
  miles,
  TIMESTAMP_DIFF(end_ts, start_ts, MINUTE) AS duration_minutes,
  SAFE_DIVIDE(miles, TIMESTAMP_DIFF(end_ts, start_ts, MINUTE) / 60.0) AS avg_speed_mph,
  purpose,
  is_purpose_missing,
  has_unknown_location
FROM dedup
WHERE rn = 1;