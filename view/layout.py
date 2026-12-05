import pygame
from model.board import BOARD_SIZE

# dimensiunea ferestrei si a unei celule
WIDTH, HEIGHT = 820, 724
CELL = 52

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
THEME = pygame.Rect(510, 600, 266, 40)        #schimba tema vizuala (light / dark)
SOUND = pygame.Rect(510, 653, 266, 40)        # activeaza / dezactiveaza sunetul