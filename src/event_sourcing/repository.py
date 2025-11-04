from typing import Any, cast

from .event import Event
from .event_store import EventStore
from .snapshot import SnapshotStore
from .upcaster import Upcaster


class Repository:
    def __init__(
        self,
        event_store: EventStore,
        snapshot_store: SnapshotStore,
        upcaster: Upcaster | None,
    ):
        self.event_store = event_store
        self.snapshot_store = snapshot_store
        self.upcaster = upcaster or Upcaster()

    def load(self, aggregate_id: str) -> tuple[list[Event], dict[str, Any] | None]:
        snapshot = self.snapshot_store.load(aggregate_id)
        all_events = self.event_store.read_all()
        relevant_events = [e for e in all_events if e.aggregate_id == aggregate_id]

        upcasted_events: list[Event] = []
        for e in relevant_events:
            upc: dict[str, Any] = (self.upcaster.upcast({
                "event_type": e.event_type,
                "aggregate_id": e.aggregate_id,
                "data": e.data,
                "timestamp": e.timestamp.isoformat(),
                "version": e.version
            }) if self.upcaster else {
                "event_type": e.event_type,
                "aggregate_id": e.aggregate_id,
                "data": e.data,
                "timestamp": e.timestamp.isoformat(),
                "version": e.version
            })
            event_type: str = str(upc["event_type"])  # coerce to str
            aggregate_id2: str = str(upc["aggregate_id"])  # coerce to str
            data2: dict[str, Any] = cast(dict[str, Any], upc["data"])  # expect dict
            version2: int = int(upc["version"])  # coerce to int
            upcasted_events.append(Event(event_type, aggregate_id2, data2, e.timestamp, version2))
        return upcasted_events, snapshot

    def save(self, aggregate_id: str, events: list[Event], state: dict[str, Any]) -> None:
        self.event_store.append(events)
        if len(events) >= 10:
            self.snapshot_store.save(aggregate_id, max(e.version for e in events), state)
