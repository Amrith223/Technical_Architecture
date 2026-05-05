# Signal Ingestion System

A high-throughput signal ingestion backend built with FastAPI and AWS.

## What it does
- Ingests up to 10,000 signals/second via HTTP POST
- Uses an in-memory queue to absorb traffic bursts without crashing
- Debounces signals — 100 signals for the same component within 10 seconds
  creates only 1 Work Item, with all signals linked to it
- Stores raw signals in S3 as an audit log
- Stores structured Work Items in DynamoDB
- Records timeseries aggregations per component per minute
- Sends priority alerts using the Strategy Pattern
- Manages incident state using the State Pattern

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Queue | In-memory deque (bounded, 100k capacity) |
| Database | AWS DynamoDB |
| Data Lake | AWS S3 |
| Cache | Redis (fakeredis for local) |
| Cloud | AWS (eu-north-1) |

```
## Architecture
Client → POST /api/signals
↓
Ingestion endpoint (returns 202 instantly)
↓
In-memory bounded queue (shock absorber)
↓
Background worker thread
↓
Debounce logic (10s window per Component ID)
↓
┌─────────────────────────────────┐
│  DynamoDB WorkItems             │  ← 1 per component per window
│  DynamoDB Signals               │  ← all raw signals, linked
│  DynamoDB Aggregations          │  ← timeseries counts
│  S3 Data Lake                   │  ← full audit log
└─────────────────────────────────┘
```

## Design Patterns

### Strategy Pattern — Alerting
Different components trigger different alert priorities:
- `RDBMS_*` → P0 Critical alert
- `CACHE_*` → P2 Warning alert

New alert types can be added without changing existing code.

### State Pattern — Incident Lifecycle
OPEN → INVESTIGATING → RESOLVED → CLOSED

Each state controls what transitions are allowed next.
Invalid transitions are rejected automatically.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check + queue size |
| POST | /api/signals | Ingest signal (instant 202) |
| GET | /dashboard | Real-time component states |
| POST | /work-items/{id}/investigate | Transition to INVESTIGATING |
| POST | /work-items/{id}/resolve | Transition to RESOLVED |
| POST | /work-items/{id}/rca | Submit RCA and close |

## How to Run Locally

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Send a test signal:
```bash
curl -X POST http://127.0.0.1:8000/api/signals \
  -H "Content-Type: application/json" \
  -d '{"component_id":"CACHE_CLUSTER_01","signal_type":"CPU_HIGH","value":92.5}'
```

## Project Structure

```
signal-ingestion/
└── app/
    ├── main.py          # FastAPI app + ingestion endpoint
    ├── queue.py         # In-memory bounded queue
    ├── debounce.py      # Debounce worker + background thread
    ├── dynamo.py        # DynamoDB read/write
    ├── s3_sink.py       # S3 raw signal storage
    ├── cache.py         # Redis hot-path cache
    ├── aggregations.py  # Timeseries aggregation
    ├── alerting.py      # Strategy pattern — alert types
    └── workflow.py      # State pattern — incident lifecycle
```
