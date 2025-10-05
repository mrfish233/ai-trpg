from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any


@dataclass
class Character:
    name: str
    level: int
    character_class: str
    abilities: Dict[str, int]
    stats: Dict[str, int]
    dice_pool: List[str]
    items: List[str] = field(default_factory=list)
    spells: List[str] = field(default_factory=list)
    traits: List[str] = field(default_factory=list)
    status_effects: List[str] = field(default_factory=list)

    def ability_modifier(self, ability: str) -> int:
        score = self.abilities.get(ability.lower(), 10)
        return (score - 10) // 2

    def update_stat(self, stat: str, delta: int) -> None:
        key = stat.lower()
        if key not in self.stats:
            self.stats[key] = 0
        self.stats[key] += delta
        if key in {"hp", "lp", "life", "health"}:
            self.stats[key] = max(0, self.stats[key])

    def set_stat(self, stat: str, value: int) -> None:
        self.stats[stat.lower()] = value

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DialogueEntry:
    timestamp: datetime
    speaker: str
    message: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "speaker": self.speaker,
            "message": self.message,
            "metadata": self.metadata,
        }


@dataclass
class EventRecord:
    id: str
    title: str
    description: str
    npcs: List[str]
    difficulty: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "npcs": self.npcs,
            "difficulty": self.difficulty,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class PendingRoll:
    character: Character
    dice_expression: str
    ability: Optional[str]
    base_dc: int
    adjusted_dc: int
    difficulty_factor: float
    narrative_prompt: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "character": self.character.name,
            "dice_expression": self.dice_expression,
            "ability": self.ability,
            "base_dc": self.base_dc,
            "adjusted_dc": self.adjusted_dc,
            "difficulty_factor": self.difficulty_factor,
            "narrative_prompt": self.narrative_prompt,
        }


@dataclass
class GameState:
    players: Dict[str, Character]
    history: List[DialogueEntry] = field(default_factory=list)
    events: List[EventRecord] = field(default_factory=list)
    pending_roll: Optional[PendingRoll] = None
    difficulty_factor: float = 1.0
    recent_outcomes: List[bool] = field(default_factory=list)

    def add_dialogue(self, speaker: str, message: str, metadata: Optional[Dict[str, Any]] = None) -> DialogueEntry:
        entry = DialogueEntry(
            timestamp=datetime.now(timezone.utc),
            speaker=speaker,
            message=message,
            metadata=metadata or {},
        )
        self.history.append(entry)
        return entry

    def add_event(self, event: EventRecord) -> None:
        self.events.append(event)

    def set_pending_roll(self, pending: Optional[PendingRoll]) -> None:
        self.pending_roll = pending

    def register_outcome(self, success: bool, window: int = 6) -> None:
        self.recent_outcomes.append(success)
        if len(self.recent_outcomes) > window:
            self.recent_outcomes.pop(0)

    def serialize(self) -> Dict[str, Any]:
        return {
            "players": {name: player.to_dict() for name, player in self.players.items()},
            "history": [entry.to_dict() for entry in self.history],
            "events": [event.to_dict() for event in self.events],
            "pending_roll": self.pending_roll.to_dict() if self.pending_roll else None,
            "difficulty_factor": self.difficulty_factor,
            "recent_outcomes": self.recent_outcomes,
        }

    @staticmethod
    def deserialize(payload: Dict[str, Any]) -> "GameState":
        players = {
            name: Character(
                name=data["name"],
                level=data["level"],
                character_class=data["character_class"],
                abilities=data["abilities"],
                stats=data["stats"],
                dice_pool=data.get("dice_pool", []),
                items=data.get("items", []),
                spells=data.get("spells", []),
                traits=data.get("traits", []),
                status_effects=data.get("status_effects", []),
            )
            for name, data in payload.get("players", {}).items()
        }
        state = GameState(players=players)
        for entry in payload.get("history", []):
            state.history.append(
                DialogueEntry(
                    timestamp=datetime.fromisoformat(entry["timestamp"]),
                    speaker=entry["speaker"],
                    message=entry["message"],
                    metadata=entry.get("metadata", {}),
                )
            )
        for event in payload.get("events", []):
            state.events.append(
                EventRecord(
                    id=event["id"],
                    title=event["title"],
                    description=event["description"],
                    npcs=event.get("npcs", []),
                    difficulty=event.get("difficulty", "unknown"),
                    timestamp=datetime.fromisoformat(event["timestamp"]),
                )
            )
        pending_data = payload.get("pending_roll")
        if pending_data:
            character = players.get(pending_data["character"])
            if character:
                state.pending_roll = PendingRoll(
                    character=character,
                    dice_expression=pending_data["dice_expression"],
                    ability=pending_data.get("ability"),
                    base_dc=pending_data.get("base_dc", 10),
                    adjusted_dc=pending_data.get("adjusted_dc", pending_data.get("base_dc", 10)),
                    difficulty_factor=pending_data.get("difficulty_factor", 1.0),
                    narrative_prompt=pending_data.get("narrative_prompt", ""),
                )
        state.difficulty_factor = payload.get("difficulty_factor", 1.0)
        state.recent_outcomes = payload.get("recent_outcomes", [])
        return state
