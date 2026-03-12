from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(slots=True)
class RuntimeBudget:
    max_seconds: float
    started_at: float

    @classmethod
    def start(cls, max_seconds: float) -> "RuntimeBudget":
        return cls(max_seconds=max_seconds, started_at=time.monotonic())

    @property
    def elapsed(self) -> float:
        return max(0.0, time.monotonic() - self.started_at)

    @property
    def remaining(self) -> float:
        return max(0.0, self.max_seconds - self.elapsed)

    def expired(self) -> bool:
        return self.remaining <= 0
