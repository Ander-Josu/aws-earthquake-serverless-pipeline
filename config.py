import os

from dotenv import load_dotenv


load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "eu-north-1")
ATHENA_DATABASE = os.getenv("ATHENA_DATABASE", "terremotos_db")
ATHENA_OUTPUT = os.getenv(
    "ATHENA_OUTPUT",
    "s3://terremotos-datalake-ander/athena-results/",
)
ATHENA_TABLE = os.getenv("ATHENA_TABLE", "terremotos_db.terremotos_parquet")
S3_CURATED_URI = os.getenv(
    "S3_CURATED_URI",
    "s3://terremotos-datalake-ander/curated/",
)
