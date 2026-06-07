import random
from typing import Tuple, Optional, List
from ai.base import AIAgent
from core.board import Board


class MinimaxAI(AIAgent):
    """
    AI Player using the Minimax algorithm with Alpha-Beta Pruning.
    Supports Easy, Medium, and Difficult modes.
    """
    def __init__(self, name: str, symbol: str, player_val: int, difficulty: str = "difficult"):
        super().__init__(name, symbol, player_val)
        if difficulty not in ("easy", "medium", "difficult"):
            raise ValueError("Difficulty must be 'easy', 'medium', or 'difficult'.")
        self.difficulty = difficulty

    def get_move(self, board: Board) -> Optional[Tuple[int, int]]:
        empty_cells = board.get_empty_cells()
        if not empty_cells:
            return None

        # Easy Mode: 70% random, 30% shallow search (depth 1)
        if self.difficulty == "easy":
            if random.random() < 0.70:
                return random.choice(empty_cells)
            else:
                return self._find_best_move(board, max_depth=1)

        # Medium Mode: 40% random, 60% limited search (depth 2)
        elif self.difficulty == "medium":
            if random.random() < 0.40:
                return random.choice(empty_cells)
            else:
                return self._find_best_move(board, max_depth=2)

        # Difficult Mode: Perfect play (adaptive search depth based on board size)
        else:
            if board.size == 3:
                max_depth = 9  # Search all spaces
            elif board.size == 4:
                max_depth = 4
            else:
                max_depth = 3
            return self._find_best_move(board, max_depth=max_depth)

    def _find_best_move(self, board: Board, max_depth: int) -> Tuple[int, int]:
        """Runs Minimax with Alpha-Beta Pruning to find the best move."""
        best_val = -float('inf')
        best_moves: List[Tuple[int, int]] = []
        empty_cells = board.get_empty_cells()

        # If it's a blank board (first move), pick center or random for performance/realism
        if len(empty_cells) == board.size * board.size:
            center = board.size // 2
            if board.is_valid_move(center, center):
                return (center, center)
            return random.choice(empty_cells)

        for r, c in empty_cells:
            board.make_move(r, c, self.player_val)
            # Use initial bounds at top-level to get exact scores for all sibling moves
            move_val = self._minimax(board, 0, max_depth, -float('inf'), float('inf'), False)
            board.undo_move(r, c)

            if move_val > best_val:
                best_val = move_val
                best_moves = [(r, c)]
            elif move_val == best_val:
                best_moves.append((r, c))

        return random.choice(best_moves)

    def _minimax(
        self, board: Board, depth: int, max_depth: int, alpha: float, beta: float, is_maximizing: bool
    ) -> float:
        """Recursive Minimax function with alpha-beta pruning."""
        # 1. Check terminal states
        winner_val, _ = board.check_winner()
        if winner_val == self.player_val:
            return 1000 - depth
        elif winner_val is not None:  # Opponent wins
            return -1000 + depth
        elif board.is_full():
            return 0

        # 2. Check depth limit
        if depth >= max_depth:
            return self._evaluate_heuristic(board)

        opponent_val = 3 - self.player_val
        empty_cells = board.get_empty_cells()

        if is_maximizing:
            max_eval = -float('inf')
            for r, c in empty_cells:
                board.make_move(r, c, self.player_val)
                eval_val = self._minimax(board, depth + 1, max_depth, alpha, beta, False)
                board.undo_move(r, c)
                max_eval = max(max_eval, eval_val)
                alpha = max(alpha, eval_val)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for r, c in empty_cells:
                board.make_move(r, c, opponent_val)
                eval_val = self._minimax(board, depth + 1, max_depth, alpha, beta, True)
                board.undo_move(r, c)
                min_eval = min(min_eval, eval_val)
                beta = min(beta, eval_val)
                if beta <= alpha:
                    break
            return min_eval

    def _evaluate_heuristic(self, board: Board) -> float:
        """
        Evaluates the current board state when the search depth limit is reached.
        Assigns positive scores for lines with AI marks and negative scores for opponent marks.
        """
        score = 0.0
        opponent_val = 3 - self.player_val
        streak = board.win_streak

        # Define lines to check: Rows, Columns, Diagonals
        lines: List[List[int]] = []

        # Rows
        for r in range(board.size):
            for c in range(board.size - streak + 1):
                lines.append([board.grid[r, c + i] for i in range(streak)])

        # Columns
        for c in range(board.size):
            for r in range(board.size - streak + 1):
                lines.append([board.grid[r + i, c] for i in range(streak)])

        # Main diagonals (down-right)
        for r in range(board.size - streak + 1):
            for c in range(board.size - streak + 1):
                lines.append([board.grid[r + i, c + i] for i in range(streak)])

        # Anti diagonals (down-left)
        for r in range(board.size - streak + 1):
            for c in range(streak - 1, board.size):
                lines.append([board.grid[r + i, c - i] for i in range(streak)])

        # Evaluate each line
        for line in lines:
            ai_count = line.count(self.player_val)
            opp_count = line.count(opponent_val)

            if ai_count > 0 and opp_count == 0:
                score += 10 ** (ai_count - 1)
            elif opp_count > 0 and ai_count == 0:
                score -= 10 ** (opp_count - 1)

        return score
