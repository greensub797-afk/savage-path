import os
import pygame
from .settings import path


class Audio:
    def __init__(self, settings):
        self.s = settings
        self.ok = True
        self.sfx = {}
        self.cur = None
        self.rain_snd = None
        self.rain_ch = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            pygame.mixer.set_num_channels(24)
        except pygame.error:
            self.ok = False
            return
        d = path("assets", "sfx")
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(".wav"):
                    try:
                        self.sfx[f[:-4]] = pygame.mixer.Sound(os.path.join(d, f))
                    except pygame.error:
                        pass
        self.rain_snd = self.sfx.get("rain")
        self.apply()

    def sfx_vol(self):
        return self.s["sfx_volume"] if self.s["sfx_on"] else 0.0

    def play(self, name, vol=1.0):
        if not self.ok or name not in self.sfx:
            return
        v = self.sfx_vol() * vol
        if v <= 0:
            return
        snd = self.sfx[name]
        snd.set_volume(min(1.0, v))
        snd.play()

    def music(self, name):
        if not self.ok or name == self.cur:
            return
        self.cur = name
        try:
            pygame.mixer.music.load(path("assets", "music", name + ".wav"))
            pygame.mixer.music.play(-1)
        except pygame.error:
            return
        self.apply()

    def stop_music(self):
        if self.ok:
            pygame.mixer.music.stop()
            self.cur = None

    def rain(self, on):
        if not self.ok or not self.rain_snd:
            return
        if on:
            if self.rain_ch is None or not self.rain_ch.get_busy():
                self.rain_ch = self.rain_snd.play(-1)
        elif self.rain_ch:
            self.rain_ch.stop()
            self.rain_ch = None
        self.apply()

    def apply(self):
        if not self.ok:
            return
        pygame.mixer.music.set_volume(self.s["music_volume"] if self.s["music_on"] else 0.0)
        if self.rain_ch:
            self.rain_ch.set_volume(self.sfx_vol() * 0.35)
