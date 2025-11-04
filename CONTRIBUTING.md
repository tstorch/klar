# Beitrag leisten

Vielen Dank für dein Interesse! So kannst du beitragen:

- Eröffne ein Issue für Bugs/Ideen.
- Erstelle einen PR von einem Feature-Branch.
- Stelle sicher, dass Lint, Typecheck und Tests lokal grün sind.

## Dev-Setup

```bash
pip install -e '.[dev]'
pre-commit install
make lint
make typecheck
make test
```

Bitte halte PRs klein und fokussiert; ergänze Tests, wenn du Verhalten änderst.
