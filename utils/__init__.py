"""
Utils package for Tic-Tac-Toe.
Contains configuration constants and file handler utilities.
"""

from .config import (
    WINDOW_TITLE, DEFAULT_WINDOW_SIZE, BG_COLOR, TEXT_COLOR,
    TEXT_SECONDARY, FRAME_BG, BUTTON_BG, BUTTON_HOVER,
    ACCENT_COLOR, ACCENT_HOVER, COLOR_X, COLOR_O, COLOR_DRAW,
    FONT_TITLE, FONT_HEADER, FONT_BODY
)
from .file_handler import log_match, load_leaderboard, save_leaderboard, update_player_stats

__all__ = [
    "WINDOW_TITLE", "DEFAULT_WINDOW_SIZE", "BG_COLOR", "TEXT_COLOR",
    "TEXT_SECONDARY", "FRAME_BG", "BUTTON_BG", "BUTTON_HOVER",
    "ACCENT_COLOR", "ACCENT_HOVER", "COLOR_X", "COLOR_O", "COLOR_DRAW",
    "FONT_TITLE", "FONT_HEADER", "FONT_BODY",
    "log_match", "load_leaderboard", "save_leaderboard", "update_player_stats"
]
