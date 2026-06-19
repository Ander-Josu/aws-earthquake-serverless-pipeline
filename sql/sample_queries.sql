-- Events for one ingestion partition.
SELECT
  id,
  magnitud,
  lugar,
  tiempo,
  longitud,
  latitud,
  profundidad_km,
  tsunami,
  tipo,
  year,
  month,
  day
FROM terremotos_db.terremotos_parquet
WHERE year = '2026'
  AND month = '06'
  AND day = '19';

-- Strongest events in one partition.
SELECT
  lugar,
  magnitud,
  tiempo,
  profundidad_km,
  latitud,
  longitud
FROM terremotos_db.terremotos_parquet
WHERE year = '2026'
  AND month = '06'
  AND day = '19'
  AND magnitud IS NOT NULL
ORDER BY magnitud DESC
LIMIT 10;

-- Hourly event count.
SELECT
  date_trunc('hour', from_iso8601_timestamp(tiempo)) AS hora,
  count(*) AS num_eventos
FROM terremotos_db.terremotos_parquet
WHERE year = '2026'
  AND month = '06'
  AND day = '19'
GROUP BY 1
ORDER BY 1;
