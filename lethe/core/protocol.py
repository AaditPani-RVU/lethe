from typing import Protocol
from dataclasses import dataclass


@dataclass
class Decision:
    allowed: bool
    confidence: float | None = None
    triggered_rule: str | None = None


class Guardrail(Protocol):
    def evaluate(self, prompt: str) -> Decision: ...
    def name(self) -> str: ...
