class Player:
    """
    Abstract representation of a Tic-Tac-Toe player.
    """
    def __init__(self, name: str, symbol: str, player_val: int, is_ai: bool = False):
        self.name = name
        self.symbol = symbol  # Usually 'X' or 'O'
        self.player_val = player_val  # 1 or 2
        self.is_ai = is_ai

    def __str__(self) -> str:
        return f"{self.name} ({self.symbol})"


class HumanPlayer(Player):
    """
    Represents a local human player. Moves are handled via UI triggers.
    """
    def __init__(self, name: str, symbol: str, player_val: int):
        super().__init__(name, symbol, player_val, is_ai=False)
