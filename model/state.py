from model.board import Board
from model.pieces import PieceFactory
from utils.storage import StorageManager

# states and constants
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
LINE_POINTS = 10
COMBO_POINTS = 5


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
        if self.score > self.high_score:
            try:
                self.high_score = self.storage.save_high_score(self.score)
            except OSError:
                self.save_failed = True
