import numpy as np
from typing import List, Tuple, Optional


class Board:
    """
    Represents the Tic-Tac-Toe grid. Supports standard 3x3 and dynamic NxN boards.
    Uses numpy for efficient matrix representations and checks.
    """
    def __init__(self, size: int = 3, win_streak: int = 3):
        if size < 3:
            raise ValueError("Board size must be at least 3x3.")
        if win_streak > size or win_streak < 3:
            raise ValueError("Win streak must be between 3 and the board size.")

        self.size = size
        self.win_streak = win_streak
        self.grid = np.zeros((size, size), dtype=int)  # 0: Empty, 1: Player 1 (X), 2: Player 2 (O)

    def reset(self) -> None:
        """Resets the board grid to empty states."""
        self.grid.fill(0)

    def is_valid_move(self, row: int, col: int) -> bool:
        """Checks if a move is within bounds and the cell is empty."""
        return 0 <= row < self.size and 0 <= col < self.size and self.grid[row, col] == 0

    def make_move(self, row: int, col: int, player_val: int) -> bool:
        """Places a player mark on the board. Returns True if successful."""
        if self.is_valid_move(row, col):
            if player_val not in (1, 2):
                raise ValueError("Player value must be 1 (X) or 2 (O).")
            self.grid[row, col] = player_val
            return True
        return False

    def undo_move(self, row: int, col: int) -> None:
        """Removes a move from the board (useful for AI simulation)."""
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row, col] = 0

    def get_empty_cells(self) -> List[Tuple[int, int]]:
        """Returns a list of coordinates (row, col) that are empty."""
        rows, cols = np.where(self.grid == 0)
        return list(zip(rows, cols))

    def is_full(self) -> bool:
        """Returns True if there are no empty cells left."""
        return np.all(self.grid != 0)

    def check_winner(self) -> Tuple[Optional[int], Optional[List[Tuple[int, int]]]]:
        """
        Checks the board for a winner with the specified win streak.
        Returns:
            Tuple of (winner_id, winning_coordinates_list) or (None, None)
        """
        # Direction vectors: Horizontal, Vertical, Diagonal Down-Right, Diagonal Down-Left
        directions = [
            (0, 1),   # Right
            (1, 0),   # Down
            (1, 1),   # Down-Right
            (1, -1)   # Down-Left
        ]

        for r in range(self.size):
            for c in range(self.size):
                player = self.grid[r, c]
                if player == 0:
                    continue

                for dr, dc in directions:
                    # Check if the streak fits on the board starting at (r, c)
                    end_r = r + (self.win_streak - 1) * dr
                    end_c = c + (self.win_streak - 1) * dc

                    if 0 <= end_r < self.size and 0 <= end_c < self.size:
                        match = True
                        coords = []
                        for i in range(self.win_streak):
                            curr_r = r + i * dr
                            curr_c = c + i * dc
                            coords.append((curr_r, curr_c))
                            if self.grid[curr_r, curr_c] != player:
                                match = False
                                break

                        if match:
                            return int(player), coords

        return None, None
