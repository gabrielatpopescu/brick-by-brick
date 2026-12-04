from model.board import Board
from model.pieces import PieceFactory
from utils.storage import StorageManager

# states and constants
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
LINE_POINTS = 10
COMBO_POINTS = 5
THEME_UNLOCK_SCORES = {
    "Workshop": 0,
    "Winter": 100,
    "Halloween": 300,
}


def unlocked_theme_count(high_score):
    return sum(high_score >= score for score in THEME_UNLOCK_SCORES.values())


def next_theme_unlock(high_score):
    for theme_name, score in THEME_UNLOCK_SCORES.items():
        if score > 0 and high_score < score:
            return theme_name, score
    return None


class GameState:
    def __init__(self, storage=None, seed=None):
        # initialize with storage manager
        if storage is not None:
            self.storage = storage
        else:
            self.storage = StorageManager()
        self.high_score = self.storage.load_high_score()
        # create all pieces and spawn a new round
        self.factory = PieceFactory(seed)
        # restart the game state
        self.restart()
        # initial state
        self.status = MENU

    # new game
    def restart(self):
        # new board
        self.board = Board()
        # new round
        self.hand = self.factory.spawn_hand()
        # reset score and combo
        self.score = 0
        self.combo = 0
        self.lines_cleared = 0
        self.last_move = None
        self.save_failed = False
        # change state
        self.status = PLAYING

    # get the piece in the round at index
    def piece_at(self, index):
        # check if index is valid
        if 0 <= index < len(self.hand):
            return self.hand[index]
        return None

    # place the piece at index on the board at coordinates
    def place_piece(self, index, row, col):
        # check if game is in progress
        # check if the piece exists
        piece = self.piece_at(index)
        if self.status != PLAYING or piece is None:
            return False
        if not self.board.can_place(piece, row, col):
            return False

        # store the current state for undo
        self.last_move = (
            [line[:] for line in self.board.grid], self.hand[:],
            self.score, self.combo, self.lines_cleared, self.factory.random.getstate(),
        )

        # place the piece on the board and update the score
        # 1 point for each cell of the piece
        # more points for clearing lines and combos
        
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

        # check if the round is over
        if all(piece is None for piece in self.hand):
            self.hand = self.factory.spawn_hand()
        if not self.board.has_valid_moves(self.hand):
            self.finish()
        
        # successful placement
        return True

    # game over and score update
    def finish(self):
        self.status = GAME_OVER
        self.update_high_score(persist=True)

    def update_high_score(self, persist=False):
        previous_high_score = self.high_score
        self.high_score = max(self.high_score, self.score)
        # check if a new theme can be unlocked
        reached_theme_milestone = any(
            previous_high_score < score <= self.high_score
            for score in THEME_UNLOCK_SCORES.values()
        )
        if not persist and not reached_theme_milestone:
            return

        # persist the high score to storage
        try:
            self.high_score = self.storage.save_high_score(self.high_score)
            self.save_failed = False
        except OSError:
            self.save_failed = True

    # undo the last move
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

    # highlight the best move for the current round
    def get_hint(self):
        # only in plying state
        if self.status != PLAYING:
            return None

        best_move = None
        best_lines = -1
        for index, piece in enumerate(self.hand):
            if piece is None:
                continue
            # keeps the first move that clears the most lines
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
