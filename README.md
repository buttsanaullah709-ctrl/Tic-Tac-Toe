# 🎮 Ultimate AI-Powered Tic-Tac-Toe

[![CI/CD](https://github.com/buttsanaullah709-ctrl/Tic-Tac-Toe/actions/workflows/ci.yml/badge.svg)](https://github.com/buttsanaullah709-ctrl/Tic-Tac-Toe/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A **premium, feature-rich desktop Tic-Tac-Toe application** built with Python and Tkinter, designed as an OSSD (Open Source Software Development) course semester project.

---

## ✨ Features

| Feature | Description |
|:--|:--|
| **Multiple Game Modes** | Offline PvP, Player vs AI (3 difficulty levels), Online 2-Player via WebSockets |
| **AI Agents** | Random AI, Minimax with Alpha-Beta Pruning, Q-Learning (Reinforcement Learning) |
| **Dynamic Board Sizes** | Supports 3×3 up to 6×6 grids with configurable win streaks |
| **Premium Animations** | Smooth step-by-step drawing of X and O, animated win-line highlight |
| **Visual Analytics** | Embedded Matplotlib charts (Win/Loss pie chart, Avg Moves bar chart) powered by Pandas |
| **Persistent Storage** | Match history saved to CSV; leaderboard stored in JSON; Q-table persisted between sessions |
| **Online Multiplayer** | Flask-SocketIO server with real-time room creation, joining, and game-over synchronization |
| **Web Client** | Modern browser-based game interface served by the Flask backend |
| **CI/CD Pipeline** | GitHub Actions runs unit tests and `flake8` linting on every push and pull request |

---

## 🏗️ Architecture

```
Tic-Tac-Toe/
├── .github/
│   └── workflows/
│       └── ci.yml               # GitHub Actions CI pipeline
├── core/
│   ├── board.py                 # NumPy-based board state & win detection
│   ├── engine.py                # Turn controller, game state machine
│   └── player.py                # Abstract Player & HumanPlayer classes
├── ai/
│   ├── base.py                  # Abstract AIAgent base class
│   ├── random_ai.py             # Random move agent (Easy baseline)
│   ├── minimax_ai.py            # Minimax + Alpha-Beta Pruning (Easy/Medium/Hard)
│   └── qlearning_ai.py          # Q-Learning RL agent with JSON persistence
├── gui/
│   ├── app.py                   # Main Tkinter application controller
│   ├── board_view.py            # Animated canvas board renderer
│   ├── dashboard.py             # Configuration control panel
│   └── stats_view.py            # Matplotlib analytics embedded in Tkinter
├── web/
│   ├── app.py                   # Flask-SocketIO multiplayer server
│   └── templates/
│       └── index.html           # Modern browser-based game client
├── utils/
│   ├── config.py                # Visual theme & constant definitions
│   └── file_handler.py          # CSV/JSON file I/O helpers
├── tests/
│   ├── test_board.py            # Unit tests for core board logic
│   └── test_ai.py               # Unit tests for AI agents
├── main.py                      # Desktop application entry point
└── requirements.txt             # Python dependencies
```

---

## 🔧 Installation

### Prerequisites

- Python 3.11 or higher
- `pip` package manager

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/buttsanaullah709-ctrl/Tic-Tac-Toe.git
cd Tic-Tac-Toe

# 2. (Optional) Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate       # Windows
source .venv/bin/activate    # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Usage

### Desktop Application

```bash
python main.py
```

The three-panel window opens:
- **Left panel** — Game configuration (mode, board size, player names, AI settings)
- **Center panel** — Animated game board canvas
- **Right panel** — Live analytics charts (updated after each match)

### Online Multiplayer Server

```bash
python web/app.py
```

Then open `http://localhost:5000` in two browser tabs. One player hosts a room, shares the 4-letter code, and the other player joins.

---

## 🤖 AI Difficulty Guide

| Mode | Agent | Strategy |
|:--|:--|:--|
| **Easy** | Minimax | 70% random moves, 30% depth-1 minimax |
| **Medium** | Minimax | 40% random moves, 60% depth-2 minimax |
| **Difficult** | Minimax | Full alpha-beta pruning — plays a perfect game |
| **Q-Learning** | RL Agent | Epsilon-greedy policy; learns from each game played |
| **Random** | Random | Picks a random empty cell every turn |

---

## 🧪 Running Tests

```bash
# Run all unit tests
python -m unittest discover -s tests

# Run with verbose output
python -m unittest discover -s tests -v
```

### Code Quality / Linting

```bash
# Check PEP 8 compliance (max line length 120)
python -m flake8 core/ ai/ gui/ utils/ tests/ main.py web/app.py
```

---

## 📊 Analytics

After playing matches, the right panel automatically updates with:

1. **Win/Loss/Draw Distribution** — Pie chart colored by outcome
2. **Average Moves by Board Size** — Bar chart showing how board dimensions affect game length

Match history is stored in `match_history.csv` and the player leaderboard in `leaderboard.json`.

---

## ⚙️ CI/CD

Every push to `main` or `dev` branches automatically triggers:

1. ✅ Dependency installation (`pip install -r requirements.txt`)
2. ✅ Syntax/import error checks (`flake8 --select=E9,F63,F7,F82`)
3. ✅ Style compliance check (`flake8 --max-line-length=120`)
4. ✅ Full unit test suite (`python -m unittest discover -s tests`)

See `.github/workflows/ci.yml` for the full pipeline definition.

---

## 📦 Dependencies

| Package | Purpose |
|:--|:--|
| `numpy` | Board state representation (NumPy arrays) |
| `pandas` | CSV match-log parsing for analytics |
| `matplotlib` | Embedded chart visualizations |
| `flask` | Web server for online multiplayer |
| `flask-socketio` | Real-time WebSocket game coordination |
| `python-socketio` | SocketIO client for the Tkinter desktop app |
| `requests` | HTTP utilities |
| `flake8` | PEP 8 linting / CI enforcement |

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on branching, code style, pull requests, and issue reporting.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
