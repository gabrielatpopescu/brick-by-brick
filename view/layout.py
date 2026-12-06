import pygame
from model.board import BOARD_SIZE

# dimensiunea ferestrei si a unei celule
WIDTH, HEIGHT = 820, 724
CELL = 52
MINI_CELL = 18

# dreptunghiul tablei 8 x 8: pozitia(x = 40, y = 148) si marimea (8 * 52 = 416 x 416)
BOARD = pygame.Rect(40, 148, CELL * BOARD_SIZE, CELL * BOARD_SIZE)

# cele 3 sloturi de sub tabla unde apar piesele disponibile in runda curenta
SLOTS = [pygame.Rect(40 + index * 142, 597, 132, 104) for index in range(3)]

# butoanele din panoul lateral
START = pygame.Rect(510, 347, 266, 49)        # porneste jocul
UNDO = pygame.Rect(510, 370, 126, 40)         # anuleaza ultima mutare
HINT = pygame.Rect(650, 370, 126, 40)         # afiseaza un indiciu pentru mutare valida
RESTART = pygame.Rect(510, 425, 126, 40)      # reincarca jocul curent
MENU_BUTTON = pygame.Rect(650, 425, 126, 40)  # revine la meniul principal
THEME = pygame.Rect(510, 600, 266, 40)        #schimba tema vizuala (Workshop / Winter / Halloween)
SOUND = pygame.Rect(510, 653, 266, 40)        # activeaza / dezactiveaza sunetul

MODAL = pygame.Rect(185, 230, 450, 268)       # chenarul central care apare la finalul jocului
OVER_RESTART = pygame.Rect(220, 430, 178, 43) # butonul de Restart din fereastra de Game Over
OVER_MENU = pygame.Rect(422, 430, 178, 43)    # butonul de Meniu din fereastra de Game Over

# transforma coordonatele logice de pe tabla (rand, coloana) intr-un dreptunghi pygame.Rect cu pozitia exacta in pixeli pe ecran
def cell_rect(row, col):
	return pygame.Rect(BOARD.x + col * CELL, BOARD.y + row * CELL, CELL, CELL)


# calculeaza coordonatele (x, y) din coltul stanga-sus al unei piese, astfel incat aceasta sa fie centrata perfect in interiorul slotului ei
def piece_origin(slot, piece):
	rect = SLOTS[slot]
	x = rect.centerx - piece.width * MINI_CELL // 2
	y = rect.centery - piece.height * MINI_CELL // 2
	return x, y