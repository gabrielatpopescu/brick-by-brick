from array import array
from math import pi, sin

import pygame

# frecventa de esantionare audio
SAMPLE_RATE = 22050

class Sound:
	def __init__(self):
		self.effects = {}
		self.muted = False

		# initializeaza mixerul audio si genereaza efectele sonore ale jocului.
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

	def make_sound(self, frequencies, duration, rate, channels):
		# genereaza un sunet scurt din unde sinusoidale cu scadere treptata a volumului
		frames = int(duration * rate)
		samples = array("h")
		for frame in range(frames):
			wave = sum(sin(2 * pi * freq * frame / rate) for freq in frequencies)
			fade = 1 - frame / frames
			volume = int(3200 * fade * wave / len(frequencies))
			for _ in range(channels):
				samples.append(volume)
		return pygame.mixer.Sound(buffer=samples)

	def play(self, effect):
		# reda efectul sonor cerut daca sunetul nu este oprit si efectul exista
		if not self.muted and effect in self.effects:
			self.effects[effect].play()
