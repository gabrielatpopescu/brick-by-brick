import unittest

from model.board import BOARD_SIZE, Board
from model.pieces import Piece


DOT = Piece("dot", ((1,),), 1)
PAIR = Piece("pair", ((1, 1),), 2)


class BoardTests(unittest.TestCase):
    def test_bounds_and_overlap(self):
        # pornim de la o tabla goala
        board = Board()
        self.assertFalse(board.can_place(PAIR, -1, 0))
        self.assertFalse(board.can_place(PAIR, 0, -1))
        self.assertFalse(board.can_place(PAIR, 0, BOARD_SIZE - 1))
        self.assertFalse(board.can_place(DOT, BOARD_SIZE, 0))
        self.assertTrue(board.can_place(PAIR, BOARD_SIZE - 1, BOARD_SIZE - 2))
        # ocupam o celula ca sa verificam suprapunerea
        board.place_piece(DOT, 0, 1)
        self.assertFalse(board.can_place(PAIR, 0, 0))
    def test_full_row_and_column_clear_together(self):
        board = Board()
        # completam primul rand si prima coloana, fara colt
        for index in range(1, BOARD_SIZE):
            board.grid[index][0] = 2
            board.grid[0][index] = 2
        board.grid[1][1] = 3

        self.assertEqual(board.place_piece(DOT, 0, 0), 2)
        self.assertEqual(len(board.last_cleared), 15)
        self.assertEqual(sum(map(sum, board.grid)), 3)
        self.assertEqual(board.grid[1][1], 3)

    def test_game_over_search_uses_only_remaining_pieces(self):
        board = Board()
        # exista goluri, dar niciunul nu e langa altul
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                board.grid[row][col] = (row + col) % 2
        # piesele deja folosite (None) sunt ignorate
        self.assertFalse(board.has_valid_moves([None, PAIR, None]))
        self.assertTrue(board.has_valid_moves([None, PAIR, DOT]))


if __name__ == "__main__":
    unittest.main()
