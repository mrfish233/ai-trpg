from __future__ import annotations

from trpg.models import Character, EventRecord, GameState
from trpg.storage import load_game, save_game


def build_character() -> Character:
    return Character(
        name="Test Hero",
        level=2,
        character_class="Wizard",
        abilities={"intelligence": 16, "dexterity": 12},
        stats={"hp": 18, "mana": 12},
        dice_pool=["d20", "d6"],
        items=["Spellbook"],
    )


def test_save_and_load_roundtrip(tmp_path) -> None:
    state = GameState(players={})
    hero = build_character()
    state.players[hero.name] = hero
    state.add_dialogue("GM", "Welcome to the arcane sanctum.")
    state.add_event(
        EventRecord(
            id="evt-1",
            title="Arcane Disturbance",
            description="A surge of wild magic ripples across the chamber.",
            npcs=["Archmage Lira"],
            difficulty="Standard",
        )
    )
    path = save_game(state, tmp_path)
    assert path.endswith("latest.json")

    loaded = load_game(tmp_path)
    assert loaded is not None
    assert hero.name in loaded.players
    assert loaded.players[hero.name].stats["hp"] == 18
    assert len(loaded.history) == 1
    assert loaded.events[0].title == "Arcane Disturbance"
