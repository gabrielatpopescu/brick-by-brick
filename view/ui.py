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

	def handle_click(self, pos):
		# gestioneaza click-urile pe butoanele din ecranul de Game Over
		if self.game.status == GAME_OVER:
			if L.OVER_RESTART.collidepoint(pos):
				self.restart()
			elif L.OVER_MENU.collidepoint(pos):
				self.open_menu()
			return

		# gestioneaza butoanele globale (teme, sunet) si pe cele din meniu / joc
		if L.THEME.collidepoint(pos):
			self.renderer.next_theme()
		elif L.SOUND.collidepoint(pos) and self.sound.effects:
			self.sound.muted = not self.sound.muted
		elif self.game.status == MENU:
			if L.START.collidepoint(pos):
				self.restart()
		elif L.UNDO.collidepoint(pos):
			self.undo()
		elif L.HINT.collidepoint(pos):
			self.hint = self.game.get_hint()
		elif L.RESTART.collidepoint(pos):
			self.restart()
		elif L.MENU_BUTTON.collidepoint(pos):
			self.open_menu()
		else:
			# verifica daca s-a dat click pe unul dintre cele 3 sloturi cu piese
			for index, rect in enumerate(L.SLOTS):
				if rect.collidepoint(pos):
					self.start_drag(index, pos)
					break

	def handle_key(self, key):
		# F11 comuta intre fullscreen si modul fereastra
		if key == pygame.K_F11:
			self.fullscreen = not self.fullscreen
			if self.fullscreen:
				self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
			else:
				self.screen = pygame.display.set_mode(
					(L.WIDTH, L.HEIGHT), pygame.RESIZABLE | pygame.DOUBLEBUF
				)
		# escape anuleaza tragerea, revine la meniu sau inchide jocul din meniu
		elif key == pygame.K_ESCAPE:
			if self.drag_slot is not None:
				self.drag_slot = None
			elif self.game.status == MENU:
				self.running = False
			else:
				self.open_menu()
		# enter porneste jocul din meniu sau din ecranul de Game Over
		elif key == pygame.K_RETURN and self.game.status in (MENU, GAME_OVER):
			self.restart()
		# scurtaturi in timpul jocului: H(Hint), U (Undo), R (Restart)
		elif self.game.status == PLAYING and self.drag_slot is None:
			if key == pygame.K_h:
				self.hint = self.game.get_hint()
			elif key == pygame.K_u:
				self.undo()
			elif key == pygame.K_r:
				self.restart()

	def logical_mouse_pos(self, pos):
		# converteste coordonatele mouse-ului din fereastra scalata in coordonatele canvas-ului
		window_width, window_height = self.screen.get_size()
		scale = min(window_width / L.WIDTH, window_height / L.HEIGHT)
		offset_x = (window_width - L.WIDTH * scale) // 2
		offset_y = (window_height - L.HEIGHT * scale) // 2
		return (
			int((pos[0] - offset_x) / scale),
			int((pos[1] - offset_y) / scale),
		)

	def process_input(self):
		# proceseaza toate evenimentele Pygame (inchidere, taste, redimensionare, mouse)
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				self.running = False
			elif event.type == pygame.KEYDOWN:
				self.handle_key(event.key)
			elif event.type == pygame.WINDOWFOCUSLOST:
				self.drag_slot = None
			elif event.type == pygame.VIDEORESIZE:
				self.screen = pygame.display.set_mode(
					event.size, pygame.RESIZABLE | pygame.DOUBLEBUF
				)
			elif event.type == pygame.MOUSEMOTION:
				self.mouse_pos = self.logical_mouse_pos(event.pos)
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
				self.mouse_pos = self.logical_mouse_pos(event.pos)
				self.handle_click(self.mouse_pos)
			elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
				self.mouse_pos = self.logical_mouse_pos(event.pos)
				self.release_drag()

	def render(self):
		# deseneaza cadrul curent pe canvas-ul logic
		self.renderer.render(
			self.game, self.sound, self.drag_slot, self.grab_cell, self.mouse_pos,
			self.drop_target(), self.hint, self.flash_until,
		)

		# scaleaza canvas-ul pastrand raportul de aspect si il centreaza in fereastra
		window_width, window_height = self.screen.get_size()
		scale = min(window_width / L.WIDTH, window_height / L.HEIGHT)
		scaled_size = (round(L.WIDTH * scale), round(L.HEIGHT * scale))
		scaled = pygame.transform.smoothscale(self.canvas, scaled_size)
		offset_x = (window_width - scaled_size[0]) // 2
		offset_y = (window_height - scaled_size[1]) // 2
		self.screen.fill("#120c0a")
		self.screen.blit(scaled, (offset_x, offset_y))
		pygame.display.flip()
