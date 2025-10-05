from __future__ import annotations

import random
import re
from typing import Dict, List, Tuple

DICE_PATTERN = re.compile(r"^(?P<count>\d+)?d(?P<sides>\d+)$")


def roll_dice(notation: str) -> Tuple[int, List[int]]:
    parts = notation.lower().replace(" ", "").split("+")
    total = 0
    breakdown: List[int] = []
    for part in parts:
        match = DICE_PATTERN.match(part)
        if match:
            count = int(match.group("count") or 1)
            sides = int(match.group("sides"))
            for _ in range(count):
                value = random.randint(1, sides)
                breakdown.append(value)
                total += value
        else:
            modifier = int(part)
            total += modifier
    return total, breakdown


def format_roll_result(notation: str, rolls: List[int]) -> str:
    values = ", ".join(str(value) for value in rolls)
    return f"Rolled {notation}: [{values}]"


def aggregate_roll_detail(notation: str, rolls: List[int]) -> Dict[str, int]:
    detail = {
        "notation": notation,
        "total": sum(rolls),
    }
    if "d20" in notation:
        detail["critical"] = 1 if 20 in rolls else 0
        detail["fumble"] = 1 if 1 in rolls else 0
    return detail
