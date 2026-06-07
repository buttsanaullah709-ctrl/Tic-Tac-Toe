import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, Any

from utils.config import (
    FRAME_BG, BUTTON_BG, BUTTON_HOVER, ACCENT_COLOR, ACCENT_HOVER,
    TEXT_COLOR, TEXT_SECONDARY, FONT_TITLE, FONT_HEADER, FONT_BODY
)


class Dashboard(tk.Frame):
    """
    Control panel dashboard for configuring game parameters:
    Game Mode, Board Sizes, AI Difficulty, Player Profiles, and Online lobbies.
    """
    def __init__(self, parent: tk.Widget, on_start_click: Callable[[Dict[str, Any]], None]):
        super().__init__(parent, bg=FRAME_BG, padx=15, pady=15)
        self.on_start_click = on_start_click
        self.create_widgets()

    def create_widgets(self) -> None:
        # Title
        title_label = tk.Label(
            self, text="CONFIGURATIONS", font=FONT_TITLE, fg=TEXT_COLOR, bg=FRAME_BG
        )
        title_label.pack(anchor="w", pady=(0, 15))

        # 1. Game Mode Frame
        mode_frame = tk.LabelFrame(
            self, text="1. Game Mode", font=FONT_HEADER,
            fg=TEXT_COLOR, bg=FRAME_BG, padx=10, pady=10
        )
        mode_frame.pack(fill="x", pady=5)

        self.game_mode = tk.StringVar(value="Offline PvP")
        modes = ["Offline PvP", "Player vs AI", "Online PvP"]
        for mode in modes:
            radio = tk.Radiobutton(
                mode_frame, text=mode, variable=self.game_mode, value=mode,
                command=self._on_mode_change, fg=TEXT_COLOR, bg=FRAME_BG,
                activebackground=FRAME_BG, activeforeground=TEXT_COLOR,
                selectcolor=FRAME_BG, font=FONT_BODY
            )
            radio.pack(anchor="w")

        # 2. Board Configuration Frame
        self.board_frame = tk.LabelFrame(
            self, text="2. Board Settings", font=FONT_HEADER,
            fg=TEXT_COLOR, bg=FRAME_BG, padx=10, pady=10
        )
        self.board_frame.pack(fill="x", pady=5)

        # Board Size Selector
        tk.Label(
            self.board_frame, text="Board Size:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        ).grid(row=0, column=0, sticky="w", pady=5)
        self.board_size = tk.IntVar(value=3)
        self.board_size_combo = ttk.Combobox(
            self.board_frame, values=[3, 4, 5, 6],
            textvariable=self.board_size, width=5, state="readonly"
        )
        self.board_size_combo.grid(row=0, column=1, padx=10)
        self.board_size_combo.bind("<<ComboboxSelected>>", self._on_board_size_change)

        # Win Streak Selector
        tk.Label(
            self.board_frame, text="Win Streak:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        ).grid(row=1, column=0, sticky="w", pady=5)
        self.win_streak = tk.IntVar(value=3)
        self.win_streak_combo = ttk.Combobox(
            self.board_frame, values=[3],
            textvariable=self.win_streak, width=5, state="readonly"
        )
        self.win_streak_combo.grid(row=1, column=1, padx=10)

        # 3. Player Details Frame
        self.players_frame = tk.LabelFrame(
            self, text="3. Player Settings", font=FONT_HEADER,
            fg=TEXT_COLOR, bg=FRAME_BG, padx=10, pady=10
        )
        self.players_frame.pack(fill="x", pady=5)

        # Player 1 (X)
        tk.Label(
            self.players_frame, text="P1 Name (X):",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        ).grid(row=0, column=0, sticky="w", pady=5)
        self.p1_name = tk.Entry(
            self.players_frame, bg=BUTTON_BG, fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR, borderwidth=1, relief="flat", width=15
        )
        self.p1_name.insert(0, "Player 1")
        self.p1_name.grid(row=0, column=1, padx=10)

        # Player 2 (O) Details
        self.p2_name_label = tk.Label(
            self.players_frame, text="P2 Name (O):",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        )
        self.p2_name_label.grid(row=1, column=0, sticky="w", pady=5)
        self.p2_name = tk.Entry(
            self.players_frame, bg=BUTTON_BG, fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR, borderwidth=1, relief="flat", width=15
        )
        self.p2_name.insert(0, "Player 2")
        self.p2_name.grid(row=1, column=1, padx=10)

        # AI Type Selector (Only relevant for Player vs AI)
        self.ai_type_label = tk.Label(
            self.players_frame, text="AI Agent:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        )
        self.ai_type = tk.StringVar(value="Minimax")
        self.ai_type_combo = ttk.Combobox(
            self.players_frame, values=["Minimax", "Q-Learning", "Random"],
            textvariable=self.ai_type, width=12, state="readonly"
        )
        self.ai_type_combo.bind("<<ComboboxSelected>>", self._on_ai_type_change)

        # AI Difficulty Selector (Only relevant for Minimax AI)
        self.difficulty_label = tk.Label(
            self.players_frame, text="Difficulty:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        )
        self.difficulty = tk.StringVar(value="difficult")
        self.difficulty_combo = ttk.Combobox(
            self.players_frame, values=["easy", "medium", "difficult"],
            textvariable=self.difficulty, width=12, state="readonly"
        )

        # 4. Online Lobby Frame (Hidden initially)
        self.online_frame = tk.LabelFrame(
            self, text="4. Online Lobby", font=FONT_HEADER,
            fg=TEXT_COLOR, bg=FRAME_BG, padx=10, pady=10
        )
        self.server_url = tk.StringVar(value="http://127.0.0.1:5000")
        self.room_code = tk.StringVar()

        tk.Label(
            self.online_frame, text="Server Address:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        self.server_entry = tk.Entry(
            self.online_frame, textvariable=self.server_url,
            bg=BUTTON_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            borderwidth=1, relief="flat", width=25
        )
        self.server_entry.grid(row=1, column=0, columnspan=2, pady=5)

        self.btn_host = tk.Button(
            self.online_frame, text="Host Room",
            bg=BUTTON_BG, fg=TEXT_COLOR,
            activebackground=BUTTON_HOVER, activeforeground=TEXT_COLOR,
            relief="flat", font=FONT_BODY
        )
        self.btn_host.grid(row=2, column=0, pady=5, padx=2)

        self.btn_join = tk.Button(
            self.online_frame, text="Join Room",
            bg=BUTTON_BG, fg=TEXT_COLOR,
            activebackground=BUTTON_HOVER, activeforeground=TEXT_COLOR,
            relief="flat", font=FONT_BODY
        )
        self.btn_join.grid(row=2, column=1, pady=5, padx=2)

        tk.Label(
            self.online_frame, text="Room Code:",
            fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_BODY
        ).grid(row=3, column=0, sticky="w", pady=5)
        self.room_entry = tk.Entry(
            self.online_frame, textvariable=self.room_code,
            bg=BUTTON_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            borderwidth=1, relief="flat", width=10
        )
        self.room_entry.grid(row=3, column=1, pady=5)

        # 5. Control Actions
        self.btn_start = tk.Button(
            self, text="START GAME", bg=ACCENT_COLOR, fg=TEXT_COLOR,
            activebackground=ACCENT_HOVER, activeforeground=TEXT_COLOR,
            font=FONT_HEADER, relief="flat", command=self._on_start
        )
        self.btn_start.pack(fill="x", side="bottom", pady=5)

        # Style Comboboxes
        self._configure_combo_styles()

    def _configure_combo_styles(self) -> None:
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "TCombobox", fieldbackground=BUTTON_BG,
            background=BUTTON_BG, foreground=TEXT_COLOR,
            arrowcolor=TEXT_COLOR, borderwidth=0
        )
        style.map(
            "TCombobox",
            fieldbackground=[('readonly', BUTTON_BG)],
            foreground=[('readonly', TEXT_COLOR)]
        )

    def _on_board_size_change(self, event: Any = None) -> None:
        """Dynamically adjusts valid win streak settings based on board size choice."""
        size = self.board_size.get()
        valid_streaks = list(range(3, size + 1))
        self.win_streak_combo['values'] = valid_streaks
        # Cap current streak value if it exceeds size
        if self.win_streak.get() > size:
            self.win_streak.set(size)
        elif self.win_streak.get() < 3:
            self.win_streak.set(3)

    def _on_mode_change(self) -> None:
        """Show/hide settings panels based on active game mode selection."""
        mode = self.game_mode.get()

        # Reset frames
        self.online_frame.pack_forget()
        self.players_frame.pack(fill="x", pady=5)
        self.board_frame.pack(fill="x", pady=5)

        # Grid-pack defaults
        self.p2_name_label.grid(row=1, column=0, sticky="w", pady=5)
        self.p2_name.grid(row=1, column=1, padx=10)
        self.ai_type_label.grid_forget()
        self.ai_type_combo.grid_forget()
        self.difficulty_label.grid_forget()
        self.difficulty_combo.grid_forget()

        if mode == "Offline PvP":
            # Just player name entry fields
            self.p2_name.delete(0, tk.END)
            self.p2_name.insert(0, "Player 2")
            self.p2_name.config(state="normal")

        elif mode == "Player vs AI":
            # AI options
            self.p2_name.delete(0, tk.END)
            self.p2_name.insert(0, "AI Bot")
            self.p2_name.config(state="disabled")

            self.ai_type_label.grid(row=2, column=0, sticky="w", pady=5)
            self.ai_type_combo.grid(row=2, column=1, padx=10)
            self._on_ai_type_change()

        elif mode == "Online PvP":
            # Online room frame
            self.players_frame.pack_forget()  # Hidden (handled by network handshake)
            self.board_frame.pack_forget()    # Board size is defined by host
            self.online_frame.pack(fill="x", pady=5)

    def _on_ai_type_change(self, event: Any = None) -> None:
        """Show difficulty selectors only when Minimax AI is active."""
        ai = self.ai_type.get()
        if ai == "Minimax":
            self.difficulty_label.grid(row=3, column=0, sticky="w", pady=5)
            self.difficulty_combo.grid(row=3, column=1, padx=10)
        else:
            self.difficulty_label.grid_forget()
            self.difficulty_combo.grid_forget()

    def _on_start(self) -> None:
        """Construct configuration payload and raise event."""
        config = {
            "mode": self.game_mode.get(),
            "size": self.board_size.get(),
            "win_streak": self.win_streak.get(),
            "p1_name": self.p1_name.get().strip() or "Player 1",
            "p2_name": self.p2_name.get().strip() or "Player 2",
            "ai_type": self.ai_type.get(),
            "difficulty": self.difficulty.get()
        }
        self.on_start_click(config)
