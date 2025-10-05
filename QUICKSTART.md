# Quick Start Guide

## Run the Program in 3 Steps

### Step 1: Install Dependencies

```bash
# Basic installation (no AI features)
python trpg_game.py

# OR with AI features
pip install openai
export OPENAI_API_KEY='your-key-here'  # Linux/Mac
set OPENAI_API_KEY=your-key-here       # Windows
python trpg_game.py
```

### Step 2: Load a Character

- Click **File > Load Character**
- Select one of the sample characters:
  - `character_elara.json` (Wizard)
  - `character_thorin.json` (Fighter)
  - `character_sylvana.json` (Ranger)

### Step 3: Play

1. Click **"Generate Scene"** to start the adventure
2. Select your character from the dropdown
3. Type an action (e.g., "I search the room for treasure")
4. Click **"Submit Action"**
5. If prompted, roll the dice!

## Example Play Session

```text
GM: "You find yourselves in a dimly lit tavern..."

Player Action: "I approach the bartender and ask about rumors"
→ GM might ask for a Charisma check
→ Roll d20
→ Result: Success! "The bartender leans in and whispers..."

Player Action: "I attack the suspicious figure in the corner"
→ GM asks for a Strength check
→ Roll d20
→ Result: Failure! "You miss and the figure escapes!"
```

## Key Controls

- **Generate Scene**: Creates new story content
- **Spawn NPC**: Introduces a character
- **Submit Action**: Process player choices
- **D20 Button**: Standard action roll
- **Other Dice**: For damage, random effects, etc.
- **Refresh Stats**: Update player display

## Saving Your Game

1. Click **File > Save Game**
2. Choose a filename
3. Game state saved with timestamps!

To resume:

1. Click **File > Load Game**
2. Select your save file
3. Continue exactly where you left off!

## Troubleshooting

### **"tkinter not found"**

```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS (usually pre-installed)
# Windows (usually pre-installed)
```

### **"Want AI features but no API key"**

- Get a key from [OpenAI](https://platform.openai.com/api-keys)
- Or play without AI - the program still works!

---
Now go forth and adventure! 🗡️🐉✨
