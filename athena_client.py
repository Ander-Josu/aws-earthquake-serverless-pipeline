import time

import boto3
import pandas as pd

from config import ATHENA_DATABASE, ATHENA_OUTPUT, AWS_REGION


athena = boto3.client("athena", region_name=AWS_REGION)


def run_athena_query(query: str) -> str:
    """Start an Athena query and wait until it finishes."""

    response = athena.start_query_execution(
        QueryString=query,
        QueryExecutionContext={"Database": ATHENA_DATABASE},
        ResultConfiguration={"OutputLocation": ATHENA_OUTPUT},
    )

    query_execution_id = response["QueryExecutionId"]

    while True:
        status_response = athena.get_query_execution(
            QueryExecutionId=query_execution_id
        )
        state = status_response["QueryExecution"]["Status"]["State"]

        if state in ["SUCCEEDED", "FAILED", "CANCELLED"]:
            break

        time.sleep(1)

    if state != "SUCCEEDED":
        reason = status_response["QueryExecution"]["Status"].get(
            "StateChangeReason",
            "Unknown error",
        )
        raise RuntimeError(f"Athena query failed: {reason}")

    return query_execution_id


def get_query_results_as_dataframe(query_execution_id: str) -> pd.DataFrame:
    """Read Athena results with boto3 and return a pandas DataFrame."""

    paginator = athena.get_paginator("get_query_results")

    rows = []
    column_names = None

    for page in paginator.paginate(QueryExecutionId=query_execution_id):
        result_rows = page["ResultSet"]["Rows"]

        for row in result_rows:
            values = [
                col.get("VarCharValue")
                for col in row.get("Data", [])
            ]

            if column_names is None:
                column_names = values
            else:
                rows.append(values)

    return pd.DataFrame(rows, columns=column_names)


def query_to_dataframe(query: str) -> pd.DataFrame:
    """Execute a SQL query in Athena and return a pandas DataFrame."""

    query_execution_id = run_athena_query(query)
    return get_query_results_as_dataframe(query_execution_id)
