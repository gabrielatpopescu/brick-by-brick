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
