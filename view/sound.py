from array import array
from math import pi, sin

import pygame

# frecventa de esantionare audio
SAMPLE_RATE = 22050

class Sound:
	def __init__(self):
		self.effects = {}
		self.muted = False

		# initializeaza nixerul audio si genereaza efectele sonore ale jocului.
		# daca nu exista dispozitiv audio disponibil, lasa dictionarul gol ca jocul sa poata rula in continuare
		try:
			if not pygame.mixer.get_init():
				pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2)
			rate, _, channels = pygame.mixer.get_init()
			if rate:
				self.effects = {
					"place": self.make_sound((330,), 0.075, rate, channels),
					"clear": self.make_sound((392, 494, 587), 0.22, rate, channels),
					"end": self.make_sound((196, 247), 0.25, rate, channels),
				}
		except (pygame.error, RuntimeError, ValueError):
			self.effects = {}
	
