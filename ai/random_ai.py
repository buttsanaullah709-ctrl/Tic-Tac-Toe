import random
from typing import Tuple, Optional
from ai.base import AIAgent
from core.board import Board


class RandomAI(AIAgent):
    """
    AI player that plays randomly. Useful for 'Easy' mode baseline.
    """
    def __init__(self, name: str, symbol: str, player_val: int):
        super().__init__(name, symbol, player_val)

    def get_move(self, board: Board) -> Optional[Tuple[int, int]]:
        empty_cells = board.get_empty_cells()
        if not empty_cells:
            return None
        return random.choice(empty_cells)
