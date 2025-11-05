from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:  # noqa: D401
        # Minimaler JSON-Formatter ohne externe Abhängigkeiten
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat()
        payload: dict[str, Any] = {
            "timestamp": ts,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str | None = None, fmt: str | None = None) -> None:
    """Initialisiere die Logging-Konfiguration.

    level: Optionales Log-Level (z. B. "DEBUG"). Wenn nicht gesetzt, wird LOG_LEVEL aus der Umgebung verwendet.
    fmt:   Optionales Format ("console" oder "json"). Wenn nicht gesetzt, wird LOG_FORMAT aus der Umgebung verwendet.
    """
    level_name = (level or os.getenv("LOG_LEVEL") or "INFO").upper()
    format_name = (fmt or os.getenv("LOG_FORMAT") or "console").lower()

    numeric_level = getattr(logging, level_name, logging.INFO)

    # Root-Logger bereinigen
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    if format_name == "json":
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        root.addHandler(handler)
        root.setLevel(numeric_level)
    else:
        logging.basicConfig(
            level=numeric_level,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )
