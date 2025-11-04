import os
import json
from threading import Lock
from typing import Optional, Dict, Any

class SnapshotStore:
    def __init__(self, directory: str):
        self.directory = directory
        os.makedirs(self.directory, exist_ok=True)
        self.lock = Lock()

    def save(self, aggregate_id: str, version: int, state: Dict[str, Any]) -> None:
        filepath = os.path.join(self.directory, f"{aggregate_id}.json")
        with self.lock:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({"version": version, "state": state}, f, ensure_ascii=False)

    def load(self, aggregate_id: str) -> Optional[Dict[str, Any]]:
        filepath = os.path.join(self.directory, f"{aggregate_id}.json")
        if not os.path.exists(filepath):
            return None
        with self.lock:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
