from collections.abc import Callable
from typing import Any


class SagaStep:
    def __init__(self, action: Callable[..., Any], compensating_action: Callable[..., Any]):
        self.action = action
        self.compensating_action = compensating_action

class Saga:
    def __init__(self):
        self.steps: list[SagaStep] = []
        self.completed_steps: list[SagaStep] = []

    def add_step(self, action: Callable[..., Any], compensating_action: Callable[..., Any]) -> None:
        self.steps.append(SagaStep(action, compensating_action))

    def execute(self) -> bool:
        try:
            for step in self.steps:
                step.action()
                self.completed_steps.append(step)
            return True
        except Exception:
            self._compensate()
            return False

    def _compensate(self) -> None:
        for step in reversed(self.completed_steps):
            try:
                step.compensating_action()
            except Exception:
                pass  # Log if needed
