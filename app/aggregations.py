import boto3
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
agg_table = dynamodb.Table(os.getenv("DYNAMO_AGGREGATIONS_TABLE"))

def record_signal_aggregation(component_id: str):
    """
    Record one signal count per component per minute.
    timestamp format: '2026-05-04T13:00' (minute-level buckets)
    This lets you later query: how many signals per minute for CACHE_CLUSTER_01?
    """
    minute_bucket = datetime.utcnow().strftime("%Y-%m-%dT%H:%M")

    agg_table.update_item(
        Key={
            "component_id": component_id,
            "timestamp": minute_bucket,
        },
        UpdateExpression="ADD signal_count :inc",
        ExpressionAttributeValues={":inc": 1},
    )