import time
import uuid
import threading
from app.queue import pop
from app.dynamo import create_work_item, store_signal
from app.s3_sink import store_raw_signal
from app.cache import update_dashboard
from app.aggregations import record_signal_aggregation
from app.alerting import alerter

DEBOUNCE_WINDOW_SECONDS = 10
active_windows = {}
lock = threading.Lock()

def get_or_create_work_item(component_id: str) -> str:
    now = time.time()
    with lock:
        entry = active_windows.get(component_id)
        if entry and entry["expires_at"] > now:
            return entry["work_item_id"]
        else:
            new_id = str(uuid.uuid4())
            active_windows[component_id] = {
                "work_item_id": new_id,
                "expires_at": now + DEBOUNCE_WINDOW_SECONDS,
            }
            create_work_item(work_item_id=new_id, component_id=component_id)
            # Send alert when new Work Item is created
            alerter.alert(component_id, "NEW", f"New incident created: {new_id}")
            # Update dashboard cache
            update_dashboard(component_id, new_id, "OPEN")
            return new_id

def worker_loop():
    print("Debounce worker started")
    while True:
        signal = pop()
        if signal is None:
            time.sleep(0.01)
            continue
        component_id = signal.get("component_id")
        work_item_id = get_or_create_work_item(component_id)

        # 1. Store in DynamoDB (Source of Truth)
        store_signal(
            signal_id=str(uuid.uuid4()),
            component_id=component_id,
            work_item_id=work_item_id,
            payload=signal,
        )
        # 2. Store raw signal in S3 (Data Lake / Audit Log)
        store_raw_signal(signal)

        # 3. Record aggregation (Timeseries)
        record_signal_aggregation(component_id)