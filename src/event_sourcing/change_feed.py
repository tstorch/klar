from typing import Callable, List, Dict, Any

class ChangeFeed:
    def __init__(self):
        self.subscribers: List[Callable[[Dict[str, Any]], None]] = []

    def subscribe(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        self.subscribers.append(callback)

    def notify(self, event: Dict[str, Any]) -> None:
        for subscriber in self.subscribers:
            try:
                subscriber(event)
            except Exception as e:
                print(f"ChangeFeed subscriber error: {e}")
