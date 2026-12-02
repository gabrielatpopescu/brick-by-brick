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

    # check for full lines and return their coordinates
    def full_lines(self, extra_cells=()):
        rows = []
        cols = []
        for row in range(BOARD_SIZE):
            if all(self.grid[row][col] or (row, col) in extra_cells
                   for col in range(BOARD_SIZE)):
                rows.append(row)
        for col in range(BOARD_SIZE):
            if all(self.grid[row][col] or (row, col) in extra_cells
                   for row in range(BOARD_SIZE)):
                cols.append(col)
        return rows, cols

    # clear full lines from the board
    def clear_full_lines(self):
        # Find both sets of lines before clearing, including any intersections.
        rows, cols = self.full_lines()
        self.last_cleared = set()
        for row in rows:
            for col in range(BOARD_SIZE):
                self.last_cleared.add((row, col))
        for col in cols:
            for row in range(BOARD_SIZE):
                self.last_cleared.add((row, col))

        for row, col in self.last_cleared:
            self.grid[row][col] = EMPTY
        return len(rows) + len(cols)

    # find all valid positions for a piece
    def valid_positions(self, piece):
        for row in range(BOARD_SIZE - piece.height + 1):
            for col in range(BOARD_SIZE - piece.width + 1):
                if self.can_place(piece, row, col):
                    # does not return a list
                    # yields the valid positions one by one
                    yield row, col

    # check if there are any valid moves left for current round
    def has_valid_moves(self, hand):
        for piece in hand:
            if piece is not None and next(self.valid_positions(piece), None) is not None:
                return True
        return False