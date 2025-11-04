# Simple project tasks

.PHONY: test example lint format typecheck

# Prefer pytest if available, else fallback to unittest
test:
	@if command -v pytest >/dev/null 2>&1; then \
		echo "Running pytest"; \
		PYTHONPATH=src pytest -q; \
	else \
		echo "Running unittest"; \
		PYTHONPATH=src python -m unittest discover -s tests -v; \
	fi

example:
	PYTHONPATH=src python examples/example_app.py

lint:
	@if command -v ruff >/dev/null 2>&1; then \
		ruff check .; \
	else \
		echo "ruff not installed. Install with: pip install ruff"; \
	fi

format:
	@if command -v ruff >/dev/null 2>&1; then \
		ruff format .; \
	else \
		echo "ruff not installed. Install with: pip install ruff"; \
	fi

typecheck:
	@if command -v pyright >/dev/null 2>&1; then \
		pyright; \
	else \
		echo "pyright not installed. Install with: pip install pyright"; \
	fi
