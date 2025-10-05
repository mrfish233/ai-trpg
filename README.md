# Tabletop RPG - AI Game Master

A comprehensive Python program for running tabletop role-playing games with an AI-powered Game Master.

## Features

### 1. AI Game Master

- Uses Large Language Models (LLM) to generate dynamic scenes, NPCs, and events
- Supports OpenAI API integration (with fallback for offline play)
- Adaptive storytelling based on player actions

### 2. Multi-Player Support

- Load character sheets from JSON files
- Automatic detection of player stats, abilities, equipment, and levels
- Multiple players can participate simultaneously

### 3. Interactive Dialogue System

- Central hub for all game interactions
- Displays story narration, player actions, NPC dialogue, and dice results
- Timestamped message history
- Color-coded messages for easy reading

### 4. Dice Rolling with GUI

- Interactive dice roller supporting d4, d6, d8, d10, d12, d20, d100
- Animated rolling effects
- Automatic resolution of action checks
- Modifier calculation based on character stats

### 5. Real-Time Stats Display

- Live display of all player statistics
- Shows HP, levels, attributes, equipment, and spells
- Updates automatically when players gain items or take damage

### 6. Dynamic Difficulty Adjustment

- Silent difficulty scaling based on player success rates
- Increases challenge when players succeed too often
- Reduces difficulty when players struggle
- Completely transparent to players
- Logged for GM reference

### 7. Comprehensive Logging

- Everything is recorded: story generation, dice rolls, decisions, difficulty changes
- Separate log file (`trpg_game.log`) for debugging and review
- Timestamped entries with severity levels

### 8. Save/Load System

- Complete game state saved in human-readable JSON format
- Includes:
  - All player data and stats
  - Complete dialogue history
  - Event log with timestamps
  - Dice roll results
  - NPC information
  - Current scene and story state
- Resume games exactly where you left off

## Installation

### Requirements

- Python 3.8 or higher
- tkinter (usually included with Python; see notes below)
- `openai` (optional, for LLM features)

### Setup

1. Basic requirements

- Python 3.8 or higher
- tkinter (usually included with Python; on some Linux distributions you may need to install the system package — see below)

2. Install Python packages (optional)

If you want LLM features, install the Python package:

```bash
pip install openai
```

3. Installing tkinter (if missing)

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install python3-tk
```

On Fedora:

```bash
sudo dnf install python3-tkinter
```

On macOS, tkinter is typically included with the standard Python installer from python.org. If you're using Homebrew Python you may need additional steps.

4. Set OpenAI API Key (optional)

On Linux/macOS (bash or zsh):

```bash
export OPENAI_API_KEY="your-api-key-here"
```

On Windows (PowerShell):

```powershell
$env:OPENAI_API_KEY = 'your-api-key-here'
```

Note: Without an API key the program will fall back to non-LLM content generation.

## Usage

### Starting the Game

```bash
python trpg_game.py
```

### Loading Characters

1. Click **File > Load Character**
2. Select a JSON character sheet
3. The character will be added to the game and appear in the player dropdown

### Playing the Game

1. **Select your character** from the dropdown
2. **Type your action** in the action field
3. **Click "Submit Action"**
4. If the action requires a roll, **click the appropriate dice button** (usually d20)
5. The GM will narrate the outcome

### Generating Content

- **Generate Scene**: Creates a new scene or location
- **Spawn NPC**: Introduces a new non-player character

### Managing the Game

- **File > Save Game**: Save current progress
- **File > Load Game**: Continue a saved game
- **Game > View Logs**: View detailed game logs
- **Game > New Game**: Start fresh

## Character Sheet Format

Character sheets are JSON files with the following structure:

```json
{
  "name": "Character Name",
  "level": 5,
  "class": "Fighter",
  "hp": 45,
  "max_hp": 45,
  "stats": {
    "strength": 16,
    "dexterity": 10,
    "constitution": 15,
    "intelligence": 9,
    "wisdom": 12,
    "charisma": 10
  },
  "equipment": [
    "Sword",
    "Shield",
    "Armor"
  ],
  "spells": [
    "Fireball",
    "Cure Wounds"
  ],
  "skills": ["Athletics", "Intimidation"]
}
```

### Sample Characters Included

- `character_elara.json` — A powerful wizard
- `character_thorin.json` — A sturdy fighter
- `character_sylvana.json` — An agile ranger

## How It Works

### Action Resolution

1. Player submits an action
2. GM analyzes if it requires a skill check
3. If yes, determines difficulty class (DC) and relevant stat
4. Player rolls d20 + stat modifier
5. Success if total >= DC
6. GM narrates outcome

### Dynamic Difficulty

The system tracks the last 10 dice rolls. If success rate is:

- < 30%: Difficulty decreases by 0.5
- > 70%: Difficulty increases by 0.5

This ensures challenging but fair gameplay.

### Save File Structure

```json
{
  "save_timestamp": "2025-10-05T18:55:00",
  "game_state": {
    "players": { },
    "dialogue_history": [],
    "events": [],
    "current_scene": "...",
    "npcs": [],
    "difficulty_modifier": 0.0
  }
}
```

## Advanced Features

### Custom LLM Integration

Replace the OpenAI integration with any LLM provider. For example, update the call in your game master class that contacts the LLM client.

### Extending the System

The modular design allows easy extension:

- Add new dice types in `setup_dice_panel()`
- Implement new action types in `evaluate_action()`
- Create custom stat systems in character sheets
- Add combat systems using the existing dice mechanics

## Troubleshooting

**Issue**: GUI doesn't appear

- Solution: Ensure tkinter is installed: `python -m tkinter`

**Issue**: LLM features not working

- Solution: Verify OpenAI API key is set and valid

**Issue**: Character sheet won't load

- Solution: Validate JSON syntax using a JSON validator

**Issue**: Save file won't load

- Solution: Check file permissions and JSON structure

## File structure

```text
trpg_game.py              # Main program
character_*.json          # Sample character sheets (e.g. character_elara.json)
example_save.json         # Example save file included in the repo
trpg_game.log             # Detailed log file
```

## Tips for Game Masters

1. Use Generate Scene frequently to keep story fresh
2. Monitor the logs to understand player patterns
3. Let dynamic difficulty work — don't override unless necessary
4. Save regularly — especially after major story events
5. Encourage creative actions — the system can handle them!

## Credits

Built with Python, tkinter, and OpenAI API integration.
Designed for tabletop RPG enthusiasts who want AI-assisted gameplay.

## License

Free to use and modify for personal and educational purposes.

---

**Enjoy your adventure!** 🎲✨
