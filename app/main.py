import threading
from fastapi import FastAPI
from pydantic import BaseModel
from app.queue import push, size
from app.debounce import worker_loop
from app.cache import get_dashboard
from app.workflow import OpenState, InvestigatingState, ResolvedState

app = FastAPI()

# This defines what a valid incoming signal looks like
class Signal(BaseModel):
    component_id: str
    signal_type:  str
    value:        float

@app.on_event("startup")
def start_worker():
    t = threading.Thread(target=worker_loop, daemon=True)
    t.start()

@app.post("/api/signals", status_code=202)
def ingest_signal(signal: Signal):
    push(signal.model_dump())
    return {"status": "accepted", "queue_size": size()}

@app.get("/health")
def health():
    return {"status": "ok", "queue_size": size()}

@app.get("/dashboard")
def dashboard():
    """Reads from cache — never hits DynamoDB directly."""
    return get_dashboard()

@app.post("/work-items/{work_item_id}/investigate")
def investigate(work_item_id: str):
    state = OpenState()
    state.investigate(work_item_id)
    return {"work_item_id": work_item_id, "status": "INVESTIGATING"}

@app.post("/work-items/{work_item_id}/resolve")
def resolve(work_item_id: str):
    state = InvestigatingState()
    state.resolve(work_item_id)
    return {"work_item_id": work_item_id, "status": "RESOLVED"}

@app.post("/work-items/{work_item_id}/close")
def close(work_item_id: str):
    state = ResolvedState()
    state.close(work_item_id)
    return {"work_item_id": work_item_id, "status": "CLOSED"}