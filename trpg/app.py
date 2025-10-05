from __future__ import annotations

import os
import tkinter as tk
from datetime import datetime, timezone
from tkinter import messagebox, ttk
from typing import Dict, Optional

from .character_loader import load_characters
from .dice import aggregate_roll_detail, format_roll_result, roll_dice
from .gm import GameMaster
from .logger import GameLogger
from .models import Character, GameState
from .storage import load_game, save_game

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARACTER_DIR = os.path.join(os.path.dirname(BASE_DIR), "character_sheets")
LOG_DIR = os.path.join(os.path.dirname(BASE_DIR), "logs")
SAVE_DIR = os.path.join(os.path.dirname(BASE_DIR), "saves")


class StoryPanel(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.text = tk.Text(self, state="disabled", wrap="word", height=20, bg="#111", fg="#f5f5f5")
        self.text.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(self, command=self.text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.text["yscrollcommand"] = scrollbar.set

    def append(self, speaker: str, message: str) -> None:
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        self.text.configure(state="normal")
        self.text.insert("end", f"[{timestamp}] {speaker}: {message}\n")
        self.text.configure(state="disabled")
        self.text.see("end")


class LogPanel(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.text = tk.Text(self, state="disabled", wrap="word", height=10, bg="#1a1a1a", fg="#9ad")
        self.text.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(self, command=self.text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.text["yscrollcommand"] = scrollbar.set

    def append(self, entry: Dict[str, object]) -> None:
        timestamp = entry.get("timestamp", datetime.now(timezone.utc).isoformat())
        event_type = entry.get("type", "event")
        payload = entry.get("payload", {})
        self.text.configure(state="normal")
        self.text.insert("end", f"{timestamp} :: {event_type} :: {payload}\n")
        self.text.configure(state="disabled")
        self.text.see("end")


class StatsPanel(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.tree = ttk.Treeview(self, columns=("level", "class", "hp", "mana"), show="headings", height=8)
        self.tree.heading("level", text="Level")
        self.tree.heading("class", text="Class")
        self.tree.heading("hp", text="HP")
        self.tree.heading("mana", text="Mana")
        self.tree.column("level", width=60, anchor="center")
        self.tree.column("class", width=120)
        self.tree.column("hp", width=80, anchor="center")
        self.tree.column("mana", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def refresh(self, players: Dict[str, Character]) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for char in players.values():
            hp = char.stats.get("hp", 0)
            mana = char.stats.get("mana", char.stats.get("mp", 0))
            self.tree.insert("", "end", iid=char.name, values=(char.level, char.character_class, hp, mana))


class DicePanel(ttk.LabelFrame):
    DICE = ["d4", "d6", "d8", "d10", "d12", "d20", "d100"]

    def __init__(self, master: tk.Misc, on_roll: callable) -> None:
        super().__init__(master, text="Dice Tray")
        self.on_roll = on_roll
        self.pending: Optional[str] = None
        for idx, die in enumerate(self.DICE):
            button = ttk.Button(self, text=die.upper(), command=lambda notation=die: self._handle_roll(notation))
            button.grid(row=0, column=idx, padx=4, pady=4, sticky="ew")
            self.columnconfigure(idx, weight=1)

    def set_pending(self, notation: Optional[str]) -> None:
        self.pending = notation
        self.configure(text=f"Dice Tray (roll {notation})" if notation else "Dice Tray")

    def _handle_roll(self, notation: str) -> None:
        target = self.pending or notation
        total, rolls = roll_dice(target)
        self.on_roll(target, total, rolls)


class GameApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("AI Game Master")
        self.geometry("1100x720")
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.logger = GameLogger(LOG_DIR)
        self.state = self._init_state()
        self.mastermind = GameMaster(self.logger)

        self.protocol("WM_DELETE_WINDOW", self._on_exit)

        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)

        self.story_panel = StoryPanel(self)
        self.story_panel.grid(row=0, column=0, sticky="nsew")

        right_panel = ttk.Notebook(self)
        right_panel.grid(row=0, column=1, sticky="nsew")

        self.stats_panel = StatsPanel(right_panel)
        right_panel.add(self.stats_panel, text="Party Stats")

        self.log_panel = LogPanel(right_panel)
        right_panel.add(self.log_panel, text="GM Log")
        self.logger.set_sink(self.log_panel.append)

        controls = ttk.Frame(self)
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", padx=4, pady=6)
        controls.columnconfigure(0, weight=1)
        controls.columnconfigure(1, weight=0)

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(controls, textvariable=self.entry_var)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.entry.bind("<Return>", lambda event: self._handle_submit())

        submit_btn = ttk.Button(controls, text="Submit Action", command=self._handle_submit)
        submit_btn.grid(row=0, column=1)

        self.dice_panel = DicePanel(self, on_roll=self._handle_dice_result)
        self.dice_panel.grid(row=2, column=0, columnspan=2, sticky="ew", padx=6, pady=6)

        self._bootstrap_story()
        self.stats_panel.refresh(self.state.players)

    def _init_state(self) -> GameState:
        saved = load_game(SAVE_DIR)
        if saved:
            self.logger.log("session", {"status": "loaded", "source": "latest.json"})
            return saved
        players = load_characters(CHARACTER_DIR)
        if not players:
            messagebox.showwarning(
                "No Characters",
                "No character sheets found in the character_sheets folder. Please add at least one JSON sheet and restart.",
            )
        state = GameState(players=players)
        self.logger.log("session", {"status": "new", "players": list(players)})
        return state

    def _bootstrap_story(self) -> None:
        if not self.state.history:
            intro = self.mastermind.introduce_scene(self.state)
            self.story_panel.append("GM", intro)
        else:
            for entry in self.state.history[-10:]:
                self.story_panel.append(entry.speaker, entry.message)
        if self.state.pending_roll:
            self.dice_panel.set_pending(self.state.pending_roll.dice_expression)

    def _handle_submit(self) -> None:
        raw = self.entry_var.get().strip()
        if not raw:
            return
        if self.state.pending_roll:
            messagebox.showinfo("Pending Roll", "Please resolve the current dice roll before starting a new action.")
            return
        self.entry_var.set("")
        if ":" not in raw:
            messagebox.showinfo("Format", "Please use 'Character: action' format.")
            return
        name, action = [part.strip() for part in raw.split(":", 1)]
        character = self.state.players.get(name)
        if not character:
            messagebox.showerror("Unknown character", f"No character named {name}.")
            return
        self.state.add_dialogue(name, action)
        self.story_panel.append(name, action)
        event = self.mastermind.create_event(self.state)
        self.story_panel.append("GM", event.description)
        pending = self.mastermind.request_action_resolution(self.state, character, action)
        self.story_panel.append("GM", pending.narrative_prompt)
        self.dice_panel.set_pending(pending.dice_expression)
        self.logger.log(
            "player_action",
            {"character": name, "action": action, "event": event.id, "dice": pending.dice_expression},
        )

    def _handle_dice_result(self, notation: str, total: int, rolls: list[int]) -> None:
        if not self.state.pending_roll:
            self.story_panel.append("System", f"Free roll {notation}: {total} ({rolls})")
            self.logger.log("free_roll", {"notation": notation, "rolls": rolls, "total": total})
            return
        pending = self.state.pending_roll
        if pending.dice_expression != notation:
            # enforce required dice expression silently adjust to required
            total, rolls = roll_dice(pending.dice_expression)
            notation = pending.dice_expression
        detail = aggregate_roll_detail(notation, rolls)
        message = format_roll_result(notation, rolls)
        self.story_panel.append(pending.character.name, message)
        self.state.add_dialogue(pending.character.name, message, {"roll_total": total})
        success, response = self.mastermind.resolve_roll(self.state, total, detail)
        self.story_panel.append("GM", response.text)
        self.stats_panel.refresh(self.state.players)
        self.dice_panel.set_pending(None)
        self.logger.log(
            "dice_roll",
            {
                "character": pending.character.name,
                "notation": notation,
                "rolls": rolls,
                "total": total,
                "success": success,
            },
        )

    def _on_exit(self) -> None:
        try:
            path = save_game(self.state, SAVE_DIR)
            self.logger.log("autosave", {"path": path})
            self.logger.flush()
        finally:
            self.destroy()


def run() -> None:
    app = GameApp()
    app.mainloop()
