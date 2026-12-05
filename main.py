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

	pygame.display.flip()

pygame.quit()