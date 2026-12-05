import pygame
from view import layout

pygame.init()
screen = pygame.display.set_mode((layout.WIDTH, layout.HEIGHT))
pygame.display.set_caption("Brick by Brick")

running = True
while running:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False

	screen.fill((25, 25, 30))

	pygame.draw.rect(screen, (80, 200, 120), layout.BOARD, 2)

	for slot in layout.SLOTS:
		pygame.draw.rect(screen, (90, 160, 255), slot, 2)

	for btn in (
		layout.START,
		layout.UNDO,
		layout.HINT,
		layout.RESTART,
		layout.MENU_BUTTON,
		layout.THEME,
		layout.SOUND,
	):
		pygame.draw.rect(screen, (255, 190, 80), btn, 2)

	pygame.draw.rect(screen, (235, 90, 90), layout.MODAL, 2)
	pygame.draw.rect(screen, (235, 90, 90), layout.OVER_RESTART, 2)
	pygame.draw.rect(screen, (235, 90, 90), layout.OVER_MENU, 2)

	pygame.display.flip()

pygame.quit()