import pygame

from model.state import GameState
from view.ui import UserInterface

# numarul maxim de cadre pe secunda
FPS = 60

def main():
    # initializeaza modulele Pygame pentru afisaj si fonturi
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.display.init()
    pygame.font.init()
    try:
        # creeaza interfata grafica legata la starea jocului si ceasul
        ui = UserInterface(GameState())
        clock = pygame.time.Clock()
        while ui.running:
            # proceseaza evenimentele de la tastatura, mouse si fereastra
            ui.process_input()
            # redeseneaza cadrul curent pe ecran
            ui.render()
            # mentine ritmul constant la 60 FPS
            clock.tick(FPS)
    finally:
        pygame.quit()

# porneste jocul doar daca fisierul este rulat direct
if __name__ == "__main__":
    main()
