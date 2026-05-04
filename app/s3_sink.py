import boto3
import json
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client("s3", region_name=os.getenv("AWS_REGION"))
BUCKET = os.getenv("S3_DATALAKE_BUCKET")

def store_raw_signal(signal: dict):
    """
    Save every raw signal as a JSON file in S3.
    This is the audit log — every signal ever received is stored here.
    File path: signals/YYYY/MM/DD/HH/<uuid>.json
    This structure makes it easy to query by date later.
    """
    now = datetime.utcnow()
    key = (
        f"signals/{now.year}/{now.month:02d}/"
        f"{now.day:02d}/{now.hour:02d}/{uuid.uuid4()}.json"
    )
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=json.dumps(signal),
        ContentType="application/json",
    )
    print(f"S3 stored: {key}")