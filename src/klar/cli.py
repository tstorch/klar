import argparse
import json
from typing import Any

from .event import Event
from .event_store import EventStore
from .monitoring import monitor
from .read_models import CsvReadModel, JsonReadModel
from .repository import Repository
from .snapshot import SnapshotStore
from .upcaster import Upcaster


@monitor
def cli() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--command", required=True, choices=["add", "get"]) 
    parser.add_argument("--aggregate_id")
    parser.add_argument("--events")
    parser.add_argument("--event_log", default="events.log")
    parser.add_argument("--snapshot_dir", default="snapshots")
    parser.add_argument("--json_read_model", default="readmodel.json")
    parser.add_argument("--csv_read_model", default="readmodel.csv")

    args = parser.parse_args()

    event_store = EventStore(args.event_log)
    snapshot_store = SnapshotStore(args.snapshot_dir)
    upcaster = Upcaster()
    json_rm = JsonReadModel(args.json_read_model)
    csv_rm = CsvReadModel(args.csv_read_model, ["id", "name", "value"], "id")
    repo = Repository(event_store, snapshot_store, upcaster)

    if args.command == "add":
        if not args.aggregate_id or not args.events:
            print("aggregate_id and events required for add")
            return
        events_data: list[dict[str, Any]] = json.loads(args.events)
        events: list[Event] = []
        version = 1
        for e in events_data:
            events.append(Event(e["event_type"], args.aggregate_id, e["data"], version=version))
            version += 1
        state: dict[str, Any] = {}
        repo.save(args.aggregate_id, events, state)
        json_rm.update(args.aggregate_id, state)
        csv_rm.update(args.aggregate_id, state)
        print(f"Saved {len(events)} events for {args.aggregate_id}")
    elif args.command == "get":
        if not args.aggregate_id:
            print("aggregate_id required for get")
            return
    state_opt: dict[str, Any] | None = json_rm.query(args.aggregate_id)
    print(state_opt if state_opt is not None else "{}")

if __name__ == "__main__":
    cli()
