import unittest
import numpy as np
from core.board import Board


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.board = Board(size=3, win_streak=3)

    def test_initialization(self):
        self.assertEqual(self.board.size, 3)
        self.assertEqual(self.board.win_streak, 3)
        self.assertTrue(np.all(self.board.grid == 0))

    def test_invalid_initialization(self):
        with self.assertRaises(ValueError):
            Board(size=2)
        with self.assertRaises(ValueError):
            Board(size=3, win_streak=4)

    def test_valid_move(self):
        self.assertTrue(self.board.is_valid_move(0, 0))
        self.assertTrue(self.board.make_move(0, 0, 1))
        self.assertFalse(self.board.is_valid_move(0, 0))
        self.assertEqual(self.board.grid[0, 0], 1)

    def test_out_of_bounds_move(self):
        self.assertFalse(self.board.is_valid_move(-1, 0))
        self.assertFalse(self.board.is_valid_move(3, 3))
        with self.assertRaises(ValueError):
            self.board.make_move(0, 0, 3)

    def test_undo_move(self):
        self.board.make_move(1, 1, 2)
        self.assertEqual(self.board.grid[1, 1], 2)
        self.board.undo_move(1, 1)
        self.assertEqual(self.board.grid[1, 1], 0)

    def test_get_empty_cells(self):
        self.board.make_move(0, 0, 1)
        empty = self.board.get_empty_cells()
        self.assertEqual(len(empty), 8)
        self.assertNotIn((0, 0), empty)

    def test_is_full(self):
        self.assertFalse(self.board.is_full())
        # Fill board
        for r in range(3):
            for c in range(3):
                self.board.make_move(r, c, 1)
        self.assertTrue(self.board.is_full())

    def test_horizontal_winner(self):
        self.board.make_move(0, 0, 1)
        self.board.make_move(0, 1, 1)
        self.board.make_move(0, 2, 1)
        winner, coords = self.board.check_winner()
        self.assertEqual(winner, 1)
        self.assertEqual(coords, [(0, 0), (0, 1), (0, 2)])

    def test_vertical_winner(self):
        self.board.make_move(0, 1, 2)
        self.board.make_move(1, 1, 2)
        self.board.make_move(2, 1, 2)
        winner, coords = self.board.check_winner()
        self.assertEqual(winner, 2)
        self.assertEqual(coords, [(0, 1), (1, 1), (2, 1)])

    def test_diagonal_winner_main(self):
        self.board.make_move(0, 0, 1)
        self.board.make_move(1, 1, 1)
        self.board.make_move(2, 2, 1)
        winner, coords = self.board.check_winner()
        self.assertEqual(winner, 1)
        self.assertEqual(coords, [(0, 0), (1, 1), (2, 2)])

    def test_diagonal_winner_anti(self):
        self.board.make_move(0, 2, 2)
        self.board.make_move(1, 1, 2)
        self.board.make_move(2, 0, 2)
        winner, coords = self.board.check_winner()
        self.assertEqual(winner, 2)
        self.assertEqual(coords, [(0, 2), (1, 1), (2, 0)])

    def test_dynamic_board_win(self):
        board_5 = Board(size=5, win_streak=4)
        # 4 in a row vertically starting at 1,1
        for r in range(1, 5):
            board_5.make_move(r, 1, 1)
        winner, coords = board_5.check_winner()
        self.assertEqual(winner, 1)
        self.assertEqual(coords, [(1, 1), (2, 1), (3, 1), (4, 1)])


if __name__ == '__main__':
    unittest.main()
