import pygame
from model.board import BOARD_SIZE

# dimensiunea ferestrei si a unei celule
WIDTH, HEIGHT = 820, 724
CELL = 52

# dreptunghiul tablei 8 x 8: pozitia(x = 40, y = 148) si marimea (8 * 52 = 416 x 416)
BOARD = pygame.Rect(40, 148, CELL * BOARD_SIZE, CELL * BOARD_SIZE)