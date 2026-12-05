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


if __name__ == "__main__":
    unittest.main()
