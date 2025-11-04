import logging
import time
from collections.abc import Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def monitor(func: F) -> F:
    def wrapper(*args: Any, **kwargs: Any):
        start = time.time()
        try:
            result = func(*args, **kwargs)
            duration = (time.time() - start) * 1000
            print(f"{func.__name__} dauer: {duration:.2f} ms")
            return result
        except Exception:
            print(f"Fehler bei {func.__name__}")
            raise
    return cast(F, wrapper)
