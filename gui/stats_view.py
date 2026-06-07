import os
import tkinter as tk
from tkinter import messagebox
import pandas as pd
from typing import Optional

# Safe imports for Matplotlib to avoid crashing if dependencies are loading
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from utils.config import (
    FRAME_BG, BG_COLOR, TEXT_COLOR, TEXT_SECONDARY,
    COLOR_X, COLOR_O, COLOR_DRAW, FONT_TITLE, FONT_HEADER, FONT_BODY
)
from utils.file_handler import MATCH_LOG_FILE


class StatsView(tk.Frame):
    """
    Statistics Dashboard displaying visual analysis of game logs using Pandas and Matplotlib.
    """
    def __init__(self, parent: tk.Widget):
        super().__init__(parent, bg=FRAME_BG, padx=15, pady=15)
        self.canvas_widget: Optional[tk.Widget] = None
        self.figure: Optional[Figure] = None

        self.create_widgets()

    def create_widgets(self) -> None:
        # Title and top buttons
        header_frame = tk.Frame(self, bg=FRAME_BG)
        header_frame.pack(fill="x", pady=(0, 10))

        title_label = tk.Label(
            header_frame, text="GAME ANALYTICS", font=FONT_TITLE, fg=TEXT_COLOR, bg=FRAME_BG
        )
        title_label.pack(side="left")

        self.btn_refresh = tk.Button(
            header_frame, text="Refresh Stats", bg=BG_COLOR, fg=TEXT_COLOR,
            relief="flat", font=FONT_BODY, padx=10, command=self.load_and_render_stats
        )
        self.btn_refresh.pack(side="right", padx=5)

        self.btn_reset = tk.Button(
            header_frame, text="Reset Logs", bg="#ef4444", fg=TEXT_COLOR,
            relief="flat", font=FONT_BODY, padx=10, command=self._reset_logs
        )
        self.btn_reset.pack(side="right", padx=5)

        # Main chart container frame
        self.chart_container = tk.Frame(self, bg=FRAME_BG)
        self.chart_container.pack(fill="both", expand=True)

        # Initial render
        self.load_and_render_stats()

    def load_and_render_stats(self) -> None:
        """Reads CSV history via Pandas and draws Matplotlib diagrams."""
        # Clear existing canvas if present
        if self.canvas_widget:
            self.canvas_widget.pack_forget()
            self.canvas_widget = None

        # Check for matplotlib availability
        if not MATPLOTLIB_AVAILABLE:
            error_lbl = tk.Label(
                self.chart_container,
                text="Analytics loading...\n(Matplotlib/Pandas dependencies are initializing)",
                fg=TEXT_SECONDARY, bg=FRAME_BG, font=FONT_HEADER
            )
            error_lbl.pack(expand=True)
            return

        # Check if log file exists and has content
        if not os.path.exists(MATCH_LOG_FILE) or os.path.getsize(MATCH_LOG_FILE) < 50:
            self._show_empty_state(
                "No match history recorded yet.\nPlay some matches to unlock analytics!"
            )
            return

        try:
            # 1. Parse CSV using Pandas
            df = pd.read_csv(MATCH_LOG_FILE)
            if df.empty:
                self._show_empty_state("No data available in match history logs.")
                return

            # 2. Setup Matplotlib figure with theme matching styles
            self.figure = Figure(figsize=(6, 4.5), facecolor=FRAME_BG)

            # Subplot 1: Win distribution (Pie Chart)
            ax_pie = self.figure.add_subplot(121)
            ax_pie.set_facecolor(FRAME_BG)

            winner_counts = df['winner'].value_counts()

            # Map winners to uniform labels and colors
            labels = []
            colors = []
            values = []

            for winner, count in winner_counts.items():
                values.append(count)
                if winner == "Draw":
                    labels.append("Draws")
                    colors.append(COLOR_DRAW)
                elif "AI" in str(winner) or "Bot" in str(winner):
                    labels.append("AI Wins")
                    colors.append(COLOR_O)
                else:
                    labels.append(f"{winner} Wins")
                    colors.append(COLOR_X)

            wedges, texts, autotexts = ax_pie.pie(
                values, labels=labels, autopct='%1.1f%%',
                startangle=90, colors=colors,
                textprops=dict(color=TEXT_COLOR, fontsize=8)
            )
            for autotext in autotexts:
                autotext.set_color('#1e293b')
                autotext.set_weight('bold')
            ax_pie.set_title(
                "Win/Loss Distribution", color=TEXT_COLOR, fontsize=10, fontweight="bold"
            )

            # Subplot 2: Total moves per game (Bar Chart)
            ax_bar = self.figure.add_subplot(122)
            ax_bar.set_facecolor(FRAME_BG)

            # Group by board size and get mean moves
            avg_moves = df.groupby('board_size', as_index=False)['total_moves'].mean()

            bars = ax_bar.bar(
                avg_moves['board_size'].astype(str) + "x" + avg_moves['board_size'].astype(str),
                avg_moves['total_moves'],
                color="#6366f1", width=0.4
            )

            ax_bar.set_title(
                "Avg Moves by Board Size", color=TEXT_COLOR, fontsize=10, fontweight="bold"
            )
            ax_bar.set_ylabel("Average Moves", color=TEXT_SECONDARY, fontsize=8)
            ax_bar.tick_params(colors=TEXT_SECONDARY, labelsize=8)
            ax_bar.spines['bottom'].set_color(TEXT_SECONDARY)
            ax_bar.spines['top'].set_visible(False)
            ax_bar.spines['right'].set_visible(False)
            ax_bar.spines['left'].set_color(TEXT_SECONDARY)

            # Add values on top of bars
            for bar in bars:
                height = bar.get_height()
                ax_bar.annotate(
                    f'{height:.1f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', color=TEXT_COLOR, fontsize=8
                )

            # Adjust layout
            self.figure.tight_layout()

            # 3. Embed Figure in Tkinter canvas
            canvas = FigureCanvasTkAgg(self.figure, master=self.chart_container)
            self.canvas_widget = canvas.get_tk_widget()
            self.canvas_widget.config(bg=FRAME_BG)
            self.canvas_widget.pack(fill="both", expand=True)
            canvas.draw()

        except Exception as e:
            self._show_empty_state(f"Error rendering statistics:\n{str(e)}")

    def _show_empty_state(self, message: str) -> None:
        """Displays a clean placeholder message in the analytics frame."""
        self.canvas_widget = tk.Label(
            self.chart_container,
            text=message,
            fg=TEXT_SECONDARY,
            bg=FRAME_BG,
            font=FONT_HEADER,
            justify="center"
        )
        self.canvas_widget.pack(expand=True)

    def _reset_logs(self) -> None:
        """Wipes the CSV log file after confirmation."""
        confirmed = messagebox.askyesno(
            "Reset Match History",
            "Are you sure you want to delete all match history logs? This cannot be undone."
        )
        if confirmed:
            try:
                if os.path.exists(MATCH_LOG_FILE):
                    os.remove(MATCH_LOG_FILE)
                self.load_and_render_stats()
                messagebox.showinfo("Logs Reset", "Match history has been cleared successfully.")
            except IOError as e:
                messagebox.showerror("Error", f"Could not clear logs: {e}")
