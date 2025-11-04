# Event Sourcing (Python)

<!-- Badges: Ersetze owner/repo passend zu deinem GitHub-Repo -->
<!-- CI -->
<!-- ![CI](https://github.com/your-org/your-repo/actions/workflows/ci.yml/badge.svg) -->
<!-- Docs -->
<!-- ![Docs](https://img.shields.io/badge/docs-mkdocs--material-blue) -->
<!-- Python Versions -->
<!-- ![Python](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-blue) -->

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

## Versionierung und Release

Dieses Projekt nutzt setuptools-scm für versionsbasierte Releases aus Git-Tags.

- Versionen werden automatisch aus Tags ermittelt (z. B. `v0.2.0`).
- Release-Workflow publiziert Pakete:
  - Tags beginnend mit `test-` -> TestPyPI
  - Tags beginnend mit `v` -> PyPI

Vorbereitung:

1) Lege in den Repository-Secrets folgende Tokens an:
   - `TEST_PYPI_API_TOKEN`
   - `PYPI_API_TOKEN`

2) Erzeuge ein Tag und pushe es:

```bash
git tag v0.2.0
git push origin v0.2.0
```

Für TestPyPI:

```bash
git tag test-0.2.0
git push origin test-0.2.0
```

## Hinweise

- Die Root-Dateien bleiben als Wrapper oder werden schrittweise abgebaut.
- Für IDE-Importe ggf. den src-Pfad als Quellenordner konfigurieren.
- Pre-commit Hooks: Optional mit `pre-commit install` aktivieren, um Lint/Format lokal zu erzwingen.

## Doku (MkDocs)

Die Projekt-Doku (mkdocs + Material) liegt im Ordner `docs/` und wird via GitHub Pages veröffentlicht.

Lokal bauen/servieren:

```bash
mkdocs serve
```

Deployment erfolgt automatisch durch den Workflow `.github/workflows/docs.yml` bei Push auf `main`.
