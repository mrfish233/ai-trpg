from __future__ import annotations

import json
import os
from typing import Dict, List

from .models import Character


def discover_character_sheets(directory: str) -> List[str]:
    paths: List[str] = []
    if not os.path.isdir(directory):
        return paths
    for entry in os.listdir(directory):
        if entry.lower().endswith(".json"):
            paths.append(os.path.join(directory, entry))
    return sorted(paths)


def load_characters(directory: str) -> Dict[str, Character]:
    characters: Dict[str, Character] = {}
    for path in discover_character_sheets(directory):
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, list):
            entries = data
        else:
            entries = [data]
        for entry in entries:
            character = Character(
                name=entry["name"],
                level=entry.get("level", 1),
                character_class=entry.get("class", entry.get("character_class", "Adventurer")),
                abilities={k.lower(): v for k, v in entry.get("abilities", {}).items()},
                stats={k.lower(): v for k, v in entry.get("stats", {}).items()},
                dice_pool=[die.lower() for die in entry.get("dice_pool", ["d20"])],
                items=entry.get("items", []),
                spells=entry.get("spells", []),
                traits=entry.get("traits", []),
                status_effects=entry.get("status_effects", []),
            )
            characters[character.name] = character
    return characters
