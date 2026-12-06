from abc import ABC, abstractmethod

from model.state import MENU

# abstract class for commands
class Command(ABC):
    @abstractmethod
    def execute(self, game_state):
        pass

# command to place a piece on the board
class PlacePieceCommand(Command):
    def __init__(self, piece_index, row, col):
        self.piece_index = piece_index
        self.row = row
        self.col = col

    def execute(self, game_state):
        return game_state.place_piece(self.piece_index, self.row, self.col)
