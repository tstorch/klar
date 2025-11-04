import os
from threading import Lock
from typing import List
from .event import Event

class EventStore:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.lock = Lock()
        if not os.path.exists(self.filepath):
            # create empty file if missing
            open(self.filepath, 'w', encoding='utf-8').close()

    def append(self, events: List[Event]) -> None:
        with self.lock:
            with open(self.filepath, 'a', encoding='utf-8') as f:
                for event in events:
                    f.write(event.serialize() + "\n")

    def read_all(self) -> List[Event]:
        events: List[Event] = []
        with self.lock:
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            events.append(Event.deserialize(line))
            except FileNotFoundError:
                pass
        return events
