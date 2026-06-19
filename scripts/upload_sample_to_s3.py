import os
from pathlib import Path

import boto3
from botocore.exceptions import ClientError, NoCredentialsError, ProfileNotFound


BUCKET = os.getenv("S3_UPLOAD_BUCKET")
PROFILE = os.getenv("AWS_PROFILE")
REGION = os.getenv("AWS_REGION", "eu-north-1")
LOCAL_FILE = os.getenv("LOCAL_FILE_PATH")
S3_KEY = os.getenv("S3_UPLOAD_KEY", "datos/raw/sample.csv")


def build_s3_client():
    session_kwargs = {"region_name": REGION}
    if PROFILE:
        session_kwargs["profile_name"] = PROFILE

    return boto3.Session(**session_kwargs).client("s3")


def main() -> None:
    if not BUCKET:
        raise ValueError("Define S3_UPLOAD_BUCKET before running this helper.")
    if not LOCAL_FILE:
        raise ValueError("Define LOCAL_FILE_PATH before running this helper.")

    local_path = Path(LOCAL_FILE)
    if not local_path.exists():
        raise FileNotFoundError(f"Local file not found: {local_path}")

    s3 = build_s3_client()
    s3.upload_file(str(local_path), BUCKET, S3_KEY)

    print("Upload completed")
    print(f"Local file: {local_path}")
    print(f"S3 URI: s3://{BUCKET}/{S3_KEY}")


if __name__ == "__main__":
    try:
        main()
    except ProfileNotFound:
        print(f"AWS profile not found: {PROFILE}")
        print("Check your profiles with: aws configure list-profiles")
    except NoCredentialsError:
        print("AWS credentials were not found.")
        print("Check your credentials with: aws sts get-caller-identity")
    except (ClientError, FileNotFoundError, ValueError) as exc:
        print(exc)
