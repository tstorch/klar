import csv
import json
import os
from collections.abc import Callable
from threading import Lock
from typing import Any


class JsonReadModel:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.file_lock = Lock()
        if not os.path.exists(filepath):
            open(filepath, "w").close()

    def update(self, aggregate_id: str, state: dict[str, Any]) -> None:
        with self.file_lock:
            data: dict[str, dict[str, Any]] = {}
            with open(self.filepath, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        obj = json.loads(line)
                        data[obj["aggregate_id"]] = obj["state"]
            data[aggregate_id] = state
            with open(self.filepath, "w", encoding="utf-8") as f:
                for aid, st in data.items():
                    line_obj = {"aggregate_id": aid, "state": st}
                    f.write(json.dumps(line_obj, ensure_ascii=False) + "\n")

    def query(self, aggregate_id: str) -> dict[str, Any] | None:
        with self.file_lock:
            if not os.path.exists(self.filepath):
                return None
            with open(self.filepath, encoding="utf-8") as f:
                for line in f:
                    obj = json.loads(line.strip())
                    if obj["aggregate_id"] == aggregate_id:
                        return obj["state"]
        return None

    def query_filtered(self, filter_func: Callable[[dict[str, Any]], bool] | None = None,
                       limit: int = 10, offset: int = 0) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        with self.file_lock:
            if not os.path.exists(self.filepath):
                return results
            with open(self.filepath, encoding="utf-8") as f:
                for line in f:
                    obj = json.loads(line.strip())
                    if filter_func is None or filter_func(obj["state"]):
                        results.append(obj)
            return results[offset:offset+limit]

class CsvReadModel:
    def __init__(self, filepath: str, columns: list[str], key_column: str):
        self.filepath = filepath
        self.columns = columns
        self.key_column = key_column
        self.lock = Lock()
        if not os.path.exists(filepath):
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()

    def update(self, aggregate_id: str, state: dict[str, Any]) -> None:
        with self.lock:
            rows: dict[str, dict[str, str]] = {}
            if os.path.exists(self.filepath):
                with open(self.filepath, newline="", encoding="utf-8") as f:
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

    def query(self, aggregate_id: str) -> dict[str, str] | None:
        with self.lock:
            if not os.path.exists(self.filepath):
                return None
            with open(self.filepath, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row[self.key_column] == aggregate_id:
                        return dict(row)
        return None
