import pygame

from controller.commands import MenuCommand, PlacePieceCommand, RestartGameCommand, UndoCommand
from model.state import GAME_OVER, MENU, PLAYING
from view import layout as L
from view.renderer import BoardRenderer, FLASH_MS
from view.sound import Sound


class UserInterface:
	def __init__(self, game):
		# seteaza titlul ferestrei si creeaza fereastra redimensionabila + canvas-ul intern
		pygame.display.set_caption("Brick by Brick")
		self.screen = pygame.display.set_mode(
			(L.WIDTH, L.HEIGHT), pygame.RESIZABLE | pygame.DOUBLEBUF
		)
		self.canvas = pygame.Surface((L.WIDTH, L.HEIGHT)).convert()
		self.fullscreen = False

		# referinte catre starea jocului, renderer si sistemul de sunet
		self.game = game
		self.renderer = BoardRenderer(self.canvas)
		self.sound = Sound()
		self.running = True

		# starea curenta pentru drag & drop, pozitia mouse-ului, hint si efectul de flash
		self.drag_slot = None
		self.grab_cell = (0, 0)
		self.mouse_pos = (0, 0)
		self.hint = None
		self.flash_until = 0

	def reset_feedback(self):
		# reseteaza piesa trasa, hint-ul activ si animatia de flash
		self.drag_slot = None
		self.hint = None
		self.flash_until = 0

	def restart(self):
		# porneste un joc nou si curata feedback-ul vizual
		RestartGameCommand().execute(self.game)
		self.reset_feedback()

	def open_menu(self):
		# revine la meniul principal si curata feedback-ul vizual
		MenuCommand().execute(self.game)
		self.reset_feedback()

	def undo(self):
		# anuleaza ultima mutare daca exista una in istoric
		if UndoCommand().execute(self.game):
			self.reset_feedback()

	def start_drag(self, slot, pos):
		# verifica daca exista o piesa in slotul selectat
		piece = self.game.piece_at(slot)
		if piece is None:
			return

		# calculeaza celula din piesa pe care a dat click utilizatorul
		start_x, start_y = L.piece_origin(slot, piece)
		row = (pos[1] - start_y) // L.MINI_CELL
		col = (pos[0] - start_x) // L.MINI_CELL
		if (row, col) in piece.cells:
			self.drag_slot = slot
			self.grab_cell = (row, col)

	def drop_target(self):
		# returneaza randul si coloana de pe tabla unde ar cadea piesa trasa
		if not L.BOARD.collidepoint(self.mouse_pos):
			return None
		row = (self.mouse_pos[1] - L.BOARD.y) // L.CELL - self.grab_cell[0]
		col = (self.mouse_pos[0] - L.BOARD.x) // L.CELL - self.grab_cell[1]
		return row, col

	def release_drag(self):
		# elibereaza piesa si incearca sa o plaseze pe tabla la pozitia tinta
		if self.drag_slot is None:
			return
		slot = self.drag_slot
		self.drag_slot = None
		target = self.drop_target()
		if target is None or not PlacePieceCommand(slot, *target).execute(self.game):
			return

		# dupa plasare reusita, sterge hint-ul si porneste efectele vizuale/sonore
		self.hint = None
		if self.game.board.last_cleared:
			self.flash_until = pygame.time.get_ticks() + FLASH_MS
			self.sound.play("clear")
		else:
			self.flash_until = 0
			self.sound.play("place")

		# reda sunetul de final daca jocul a ajuns in Game Over
		if self.game.status == GAME_OVER:
			self.sound.play("end")