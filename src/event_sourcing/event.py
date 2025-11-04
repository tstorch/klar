import json
from datetime import datetime
from typing import Dict, Any, Optional

class Event:
    def __init__(self, event_type: str, aggregate_id: str, data: Dict[str, Any], timestamp: Optional[datetime] = None, version: int = 1):
        self.event_type = event_type
        self.aggregate_id = aggregate_id
        self.data = data
        self.timestamp = timestamp or datetime.utcnow()
        self.version = version

    def serialize(self) -> str:
        return json.dumps({
            "event_type": self.event_type,
            "aggregate_id": self.aggregate_id,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "version": self.version
        }, ensure_ascii=False)

    @staticmethod
    def deserialize(data_str: str) -> "Event":
        data = json.loads(data_str)
        return Event(
            data["event_type"],
            data["aggregate_id"],
            data["data"],
            datetime.fromisoformat(data["timestamp"]),
            data["version"]
        )
