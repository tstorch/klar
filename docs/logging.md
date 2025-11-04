# Logging

Die Basiskonfiguration kann über `event_sourcing.logging_config.configure_logging()` gesetzt werden.

```python
from event_sourcing.logging_config import configure_logging

configure_logging()  # liest LOG_LEVEL und LOG_FORMAT
```

- Format `console`: klassisches Text-Logging
- Format `json`: strukturierte JSON-Logs mit Zeitstempel, Level, Loggername und Nachricht
