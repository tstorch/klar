import threading
from collections.abc import Callable
from queue import Empty, Queue
from typing import Any


class EventBus:
    def __init__(self):
        self.subscribers: list[Callable[[Any], None]] = []
        self.queue: Queue[Any] = Queue()
        self.running = False
        self.thread = threading.Thread(target=self._dispatcher, daemon=True)

    def subscribe(self, callback: Callable[[Any], None]) -> None:
        self.subscribers.append(callback)

    def publish(self, event: Any) -> None:
        self.queue.put(event)

    def start(self) -> None:
        if not self.running:
            self.running = True
            self.thread.start()

    def stop(self) -> None:
        self.running = False
        self.thread.join()

    def _dispatcher(self) -> None:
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
