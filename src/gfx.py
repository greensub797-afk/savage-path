import math
import os
import random
import pygame
from .settings import path, W, H

_cache = {}
_exists = {}
_scaled = {}
_fonts = {}
_white = {}


def _find_img(name):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = path("assets", "images", name + ext)
        if os.path.exists(p):
            return p
    return None


def has_img(name):
    if name not in _exists:
        _exists[name] = _find_img(name) is not None
    return _exists[name]


def img(name):
    if name not in _cache:
        p = _find_img(name)
        try:
            s = pygame.image.load(p).convert_alpha() if p else None
        except (pygame.error, FileNotFoundError):
            s = None
        if s is None:
            s = pygame.Surface((16, 16))
            s.fill((255, 0, 255))
        _cache[name] = s
    return _cache[name]


def img_fit(name, max_w, max_h):
    """Return cached aspect-preserved scaled copy of img(name) fitting inside (max_w, max_h)."""
    key = (name, int(max_w), int(max_h))
    if key not in _scaled:
        raw = img(name)
        rw, rh = raw.get_size()
        sc = min(max_w / max(1, rw), max_h / max(1, rh))
        nw, nh = max(1, int(round(rw * sc))), max(1, int(round(rh * sc)))
        _scaled[key] = pygame.transform.scale(raw, (nw, nh))
    return _scaled[key]


def anim_frame(sprite, anim, idx=0):
    """Return '{sprite}_{anim}{idx}' if present, else fall back to '{sprite}'."""
    name = "%s_%s%d" % (sprite, anim, idx)
    return name if has_img(name) else sprite


def flipped(name):
    k = name + "_f"
    if k not in _cache:
        _cache[k] = pygame.transform.flip(img(name), True, False)
    return _cache[k]


def white(name):
    if name not in _white:
        m = pygame.mask.from_surface(img(name))
        _white[name] = m.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    return _white[name]


def font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def text(surf, s, pos, size=14, color=(235, 235, 235), center=False, right=False, shadow=True):
    f = font(size)
    t = f.render(str(s), False, color)
    r = t.get_rect()
    if center:
        r.center = pos
    elif right:
        r.topright = pos
    else:
        r.topleft = pos
    if shadow:
        sh = f.render(str(s), False, (10, 8, 14))
        surf.blit(sh, (r.x + 1, r.y + 1))
    surf.blit(t, r)
    return r


def gradient(top, bottom):
    s = pygame.Surface((W, H))
    for y in range(H):
        k = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
        pygame.draw.line(s, c, (0, y), (W, y))
    return s


class Rain:
    def __init__(self, n=130):
        self.d = [[random.uniform(0, W), random.uniform(0, H), random.uniform(180, 280)] for _ in range(n)]

    def update(self, dt):
        for p in self.d:
            p[1] += p[2] * dt
            p[0] -= p[2] * 0.2 * dt
            if p[1] > H:
                p[1] = -8
                p[0] = random.uniform(0, W + 60)

    def draw(self, surf):
        for x, y, sp in self.d:
            pygame.draw.line(surf, (140, 160, 205), (x, y), (x - 2, y + 5))


class Flakes:
    """Screen-space weather: snow, falling ash, or rising green spores."""

    def __init__(self, kind, n=90):
        self.kind = kind
        self.t = 0.0
        self.d = [[random.uniform(0, W), random.uniform(0, H), random.uniform(0, 6.28)] for _ in range(n)]

    def update(self, dt):
        self.t += dt
        sp = {"snow": 38, "ash": 26, "spores": -16}.get(self.kind, 20)
        for p in self.d:
            p[1] += sp * dt
            p[0] += math.sin(p[2] + self.t) * 14 * dt - (8 * dt if self.kind == "ash" else 0)
            p[2] += dt * 0.2
            if p[1] > H + 4:
                p[1] = -4
                p[0] = random.uniform(0, W)
            elif p[1] < -4:
                p[1] = H + 4
                p[0] = random.uniform(0, W)

    def draw(self, surf):
        for i, (x, y, ph) in enumerate(self.d):
            if self.kind == "snow":
                pygame.draw.rect(surf, (240, 245, 255), (x, y, 2 if i % 3 == 0 else 1, 2 if i % 3 == 0 else 1))
            elif self.kind == "ash":
                pygame.draw.rect(surf, (150, 148, 146) if i % 2 else (88, 86, 86), (x, y, 2, 1))
            else:
                pygame.draw.rect(surf, (90, 255, 150) if i % 2 else (60, 200, 130), (x, y, 1, 1))


class Lightning:
    def __init__(self, audio=None):
        self.audio = audio
        self.t = random.uniform(3, 8)
        self.flash = 0.0
        self.thunder = -1.0

    def update(self, dt):
        self.t -= dt
        if self.t <= 0:
            self.flash = 0.35
            self.thunder = random.uniform(0.4, 1.2)
            self.t = random.uniform(7, 15)
        if self.flash > 0:
            self.flash -= dt
        if self.thunder > 0:
            self.thunder -= dt
            if self.thunder <= 0 and self.audio:
                self.audio.play("thunder", 0.7)

    def draw(self, surf):
        if self.flash > 0:
            a = int(150 * min(1, self.flash / 0.35))
            ov = pygame.Surface((W, H))
            ov.fill((210, 220, 255))
            ov.set_alpha(a)
            surf.blit(ov, (0, 0))
