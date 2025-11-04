from typing import Dict, Any
from .read_models import JsonReadModel, CsvReadModel

class Validator:
    def validate(self, aggregate_id: str, event: Dict[str, Any]) -> None:
        raise NotImplementedError("Implement in subclass")

class JsonValidator(Validator):
    def __init__(self, json_rm: JsonReadModel):
        self.json_rm = json_rm

    def validate(self, aggregate_id: str, event: Dict[str, Any]) -> None:
        state = self.json_rm.query(aggregate_id)
        etype = event.get("event_type")
        if etype == "Created" and state is not None:
            raise ValueError(f"Aggregate {aggregate_id} already exists")
        if etype == "Updated" and state is None:
            raise ValueError(f"Aggregate {aggregate_id} not found to update")

class CsvValidator(Validator):
    def __init__(self, csv_rm: CsvReadModel):
        self.csv_rm = csv_rm

    def validate(self, aggregate_id: str, event: Dict[str, Any]) -> None:
        state = self.csv_rm.query(aggregate_id)
        etype = event.get("event_type")
        if etype == "Created" and state is not None:
            raise ValueError(f"Aggregate {aggregate_id} already exists")
        if etype == "Updated" and state is None:
            raise ValueError(f"Aggregate {aggregate_id} not found to update")
