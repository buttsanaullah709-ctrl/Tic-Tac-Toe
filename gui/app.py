import tkinter as tk
from tkinter import messagebox
from typing import Dict, Any, Optional

from core.board import Board
from core.engine import GameEngine, GameStatus
from core.player import HumanPlayer
from ai.random_ai import RandomAI
from ai.minimax_ai import MinimaxAI
from ai.qlearning_ai import QLearningAI

from gui.auth_view import AuthView
from gui.board_view import BoardView
from gui.dashboard import Dashboard
from gui.stats_view import StatsView

from utils.config import (
    WINDOW_TITLE, DEFAULT_WINDOW_SIZE, BG_COLOR,
    TEXT_COLOR, TEXT_SECONDARY, FONT_HEADER, FONT_BODY,
    FRAME_BG, BUTTON_BG, BUTTON_HOVER
)
from utils.file_handler import log_match, update_player_stats

# Safe import for socketio
try:
    import socketio
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False


class App(tk.Tk):
    """
    Main application orchestrator. Renders the main dashboard, board grid,
    and embedded analytics charts side-by-side.
    """
    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry(DEFAULT_WINDOW_SIZE)
        self.configure(bg=BG_COLOR)

        # Game states
        self.board = Board(size=3)
        self.engine = GameEngine(self.board)
        self.game_config: Dict[str, Any] = {}

        # SocketIO client details
        self.sio: Optional[socketio.Client] = None
        self.online_symbol: Optional[str] = None
        self.online_room: Optional[str] = None
        
        # User auth data
        self.auth_data = None

        self.setup_layout()

    def setup_layout(self) -> None:
        # Show Authentication View initially
        self.auth_view = AuthView(self, on_auth_success=self.handle_auth_success)
        self.auth_view.pack(expand=True, fill="both")

    def handle_auth_success(self, user_data: dict) -> None:
        self.auth_data = user_data
        self.auth_view.pack_forget()
        self._build_main_layout()
        # Pre-fill player 1 name in dashboard
        self.dashboard.p1_name.delete(0, tk.END)
        self.dashboard.p1_name.insert(0, user_data.get('username', 'Player 1'))

    def _build_main_layout(self) -> None:
        # 0. Top bar with user info and logout
        self.grid_columnconfigure(0, weight=0)  # Left panel (Dashboard)
        self.grid_columnconfigure(1, weight=1)  # Center (Game Area)
        self.grid_columnconfigure(2, weight=1)  # Right (Stats Panel)
        self.grid_rowconfigure(0, weight=0)  # Top bar
        self.grid_rowconfigure(1, weight=1)  # Main content

        self.top_bar = tk.Frame(self, bg=FRAME_BG, pady=5)
        self.top_bar.grid(row=0, column=0, columnspan=3, sticky="ew", padx=15, pady=(10, 0))
        
        username = self.auth_data.get('username', 'User') if self.auth_data else 'User'
        self.user_label = tk.Label(
            self.top_bar, text=f"👤  {username}", font=FONT_BODY, fg=TEXT_COLOR, bg=FRAME_BG
        )
        self.user_label.pack(side="left", padx=10)
        
        self.btn_logout = tk.Button(
            self.top_bar, text="Logout", bg="#ef4444", fg="white",
            activebackground="#dc2626", activeforeground="white",
            font=FONT_BODY, relief="flat", command=self.handle_logout, cursor="hand2"
        )
        self.btn_logout.pack(side="right", padx=10, ipadx=10, ipady=2)

        # 1. Main Horizontal Layout
        # Dashboard Configuration Panel (Left)
        self.dashboard = Dashboard(self, on_start_click=self.handle_game_start)
        self.dashboard.grid(row=1, column=0, sticky="nsew", padx=(15, 5), pady=(5, 15))
        # Bind Host/Join clicks for online mode
        self.dashboard.btn_host.config(command=self.host_online_game)
        self.dashboard.btn_join.config(command=self.join_online_game)

        # Center Board Panel
        self.center_frame = tk.Frame(self, bg=BG_COLOR)
        self.center_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=(5, 15))

        # Status Label (Header of board)
        self.status_label = tk.Label(
            self.center_frame,
            text="Welcome to Tic-Tac-Toe! Configure options and click 'Start Game'.",
            font=FONT_HEADER, fg=TEXT_COLOR, bg=BG_COLOR, wraplength=400, justify="center"
        )
        self.status_label.pack(pady=10)

        # Board View Canvas
        self.board_view = BoardView(self.center_frame, size=3, on_cell_click=self.handle_cell_click)
        self.board_view.pack(pady=10)

        # Stats Analytics Panel (Right)
        self.stats_view = StatsView(self)
        self.stats_view.grid(row=1, column=2, sticky="nsew", padx=(5, 15), pady=(5, 15))

    def safe_run_in_main_thread(self, func, *args, **kwargs) -> None:
        """Schedules execution of UI updates on the main thread safely (essential for WebSockets)."""
        self.after(0, lambda: func(*args, **kwargs))

    def handle_game_start(self, config: Dict[str, Any]) -> None:
        """Starts a standard offline/AI game session."""
        self.disconnect_socket()  # Ensure online connection is closed
        self.game_config = config

        # 1. Instantiate Board & Grid
        size = config["size"]
        win_streak = config["win_streak"]
        self.board = Board(size=size, win_streak=win_streak)
        self.engine = GameEngine(self.board)

        # Update Canvas size
        self.board_view.update_size(size)

        # 2. Setup Player Objects
        p1 = HumanPlayer(config["p1_name"], "X", 1)

        if config["mode"] == "Offline PvP":
            p2 = HumanPlayer(config["p2_name"], "O", 2)
        else:
            # Player vs AI
            ai_type = config["ai_type"]
            difficulty = config["difficulty"]

            if ai_type == "Random":
                p2 = RandomAI(config["p2_name"], "O", 2)
            elif ai_type == "Q-Learning":
                # Save Q-table in workspace
                p2 = QLearningAI(config["p2_name"], "O", 2, q_table_path="q_table.json")
            else:
                p2 = MinimaxAI(config["p2_name"], "O", 2, difficulty=difficulty)

        self.engine.start_game(p1, p2)
        self.update_status()

    def handle_cell_click(self, row: int, col: int) -> None:
        """Triggers game state changes when cells are clicked."""
        if self.engine.status != GameStatus.PLAYING:
            return

        current = self.engine.current_player
        if not current:
            return

        # Handshake for local Human turn
        if not current.is_ai:
            if self.game_config.get("mode") == "Online PvP":
                # If online, enforce network turn authorization
                if current.symbol != self.online_symbol:
                    return
                # Emit move to SocketIO server
                if self.sio and self.sio.connected:
                    self.sio.emit('play_move', {
                        'room_code': self.online_room,
                        'row': row,
                        'col': col
                    })

            # Execute move locally
            success = self.engine.make_move(row, col)
            if success:
                self.board_view.draw_mark(row, col, current.symbol, animated=True)
                self.update_status()

                # Check for updates
                self.process_post_move()

    def process_post_move(self) -> None:
        """Processes game terminal states, updates analytics, or triggers AI."""
        if self.engine.status == GameStatus.WON:
            self._handle_game_end_stats(winner_name=self.engine.winner.name)
            if self.engine.winning_line:
                self.board_view.highlight_win(self.engine.winning_line)

            # If Q-learning agent, log negative reinforcement for defeat (AI O is index 2)
            # Human winning means Player 2 (AI) lost
            self._update_q_learning_agent(reward=-10.0)

        elif self.engine.status == GameStatus.DRAW:
            self._handle_game_end_stats(winner_name="Draw")
            self._update_q_learning_agent(reward=2.0)

        elif self.engine.status == GameStatus.PLAYING:
            # Check if it's the AI's turn next
            next_player = self.engine.current_player
            if next_player and next_player.is_ai:
                # Delay AI turn slightly for premium UI feel (micro-animation delay)
                self.status_label.config(text=f"{next_player.name} is thinking...")
                self.after(600, self.make_ai_move)

    def make_ai_move(self) -> None:
        """Executes an active AI move."""
        if self.engine.status != GameStatus.PLAYING:
            return

        ai_player = self.engine.current_player
        if not ai_player or not ai_player.is_ai:
            return

        # AI calculates move
        move = ai_player.get_move(self.board)
        if move:
            row, col = move
            self.engine.make_move(row, col)
            self.board_view.draw_mark(row, col, ai_player.symbol, animated=True)
            self.update_status()

            # Learn standard move reward
            self._update_q_learning_agent(reward=-0.1)  # Slight cost per move to learn speed

            # Process game terminal status
            if self.engine.status == GameStatus.WON:
                self._handle_game_end_stats(winner_name=self.engine.winner.name)
                if self.engine.winning_line:
                    self.board_view.highlight_win(self.engine.winning_line)
                # Success reward for AI win
                self._update_q_learning_agent(reward=10.0)

            elif self.engine.status == GameStatus.DRAW:
                self._handle_game_end_stats(winner_name="Draw")
                self._update_q_learning_agent(reward=2.0)

    def _update_q_learning_agent(self, reward: float) -> None:
        """Reinforces Q-Learning agents and saves learned weights."""
        for p in self.engine.players:
            if isinstance(p, QLearningAI):
                p.update_q_value(self.board, reward, terminal=True)
                p.save_q_table()

    def _handle_game_end_stats(self, winner_name: str) -> None:
        """Logs match info and updates leaderboard & Matplotlib charts."""
        p1 = self.engine.players[0]
        p2 = self.engine.players[1]

        # Log to match_history.csv
        log_match(
            player1=p1.name,
            player2=p2.name,
            winner=winner_name,
            total_moves=len(self.engine.move_history),
            board_size=self.board.size
        )

        # Update leaderboard.json
        id_token = self.auth_data.get("idToken") if self.auth_data else None
        user_id = self.auth_data.get("localId") if self.auth_data else None
        
        if winner_name == "Draw":
            update_player_stats(p1.name, 'draw', id_token, user_id)
            update_player_stats(p2.name, 'draw', id_token, user_id)
        else:
            loser_name = p2.name if winner_name == p1.name else p1.name
            update_player_stats(winner_name, 'win', id_token, user_id)
            update_player_stats(loser_name, 'loss', id_token, user_id)

        # Refresh analytics view
        self.stats_view.load_and_render_stats()

    def update_status(self) -> None:
        """Updates the top text displaying instructions or turn indicators."""
        self.status_label.config(text=self.engine.get_status_message())

    # =========================================================================
    # Online SocketIO Multiplayer Logic
    # =========================================================================

    def disconnect_socket(self) -> None:
        """Gracefully disconnects any active WebSockets connection."""
        if self.sio:
            try:
                self.sio.disconnect()
            except Exception:
                pass
            self.sio = None

    def initialize_socket(self, server_url: str) -> bool:
        """Initializes connection to the Flask SocketIO server."""
        if not SOCKETIO_AVAILABLE:
            messagebox.showerror("Dependency Error", "python-socketio is not installed.")
            return False

        self.disconnect_socket()
        self.sio = socketio.Client()

        # Attach SocketIO client handlers
        self.sio.on('connect', self._on_socket_connect)
        self.sio.on('room_created', self._on_room_created)
        self.sio.on('start_game', self._on_online_start_game)
        self.sio.on('move_played', self._on_online_move_played)
        self.sio.on('opponent_left', self._on_online_opponent_left)
        self.sio.on('error', self._on_socket_error)

        try:
            self.sio.connect(server_url)
            return True
        except Exception as e:
            messagebox.showerror("Connection Failed", f"Could not connect to {server_url}:\n{e}")
            self.sio = None
            return False

    def host_online_game(self) -> None:
        """Sends host room request to server."""
        server = self.dashboard.server_url.get().strip()
        p1_name = self.dashboard.p1_name.get().strip() or "Host"
        size = self.dashboard.board_size.get()
        streak = self.dashboard.win_streak.get()

        if self.initialize_socket(server):
            self.sio.emit('create_room', {
                'name': p1_name,
                'size': size,
                'win_streak': streak
            })

    def join_online_game(self) -> None:
        """Sends join room request to server."""
        server = self.dashboard.server_url.get().strip()
        p1_name = self.dashboard.p1_name.get().strip() or "Guest"
        code = self.dashboard.room_code.get().strip().upper()

        if not code:
            messagebox.showwarning("Missing Room Code", "Please enter a 4-letter Room Code.")
            return

        if self.initialize_socket(server):
            self.sio.emit('join_room', {
                'name': p1_name,
                'room_code': code
            })

    # Callback Handlers from WebSockets
    def _on_socket_connect(self) -> None:
        self.safe_run_in_main_thread(
            self.status_label.config, text="Handshaking with multiplayer server..."
        )

    def _on_room_created(self, data: Dict[str, Any]) -> None:
        code = data['room_code']
        self.online_room = code
        self.online_symbol = data['player_symbol']

        def update_ui():
            self.dashboard.room_code.set(code)
            self.status_label.config(
                text=f"Hosted Room: {code}\nShare code with a friend. Waiting for connection..."
            )

        self.safe_run_in_main_thread(update_ui)

    def _on_online_start_game(self, data: Dict[str, Any]) -> None:
        self.online_room = data['room_code']
        size = data['board_size']
        streak = data['win_streak']
        players = data['players']

        # Creators symbol is 'X', joiner is 'O'
        self.online_symbol = 'X' if data['p1_sid'] == self.sio.sid else 'O'

        def init_online_view():
            self.board = Board(size=size, win_streak=streak)
            self.engine = GameEngine(self.board)
            self.board_view.update_size(size)

            p1 = HumanPlayer(players[0], "X", 1)
            p2 = HumanPlayer(players[1], "O", 2)

            # Inject game configuration context
            self.game_config = {
                "mode": "Online PvP",
                "size": size,
                "win_streak": streak,
                "p1_name": p1.name,
                "p2_name": p2.name
            }

            self.engine.start_game(p1, p2)
            self.update_status()

        self.safe_run_in_main_thread(init_online_view)

    def _on_online_move_played(self, data: Dict[str, Any]) -> None:
        row = data['row']
        col = data['col']
        symbol = data['player_symbol']

        def execute_opponent_move():
            if self.engine.status == GameStatus.PLAYING:
                success = self.engine.make_move(row, col)
                if success:
                    self.board_view.draw_mark(row, col, symbol, animated=True)
                    self.update_status()
                    self.process_post_move()

        self.safe_run_in_main_thread(execute_opponent_move)

    def _on_online_opponent_left(self, data: Dict[str, Any]) -> None:
        msg = data.get('message', 'Opponent left.')

        def reset_ui():
            self.engine.status = GameStatus.IDLE
            self.status_label.config(text=f"Match Terminated: {msg}")
            self.disconnect_socket()
            messagebox.showinfo("Game Ended", msg)

        self.safe_run_in_main_thread(reset_ui)

    def _on_socket_error(self, data: Dict[str, Any]) -> None:
        msg = data.get('message', 'Unknown server error.')
        self.safe_run_in_main_thread(messagebox.showerror, "Server Error", msg)

    def handle_logout(self) -> None:
        """Logs the user out, clears auth data, and returns to login screen."""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if not confirm:
            return
            
        self.disconnect_socket()
        self.auth_data = None
        
        # Destroy all main layout widgets
        for widget in self.winfo_children():
            widget.destroy()
        
        # Rebuild the auth view
        self.setup_layout()

    def destroy(self) -> None:
        """Overwrites default destroy routine to release connections cleanly."""
        self.disconnect_socket()
        super().destroy()
