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

# command to restart the game
class RestartGameCommand(Command):
    def execute(self, game_state):
        game_state.restart()

# command to return to the menu
class MenuCommand(Command):
    def execute(self, game_state):
        game_state.status = MENU

# command to undo the last move
class UndoCommand(Command):
    def execute(self, game_state):
        return game_state.undo()
