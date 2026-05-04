import time
import uuid
import threading
from app.queue import pop
from app.dynamo import create_work_item, store_signal

DEBOUNCE_WINDOW_SECONDS = 10

# In-memory dictionary: component_id -> {work_item_id, expires_at}
active_windows = {}
lock = threading.Lock()  # makes sure two threads don't edit the dict at the same time

def get_or_create_work_item(component_id: str) -> str:
    now = time.time()
    with lock:
        entry = active_windows.get(component_id)
        if entry and entry["expires_at"] > now:
            # within the 10s window — reuse the same Work Item
            return entry["work_item_id"]
        else:
            # window expired or first signal — create a new Work Item
            new_id = str(uuid.uuid4())
            active_windows[component_id] = {
                "work_item_id": new_id,
                "expires_at":   now + DEBOUNCE_WINDOW_SECONDS,
            }
            create_work_item(work_item_id=new_id, component_id=component_id)
            return new_id

def worker_loop():
    """Runs forever in the background, draining the queue one signal at a time."""
    print("Debounce worker started")
    while True:
        signal = pop()
        if signal is None:
            time.sleep(0.01)  # queue empty, wait 10ms then check again
            continue
        component_id = signal.get("component_id")
        work_item_id = get_or_create_work_item(component_id)
        store_signal(
            signal_id=str(uuid.uuid4()),
            component_id=component_id,
            work_item_id=work_item_id,
            payload=signal,
        )