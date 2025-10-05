# AI Game Master for TRPG Sessions

A desktop assistant that runs your tabletop role-playing adventures with an AI-powered Game Master (GM). The app loads player character sheets, orchestrates narrative events via an LLM, provides a shared dialogue log, handles interactive dice rolls, adapts encounter difficulty on the fly, and preserves every detail to resume later.

## Features

- **AI Game Master** – Generates scenes, NPCs, and consequences using OpenAI (or an offline-friendly stub if no key is configured).
- **Automatic party loading** – Drop JSON character sheets into `character_sheets/` and the app reads abilities, stats, and dice pools automatically.
- **Shared dialogue hub** – All narration, player inputs, dice rolls, and outcomes flow through the story panel for easy tracking.
- **Interactive dice tray** – Players roll via GUI buttons. The GM can request specific dice and resolves actions automatically.
- **Live stats dashboard** – A party overview highlights each hero’s class, level, HP, and mana, updating after every consequence.
- **Adaptive difficulty** – Silent, data-driven tweaks keep encounters tense yet fair by nudging DCs based on recent successes.
- **Comprehensive logging** – Every story beat, NPC decision, dice roll, and hidden difficulty adjustment is recorded to JSON lines.
- **Save & resume** – Campaign state (party, history, events, logs, dice results) persists to `saves/latest.json` with timestamps.

## Getting Started

### Prerequisites

- Python 3.10+
- (Optional) AI keys exposed via environment variables. The app checks `GROQ_API_KEY` first, then `OPENAI_API_KEY`; if neither is set, it falls back to the built-in narrative stub.

Install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Run the GM

```powershell
python main.py
```

The GUI opens with the latest save (if available). Otherwise, the GM greets the party with a fresh scene.

### Character Sheet Format

Provide one JSON file per party (list or single object) inside `character_sheets/`. Example:

```json
[
  {
    "name": "Aria Moonblade",
    "class": "Ranger",
    "level": 3,
    "abilities": {"strength": 12, "dexterity": 16, "constitution": 13, "intelligence": 11, "wisdom": 14, "charisma": 10},
    "stats": {"hp": 28, "mana": 8, "ac": 15},
    "dice_pool": ["d20", "d8"],
    "items": ["Longbow", "Twin Daggers"],
    "spells": ["Hunter's Mark"],
    "traits": ["Keen Sight"]
  }
]
```

Players submit actions with the format `Character Name: action description`. The GM will cue the required die roll, highlight the dice tray, and resolve the outcome.

## Data & Logs

- `logs/session-YYYYMMDD.jsonl` – Rolling log of every event, difficulty tweak, and system decision.
- `saves/latest.json` – Campaign snapshot with dialogue history, pending rolls, and player state.
- Dialogue history, events, and stats sync automatically when you reload.

## Testing

Unit tests live under `tests/`. Once you add or modify code, run:

```powershell
python -m pytest
```

## Roadmap Ideas

- Add configurable encounter templates and GM personalities.
- Export rich session summaries with Markdown formatting.
- Support remote clients over the network for distributed play.

Happy adventuring!
