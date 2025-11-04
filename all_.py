Hier sind die restlichen Module als separate Python-Dateien zum Abspeichern:

***

```python
# auth.py

from typing import Dict, List

class AuthorizationService:
    def __init__(self, user_roles: Dict[str, List[str]]):
        self.user_roles = user_roles

    def check_permission(self, user: str, action: str) -> bool:
        roles = self.user_roles.get(user, [])
        if "admin" in roles:
            return True
        if action == "read" and "reader" in roles:
            return True
        # Erweiterbar um weitere Rollen/Aktionen
        return False
```

***

```python
# read_models.py

import json
import csv
import os
from threading import Lock
from typing import Optional, List, Dict, Callable

class JsonReadModel:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.file_lock = Lock()
        if not os.path.exists(filepath):
            open(filepath, "w").close()

    def update(self, aggregate_id: str, state: dict):
        with self.file_lock:
            data = {}
            with open(self.filepath, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        obj = json.loads(line)
                        data[obj["aggregate_id"]] = obj["state"]
            data[aggregate_id] = state
            with open(self.filepath, "w", encoding="utf-8") as f:
                for aid, st in data.items():
                    f.write(json.dumps({"aggregate_id": aid, "state": st}, ensure_ascii=False) + "\n")

    def query(self, aggregate_id: str) -> Optional[dict]:
        with self.file_lock:
            if not os.path.exists(self.filepath):
                return None
            with open(self.filepath, "r", encoding="utf-8") as f:
                for line in f:
                    obj = json.loads(line.strip())
                    if obj["aggregate_id"] == aggregate_id:
                        return obj["state"]
        return None

    # Erweiterte Query mit Filter, Paging
    def query_filtered(self, filter_func: Optional[Callable[[dict], bool]] = None,
                       limit: int = 10, offset: int = 0) -> List[dict]:
        results = []
        with self.file_lock:
            if not os.path.exists(self.filepath):
                return results
            with open(self.filepath, "r", encoding="utf-8") as f:
                for line in f:
                    obj = json.loads(line.strip())
                    if filter_func is None or filter_func(obj["state"]):
                        results.append(obj)
            return results[offset:offset+limit]

class CsvReadModel:
    def __init__(self, filepath: str, columns: List[str], key_column: str):
        self.filepath = filepath
        self.columns = columns
        self.key_column = key_column
        self.lock = Lock()
        if not os.path.exists(filepath):
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()

    def update(self, aggregate_id: str, state: dict):
        with self.lock:
            rows = {}
            if os.path.exists(self.filepath):
                with open(self.filepath, "r", newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        rows[row[self.key_column]] = row
            new_row = {col: str(state.get(col, "")) for col in self.columns}
            new_row[self.key_column] = aggregate_id
            rows[aggregate_id] = new_row
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.columns)
                writer.writeheader()
                for row in rows.values():
                    writer.writerow(row)

    def query(self, aggregate_id: str) -> Optional[dict]:
        with self.lock:
            if not os.path.exists(self.filepath):
                return None
            with open(self.filepath, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row[self.key_column] == aggregate_id:
                        return dict(row)
        return None
```

***

```python
# validators.py

from typing import Dict

class Validator:
    def validate(self, aggregate_id: str, event: Dict):
        raise NotImplementedError()

class JsonValidator(Validator):
    def __init__(self, json_read_model):
        self.json_rm = json_read_model
    def validate(self, aggregate_id: str, event: Dict):
        state = self.json_rm.query(aggregate_id)
        et = event.get("event_type")
        if et == "Created" and state is not None:
            raise ValueError("Aggregate already exists")
        if et == "Updated" and state is None:
            raise ValueError("Aggregate does not exist")

class CsvValidator(Validator):
    def __init__(self, csv_read_model):
        self.csv_rm = csv_read_model
    def validate(self, aggregate_id: str, event: Dict):
        state = self.csv_rm.query(aggregate_id)
        et = event.get("event_type")
        if et == "Created" and state is not None:
            raise ValueError("Aggregate already exists")
        if et == "Updated" and state is None:
            raise ValueError("Aggregate does not exist")
```

***

```python
# cli.py

import argparse
import json
from repository import Repository
from event_store import EventStore
from snapshot import SnapshotStore
from upcaster import Upcaster
from read_models import JsonReadModel, CsvReadModel
from validators import JsonValidator, CsvValidator
from monitoring import monitor

def cli():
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
        events_data = json.loads(args.events)
        from event import Event
        events = []
        version = 1
        for e in events_data:
            events.append(Event(e["event_type"], args.aggregate_id, e["data"], version=version))
            version += 1
        state = {}  # state calculation would happen here or aggregate logic
        repo.save(args.aggregate_id, events, state)
        json_rm.update(args.aggregate_id, state)
        csv_rm.update(args.aggregate_id, state)
        print(f"Saved {len(events)} events for {args.aggregate_id}")
    elif args.command == "get":
        if not args.aggregate_id:
            print("aggregate_id required for get")
            return
        state = json_rm.query(args.aggregate_id)
        print(state if state else "{}")

if __name__ == "__main__":
    cli()
```

***

```python
# server.py

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from repository import Repository
from event_store import EventStore
from snapshot import SnapshotStore
from upcaster import Upcaster
from read_models import JsonReadModel, CsvReadModel
from validators import JsonValidator, CsvValidator

class RequestHandler(BaseHTTPRequestHandler):
    event_store = None
    repo = None
    json_rm = None
    csv_rm = None
    snapshot_store = None
    upcaster = None

    def _send(self, code, val):
        self.send_response(code)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(val).encode("utf-8"))

    def do_POST(self):
        if self.path == "/add":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
                aggregate_id = data["aggregate_id"]
                events_raw = data["events"]
                from event import Event
                events = []
                version = 1
                for e in events_raw:
                    events.append(Event(e["event_type"], aggregate_id, e["data"], version=version))
                    version += 1
                state = {}
                self.repo.save(aggregate_id, events, state)
                self.json_rm.update(aggregate_id, state)
                self.csv_rm.update(aggregate_id, state)
                self._send(200, {"result": f"{len(events)} events saved"})
            except Exception as e:
                self._send(500, {"error": str(e)})
        else:
            self._send(404, {"error": "not found"})

    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        parsed = urlparse(self.path)
        if parsed.path == "/get":
            params = parse_qs(parsed.query)
            aggregate_id = params.get("aggregate_id", [None])[0]
            if aggregate_id is None:
                self._send(400, {"error": "aggregate_id required"})
                return
            state = self.json_rm.query(aggregate_id)
            if state is None:
                self._send(404, {"error": "aggregate not found"})
            else:
                self._send(200, {"aggregate_id": aggregate_id, "state": state})
        else:
            self._send(404, {"error": "not found"})

def run_server(host="localhost", port=8000):
    event_store = EventStore("events.log")
    snapshot_store = SnapshotStore("snapshots")
    upcaster = Upcaster()
    json_rm = JsonReadModel("readmodel.json")
    csv_rm = CsvReadModel("readmodel.csv", ["id", "name", "value"], "id")
    repo = Repository(event_store, snapshot_store, upcaster)

    RequestHandler.event_store = event_store
    RequestHandler.repo = repo
    RequestHandler.json_rm = json_rm
    RequestHandler.csv_rm = csv_rm
    RequestHandler.snapshot_store = snapshot_store
    RequestHandler.upcaster = upcaster

    server = HTTPServer((host, port), RequestHandler)
    print(f"Server started at http://{host}:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
```

***

Falls weitere Module wie Sagas, Security-Enhancements oder Tests gewünscht sind, einfach Bescheid geben.

Diese Module kannst du nun einzeln abspeichern und dein Event Sourcing System damit vollständig aufbauen.

[1](https://github.com/pyeventsourcing/eventsourcing)
[2](https://github.com/pyeventsourcing)
[3](https://breadcrumbscollector.tech/implementing-event-sourcing-in-python-part-2-robust-event-store-atop-postgresql/)
[4](https://www.stxnext.com/blog/event-sourcing-python)
[5](https://www.reddit.com/r/Python/comments/wic50k/library_for_building_eventdriven_or_event/)
[6](https://pypi.org/project/eventsourcing-sqlalchemy/)
[7](https://eventsourcing.readthedocs.io)
[8](https://eventsourcing.readthedocs.io/en/stable/topics/modules.html)
[9](https://www.youtube.com/watch?v=V1iKSn7Fark)
[10](https://stackoverflow.com/questions/73640959/how-to-move-domain-code-if-eventsourcing-library-records-aggregate-class-path)