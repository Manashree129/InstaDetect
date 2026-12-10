import pygame

class Buzzer:
    def __init__(self, sound_path):
        pygame.mixer.init()
        self.sound = pygame.mixer.Sound(sound_path)
        self.playing = False

    def start(self):
        if not self.playing:
            self.sound.play(-1)
            self.playing = True

    def stop(self):
        if self.playing:
            self.sound.stop()
            self.playing = False
