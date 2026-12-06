import pygame

from model.board import BOARD_SIZE
from model.state import GAME_OVER, MENU
from view import layout as L
from view.theme import THEMES

# durata efectului vizual de flash la stergerea liniilor
FLASH_MS = 300

# configuratie fixa de caramizi afisata decorativ pe tabla din meniul principal
MENU_CELLS = (
	(1, 1, 2), (1, 2, 2), (2, 1, 2), (2, 2, 2),
	(1, 5, 3), (2, 5, 3), (3, 5, 3), (3, 6, 3),
	(4, 0, 5), (4, 1, 5), (4, 2, 5), (5, 1, 5),
	(5, 4, 1), (5, 5, 1), (6, 4, 1), (6, 5, 1),
	(7, 1, 4), (7, 2, 4), (7, 3, 4),
)

# current theme is 0
class BoardRenderer:
	def __init__(self, screen):
		# Initializeaza suprafata de desenare, tema implicita (index 0) si fonturile
		self.screen = screen
		self.theme_index = 0
		self.font_sizes = {"small": 15, "body": 18, "heading": 26, "title": 40}
		self.fonts = {
			"small": pygame.font.SysFont("consolas,couriernew,monospace", 15, bold=True),
			"body": pygame.font.SysFont("consolas,couriernew,monospace", 18, bold=True),
			"heading": pygame.font.SysFont("consolas,couriernew,monospace", 26, bold=True),
			"title": pygame.font.SysFont("consolas,couriernew,monospace", 40, bold=True),
		}

	@property
	def theme(self):
		# returneaza dictionarul de culori pentru tema activa
		return THEMES[self.theme_index]

	def next_theme(self):
		# trece ciclic la urmatoarea tema disponibila
		self.theme_index = (self.theme_index + 1) % len(THEMES)

	def text(self, label, x, y, font="body", color="text", centered=False, shadow=False, max_width=None):
		# selectează fontul cerut
		text_font = self.fonts[font]

		# daca exista o latime maxima, micsoreaza treptat fontul pana incape textul
		if max_width is not None:
			size = self.font_sizes[font]
			while size > 10 and text_font.render(str(label), False, self.theme[color]).get_width() > max_width:
				size -= 1
				text_font = pygame.font.SysFont("consolas,couriernew,monospace", size, bold=True)

		# deseneaza mai intai umbra textului, deplasata cu 2 pixeli dreapta jos
		if shadow:
			shade = text_font.render(str(label), False, self.theme["outline"])
			srect = shade.get_rect(center=(x + 2, y + 2)) if centered else shade.get_rect(topleft=(x + 2, y + 2))
			self.screen.blit(shade, srect)

		image = text_font.render(str(label), False, self.theme[color])
		rect = image.get_rect(center=(x, y)) if centered else image.get_rect(topleft=(x, y))
		self.screen.blit(image, rect)

	def draw_background(self):
		# deseneaza fundalul cu model tip tabla de sah
		self.screen.fill(self.theme["background"])
		step = 24
		for y in range(0, L.HEIGHT, step):
			for x in range(0, L.WIDTH, step):
				if ((x // step) + (y // step)) % 2 == 0:
					pygame.draw.rect(self.screen, self.theme["bg_tile"], (x, y, step, step))

	def panel(self, rect, fill="panel", rivets=False):
		# deseneaza un panou cu umbra, contur, lumina pe margini si optional nituri in colturi
		pygame.draw.rect(self.screen, self.theme["outline"], rect.move(4, 4))
		pygame.draw.rect(self.screen, self.theme[fill], rect)
		pygame.draw.rect(self.screen, self.theme["panel_hi"], (rect.x + 2, rect.y + 2, rect.w - 4, 2))
		pygame.draw.rect(self.screen, self.theme["panel_hi"], (rect.x + 2, rect.y + 2, 2, rect.h - 4))
		pygame.draw.rect(self.screen, self.theme["border"], rect.inflate(-4, -4), 2)
		pygame.draw.rect(self.screen, self.theme["outline"], rect, 2)
		if rivets:
			for rx, ry in (
				(rect.x + 6, rect.y + 6), (rect.right - 9, rect.y + 6),
				(rect.x + 6, rect.bottom - 9), (rect.right - 9, rect.bottom - 9),
			):
				pygame.draw.rect(self.screen, self.theme["border"], (rx, ry, 3, 3))

	def button(self, rect, title, primary=False, enabled=True):
		# deseneaza un buton cu efect de hover si stare activa/dezactiva
		hovered = enabled and rect.collidepoint(pygame.mouse.get_pos())
		fill = "accent" if primary else ("panel_hi" if hovered else "panel")
		color = "ink" if primary else ("text" if enabled else "muted")
		draw_rect = rect.move(0, -1) if hovered else rect

		pygame.draw.rect(self.screen, self.theme["outline"], draw_rect.move(3, 3))
		pygame.draw.rect(self.screen, self.theme[fill], draw_rect)
		pygame.draw.rect(self.screen, self.theme["outline"], draw_rect, 2)
		if primary:
			pygame.draw.rect(self.screen, "#fff6de", (draw_rect.x + 2, draw_rect.y + 2, draw_rect.w - 4, 2))
		elif enabled:
			pygame.draw.rect(self.screen, self.theme["panel_hi"], (draw_rect.x + 2, draw_rect.y + 2, draw_rect.w - 4, 2))
		self.text(title, *draw_rect.center, "body", color, centered=True)

	def brick(self, rect, color_id):
		# deseneaza o singura caramida cu efect 3D (margini liminate/umbrite si reflexie)
		color = pygame.Color(self.theme["blocks"][color_id - 1])
		tile = rect.inflate(-4, -4)
		shadow = color.lerp(pygame.Color("#171019"), 0.34)
		light = color.lerp(pygame.Color("#fff1d5"), 0.32)
		bevel = max(2, tile.width // 8)

		# corpul caramizii
		pygame.draw.rect(self.screen, color, tile)
		pygame.draw.rect(self.screen, light, (tile.x + 2, tile.y + 2, tile.w - 4, bevel))
		pygame.draw.rect(self.screen, light, (tile.x + 2, tile.y + 2, bevel, tile.h - 4))
		pygame.draw.rect(self.screen, shadow, (tile.x + 2, tile.bottom - 2 - bevel, tile.w - 4, bevel))
		pygame.draw.rect(self.screen, shadow, (tile.right - 2 - bevel, tile.y + 2, bevel, tile.h - 4))
		pygame.draw.rect(self.screen, self.theme["outline"], tile, 2)

		if tile.width >= 18:
			glint = max(2, tile.width // 10)
			pygame.draw.rect(self.screen, "#fff7e8", (tile.x + bevel + 3, tile.y + bevel + 3, glint, glint))

	def draw_grid(self, board=None):
		# deseneaza grila tablei de joc si caramizile plasate (sau decorul din meniu)
		self.panel(L.BOARD.inflate(18, 18), "well", rivets=True)
		for row in range(BOARD_SIZE):
			for col in range(BOARD_SIZE):
				rect = L.cell_rect(row, col)
				slot = rect.inflate(-4, -4)
				# deseneaza fundalul celulei goale cu umbra interioara (efect adancit)
				pygame.draw.rect(self.screen, self.theme["cell"], slot)
				pygame.draw.rect(self.screen, self.theme["cell_dark"], (slot.x, slot.y, slot.w, 3))
				pygame.draw.rect(self.screen, self.theme["cell_dark"], (slot.x, slot.y, 3, slot.h))
				pygame.draw.rect(self.screen, self.theme["outline"], slot, 1)
				if board is not None and board.grid[row][col]:
					self.brick(rect, board.grid[row][col])

		if board is None:
			for row, col, color in MENU_CELLS:
				self.brick(L.cell_rect(row, col), color)

	def draw_hand(self, hand, drag_slot, hint):
		# deseneaza cele 3 sloturi cu pisele disponibile ale jucatorului
		for index, slot in enumerate(L.SLOTS):
			self.panel(slot, "well")
			if hint is not None and index == hint[0]:
				pygame.draw.rect(self.screen, self.theme["accent"], slot.inflate(-4, -4), 2)

			piece = hand[index]
			# sari peste sloturile goale sau piesa care este trasa in acest moment
			if piece is None or index == drag_slot:
				continue
			# calculeaza originea piesei centrata in slot si deseneaza fiecare celula
			x, y = L.piece_origin(index, piece)
			for row, col in piece.cells:
				rect = pygame.Rect(x + col * L.MINI_CELL, y + row * L.MINI_CELL,
								L.MINI_CELL, L.MINI_CELL)
				self.brick(rect, piece.color)

	def draw_ghost_preview(self, board, piece, row, col, is_hint=False):
		# verifica daca piesa incape la pozitia tinta si alege culoarea previzualizarii
		fits = board.can_place(piece, row, col)
		color = self.theme["accent"] if is_hint else self.theme["blocks"][piece.color - 1]
		# daca nu incape, afiseaza previzualizarea cu rosu
		if not fits:
			color = "#f26a60"
		tile = pygame.Surface((L.CELL - 4, L.CELL - 4), pygame.SRCALPHA)
		pygame.draw.rect(tile, (*pygame.Color(color)[:3], 125), tile.get_rect())
		pygame.draw.rect(tile, color, tile.get_rect(), 2)

		# deseneaza previzualizarea pentru fiecare celula a piesei aflata in limitele tablei
		for dr, dc in piece.cells:
			target_row, target_col = row + dr, col + dc
			if 0 <= target_row < BOARD_SIZE and 0 <= target_col < BOARD_SIZE:
				rect = L.cell_rect(target_row, target_col).inflate(-4, -4)
				self.screen.blit(tile, rect)

	def draw_dragged_piece(self, piece, pos, grab_cell):
		# cand piesa este in afara tablei, o deseneaza la dimensiune mica, atasata de cursor
		row, col = grab_cell
		x = pos[0] - col * L.MINI_CELL - L.MINI_CELL // 2
		y = pos[1] - row * L.MINI_CELL - L.MINI_CELL // 2
		for dr, dc in piece.cells:
			rect = pygame.Rect(x + dc * L.MINI_CELL, y + dr * L.MINI_CELL,
							L.MINI_CELL, L.MINI_CELL)
			self.brick(rect, piece.color)

	def draw_clear_flash(self, cells, remaining):
		# deseneaza efectul luminos care dispare treptat pe liniile/ coloanele tocmai sterse
		if not cells or remaining <= 0:
			return
		alpha = int(190 * remaining / FLASH_MS)
		tile = pygame.Surface((L.CELL - 6, L.CELL - 6), pygame.SRCALPHA)
		tile.fill((*pygame.Color(self.theme["accent"])[:3], alpha))
		for row, col in cells:
			self.screen.blit(tile, L.cell_rect(row, col).inflate(-6, -6))

	def draw_hud(self, game):
		# deseneaza panoul cu statistici: scor curent, cel mai bun scor, linii sterse si combo
		self.panel(pygame.Rect(494, 140, 298, 188), rivets=True)
		self.text("Score", 514, 157, "small", "muted")
		self.text(game.score, 514, 182, "title", shadow=True, max_width=120)
		self.text("Highest score", 653, 157, "small", "muted")
		self.text(max(game.high_score, game.score), 653, 188, "heading", "accent", shadow=True, max_width=120)

		# linile de separare intre scoruri si statisticile de linii/combo
		pygame.draw.line(self.screen, self.theme["border"], (514, 246), (772, 246), 2)
		self.text("Lines", 514, 261, "small", "muted")
		self.text(game.lines_cleared, 514, 286, "body")
		self.text("Combo", 653, 261, "small", "muted")
		self.text(f"x{game.combo}" if game.combo else "–", 653, 286, "body")

	def draw_menu(self, game):
		# deseneaza tabla decorativa si panoul din dreapta al meniului
		self.draw_grid()
		panel = pygame.Rect(494, 140, 298, 432)
		self.panel(panel, rivets=True)
		center_x = panel.centerx
		# titlul, instructiunile scurte, butonul Play si cel mai bun scor salvat
		self.text("Block puzzle", center_x, 168, "heading", shadow=True, centered=True, max_width=260)
		self.text("Drag pieces onto the board.", center_x, 218, centered=True, max_width=260)
		self.text("Fill rows or columns", center_x, 246, centered=True, max_width=260)
		self.text("to clear them.", center_x, 274, centered=True, max_width=260)
		self.button(L.START, "Play", primary=True)
		self.text(f"Highest score: {game.high_score}", center_x, 425, "heading", "accent", shadow=True, centered=True, max_width=260)

	def draw_game_over(self, game):
		shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
		shade.fill((16, 12, 19, 182))
		self.screen.blit(shade, (0, 0))
		# deseneaza fereastra de Game Over cu scorul final si butoane
		self.panel(L.MODAL, rivets=True)
		self.text("Game Over", L.MODAL.centerx, 274, "heading", centered=True, shadow=True)
		self.text("No pieces left to place.", L.MODAL.centerx, 315,
				"body", "muted", centered=True)
		self.text(f"Score: {game.score}    Best: {max(game.high_score, game.score)}",
				L.MODAL.centerx, 365, "heading", "accent", centered=True, shadow=True, max_width=410)
		if game.save_failed:
			self.text("Score not saved.", L.MODAL.centerx, 402,
					"small", "muted", centered=True)
		self.button(L.OVER_RESTART, "Play again", primary=True)
		self.button(L.OVER_MENU, "Menu")

	def render(self, game, sound, drag_slot, grab_cell, mouse_pos, target, hint, flash_until):
		# deseneaza fundalul si titlul jocului
		self.draw_background()
		self.text("Brick by Brick", 36, 26, "title", shadow=True)

		if game.status == MENU:
			# afiseaza ecranul de meniu principal
			self.draw_menu(game)
		else:
			# afiseaza ecranul de joc
			self.text("Drag a piece from the rack onto the board.", 40, 104, "body", "muted")
			self.draw_grid(game.board)
			remaining = flash_until - pygame.time.get_ticks()
			self.draw_clear_flash(game.board.last_cleared, remaining)
			self.draw_hand(game.hand, drag_slot, hint)
			self.draw_hud(game)
			self.button(L.UNDO, "Undo", enabled=game.last_move is not None)
			self.button(L.HINT, "Hint")
			self.button(L.RESTART, "Restart")
			self.button(L.MENU_BUTTON, "Menu")

			# daca utilizatorul trage o piesa, o deseneaza langa mouse sau ca preview pe tabla
			if drag_slot is not None:
				piece = game.piece_at(drag_slot)
				if target is None:
					self.draw_dragged_piece(piece, mouse_pos, grab_cell)
				else:
					self.draw_ghost_preview(game.board, piece, *target)
			# daca nu se targe nimic dar exista un hint activ, il afiseaza pe tabla
			elif hint is not None:
				index, row, col = hint
				self.draw_ghost_preview(game.board, game.hand[index], row, col, is_hint=True)

		# butoanele globale (tema si sunet), vizibile in toate ecranele
		self.button(L.THEME, f"Theme: {self.theme['name']}")
		if sound.effects:
			self.button(L.SOUND, "Sound off" if sound.muted else "Sound on")
		else:
			self.button(L.SOUND, "Sound unavailable", enabled=False)
		# daca jocul s a incheiat, deseneaza fereastra de Game Over peste ecranul curent
		if game.status == GAME_OVER:
			self.draw_game_over(game)
