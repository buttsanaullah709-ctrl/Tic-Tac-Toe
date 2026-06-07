from typing import Tuple, Optional, List
from core.board import Board
from core.player import Player


class GameStatus:
    IDLE = "IDLE"
    PLAYING = "PLAYING"
    WON = "WON"
    DRAW = "DRAW"
    WAITING_FOR_NETWORK = "WAITING_FOR_NETWORK"


class GameEngine:
    """
    Main controller class for managing Tic-Tac-Toe state machine, player turns, and rules.
    """
    def __init__(self, board: Board):
        self.board = board
        self.players: List[Player] = []
        self.current_player_idx = 0
        self.status = GameStatus.IDLE
        self.winner: Optional[Player] = None
        self.winning_line: Optional[List[Tuple[int, int]]] = None
        self.move_history: List[Tuple[str, int, int]] = []  # Log moves as (player_name, row, col)

    @property
    def current_player(self) -> Optional[Player]:
        if not self.players:
            return None
        return self.players[self.current_player_idx]

    def start_game(self, player1: Player, player2: Player) -> None:
        """Initializes a new game with the given players."""
        self.board.reset()
        self.players = [player1, player2]
        self.current_player_idx = 0
        self.status = GameStatus.PLAYING
        self.winner = None
        self.winning_line = None
        self.move_history = []

    def make_move(self, row: int, col: int) -> bool:
        """
        Executes a move for the current player at (row, col).
        Returns True if the move was successfully played.
        """
        if self.status != GameStatus.PLAYING:
            return False

        current = self.current_player
        if not current:
            return False

        if self.board.make_move(row, col, current.player_val):
            # Record move history
            self.move_history.append((current.name, row, col))

            # Check for win
            winner_val, win_coords = self.board.check_winner()
            if winner_val is not None:
                self.status = GameStatus.WON
                self.winner = current
                self.winning_line = win_coords
            # Check for draw
            elif self.board.is_full():
                self.status = GameStatus.DRAW
            # Switch player
            else:
                self.switch_player()
            return True

        return False

    def switch_player(self) -> None:
        """Passes turn to the next player."""
        self.current_player_idx = 1 - self.current_player_idx

    def get_status_message(self) -> str:
        """Returns a user-friendly status message describing the current game state."""
        if self.status == GameStatus.IDLE:
            return "Game not started. Configure options and click 'Start Game'."
        elif self.status == GameStatus.PLAYING:
            return f"Active Turn: {self.current_player}"
        elif self.status == GameStatus.WON:
            return f"Game Over! {self.winner} wins!"
        elif self.status == GameStatus.DRAW:
            return "Game Over! It's a draw!"
        elif self.status == GameStatus.WAITING_FOR_NETWORK:
            return "Waiting for remote player to make a move..."
        return "Unknown state."
