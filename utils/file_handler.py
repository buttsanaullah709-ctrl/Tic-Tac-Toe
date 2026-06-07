import os
import csv
import json
import datetime
from typing import Dict

MATCH_LOG_FILE = "match_history.csv"
LEADERBOARD_FILE = "leaderboard.json"


def log_match(player1: str, player2: str, winner: str, total_moves: int, board_size: int) -> None:
    """Logs completed game details into a CSV file."""
    file_exists = os.path.exists(MATCH_LOG_FILE)

    try:
        with open(MATCH_LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["timestamp", "player1", "player2", "winner", "total_moves", "board_size"])

            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([timestamp, player1, player2, winner, total_moves, board_size])
    except IOError as e:
        print(f"Error logging match to CSV: {e}")


def load_leaderboard() -> Dict[str, Dict[str, int]]:
    """Loads player stats from leaderboard.json."""
    if not os.path.exists(LEADERBOARD_FILE):
        return {}

    try:
        with open(LEADERBOARD_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading leaderboard. Resetting. Details: {e}")
        return {}


def save_leaderboard(leaderboard: Dict[str, Dict[str, int]]) -> None:
    """Saves player stats to leaderboard.json."""
    try:
        with open(LEADERBOARD_FILE, 'w', encoding='utf-8') as f:
            json.dump(leaderboard, f, indent=4)
    except IOError as e:
        print(f"Error saving leaderboard: {e}")


def update_player_stats(player_name: str, result: str) -> None:
    """Updates a player's wins, losses, or draws in the leaderboard database."""
    if not player_name or player_name.strip() == "":
        return

    player_name = player_name.strip()
    leaderboard = load_leaderboard()

    if player_name not in leaderboard:
        leaderboard[player_name] = {"wins": 0, "losses": 0, "draws": 0}

    if result == 'win':
        leaderboard[player_name]["wins"] += 1
    elif result == 'loss':
        leaderboard[player_name]["losses"] += 1
    elif result == 'draw':
        leaderboard[player_name]["draws"] += 1

    save_leaderboard(leaderboard)
