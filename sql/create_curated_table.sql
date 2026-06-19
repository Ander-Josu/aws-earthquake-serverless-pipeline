CREATE TABLE terremotos_db.terremotos_parquet
WITH (
  format = 'PARQUET',
  parquet_compression = 'SNAPPY',
  partitioned_by = ARRAY['year', 'month', 'day'],
  external_location = 's3://terremotos-datalake-ander/curated/'
) AS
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
FROM terremotos_db.terremotos;
