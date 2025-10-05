from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class GameLogger:
    """Persistent JSON-lines logger for all campaign activity."""

    def __init__(self, directory: str) -> None:
        self.directory = directory
        os.makedirs(directory, exist_ok=True)
        self._buffer: List[Dict[str, Any]] = []
        self._sink = None

    def set_sink(self, sink) -> None:
        self._sink = sink

    def log(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "payload": payload,
        }
        self._buffer.append(entry)
        if self._sink:
            self._sink(entry)
        return entry

    def flush(self, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = datetime.now(timezone.utc).strftime("session-%Y%m%d.jsonl")
        path = os.path.join(self.directory, filename)
        if self._buffer:
            with open(path, "a", encoding="utf-8") as handle:
                for entry in self._buffer:
                    handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
            self._buffer.clear()
        return path

    def export(self) -> List[Dict[str, Any]]:
        return list(self._buffer)
