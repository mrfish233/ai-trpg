from __future__ import annotations

from trpg.difficulty import DifficultyManager


def test_difficulty_adjusts_for_failures() -> None:
    manager = DifficultyManager()
    factor, delta = manager.adjust([False, False, False, True])
    assert factor > 1.0
    assert delta > 0


def test_difficulty_adjusts_for_successes() -> None:
    manager = DifficultyManager(base_factor=1.2)
    factor, delta = manager.adjust([True, True, True, False])
    assert factor <= 1.2
    assert delta <= 0
    adjusted_dc = manager.apply(15)
    assert isinstance(adjusted_dc, int)
    assert adjusted_dc >= 5
