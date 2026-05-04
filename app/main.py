import threading
from fastapi import FastAPI
from pydantic import BaseModel
from app.queue import push, size
from app.debounce import worker_loop

app = FastAPI()

# This defines what a valid incoming signal looks like
class Signal(BaseModel):
    component_id: str
    signal_type:  str
    value:        float

@app.on_event("startup")
def start_worker():
    # When the server starts, launch the background worker in a separate thread
    t = threading.Thread(target=worker_loop, daemon=True)
    t.start()

@app.post("/api/signals", status_code=202)
def ingest_signal(signal: Signal):
    # Push to in-memory queue instantly — does NOT wait for DynamoDB
    push(signal.model_dump())
    return {"status": "accepted", "queue_size": size()}

@app.get("/health")
def health():
    return {"status": "ok", "queue_size": size()}