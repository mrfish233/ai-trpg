from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class DifficultyManager:
    base_factor: float = 1.0
    minimum: float = 0.7
    maximum: float = 1.3
    smoothing: float = 0.05
    history_window: int = 6

    def adjust(self, state_results: List[bool]) -> Tuple[float, float]:
        if not state_results:
            return self.base_factor, 0.0
        successes = sum(1 for flag in state_results if flag)
        rate = successes / len(state_results)
        previous = self.base_factor
        if rate < 0.4:
            self.base_factor = min(self.maximum, self.base_factor + 0.1)
        elif rate > 0.75:
            self.base_factor = max(self.minimum, self.base_factor - 0.1)
        else:
            if self.base_factor > 1.0:
                self.base_factor = max(1.0, self.base_factor - self.smoothing)
            elif self.base_factor < 1.0:
                self.base_factor = min(1.0, self.base_factor + self.smoothing)
        return self.base_factor, self.base_factor - previous

    def apply(self, difficulty_class: int) -> int:
        adjusted = int(round(difficulty_class * self.base_factor))
        return max(5, adjusted)
