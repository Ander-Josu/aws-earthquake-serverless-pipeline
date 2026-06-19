from config import ATHENA_TABLE


TODAY_EVENTS_QUERY = f"""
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
FROM {ATHENA_TABLE}
WHERE year = '{{year}}'
  AND month = '{{month}}'
  AND day = '{{day}}'
"""


TOP_MAGNITUDE_QUERY = f"""
SELECT
  lugar,
  magnitud,
  tiempo,
  profundidad_km,
  latitud,
  longitud
FROM {ATHENA_TABLE}
WHERE year = '{{year}}'
  AND month = '{{month}}'
  AND day = '{{day}}'
  AND magnitud IS NOT NULL
ORDER BY magnitud DESC
LIMIT 10
"""


EVENTS_BY_HOUR_QUERY = f"""
SELECT
  date_trunc('hour', from_iso8601_timestamp(tiempo)) AS hora,
  count(*) AS num_eventos
FROM {ATHENA_TABLE}
WHERE year = '{{year}}'
  AND month = '{{month}}'
  AND day = '{{day}}'
GROUP BY 1
ORDER BY 1
"""


SIGNIFICANT_EVENTS_QUERY = f"""
SELECT
  lugar,
  magnitud,
  tiempo,
  latitud,
  longitud,
  profundidad_km
FROM {ATHENA_TABLE}
WHERE year = '{{year}}'
  AND month = '{{month}}'
  AND day = '{{day}}'
  AND magnitud >= 4.5
ORDER BY magnitud DESC
"""
