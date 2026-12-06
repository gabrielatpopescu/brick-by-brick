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