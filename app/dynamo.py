import boto3
import os
from dotenv import load_dotenv
from decimal import Decimal
import json

load_dotenv()

dynamodb         = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
work_items_table = dynamodb.Table(os.getenv("DYNAMO_WORK_ITEMS_TABLE"))
signals_table    = dynamodb.Table(os.getenv("DYNAMO_SIGNALS_TABLE"))

def float_to_decimal(obj):
    """Recursively convert all floats in a dict to Decimal (DynamoDB requirement)."""
    return json.loads(json.dumps(obj), parse_float=Decimal)

def create_work_item(work_item_id: str, component_id: str):
    work_items_table.put_item(Item={
        "work_item_id": work_item_id,
        "component_id": component_id,
        "status":       "open",
    })

def store_signal(signal_id: str, component_id: str, work_item_id: str, payload: dict):
    signals_table.put_item(Item={
        "signal_id":    signal_id,
        "component_id": component_id,
        "work_item_id": work_item_id,
        "payload":      float_to_decimal(payload),  # ← converts floats to Decimal
    })