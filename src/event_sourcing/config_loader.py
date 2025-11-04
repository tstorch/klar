import configparser
import os
import threading
import time
from collections.abc import Callable
from typing import Any


class ConfigLoader:
    def __init__(self, filepath: str, on_reload: Callable[[], None] | None = None):
        self.filepath = filepath
        self.on_reload = on_reload
        self.config = configparser.ConfigParser()
        self._last_modified = 0.0
        self._lock = threading.Lock()
        self._load()
        self._watcher_thread = threading.Thread(target=self._watch_loop, daemon=True)
        self._watcher_thread.start()

    def _load(self) -> None:
        with self._lock:
            self.config.read(self.filepath)
            self._last_modified = self._get_mtime()

    def _get_mtime(self) -> float:
        try:
            return os.path.getmtime(self.filepath)
        except FileNotFoundError:
            return 0.0

    def get(self, section: str, option: str, fallback: Any | None = None) -> Any | None:
        with self._lock:
            if self.config.has_option(section, option):
                return self.config.get(section, option)
            return fallback

    def _watch_loop(self) -> None:
        while True:
            time.sleep(1)
            mtime = self._get_mtime()
            if mtime != self._last_modified and mtime != 0.0:
                self._load()
                if self.on_reload:
                    self.on_reload()
