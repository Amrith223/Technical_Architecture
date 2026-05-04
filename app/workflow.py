# STATE PATTERN
# Think of a traffic light — it can only go Green→Yellow→Red→Green.
# It cannot jump from Green directly to Red.
# Each state knows what comes next.

from app.dynamo import work_items_table

class WorkItemState:
    """Base state — all states must implement these methods."""
    def investigate(self, work_item_id: str):
        print(f"Cannot investigate from {self.__class__.__name__}")
    def resolve(self, work_item_id: str):
        print(f"Cannot resolve from {self.__class__.__name__}")
    def close(self, work_item_id: str):
        print(f"Cannot close from {self.__class__.__name__}")
    def name(self) -> str:
        raise NotImplementedError

class OpenState(WorkItemState):
    def name(self): return "OPEN"
    def investigate(self, work_item_id: str):
        _update_status(work_item_id, "INVESTIGATING")
        print(f"Work Item {work_item_id} → INVESTIGATING")
        return InvestigatingState()

class InvestigatingState(WorkItemState):
    def name(self): return "INVESTIGATING"
    def resolve(self, work_item_id: str):
        _update_status(work_item_id, "RESOLVED")
        print(f"Work Item {work_item_id} → RESOLVED")
        return ResolvedState()

class ResolvedState(WorkItemState):
    def name(self): return "RESOLVED"
    def close(self, work_item_id: str):
        _update_status(work_item_id, "CLOSED")
        print(f"Work Item {work_item_id} → CLOSED")
        return ClosedState()

class ClosedState(WorkItemState):
    def name(self): return "CLOSED"
    # No transitions allowed from CLOSED

def _update_status(work_item_id: str, status: str):
    """Update the Work Item status in DynamoDB."""
    work_items_table.update_item(
        Key={"work_item_id": work_item_id},
        UpdateExpression="SET #s = :s",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": status},
    )