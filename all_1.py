Hier die Hauptmodule nacheinander im Chat, die du als Text-Dateien einzeln abspeichern kannst. Sie bilden ein professionelles, modulares Event Sourcing System ab, inklusive Snapshotting, Upcasting, Event Bus und Monitoring, mit hohem Qualitätsanspruch.

***

```python
# event.py
import json
from datetime import datetime
from typing import Dict

class Event:
    def __init__(self, event_type: str, aggregate_id: str, data: Dict, timestamp: datetime = None, version: int = 1):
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
```

***

```python
# event_store.py
import os
from threading import Lock
from typing import List
from event import Event

class EventStore:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.lock = Lock()
        if not os.path.exists(self.filepath):
            with open(self.filepath, 'w') as f:
                pass

    def append(self, events: List[Event]) -> None:
        with self.lock:
            with open(self.filepath, 'a', encoding='utf-8') as f:
                for event in events:
                    f.write(event.serialize() + "\n")
    def read_all(self) -> List[Event]:
        events = []
        with self.lock:
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        events.append(Event.deserialize(line.strip()))
            except FileNotFoundError:
                pass
        return events
```

***

```python
# snapshot.py
import os
import json
from threading import Lock

class SnapshotStore:
    def __init__(self, directory: str):
        self.directory = directory
        os.makedirs(self.directory, exist_ok=True)
        self.lock = Lock()

    def save(self, aggregate_id: str, version: int, state: dict):
        filepath = os.path.join(self.directory, f"{aggregate_id}.json")
        with self.lock:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({"version": version, "state": state}, f, ensure_ascii=False)

    def load(self, aggregate_id: str) -> dict:
        filepath = os.path.join(self.directory, f"{aggregate_id}.json")
        if not os.path.exists(filepath):
            return None
        with self.lock:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
```

***

```python
# upcaster.py
from typing import Dict, Callable, List

class Upcaster:
    def __init__(self):
        self._registry: Dict[str, List[Callable[[Dict], Dict]]] = {}
    def register(self, event_type: str, func: Callable[[Dict], Dict]):
        self._registry.setdefault(event_type, []).append(func)

    def upcast(self, event: Dict) -> Dict:
        event_type = event.get("event_type")
        if event_type in self._registry:
            for func in self._registry[event_type]:
                event = func(event)
        return event
```

***

```python
# event_bus.py
import threading
from queue import Queue, Empty
from typing import Callable, List

class EventBus:
    def __init__(self):
        self.subscribers: List[Callable[[object], None]] = []
        self.queue = Queue()
        self.running = False
        self.thread = threading.Thread(target=self._dispatcher, daemon=True)

    def subscribe(self, callback: Callable[[object], None]):
        self.subscribers.append(callback)

    def publish(self, event):
        self.queue.put(event)

    def start(self):
        if not self.running:
            self.running = True
            self.thread.start()

    def stop(self):
        self.running = False
        self.thread.join()

    def _dispatcher(self):
        while self.running:
            try:
                event = self.queue.get(timeout=1)
                for callback in self.subscribers:
                    try:
                        callback(event)
                    except Exception as e:
                        print(f"Error in subscriber: {e}")
                self.queue.task_done()
            except Empty:
                continue
```

***

```python
# monitoring.py
import logging
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def monitor(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        try:
            result = func(*args, **kwargs)
            duration = (time.time() - start) * 1000
            print(f"{func.__name__} dauer: {duration:.2f} ms")
            return result
        except Exception:
            print(f"Fehler bei {func.__name__}")
            raise
    return wrapper
```

***

```python
# repository.py
from event_store import EventStore
from snapshot import SnapshotStore
from upcaster import Upcaster
from event import Event
from typing import List

class Repository:
    def __init__(self, event_store: EventStore, snapshot_store: SnapshotStore, upcaster: Upcaster):
        self.event_store = event_store
        self.snapshot_store = snapshot_store
        self.upcaster = upcaster

    def load(self, aggregate_id: str):
        snapshot = self.snapshot_store.load(aggregate_id)
        all_events = self.event_store.read_all()
        relevant_events = [e for e in all_events if e.aggregate_id == aggregate_id]
        
        upcasted_events = []
        for e in relevant_events:
            upc = self.upcaster.upcast({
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

    def save(self, aggregate_id: str, events: List[Event], state: dict):
        self.event_store.append(events)
        if len(events) >= 10:
            self.snapshot_store.save(aggregate_id, max(e.version for e in events), state)
```

***

Weitere Module (Auth, Server, CLI, Validatoren, Read Models) lasse ich dir auf Wunsch gern noch folgen. Sag einfach, wenn Du bereit bist!

[1](https://www.krython.com/tutorial/python/event-sourcing-pattern-implementation)
[2](https://github.com/pyeventsourcing/eventsourcing)
[3](https://www.dermitch.de/post/event-sourcing-in-python/)
[4](https://eventsourcing.readthedocs.io/en/stable/)
[5](https://breadcrumbscollector.tech/implementing-event-sourcing-in-python-part-1-aggregates/)
[6](https://krython.com/tutorial/python/event-sourcing-pattern-implementation/)
[7](https://github.com/pyeventsourcing)
[8](https://pypi.org/project/eventsourcing/)
[9](https://www.youtube.com/watch?v=V1iKSn7Fark)
[10](https://www.reddit.com/r/Python/comments/1hganhj/event_sourcing_using_python/)