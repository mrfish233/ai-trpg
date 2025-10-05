from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

from .models import GameState


def default_save_path(directory: str) -> str:
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "latest.json")


def save_game(state: GameState, directory: str) -> str:
    payload: Dict[str, Any] = {
        "saved_at": datetime.now(timezone.utc).isoformat(),
        "state": state.serialize(),
    }
    path = default_save_path(directory)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return path


def load_game(directory: str) -> GameState | None:
    path = default_save_path(directory)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    state_payload = payload.get("state", {})
    return GameState.deserialize(state_payload)
