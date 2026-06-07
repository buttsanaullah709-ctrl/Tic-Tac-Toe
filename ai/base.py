from abc import abstractmethod
from typing import Tuple, Optional
from core.player import Player
from core.board import Board


class AIAgent(Player):
    """
    Abstract Base Class for all AI Tic-Tac-Toe agents.
    """
    def __init__(self, name: str, symbol: str, player_val: int):
        super().__init__(name, symbol, player_val, is_ai=True)

    @abstractmethod
    def get_move(self, board: Board) -> Optional[Tuple[int, int]]:
        """
        Calculates and returns the best move (row, col) on the board.
        Returns None if no moves are available.
        """
        pass
