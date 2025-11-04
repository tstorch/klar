# Konfiguration

Das Projekt lässt sich primär über Umgebungsvariablen steuern.

## Wichtige Umgebungsvariablen

- `LOG_LEVEL`: z. B. `DEBUG`, `INFO` (Standard), `WARNING`, `ERROR`.
- `LOG_FORMAT`: `console` (Standard) oder `json` für strukturierte Logs.

Beispiel:

```bash
LOG_LEVEL=DEBUG LOG_FORMAT=json make example
```
