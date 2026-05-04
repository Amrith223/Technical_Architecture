import fakeredis
import json

# fakeredis behaves exactly like real Redis but runs in memory locally
# When you move to AWS, swap this for a real Redis connection
redis_client = fakeredis.FakeRedis(decode_responses=True)

DASHBOARD_KEY = "dashboard:state"

def update_dashboard(component_id: str, work_item_id: str, status: str):
    """
    Store the latest state of each component in the cache.
    The UI reads from here instead of hitting DynamoDB every time.
    This is the 'hot path' — reads are instant.
    """
    state = get_dashboard()
    state[component_id] = {
        "work_item_id": work_item_id,
        "status": status,
    }
    redis_client.set(DASHBOARD_KEY, json.dumps(state))

def get_dashboard() -> dict:
    """Get the current dashboard state."""
    data = redis_client.get(DASHBOARD_KEY)
    if data:
        return json.loads(data)
    return {}