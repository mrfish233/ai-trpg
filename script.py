
# Save the complete TRPG program to a file
program_code = '''
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import json
import random
import logging
from datetime import datetime
from typing import Dict, List, Optional
import os

# For LLM integration - using OpenAI as example
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    print("OpenAI library not installed. Install with: pip install openai")

class TRPGGameMaster:
    """Main Game Master class that handles LLM interactions and game logic"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if HAS_OPENAI and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
        
        self.game_state = {
            "players": {},
            "current_scene": "",
            "npcs": [],
            "dialogue_history": [],
            "events": [],
            "difficulty_modifier": 0.0,
            "session_start": datetime.now().isoformat()
        }
        
        # Setup logging
        self.setup_logging()
        self.logger.info("Game Master initialized")
    
    def setup_logging(self):
        """Setup comprehensive logging system"""
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('trpg_game.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('TRPG_GM')
    
    def load_character_sheet(self, filepath: str) -> Dict:
        """Load and parse character sheet from JSON"""
        try:
            with open(filepath, 'r') as f:
                character = json.load(f)
            self.logger.info(f"Loaded character: {character.get('name', 'Unknown')}")
            return character
        except Exception as e:
            self.logger.error(f"Failed to load character sheet: {e}")
            return {}
    
    def add_player(self, player_data: Dict):
        """Add a player to the game"""
        player_id = player_data.get('name', f"Player_{len(self.game_state['players'])}")
        self.game_state['players'][player_id] = player_data
        self.logger.info(f"Added player: {player_id}")
        self.add_to_dialogue(f"[SYSTEM] {player_id} has joined the game!")
    
    def generate_scene(self, context: str = "") -> str:
        """Generate a scene using LLM"""
        if not self.client:
            # Fallback scene generation
            scenes = [
                "You find yourselves in a dimly lit tavern. The smell of ale and roasted meat fills the air.",
                "A dense forest surrounds you. Strange sounds echo through the trees.",
                "You stand before the entrance to an ancient dungeon. Torchlight flickers on moss-covered stones."
            ]
            scene = random.choice(scenes)
        else:
            try:
                prompt = f"""You are a Game Master for a tabletop RPG. Generate an engaging scene.
                Context: {context}
                Current players: {', '.join(self.game_state['players'].keys())}
                Keep it brief (2-3 sentences) and atmospheric."""
                
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are an creative RPG Game Master."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=150,
                    temperature=0.8
                )
                scene = response.choices[0].message.content.strip()
                self.logger.info(f"Generated scene via LLM")
            except Exception as e:
                self.logger.error(f"LLM scene generation failed: {e}")
                scene = "You find yourselves at a crossroads. What will you do?"
        
        self.game_state['current_scene'] = scene
        self.add_to_dialogue(f"[GM] {scene}")
        return scene
    
    def generate_npc(self, npc_type: str = "random") -> Dict:
        """Generate NPC using LLM"""
        if not self.client:
            npc = {
                "name": random.choice(["Merchant", "Guard", "Stranger"]),
                "personality": "neutral",
                "dialogue": "Greetings, travelers."
            }
        else:
            try:
                prompt = f"Create a brief RPG NPC ({npc_type}). Return only: name, personality trait, and one line of dialogue."
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=100,
                    temperature=0.9
                )
                content = response.choices[0].message.content
                npc = {"name": "NPC", "description": content}
            except Exception as e:
                self.logger.error(f"NPC generation failed: {e}")
                npc = {"name": "Mysterious Figure", "description": "A figure stands before you."}
        
        self.game_state['npcs'].append(npc)
        self.logger.info(f"Generated NPC: {npc.get('name', 'Unknown')}")
        return npc
    
    def add_to_dialogue(self, message: str):
        """Add message to dialogue history with timestamp"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "message": message
        }
        self.game_state['dialogue_history'].append(entry)
        self.logger.info(f"Dialogue: {message}")
    
    def evaluate_action(self, player_name: str, action: str) -> Dict:
        """Evaluate if action requires dice roll and determine difficulty"""
        player = self.game_state['players'].get(player_name)
        if not player:
            return {"requires_roll": False, "message": "Player not found"}
        
        # Determine if action requires a roll
        action_keywords = ['attack', 'persuade', 'sneak', 'climb', 'jump', 'cast', 'lockpick']
        requires_roll = any(keyword in action.lower() for keyword in action_keywords)
        
        if not requires_roll:
            self.add_to_dialogue(f"[GM] {player_name} {action} successfully!")
            return {"requires_roll": False, "message": f"{player_name} {action}"}
        
        # Determine relevant stat and difficulty
        difficulty = self.calculate_difficulty(player, action)
        
        self.logger.info(f"Action '{action}' by {player_name} requires roll. Difficulty: {difficulty}")
        
        return {
            "requires_roll": True,
            "difficulty": difficulty,
            "dice_type": "d20",  # Standard D&D style
            "relevant_stat": self.determine_relevant_stat(action)
        }
    
    def determine_relevant_stat(self, action: str) -> str:
        """Determine which character stat applies to the action"""
        action_lower = action.lower()
        if any(word in action_lower for word in ['attack', 'fight', 'strike']):
            return 'strength'
        elif any(word in action_lower for word in ['persuade', 'charm', 'deceive']):
            return 'charisma'
        elif any(word in action_lower for word in ['sneak', 'hide', 'dodge']):
            return 'dexterity'
        elif any(word in action_lower for word in ['cast', 'spell', 'magic']):
            return 'intelligence'
        else:
            return 'dexterity'
    
    def calculate_difficulty(self, player: Dict, action: str) -> int:
        """Calculate base difficulty for an action"""
        base_difficulty = 10  # Medium difficulty
        
        # Adjust based on player level
        player_level = player.get('level', 1)
        if player_level > 5:
            base_difficulty += 2
        
        # Add dynamic modifier (can be positive or negative)
        adjusted_difficulty = base_difficulty + self.game_state['difficulty_modifier']
        
        return max(5, min(20, int(adjusted_difficulty)))  # Clamp between 5 and 20
    
    def adjust_dynamic_difficulty(self, success_rate: float):
        """Silently adjust difficulty based on player success rate"""
        if success_rate < 0.3:  # Players struggling
            self.game_state['difficulty_modifier'] -= 0.5
            self.logger.info(f"Difficulty decreased. New modifier: {self.game_state['difficulty_modifier']}")
        elif success_rate > 0.7:  # Players succeeding too easily
            self.game_state['difficulty_modifier'] += 0.5
            self.logger.info(f"Difficulty increased. New modifier: {self.game_state['difficulty_modifier']}")
    
    def resolve_dice_roll(self, player_name: str, roll_result: int, difficulty: int, stat_modifier: int = 0) -> Dict:
        """Resolve the outcome of a dice roll"""
        total = roll_result + stat_modifier
        success = total >= difficulty
        
        result = {
            "player": player_name,
            "roll": roll_result,
            "modifier": stat_modifier,
            "total": total,
            "difficulty": difficulty,
            "success": success,
            "timestamp": datetime.now().isoformat()
        }
        
        self.game_state['events'].append({
            "type": "dice_roll",
            "data": result
        })
        
        outcome_msg = "SUCCESS" if success else "FAILURE"
        self.add_to_dialogue(
            f"[DICE] {player_name} rolled {roll_result} + {stat_modifier} = {total} vs DC {difficulty} - {outcome_msg}!"
        )
        
        self.logger.info(f"Dice roll resolved: {result}")
        
        # Track success rate for dynamic difficulty
        recent_rolls = [e for e in self.game_state['events'][-10:] if e.get('type') == 'dice_roll']
        if len(recent_rolls) >= 5:
            success_rate = sum(1 for e in recent_rolls if e['data']['success']) / len(recent_rolls)
            self.adjust_dynamic_difficulty(success_rate)
        
        return result
    
    def save_game(self, filepath: str = "trpg_save.json"):
        """Save complete game state to JSON file"""
        try:
            save_data = {
                "save_timestamp": datetime.now().isoformat(),
                "game_state": self.game_state
            }
            with open(filepath, 'w') as f:
                json.dump(save_data, f, indent=2)
            self.logger.info(f"Game saved to {filepath}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save game: {e}")
            return False
    
    def load_game(self, filepath: str = "trpg_save.json"):
        """Load game state from JSON file"""
        try:
            with open(filepath, 'r') as f:
                save_data = json.load(f)
            self.game_state = save_data.get('game_state', {})
            self.logger.info(f"Game loaded from {filepath}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to load game: {e}")
            return False


class TRPGGUI:
    """GUI Interface for the TRPG"""
    
    def __init__(self, master, game_master: TRPGGameMaster):
        self.master = master
        self.gm = game_master
        self.master.title("Tabletop RPG - AI Game Master")
        self.master.geometry("1200x800")
        
        self.setup_ui()
        self.current_action_context = None
    
    def setup_ui(self):
        """Setup the main UI components"""
        # Create main frames
        self.dialogue_frame = ttk.Frame(self.master)
        self.dialogue_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        
        self.stats_frame = ttk.LabelFrame(self.master, text="Player Stats")
        self.stats_frame.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        
        self.action_frame = ttk.LabelFrame(self.master, text="Actions")
        self.action_frame.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="ew")
        
        self.dice_frame = ttk.LabelFrame(self.master, text="Dice Roller")
        self.dice_frame.grid(row=2, column=0, columnspan=3, padx=10, pady=10, sticky="ew")
        
        # Configure grid weights
        self.master.grid_rowconfigure(0, weight=3)
        self.master.grid_rowconfigure(1, weight=1)
        self.master.grid_rowconfigure(2, weight=1)
        self.master.grid_columnconfigure(0, weight=2)
        self.master.grid_columnconfigure(1, weight=2)
        self.master.grid_columnconfigure(2, weight=1)
        
        self.setup_dialogue_panel()
        self.setup_stats_panel()
        self.setup_action_panel()
        self.setup_dice_panel()
        self.setup_menu()
    
    def setup_dialogue_panel(self):
        """Setup dialogue/story display"""
        ttk.Label(self.dialogue_frame, text="Story & Dialogue", font=('Arial', 14, 'bold')).pack()
        
        self.dialogue_text = scrolledtext.ScrolledText(
            self.dialogue_frame,
            wrap=tk.WORD,
            width=80,
            height=25,
            font=('Courier', 10)
        )
        self.dialogue_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configure tags for different message types
        self.dialogue_text.tag_config("GM", foreground="blue", font=('Courier', 10, 'bold'))
        self.dialogue_text.tag_config("SYSTEM", foreground="green")
        self.dialogue_text.tag_config("DICE", foreground="red")
        self.dialogue_text.tag_config("PLAYER", foreground="purple")
    
    def setup_stats_panel(self):
        """Setup player stats display"""
        self.stats_text = scrolledtext.ScrolledText(
            self.stats_frame,
            wrap=tk.WORD,
            width=30,
            height=25,
            font=('Courier', 9)
        )
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Button(self.stats_frame, text="Refresh Stats", command=self.update_stats_display).pack(pady=5)
    
    def setup_action_panel(self):
        """Setup action input panel"""
        ttk.Label(self.action_frame, text="Player:").grid(row=0, column=0, padx=5, pady=5)
        
        self.player_select = ttk.Combobox(self.action_frame, width=20)
        self.player_select.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(self.action_frame, text="Action:").grid(row=0, column=2, padx=5, pady=5)
        
        self.action_entry = ttk.Entry(self.action_frame, width=50)
        self.action_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Button(self.action_frame, text="Submit Action", command=self.submit_action).grid(row=0, column=4, padx=5, pady=5)
        
        ttk.Button(self.action_frame, text="Generate Scene", command=self.generate_new_scene).grid(row=1, column=0, columnspan=2, padx=5, pady=5)
        
        ttk.Button(self.action_frame, text="Spawn NPC", command=self.spawn_npc).grid(row=1, column=2, columnspan=2, padx=5, pady=5)
    
    def setup_dice_panel(self):
        """Setup dice rolling interface"""
        self.dice_result_label = ttk.Label(
            self.dice_frame,
            text="",
            font=('Arial', 48, 'bold')
        )
        self.dice_result_label.pack(pady=10)
        
        dice_buttons_frame = ttk.Frame(self.dice_frame)
        dice_buttons_frame.pack()
        
        dice_types = ['d4', 'd6', 'd8', 'd10', 'd12', 'd20', 'd100']
        for dice in dice_types:
            ttk.Button(
                dice_buttons_frame,
                text=dice.upper(),
                command=lambda d=dice: self.roll_dice(d)
            ).pack(side=tk.LEFT, padx=5)
        
        self.dice_modifier_label = ttk.Label(self.dice_frame, text="")
        self.dice_modifier_label.pack(pady=5)
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = tk.Menu(self.master)
        self.master.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Load Character", command=self.load_character)
        file_menu.add_command(label="Save Game", command=self.save_game)
        file_menu.add_command(label="Load Game", command=self.load_game)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.master.quit)
        
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Game", menu=game_menu)
        game_menu.add_command(label="New Game", command=self.new_game)
        game_menu.add_command(label="View Logs", command=self.view_logs)
    
    def add_dialogue_message(self, message: str):
        """Add a message to the dialogue display"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Determine message type and apply appropriate tag
        if message.startswith("[GM]"):
            tag = "GM"
        elif message.startswith("[SYSTEM]"):
            tag = "SYSTEM"
        elif message.startswith("[DICE]"):
            tag = "DICE"
        elif message.startswith("[PLAYER]"):
            tag = "PLAYER"
        else:
            tag = None
        
        full_message = f"[{timestamp}] {message}\\n"
        
        self.dialogue_text.insert(tk.END, full_message, tag)
        self.dialogue_text.see(tk.END)
    
    def update_stats_display(self):
        """Update the stats display panel"""
        self.stats_text.delete(1.0, tk.END)
        
        for player_name, player_data in self.gm.game_state['players'].items():
            stats = f"=== {player_name} ===\\n"
            stats += f"Level: {player_data.get('level', 1)}\\n"
            stats += f"HP: {player_data.get('hp', 100)}/{player_data.get('max_hp', 100)}\\n"
            stats += f"\\nAttributes:\\n"
            
            for stat in ['strength', 'dexterity', 'constitution', 'intelligence', 'wisdom', 'charisma']:
                value = player_data.get('stats', {}).get(stat, 10)
                modifier = (value - 10) // 2
                stats += f"  {stat.capitalize()}: {value} ({modifier:+d})\\n"
            
            stats += f"\\nEquipment:\\n"
            for item in player_data.get('equipment', []):
                stats += f"  - {item}\\n"
            
            stats += "\\n"
            
            self.stats_text.insert(tk.END, stats)
    
    def submit_action(self):
        """Handle player action submission"""
        player_name = self.player_select.get()
        action = self.action_entry.get()
        
        if not player_name or not action:
            messagebox.showwarning("Invalid Input", "Please select a player and enter an action.")
            return
        
        self.add_dialogue_message(f"[PLAYER] {player_name}: {action}")
        
        # Evaluate if action requires dice roll
        result = self.gm.evaluate_action(player_name, action)
        
        if result['requires_roll']:
            self.current_action_context = {
                "player": player_name,
                "action": action,
                "difficulty": result['difficulty'],
                "stat": result['relevant_stat']
            }
            
            # Update dice panel to show what's needed
            player = self.gm.game_state['players'][player_name]
            stat_value = player.get('stats', {}).get(result['relevant_stat'], 10)
            modifier = (stat_value - 10) // 2
            
            self.dice_modifier_label.config(
                text=f"Roll d20 for {action}! (DC: {result['difficulty']}, Modifier: {modifier:+d})"
            )
            messagebox.showinfo("Action Requires Roll", f"This action requires a d20 roll!\\nDifficulty: {result['difficulty']}")
        else:
            self.add_dialogue_message(result['message'])
        
        self.action_entry.delete(0, tk.END)
    
    def roll_dice(self, dice_type: str):
        """Roll specified dice type"""
        dice_max = int(dice_type[1:])  # Extract number from 'd20', 'd6', etc.
        result = random.randint(1, dice_max)
        
        # Animate the roll
        self.animate_dice_roll(dice_type, result)
        
        # If this roll is for a pending action, resolve it
        if self.current_action_context and dice_type == 'd20':
            player_name = self.current_action_context['player']
            player = self.gm.game_state['players'][player_name]
            stat = self.current_action_context['stat']
            stat_value = player.get('stats', {}).get(stat, 10)
            modifier = (stat_value - 10) // 2
            
            resolution = self.gm.resolve_dice_roll(
                player_name,
                result,
                self.current_action_context['difficulty'],
                modifier
            )
            
            # Update dialogue
            for entry in self.gm.game_state['dialogue_history'][-1:]:
                self.add_dialogue_message(entry['message'])
            
            self.current_action_context = None
            self.dice_modifier_label.config(text="")
        else:
            self.add_dialogue_message(f"[DICE] Rolled {dice_type}: {result}")
    
    def animate_dice_roll(self, dice_type: str, final_result: int):
        """Animate dice rolling effect"""
        dice_max = int(dice_type[1:])
        
        def update_animation(count=0):
            if count < 10:
                temp_result = random.randint(1, dice_max)
                self.dice_result_label.config(text=f"🎲 {temp_result} 🎲")
                self.master.after(50, lambda: update_animation(count + 1))
            else:
                self.dice_result_label.config(text=f"🎲 {final_result} 🎲")
        
        update_animation()
    
    def generate_new_scene(self):
        """Generate a new scene"""
        context = self.gm.game_state.get('current_scene', '')
        scene = self.gm.generate_scene(context)
        for entry in self.gm.game_state['dialogue_history'][-1:]:
            self.add_dialogue_message(entry['message'])
    
    def spawn_npc(self):
        """Spawn a new NPC"""
        npc = self.gm.generate_npc()
        self.add_dialogue_message(f"[SYSTEM] A new character appears: {npc.get('name', 'Unknown')}")
        if 'description' in npc:
            self.add_dialogue_message(f"[GM] {npc['description']}")
    
    def load_character(self):
        """Load a character sheet"""
        from tkinter import filedialog
        filepath = filedialog.askopenfilename(
            title="Select Character Sheet",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            character = self.gm.load_character_sheet(filepath)
            if character:
                self.gm.add_player(character)
                self.update_player_list()
                self.update_stats_display()
                self.add_dialogue_message(f"[SYSTEM] {character.get('name', 'Player')} has joined!")
    
    def update_player_list(self):
        """Update the player selection dropdown"""
        players = list(self.gm.game_state['players'].keys())
        self.player_select['values'] = players
        if players:
            self.player_select.current(0)
    
    def save_game(self):
        """Save the current game"""
        from tkinter import filedialog
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            if self.gm.save_game(filepath):
                messagebox.showinfo("Save Successful", f"Game saved to {filepath}")
            else:
                messagebox.showerror("Save Failed", "Failed to save game.")
    
    def load_game(self):
        """Load a saved game"""
        from tkinter import filedialog
        filepath = filedialog.askopenfilename(
            title="Load Game",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filepath:
            if self.gm.load_game(filepath):
                self.update_player_list()
                self.update_stats_display()
                
                # Reload dialogue history
                self.dialogue_text.delete(1.0, tk.END)
                for entry in self.gm.game_state['dialogue_history']:
                    self.add_dialogue_message(entry['message'])
                
                messagebox.showinfo("Load Successful", f"Game loaded from {filepath}")
            else:
                messagebox.showerror("Load Failed", "Failed to load game.")
    
    def new_game(self):
        """Start a new game"""
        if messagebox.askyesno("New Game", "Start a new game? Current progress will be lost."):
            self.gm.game_state = {
                "players": {},
                "current_scene": "",
                "npcs": [],
                "dialogue_history": [],
                "events": [],
                "difficulty_modifier": 0.0,
                "session_start": datetime.now().isoformat()
            }
            self.dialogue_text.delete(1.0, tk.END)
            self.stats_text.delete(1.0, tk.END)
            self.add_dialogue_message("[SYSTEM] New game started!")
    
    def view_logs(self):
        """Open log file viewer"""
        log_window = tk.Toplevel(self.master)
        log_window.title("Game Logs")
        log_window.geometry("800x600")
        
        log_text = scrolledtext.ScrolledText(log_window, wrap=tk.WORD)
        log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        try:
            with open('trpg_game.log', 'r') as f:
                log_text.insert(tk.END, f.read())
        except FileNotFoundError:
            log_text.insert(tk.END, "No log file found.")


def create_sample_character(name: str = "Hero") -> Dict:
    """Create a sample character for testing"""
    return {
        "name": name,
        "level": 3,
        "hp": 30,
        "max_hp": 30,
        "stats": {
            "strength": 14,
            "dexterity": 12,
            "constitution": 13,
            "intelligence": 10,
            "wisdom": 11,
            "charisma": 15
        },
        "equipment": [
            "Longsword",
            "Shield",
            "Leather Armor",
            "Healing Potion x2"
        ],
        "spells": ["Fireball", "Cure Wounds"]
    }


def main():
    """Main entry point"""
    print("=== Tabletop RPG - AI Game Master ===")
    print("\\nNote: For LLM features, set OPENAI_API_KEY environment variable")
    print("      or the system will use fallback generation.\\n")
    
    # Initialize Game Master
    gm = TRPGGameMaster()
    
    # Add sample character for testing
    sample_char = create_sample_character("Aragorn")
    gm.add_player(sample_char)
    
    # Create GUI
    root = tk.Tk()
    gui = TRPGGUI(root, gm)
    
    # Update initial displays
    gui.update_player_list()
    gui.update_stats_display()
    gui.add_dialogue_message("[SYSTEM] Welcome to the Tabletop RPG!")
    gui.add_dialogue_message("[SYSTEM] Load characters or start with the sample character.")
    
    root.mainloop()


if __name__ == "__main__":
    main()
'''

# Save to file
with open('trpg_game.py', 'w') as f:
    f.write(program_code)

print("✓ Main program saved to: trpg_game.py")
print("\nFile size:", len(program_code), "bytes")
