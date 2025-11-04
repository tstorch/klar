from typing import Dict, Callable, List, Any

class Upcaster:
    def __init__(self):
        self._registry: Dict[str, List[Callable[[Dict[str, Any]], Dict[str, Any]]]] = {}

    def register(self, event_type: str, func: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self._registry.setdefault(event_type, []).append(func)

    def upcast(self, event: Dict[str, Any]) -> Dict[str, Any]:
        event_type = event.get("event_type")
        if event_type in self._registry:
            for func in self._registry[event_type]:
                event = func(event)
        return event
