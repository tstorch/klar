from collections.abc import Callable
from typing import Any


class ChangeFeed:
    def __init__(self):
        self.subscribers: list[Callable[[dict[str, Any]], None]] = []

    def subscribe(self, callback: Callable[[dict[str, Any]], None]) -> None:
        self.subscribers.append(callback)

    def notify(self, event: dict[str, Any]) -> None:
        for subscriber in self.subscribers:
            try:
                subscriber(event)
            except Exception as e:
                print(f"ChangeFeed subscriber error: {e}")
