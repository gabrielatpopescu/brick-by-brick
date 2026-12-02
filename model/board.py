# board will be 8 x 8
BOARD_SIZE = 8
EMPTY = 0


class Board:
    # initialize the board
    def __init__(self):
        # create array of empty cells
        self.grid = [[EMPTY] * BOARD_SIZE for i in range(BOARD_SIZE)]
        # store last cleared cells
        self.last_cleared = set()

    # check valid position for the piece
    def can_place(self, piece, row, col):
        if row < 0 or col < 0:
            return False
        if row + piece.height > BOARD_SIZE or col + piece.width > BOARD_SIZE:
            return False
        for offset_row, offset_col in piece.cells:
            if self.grid[row + offset_row][col + offset_col] != EMPTY:
                return False
        return True

    # place the piece on the board
    def place_piece(self, piece, row, col):
        if not self.can_place(piece, row, col):
            raise ValueError("The piece does not fit at this position.")
        for offset_row, offset_col in piece.cells:
            self.grid[row + offset_row][col + offset_col] = piece.color
        return self.clear_full_lines()

    