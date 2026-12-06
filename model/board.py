# tabla va avea 8 x 8 celule
BOARD_SIZE = 8
EMPTY = 0


class Board:
    # initializeaza tabla
    def __init__(self):
        # creeaza o matrice cu celule goale
        self.grid = [[EMPTY] * BOARD_SIZE for i in range(BOARD_SIZE)]
        # memoreaza celulele sterse ultima data
        self.last_cleared = set()

    # verifica daca piesa poate fi plasata la pozitia data
    def can_place(self, piece, row, col):
        if row < 0 or col < 0:
            return False
        if row + piece.height > BOARD_SIZE or col + piece.width > BOARD_SIZE:
            return False
        for offset_row, offset_col in piece.cells:
            if self.grid[row + offset_row][col + offset_col] != EMPTY:
                return False
        return True

    # plaseaza piesa pe tabla
    def place_piece(self, piece, row, col):
        if not self.can_place(piece, row, col):
            raise ValueError("The piece does not fit at this position.")
        for offset_row, offset_col in piece.cells:
            self.grid[row + offset_row][col + offset_col] = piece.color
        return self.clear_full_lines()

    # verifica liniile complete si returneaza coordonatele lor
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

    # sterge liniile complete de pe tabla
    def clear_full_lines(self):
        # identifica randurile si coloanele complete inainte de stergere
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

    # gaseste toate pozitiile valide pentru piesa
    def valid_positions(self, piece):
        for row in range(BOARD_SIZE - piece.height + 1):
            for col in range(BOARD_SIZE - piece.width + 1):
                if self.can_place(piece, row, col):
                    # nu returneaza o lista
                    # furnizeaza pozitiile valide pe rand
                    yield row, col

    # verifica daca mai exista mutari valide in runda curenta
    def has_valid_moves(self, hand):
        for piece in hand:
            if piece is not None and next(self.valid_positions(piece), None) is not None:
                return True
        return False
