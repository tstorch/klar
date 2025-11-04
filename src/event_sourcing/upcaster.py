from collections.abc import Callable
from typing import Any


class Upcaster:
    def __init__(self):
        self._registry: dict[str, list[Callable[[dict[str, Any]], dict[str, Any]]]] = {}

    def register(self, event_type: str, func: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
        self._registry.setdefault(event_type, []).append(func)

    def upcast(self, event: dict[str, Any]) -> dict[str, Any]:
        event_type = event.get("event_type")
        if event_type in self._registry:
            for func in self._registry[event_type]:
                event = func(event)
        return event
