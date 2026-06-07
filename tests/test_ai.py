import unittest
from core.board import Board
from ai.random_ai import RandomAI
from ai.minimax_ai import MinimaxAI


class TestAI(unittest.TestCase):
    def setUp(self):
        self.board = Board(size=3, win_streak=3)

    def test_random_ai_move(self):
        ai = RandomAI("RandomBot", "O", 2)
        move = ai.get_move(self.board)
        self.assertIsNotNone(move)
        r, c = move
        self.assertTrue(self.board.is_valid_move(r, c))

    def test_minimax_immediate_win(self):
        ai = MinimaxAI("MinimaxBot", "X", 1, difficulty="difficult")
        # Set up a board where player 1 has an immediate win on row 0
        self.board.make_move(0, 0, 1)
        self.board.make_move(0, 1, 1)
        self.board.make_move(1, 0, 2)
        self.board.make_move(1, 1, 2)

        move = ai.get_move(self.board)
        self.assertEqual(move, (0, 2))  # Should complete the line

    def test_minimax_block_opponent(self):
        ai = MinimaxAI("MinimaxBot", "O", 2, difficulty="difficult")
        # Set up a board where opponent (player 1) is about to win on col 1
        self.board.make_move(0, 1, 1)
        self.board.make_move(1, 1, 1)
        self.board.make_move(0, 0, 2)

        move = ai.get_move(self.board)
        self.assertEqual(move, (2, 1))  # Should block the win

    def test_minimax_vs_minimax_draw(self):
        p1 = MinimaxAI("P1", "X", 1, difficulty="difficult")
        p2 = MinimaxAI("P2", "O", 2, difficulty="difficult")

        # Play out a full game between two perfect AI agents
        current_ai = p1
        while not self.board.is_full():
            winner, _ = self.board.check_winner()
            if winner is not None:
                break
            move = current_ai.get_move(self.board)
            self.assertIsNotNone(move)
            self.board.make_move(move[0], move[1], current_ai.player_val)
            current_ai = p2 if current_ai == p1 else p1

        winner, _ = self.board.check_winner()
        self.assertIsNone(winner)  # Perfect play on 3x3 always results in a draw


if __name__ == '__main__':
    unittest.main()
