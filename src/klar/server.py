import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from .event import Event
from .event_store import EventStore
from .read_models import CsvReadModel, JsonReadModel
from .repository import Repository
from .snapshot import SnapshotStore
from .upcaster import Upcaster


class RequestHandler(BaseHTTPRequestHandler):
    event_store: EventStore | None = None
    repo: Repository | None = None
    json_rm: JsonReadModel | None = None
    csv_rm: CsvReadModel | None = None
    snapshot_store: SnapshotStore | None = None
    upcaster: Upcaster | None = None

    def _send(self, code: int, val: Any) -> None:
        self.send_response(code)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(val).encode("utf-8"))

    def do_POST(self) -> None:
        if self.path == "/add":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
                aggregate_id = data["aggregate_id"]
                events_raw = data["events"]
                events: list[Event] = []
                version = 1
                for e in events_raw:
                    events.append(Event(e["event_type"], aggregate_id, e["data"], version=version))
                    version += 1
                state: dict[str, Any] = {}
                assert self.repo is not None
                assert self.json_rm is not None
                assert self.csv_rm is not None
                self.repo.save(aggregate_id, events, state)
                self.json_rm.update(aggregate_id, state)
                self.csv_rm.update(aggregate_id, state)
                self._send(200, {"result": f"{len(events)} events saved"})
            except Exception as e:
                self._send(500, {"error": str(e)})
        else:
            self._send(404, {"error": "not found"})

    def do_GET(self) -> None:
        from urllib.parse import parse_qs, urlparse
        parsed = urlparse(self.path)
        if parsed.path == "/get":
            params = parse_qs(parsed.query)
            aggregate_id = params.get("aggregate_id", [None])[0]
            if aggregate_id is None:
                self._send(400, {"error": "aggregate_id required"})
                return
            assert self.json_rm is not None
            state = self.json_rm.query(aggregate_id)
            if state is None:
                self._send(404, {"error": "aggregate not found"})
            else:
                self._send(200, {"aggregate_id": aggregate_id, "state": state})
        else:
            self._send(404, {"error": "not found"})

def run_server(host: str = "localhost", port: int = 8000) -> None:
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
