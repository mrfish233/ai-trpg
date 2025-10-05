from __future__ import annotations

import random
import uuid
from typing import Dict, Optional, Tuple

from .difficulty import DifficultyManager
from .llm_client import LLMResponse, build_llm_client
from .logger import GameLogger
from .models import Character, EventRecord, GameState, PendingRoll

ABILITY_MAP = {
    "attack": "strength",
    "strike": "strength",
    "climb": "strength",
    "force": "strength",
    "sneak": "dexterity",
    "hide": "dexterity",
    "pick": "dexterity",
    "shoot": "dexterity",
    "magic": "intelligence",
    "recall": "intelligence",
    "investigate": "intelligence",
    "perceive": "wisdom",
    "heal": "wisdom",
    "inspire": "charisma",
    "convince": "charisma",
}


class GameMaster:
    def __init__(self, logger: GameLogger, difficulty: Optional[DifficultyManager] = None) -> None:
        self.client = build_llm_client()
        self.logger = logger
        self.difficulty = difficulty or DifficultyManager()

    def introduce_scene(self, state: GameState) -> str:
        prompt = self._build_scene_prompt(state)
        response = self.client.generate(prompt, temperature=0.7)
        state.add_dialogue("GM", response.text, {"provider": response.provider})
        self.logger.log("scene", {"prompt": prompt, "response": response.text})
        return response.text

    def create_event(self, state: GameState) -> EventRecord:
        prompt = self._build_event_prompt(state)
        response = self.client.generate(prompt, temperature=0.8)
        title = response.text.split(".")[0][:80] or "Unfolding Event"
        event = EventRecord(
            id=str(uuid.uuid4()),
            title=title,
            description=response.text,
            npcs=self._guess_npcs(response.text),
            difficulty=self._estimate_difficulty(state),
        )
        state.add_event(event)
        state.add_dialogue("GM", response.text, {"provider": response.provider, "event_id": event.id})
        self.logger.log("event", {"prompt": prompt, "response": response.text, "event_id": event.id})
        return event

    def request_action_resolution(self, state: GameState, actor: Character, action: str) -> PendingRoll:
        ability = self._infer_ability(action)
        base_dc = self._base_difficulty(action, actor)
        adjusted_dc = self.difficulty.apply(base_dc)
        dice = self._select_dice(actor, ability)
        prompt = (
            f"Scene context:\n"
            f"- Actor: {actor.name} (Level {actor.level} {actor.character_class})\n"
            f"- Action: {action}\n"
            f"- Ability focus: {ability or 'general skill'}\n"
            f"- DC: {adjusted_dc}\n"
            "Respond with a short setup for the dice roll."
        )
        response = self.client.generate(prompt, temperature=0.6)
        pending = PendingRoll(
            character=actor,
            dice_expression=dice,
            ability=ability,
            base_dc=base_dc,
            adjusted_dc=adjusted_dc,
            difficulty_factor=self.difficulty.base_factor,
            narrative_prompt=response.text,
        )
        state.set_pending_roll(pending)
        state.add_dialogue("GM", response.text, {"prompt": prompt})
        self.logger.log(
            "roll_request",
            {
                "actor": actor.name,
                "action": action,
                "ability": ability,
                "dice": dice,
                "base_dc": base_dc,
                "adjusted_dc": adjusted_dc,
                "difficulty_factor": self.difficulty.base_factor,
                "narrative": response.text,
            },
        )
        return pending

    def resolve_roll(self, state: GameState, roll_total: int, detail: Dict[str, int]) -> Tuple[bool, LLMResponse]:
        pending = state.pending_roll
        if not pending:
            raise ValueError("No pending roll to resolve")
        modifier = 0
        if pending.ability:
            modifier = pending.character.ability_modifier(pending.ability)
        total = roll_total + modifier
        success = total >= pending.adjusted_dc
        state.register_outcome(success)
        factor, delta = self.difficulty.adjust(state.recent_outcomes)
        state.difficulty_factor = factor
        resolution_prompt = (
            f"Resolve the following action.\n"
            f"Actor: {pending.character.name}\n"
            f"Action: {pending.narrative_prompt}\n"
            f"Roll total: {roll_total} (modifier {modifier}) -> {total} vs DC {pending.adjusted_dc}.\n"
            f"Outcome: {'success' if success else 'failure'}.\n"
            "Provide a short cinematic narration (<=5 sentences) and suggest any mechanical consequences."
        )
        response = self.client.generate(resolution_prompt, temperature=0.7)
        if success and "reward" not in detail:
            detail["reward"] = max(0, total // 10)
        if success and "heal" not in detail:
            detail["heal"] = 0
        if not success and "damage" not in detail:
            detail["damage"] = max(1, (pending.adjusted_dc - total) // 2 or 1)
        self._apply_consequence(pending.character, success, detail)
        state.add_dialogue("GM", response.text, {"success": success, "roll_total": total})
        self.logger.log(
            "roll_resolution",
            {
                "character": pending.character.name,
                "roll": roll_total,
                "modifier": modifier,
                "total": total,
                "dc": pending.adjusted_dc,
                "success": success,
                "difficulty_factor": factor,
                "difficulty_delta": delta,
                "response": response.text,
            },
        )
        state.set_pending_roll(None)
        return success, response

    def _build_scene_prompt(self, state: GameState) -> str:
        roster = ", ".join(
            f"{char.name} (Lv {char.level} {char.character_class})"
            for char in state.players.values()
        )
        return (
            "Craft a scene opener for a tabletop RPG session featuring the following party: "
            f"{roster}. Highlight sensory details and introduce an immediate hook."
        )

    def _build_event_prompt(self, state: GameState) -> str:
        last_scene = state.history[-1].message if state.history else "The party awaits guidance."
        return (
            "Based on the recent story beat, propose the next dramatic event.\n"
            f"Latest scene: {last_scene}\n"
            "Identify involved NPCs and stakes. Keep it under 5 sentences."
        )

    @staticmethod
    def _guess_npcs(text: str) -> list[str]:
        tokens = [token.strip(",. !?") for token in text.split()]
        proper = [token for token in tokens if token.istitle()]
        return proper[:3]

    @staticmethod
    def _infer_ability(action: str) -> Optional[str]:
        lowered = action.lower()
        for keyword, ability in ABILITY_MAP.items():
            if keyword in lowered:
                return ability
        return None

    @staticmethod
    def _base_difficulty(action: str, actor: Character) -> int:
        length = len(action)
        base = 10 + min(10, length // 20)
        return max(8, base - actor.level // 2)

    @staticmethod
    def _select_dice(actor: Character, ability: Optional[str]) -> str:
        if ability and "d20" in actor.dice_pool:
            return "d20"
        if actor.dice_pool:
            return actor.dice_pool[0]
        return "d20"

    def _apply_consequence(self, actor: Character, success: bool, detail: Dict[str, int]) -> None:
        hp_key = "hp"
        if success:
            actor.update_stat(hp_key, detail.get("heal", 0))
            reward = detail.get("reward", 0)
            if reward:
                actor.items.append(f"Mystery Loot (+{reward})")
        else:
            damage = detail.get("damage", random.randint(1, 6))
            actor.update_stat(hp_key, -abs(damage))

    def _estimate_difficulty(self, state: GameState) -> str:
        avg_level = sum(char.level for char in state.players.values()) / max(1, len(state.players))
        if avg_level < 3:
            return "Easy"
        if avg_level < 6:
            return "Standard"
        return "Heroic"
