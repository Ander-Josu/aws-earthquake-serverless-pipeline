# AWS Earthquake Serverless Data Pipeline

Pipeline serverless de datos en AWS para ingerir, almacenar, optimizar y visualizar terremotos casi en tiempo real a partir de la API publica de USGS.

El proyecto implementa una arquitectura moderna de datos con servicios gestionados de AWS y una capa final de visualizacion creada con Python, Athena, pandas, Plotly y Streamlit.

## Objetivo

Construir un pipeline completo que automatice la ingesta de eventos sismicos, los almacene en un data lake sobre Amazon S3, los catalogue y consulte con AWS Glue Data Catalog y Amazon Athena, los optimice a formato Parquet y los visualice mediante un dashboard interactivo.

La practica original planteaba QuickSight como herramienta de visualizacion. En esta version se sustituye por un dashboard propio con Streamlit para reforzar la parte programatica y mostrar una integracion directa entre Athena, boto3, pandas y visualizacion web.

## Arquitectura

```text
Amazon EventBridge Scheduler
        |
        v
AWS Lambda
        |
        v
Amazon S3 - raw JSON Lines
        |
        v
AWS Glue Data Catalog + Amazon Athena
        |
        v
Athena CTAS
        |
        v
Amazon S3 - curated Parquet
        |
        v
Python + boto3 + pandas
        |
        v
Streamlit Dashboard
```

## Servicios utilizados

- Amazon EventBridge Scheduler: ejecuta la Lambda automaticamente cada 15 minutos.
- AWS Lambda: consulta la API publica de USGS, transforma los datos y los escribe en S3.
- Amazon S3: actua como data lake con una zona `raw/` en JSON Lines y una zona `curated/` en Parquet.
- AWS Glue Data Catalog: registra las tablas externas consultadas desde Athena.
- Amazon Athena: permite consultar los datos con SQL directamente sobre S3.
- Parquet + SNAPPY: optimiza el almacenamiento y reduce el volumen de datos escaneados.
- boto3: conecta Python local con Athena.
- pandas: procesa los resultados de las consultas.
- Streamlit: construye el dashboard interactivo.

## Estructura del proyecto

```text
AWS/
|-- app.py
|-- athena_client.py
|-- config.py
|-- queries.py
|-- test_athena.py
|-- requirements.txt
|-- README.md
|-- .env.example
|-- .gitignore
|-- docs/
|   `-- images/
|-- scripts/
|   `-- upload_sample_to_s3.py
`-- sql/
    |-- create_curated_table.sql
    `-- sample_queries.sql
```

## Flujo de datos

1. EventBridge Scheduler ejecuta la funcion Lambda cada 15 minutos.
2. Lambda descarga el feed `all_day.geojson` de USGS.
3. La funcion aplana los campos principales del GeoJSON.
4. Los datos se escriben en S3 en formato JSON Lines dentro de `raw/`.
5. Athena crea una tabla externa sobre la zona `raw/`.
6. Mediante CTAS, Athena reescribe los datos en formato Parquet comprimido con SNAPPY dentro de `curated/`.
7. El dashboard de Streamlit consulta Athena usando boto3 y visualiza los datos.

## Zonas del data lake

### raw/

Contiene los datos originales generados por Lambda en formato JSON Lines.

```text
s3://terremotos-datalake-ander/raw/year=2026/month=06/day=19/
```

### curated/

Contiene los datos optimizados en formato Parquet comprimido con SNAPPY.

```text
s3://terremotos-datalake-ander/curated/year=2026/month=06/day=19/
```

## Optimizacion con Parquet

La tabla inicial en JSON permite validar rapidamente el pipeline, pero no es el formato mas eficiente para analitica. Por eso se crea una tabla optimizada con CTAS en Athena.

En la prueba realizada, la misma consulta paso de escanear:

| Formato | Datos escaneados |
| --- | ---: |
| JSON | 581.64 KB |
| Parquet | 9.27 KB |

Esto supone una reduccion aproximada del **98.4 %** en datos analizados.

## Dashboard

El dashboard incluye:

- KPIs principales: eventos unicos, magnitud maxima, profundidad media y eventos significativos.
- Mapa de epicentros.
- Distribucion de magnitudes.
- Evolucion temporal por hora.
- Tabla de los terremotos mas fuertes.
- Tabla de eventos significativos.
- Vista completa de datos analiticos.

## Ejecucion local

### 1. Crear entorno virtual

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables opcionales

Copia `.env.example` como `.env` si quieres documentar tu configuracion local. La app usa valores por defecto para el proyecto, pero tambien carga un archivo `.env` local si existe.

```bash
copy .env.example .env
```

### 4. Verificar credenciales AWS

```bash
aws sts get-caller-identity
```

Si usas IAM Identity Center:

```bash
aws sso login
```

### 5. Probar conexion con Athena

```bash
python test_athena.py
```

### 6. Ejecutar dashboard

```bash
streamlit run app.py
```

El dashboard se abrira normalmente en:

```text
http://localhost:8501
```

## Capturas recomendadas

Para documentar el proyecto en GitHub o LinkedIn, anade capturas en `docs/images/`:

- `architecture.png`: arquitectura general del pipeline.
- `s3_raw_curated.png`: bucket S3 con las carpetas `raw/` y `curated/`.
- `athena_json_query.png`: consulta Athena sobre JSON.
- `athena_parquet_query.png`: consulta Athena sobre Parquet.
- `streamlit_dashboard.png`: dashboard de Streamlit.

## Aprendizajes principales

- Pipelines serverless.
- Permisos IAM.
- Ingesta automatizada.
- Data lake en S3.
- Particionado tipo Hive.
- Glue Data Catalog.
- Consultas SQL con Athena.
- Optimizacion con Parquet.
- Compresion SNAPPY.
- Reduccion de coste por menor escaneo.
- Integracion de AWS con Python.
- Dashboards con Streamlit.

## Proximas mejoras

- Automatizar el CTAS con una segunda Lambda o Step Functions.
- Anadir una alerta SNS para terremotos de magnitud igual o superior a 5.
- Crear una capa `marts/` con metricas agregadas.
- Anadir tests de calidad de datos.
- Desplegar el dashboard en la nube.
- Anadir CI/CD para validacion del codigo.

