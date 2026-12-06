from model.board import Board
from model.pieces import PieceFactory
from utils.storage import StorageManager

# stari si constante
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
LINE_POINTS = 10
COMBO_POINTS = 5

class GameState:
    def __init__(self, storage=None, seed=None):
        # initializeaza stocarea si incarca scorul maxim
        if storage is not None:
            self.storage = storage
        else:
            self.storage = StorageManager()
        self.high_score = self.storage.load_high_score()
        # creeaza toate piesele si porneste o runda noua
        self.factory = PieceFactory(seed)
        # reseteaza starea jocului
        self.restart()
        # starea initiala
        self.status = MENU

    # joc nou
    def restart(self):
        # tabla noua
        self.board = Board()
        # runda noua
        self.hand = self.factory.spawn_hand()
        # reseteaza scorul si combo
        self.score = 0
        self.combo = 0
        self.lines_cleared = 0
        self.last_move = None
        self.save_failed = False
        # schimba starea
        self.status = PLAYING

    # returneaza piesa de la indexul dat din runda curenta
    def piece_at(self, index):
        # verifica daca indexul e valid
        if 0 <= index < len(self.hand):
            return self.hand[index]
        return None

    # plaseaza piesa de la indexul dat pe tabla la coordonate
    def place_piece(self, index, row, col):
        # verifica daca jocul e in desfasurare
        # verifica daca piesa exista
        piece = self.piece_at(index)
        if self.status != PLAYING or piece is None:
            return False
        if not self.board.can_place(piece, row, col):
            return False

        # salveaza starea curenta pt anularea mutarii
        self.last_move = (
            [line[:] for line in self.board.grid], self.hand[:],
            self.score, self.combo, self.lines_cleared, self.factory.random.getstate(),
        )

        # plaseaza piesa pe tabla si actualizeaza scorul
        # 1 punct pt fiecare celula a piesei
        # puncte extra pt stergerea liniilor si combo-uri
        
        lines = self.board.place_piece(piece, row, col)
        self.hand[index] = None
        self.score = self.score +len(piece.cells)
        self.lines_cleared = self.lines_cleared + lines
        if lines:
            self.combo += 1
            self.score += LINE_POINTS * lines * lines
            self.score += COMBO_POINTS * lines * (self.combo - 1)
        else:
            self.combo = 0

        self.update_high_score()

        # verifica daca runda s a incheiat
        if all(piece is None for piece in self.hand):
            self.hand = self.factory.spawn_hand()
        if not self.board.has_valid_moves(self.hand):
            self.finish()
        
        # plasare reusita
        return True

    # incheie jocul si actualizeaza scorul
    def finish(self):
        self.status = GAME_OVER
        self.update_high_score(persist=True)

    def update_high_score(self, persist=False):
        previous_high_score = self.high_score
        self.high_score = max(self.high_score, self.score)
        if not persist:
            return
        # salveaza scorul maxim in stocare
        try:
            self.high_score = self.storage.save_high_score(self.high_score)
            self.save_failed = False
        except OSError:
            self.save_failed = True

    # anuleaza ultima mutare
    def undo(self):
        if self.status != PLAYING or self.last_move is None:
            return False
        grid, hand, score, combo, lines, random_state = self.last_move
        self.board.grid = grid
        self.board.last_cleared.clear()
        self.hand = hand
        self.score = score
        self.combo = combo
        self.lines_cleared = lines
        self.factory.random.setstate(random_state)
        self.last_move = None
        return True

    # arata cea mai buna mutare din runda curenta
    def get_hint(self):
        # functioneaza doar in timpul jocului
        if self.status != PLAYING:
            return None

        best_move = None
        best_lines = -1
        for index, piece in enumerate(self.hand):
            if piece is None:
                continue
            # pastreaza prima mutare care sterge cele mai multe linii
            for row, col in self.board.valid_positions(piece):
                cells = set()
                for dr, dc in piece.cells:
                    cell_row = row + dr
                    cell_col = col + dc
                    cells.add((cell_row, cell_col)) 

                rows, cols = self.board.full_lines(cells)
                lines = len(rows) + len(cols)
                if lines > best_lines:
                    best_lines = lines
                    best_move = index, row, col
        return best_move
