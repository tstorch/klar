# Event Sourcing (Python)

Diese Codebasis ist in ein src-basiertes Paket organisiert.

## Struktur

- src/event_sourcing/
  - event.py, event_store.py, snapshot.py, upcaster.py
  - repository.py, event_bus.py, read_models.py, validators.py
  - change_feed.py, config_loader.py, auth.py, monitoring.py
  - cli.py (Kommandozeile), server.py (HTTP-Server), sagas.py
- examples/
  - example_app.py (ShoppingCart-Demo)
- tests/
  - Platzhalter für Tests
- docs/
  - Platz für Architekturdoku/Notizen

## Installation

```bash
# Im Projektverzeichnis
pip install -e .
```

Alternativ für Entwicklungs-Tools (Pytest, Ruff, Pyright):

```bash
# Extras direkt installieren
pip install -e '.[dev]'

# oder über die mitgelieferte Datei
pip install -r requirements-dev.txt
```

Hinweis zu requirements.txt: Es gibt keine Laufzeit-Abhängigkeiten außerhalb der Standardbibliothek.
Alle optionalen Dev-Abhängigkeiten sind im pyproject als Extras ("dev") gepflegt, daher wurde kein
separates requirements.txt angelegt.

## CLI

```bash
# Beispiel: Einfügen
event-sourcing-cli --command add --aggregate_id A-1 \
  --events '[{"event_type":"Created","data":{"id":"A-1"}}]'

# Beispiel: Abfragen
event-sourcing-cli --command get --aggregate_id A-1
```

## Beispiel-App

```bash
python examples/example_app.py
```

## Makefile-Tasks

```bash
# Tests (pytest oder unittest, je nach Verfügbarkeit)
make test

# Linting & Format (Ruff)
make lint
make format

# Typechecking (Pyright)
make typecheck

# Beispiel ausführen
make example

# Coverage
make coverage
```

## Hinweise

- Die Root-Dateien bleiben als Wrapper oder werden schrittweise abgebaut.
- Für IDE-Importe ggf. den src-Pfad als Quellenordner konfigurieren.
- Pre-commit Hooks: Optional mit `pre-commit install` aktivieren, um Lint/Format lokal zu erzwingen.
