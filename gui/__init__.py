"""
GUI package for Tic-Tac-Toe.
Contains the Tkinter application, board view, dashboard, and stats components.
"""

from .app import App
from .board_view import BoardView
from .dashboard import Dashboard
from .stats_view import StatsView

__all__ = [
    "App",
    "BoardView",
    "Dashboard",
    "StatsView",
]
