from typing import List, Dict, Any, Optional, Tuple
from .event_store import EventStore
from .snapshot import SnapshotStore
from .upcaster import Upcaster
from .event import Event

class Repository:
    def __init__(self, event_store: EventStore, snapshot_store: SnapshotStore, upcaster: Optional[Upcaster]):
        self.event_store = event_store
        self.snapshot_store = snapshot_store
        self.upcaster = upcaster or Upcaster()

    def load(self, aggregate_id: str) -> Tuple[List[Event], Optional[Dict[str, Any]]]:
        snapshot = self.snapshot_store.load(aggregate_id)
        all_events = self.event_store.read_all()
        relevant_events = [e for e in all_events if e.aggregate_id == aggregate_id]

        upcasted_events: List[Event] = []
        for e in relevant_events:
            upc = (self.upcaster.upcast({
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
            upcasted_events.append(Event(
                upc["event_type"], upc["aggregate_id"], upc["data"], e.timestamp, upc["version"]
            ))
        return upcasted_events, snapshot

    def save(self, aggregate_id: str, events: List[Event], state: Dict[str, Any]) -> None:
        self.event_store.append(events)
        if len(events) >= 10:
            self.snapshot_store.save(aggregate_id, max(e.version for e in events), state)
