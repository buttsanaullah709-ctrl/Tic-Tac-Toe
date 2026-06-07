import os
import json
import random
from typing import Tuple, Optional, Dict
from ai.base import AIAgent
from core.board import Board


class QLearningAI(AIAgent):
    """
    Q-Learning Agent (Machine Learning Basics).
    Learns by playing. Updates and saves Q-table dynamically.
    """
    def __init__(
        self,
        name: str,
        symbol: str,
        player_val: int,
        q_table_path: str = "q_table.json",
        alpha: float = 0.2,
        gamma: float = 0.9,
        epsilon: float = 0.1
    ):
        super().__init__(name, symbol, player_val)
        self.q_table_path = q_table_path
        self.alpha = alpha  # Learning rate
        self.gamma = gamma  # Discount factor
        self.epsilon = epsilon  # Exploration rate
        self.q_table: Dict[str, Dict[str, float]] = {}  # {state_str: {action_str: q_value}}
        self.last_state: Optional[str] = None
        self.last_action: Optional[int] = None

        self.load_q_table()

    def get_state_key(self, board: Board) -> str:
        """Serializes the board grid into a unique string key."""
        return "".join(map(str, board.grid.flatten()))

    def load_q_table(self) -> None:
        """Loads Q-table from a JSON file if it exists."""
        if os.path.exists(self.q_table_path):
            try:
                with open(self.q_table_path, 'r') as f:
                    self.q_table = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.q_table = {}
        else:
            self.q_table = {}

    def save_q_table(self) -> None:
        """Saves Q-table to a JSON file."""
        try:
            with open(self.q_table_path, 'w') as f:
                json.dump(self.q_table, f, indent=2)
        except IOError:
            pass

    def get_q_value(self, state: str, action: int) -> float:
        """Retrieves a Q-value, initializing it if absent."""
        action_key = str(action)
        if state not in self.q_table:
            self.q_table[state] = {}
        if action_key not in self.q_table[state]:
            self.q_table[state][action_key] = 0.0
        return self.q_table[state][action_key]

    def set_q_value(self, state: str, action: int, value: float) -> None:
        """Sets a Q-value in the table."""
        action_key = str(action)
        if state not in self.q_table:
            self.q_table[state] = {}
        self.q_table[state][action_key] = value

    def get_move(self, board: Board) -> Optional[Tuple[int, int]]:
        """Selects a move based on Epsilon-Greedy policy."""
        empty_cells = board.get_empty_cells()
        if not empty_cells:
            return None

        state_key = self.get_state_key(board)

        # Epsilon-Greedy choice
        if random.random() < self.epsilon:
            # Exploration: pick random
            move = random.choice(empty_cells)
        else:
            # Exploitation: pick best Q-value move
            best_val = -float('inf')
            best_moves = []

            for r, c in empty_cells:
                action = r * board.size + c
                q_val = self.get_q_value(state_key, action)
                if q_val > best_val:
                    best_val = q_val
                    best_moves = [(r, c)]
                elif q_val == best_val:
                    best_moves.append((r, c))

            move = random.choice(best_moves)

        self.last_state = state_key
        self.last_action = move[0] * board.size + move[1]
        return move

    def update_q_value(self, board: Board, reward: float, terminal: bool) -> None:
        """
        Updates the Q-value for the last action taken based on the transition.
        """
        if self.last_state is None or self.last_action is None:
            return

        state_key = self.get_state_key(board)
        current_q = self.get_q_value(self.last_state, self.last_action)

        if terminal:
            max_future_q = 0.0
        else:
            empty_cells = board.get_empty_cells()
            if empty_cells:
                max_future_q = max(self.get_q_value(state_key, r * board.size + c) for r, c in empty_cells)
            else:
                max_future_q = 0.0

        # Q-learning update equation
        new_q = current_q + self.alpha * (reward + self.gamma * max_future_q - current_q)
        self.set_q_value(self.last_state, self.last_action, new_q)

        # Reset trackers
        self.last_state = None
        self.last_action = None
