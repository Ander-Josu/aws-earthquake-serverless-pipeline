from queries import TODAY_EVENTS_QUERY
from athena_client import query_to_dataframe


query = TODAY_EVENTS_QUERY.format(
    year="2026",
    month="06",
    day="19",
) + "\nLIMIT 10"


df = query_to_dataframe(query)

print(df.head())
print("Rows and columns:", df.shape)
