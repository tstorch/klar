import json
from datetime import datetime, timezone
from typing import Any


class Event:
    def __init__(
        self,
        event_type: str,
        aggregate_id: str,
        data: dict[str, Any],
        timestamp: datetime | None = None,
        version: int = 1,
    ):
        self.event_type = event_type
        self.aggregate_id = aggregate_id
        self.data = data
        # Always store timezone-aware UTC timestamps
        self.timestamp = timestamp or datetime.now(timezone.utc)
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
