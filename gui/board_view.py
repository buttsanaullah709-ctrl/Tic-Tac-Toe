import tkinter as tk
from typing import Tuple, List, Callable

from utils.config import (
    COLOR_X, COLOR_O,
    BG_COLOR, FRAME_BG
)


class BoardView(tk.Frame):
    """
    Canvas-based view of the game board. Handles rendering, grid calculations,
    and step-by-step drawing animations.
    """
    def __init__(self, parent: tk.Widget, size: int, on_cell_click: Callable[[int, int], None]):
        super().__init__(parent, bg=BG_COLOR)
        self.size = size
        self.on_cell_click = on_cell_click
        self.canvas_size = 450
        self.padding = 15
        self.cell_size = self.canvas_size // self.size

        # Tkinter Canvas
        self.canvas = tk.Canvas(
            self,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=FRAME_BG,
            highlightthickness=0
        )
        self.canvas.pack(padx=20, pady=20)
        self.canvas.bind("<Button-1>", self._on_click)

        self.draw_grid()
        self.animations: List[str] = []  # Keep track of active animation after calls

    def update_size(self, new_size: int) -> None:
        """Updates board dimensions and redraws the grid."""
        self.size = new_size
        self.cell_size = self.canvas_size // self.size
        self.clear()

    def draw_grid(self) -> None:
        """Draws the grid lines separating board cells."""
        self.canvas.delete("grid_line")
        for i in range(1, self.size):
            coord = i * self.cell_size
            # Vertical line
            self.canvas.create_line(
                coord, 0, coord, self.canvas_size,
                fill=BG_COLOR, width=4, tags="grid_line"
            )
            # Horizontal line
            self.canvas.create_line(
                0, coord, self.canvas_size, coord,
                fill=BG_COLOR, width=4, tags="grid_line"
            )

    def draw_mark(self, row: int, col: int, symbol: str, animated: bool = True) -> None:
        """Draws X or O on the grid. animated=True triggers step-by-step drawing."""
        x1 = col * self.cell_size + self.padding
        y1 = row * self.cell_size + self.padding
        x2 = (col + 1) * self.cell_size - self.padding
        y2 = (row + 1) * self.cell_size - self.padding

        if symbol == "X":
            if animated:
                self._animate_x(x1, y1, x2, y2)
            else:
                self.canvas.create_line(
                    x1, y1, x2, y2, fill=COLOR_X, width=8, capstyle=tk.ROUND, tags="marks"
                )
                self.canvas.create_line(
                    x2, y1, x1, y2, fill=COLOR_X, width=8, capstyle=tk.ROUND, tags="marks"
                )
        elif symbol == "O":
            if animated:
                self._animate_o(x1, y1, x2, y2)
            else:
                self.canvas.create_oval(x1, y1, x2, y2, outline=COLOR_O, width=8, tags="marks")

    def _animate_x(self, x1: float, y1: float, x2: float, y2: float) -> None:
        """Animates drawing the first diagonal and then the second diagonal of X."""
        steps = 10
        delay = 15  # ms

        # Draw diagonal 1: (x1, y1) to (x2, y2)
        line1 = self.canvas.create_line(
            x1, y1, x1, y1, fill=COLOR_X, width=8, capstyle=tk.ROUND, tags="marks"
        )

        def draw_step1(step: int):
            if step <= steps:
                curr_x = x1 + (x2 - x1) * (step / steps)
                curr_y = y1 + (y2 - y1) * (step / steps)
                self.canvas.coords(line1, x1, y1, curr_x, curr_y)
                self.after(delay, lambda: draw_step1(step + 1))
            else:
                # Finished line 1, now draw diagonal 2: (x2, y1) to (x1, y2)
                line2 = self.canvas.create_line(
                    x2, y1, x2, y1, fill=COLOR_X, width=8, capstyle=tk.ROUND, tags="marks"
                )
                draw_step2(0, line2)

        def draw_step2(step: int, l2: int):
            if step <= steps:
                curr_x = x2 + (x1 - x2) * (step / steps)
                curr_y = y1 + (y2 - y1) * (step / steps)
                self.canvas.coords(l2, x2, y1, curr_x, curr_y)
                self.after(delay, lambda: draw_step2(step + 1, l2))

        draw_step1(0)

    def _animate_o(self, x1: float, y1: float, x2: float, y2: float) -> None:
        """Animates drawing the O mark as an expanding arc."""
        steps = 15
        delay = 15  # ms

        arc_id = self.canvas.create_arc(
            x1, y1, x2, y2,
            outline=COLOR_O, width=8, style=tk.ARC,
            start=0, extent=0, tags="marks"
        )

        def draw_step(step: int):
            if step <= steps:
                curr_extent = 359.9 * (step / steps)
                self.canvas.itemconfigure(arc_id, extent=curr_extent)
                self.after(delay, lambda: draw_step(step + 1))

        draw_step(0)

    def highlight_win(self, coords: List[Tuple[int, int]]) -> None:
        """Draws an animated line through the winning coordinates."""
        if not coords:
            return

        # Sort coordinates to draw line in order
        coords = sorted(coords)
        first_r, first_c = coords[0]
        last_r, last_c = coords[-1]

        # Calculate center pixel positions of cells
        x1 = first_c * self.cell_size + self.cell_size // 2
        y1 = first_r * self.cell_size + self.cell_size // 2
        x2 = last_c * self.cell_size + self.cell_size // 2
        y2 = last_r * self.cell_size + self.cell_size // 2

        steps = 15
        delay = 20

        # Draw winning line with glowing background
        glow_id = self.canvas.create_line(
            x1, y1, x1, y1, fill="#10b981", width=14,
            capstyle=tk.ROUND, stipple="gray50", tags="win_glow"
        )
        line_id = self.canvas.create_line(
            x1, y1, x1, y1, fill="#f8fafc", width=6, capstyle=tk.ROUND, tags="win_line"
        )

        def draw_step(step: int):
            if step <= steps:
                curr_x = x1 + (x2 - x1) * (step / steps)
                curr_y = y1 + (y2 - y1) * (step / steps)
                self.canvas.coords(glow_id, x1, y1, curr_x, curr_y)
                self.canvas.coords(line_id, x1, y1, curr_x, curr_y)
                self.after(delay, lambda: draw_step(step + 1))

        draw_step(0)

    def _on_click(self, event: tk.Event) -> None:
        """Converts click coordinates into grid row and column."""
        row = event.y // self.cell_size
        col = event.x // self.cell_size
        if 0 <= row < self.size and 0 <= col < self.size:
            self.on_cell_click(row, col)

    def clear(self) -> None:
        """Clears all marks and overlays from the canvas."""
        self.canvas.delete("marks")
        self.canvas.delete("win_line")
        self.canvas.delete("win_glow")
        self.draw_grid()
