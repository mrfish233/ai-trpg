from __future__ import annotations

import json

from trpg.character_loader import load_characters


def test_character_loader_reads_json(tmp_path) -> None:
    payload = [
        {
            "name": "Aria",
            "class": "Ranger",
            "level": 3,
            "abilities": {"dexterity": 16, "wisdom": 14},
            "stats": {"hp": 24, "mana": 7},
            "dice_pool": ["d20", "d8"],
            "items": ["Bow"],
        }
    ]
    path = tmp_path / "party.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    characters = load_characters(str(tmp_path))

    assert "Aria" in characters
    aria = characters["Aria"]
    assert aria.level == 3
    assert aria.abilities["dexterity"] == 16
    assert "d20" in aria.dice_pool
