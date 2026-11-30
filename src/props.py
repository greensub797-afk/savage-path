"""Level props: procedural pixel-art map objects, layout, floor rendering and ambient animation (fire, smoke, lamps...)."""
import math
import random
import pygame
from pygame.math import Vector2 as V

DARK = (12, 10, 16)
CAPSULE_SPOTS = [(0.15, 0.25), (0.85, 0.25), (0.15, 0.72), (0.85, 0.72)]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def R(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (int(x), int(y), max(1, int(w)), max(1, int(h))))


def box(s, c, x, y, w, h, edge=True):
    pygame.draw.rect(s, c, (int(x), int(y), int(w), int(h)))
    if edge:
        pygame.draw.rect(s, DARK, (int(x), int(y), int(w), int(h)), 1)


def poly(s, c, pts, edge=True):
    pygame.draw.polygon(s, c, pts)
    if edge:
        pygame.draw.polygon(s, DARK, pts, 1)


def ell(s, c, x, y, w, h, edge=True):
    pygame.draw.ellipse(s, c, (int(x), int(y), int(w), int(h)))
    if edge:
        pygame.draw.ellipse(s, DARK, (int(x), int(y), int(w), int(h)), 1)


def wheel(s, x, y, r=3):
    pygame.draw.circle(s, (20, 20, 24), (int(x), int(y)), r)
    pygame.draw.circle(s, (110, 110, 118), (int(x), int(y)), max(1, r - 2))


def windows(s, x, y, cols, rows, cw, ch, gx, gy, rnd, lit=0.15, col=(26, 30, 40)):
    for i in range(cols):
        for j in range(rows):
            c = (230, 200, 100) if rnd.random() < lit else col
            R(s, c, x + i * gx, y + j * gy, cw, ch)
            if c == col and rnd.random() < 0.25:
                pygame.draw.line(s, (90, 100, 120), (x + i * gx, y + j * gy), (x + i * gx + cw, y + j * gy + ch))


# ---------------------------------------------------------------- camp / forest / village
def d_tent(s, x, y, r):
    col = r.choice([(78, 86, 56), (90, 84, 60), (70, 80, 66)])
    pts = [(x + 24, y + 2), (x + 47, y + 32), (x + 1, y + 32)]
    poly(s, col, pts, False)
    poly(s, shade(col, 0.78), [(x + 24, y + 2), (x + 1, y + 32), (x + 24, y + 32)], False)
    pygame.draw.polygon(s, DARK, pts, 1)
    poly(s, (22, 24, 20), [(x + 24, y + 14), (x + 31, y + 32), (x + 17, y + 32)])
    pygame.draw.line(s, shade(col, 1.25), (x + 24, y + 2), (x + 24, y + 14))
    R(s, (90, 70, 40), x, y + 32, 3, 2)
    R(s, (90, 70, 40), x + 45, y + 32, 3, 2)
    R(s, (200, 60, 50), x + 22, y - 3, 6, 4)


def d_cave(s, x, y, r):
    pts = [(x, y + 64), (x + 6, y + 28), (x + 20, y + 12), (x + 42, y + 3), (x + 70, y + 5), (x + 92, y + 14),
           (x + 107, y + 32), (x + 112, y + 64)]
    poly(s, (66, 66, 76), pts)
    for k in range(10):
        a = r.randrange(0, 100)
        b = r.randrange(6, 40)
        pygame.draw.line(s, (88, 88, 100), (x + a, y + b), (x + a + 10, y + b + 3))
        pygame.draw.line(s, (48, 48, 58), (x + a, y + b + 6), (x + a + 8, y + b + 10))
    ell(s, (6, 6, 10), x + 30, y + 22, 52, 46, False)
    ell(s, (16, 12, 24), x + 38, y + 30, 36, 34, False)
    for k in range(6):
        px = x + 34 + k * 8
        poly(s, (80, 80, 92), [(px, y + 24), (px + 4, y + 24), (px + 2, y + 32 + (k % 3) * 3)], False)
    ell(s, (255, 40, 40), x + 46, y + 44, 3, 2, False)
    ell(s, (255, 40, 40), x + 58, y + 46, 3, 2, False)


def d_campfire(s, x, y, r):
    for i in range(8):
        a = i * 0.785
        pygame.draw.circle(s, (110, 110, 118), (int(x + 10 + math.cos(a) * 8), int(y + 11 + math.sin(a) * 6)), 2)
        pygame.draw.circle(s, DARK, (int(x + 10 + math.cos(a) * 8), int(y + 11 + math.sin(a) * 6)), 2, 1)
    ell(s, (36, 30, 28), x + 5, y + 8, 10, 7, False)
    pygame.draw.line(s, (110, 74, 40), (x + 4, y + 14), (x + 16, y + 8), 3)
    pygame.draw.line(s, (96, 64, 36), (x + 4, y + 8), (x + 16, y + 14), 3)


def d_sleepbag(s, x, y, r):
    c = r.choice([(60, 90, 140), (120, 60, 60), (70, 110, 70), (120, 100, 50)])
    pygame.draw.rect(s, c, (x, y + 1, 24, 10), border_radius=5)
    pygame.draw.rect(s, DARK, (x, y + 1, 24, 10), 1, border_radius=5)
    pygame.draw.rect(s, (225, 225, 215), (x + 2, y + 3, 7, 6), border_radius=3)
    pygame.draw.line(s, shade(c, 0.7), (x + 12, y + 2), (x + 12, y + 10))


def tree(s, x, y, w, h, leaf, trunk, muddy=False, r=None):
    r = r or random.Random(x + y)
    th, tw = int(h * 0.45), max(4, int(w * 0.22))
    box(s, trunk, x + w / 2 - tw / 2, y + h - th, tw, th)
    cx = x + w / 2
    ell(s, shade(leaf, 0.8), x, y + h * 0.18, w, h * 0.5)
    ell(s, leaf, x + w * 0.12, y + h * 0.02, w * 0.76, h * 0.45)
    ell(s, shade(leaf, 1.25), x + w * 0.25, y + h * 0.08, w * 0.3, h * 0.15, False)
    if muddy:
        for _ in range(int(w / 3)):
            R(s, (88, 62, 38), cx - tw / 2 + r.randrange(tw), y + h - r.randrange(int(th * 0.6)), 2, 2)
        ell(s, (76, 56, 34), cx - tw, y + h - 3, tw * 2, 4, False)


def d_rock(s, x, y, r, w=20, h=14, snow=False):
    pts = [(x, y + h), (x + 2, y + h * 0.45), (x + w * 0.3, y + 1), (x + w * 0.7, y + 2), (x + w - 1, y + h * 0.5), (x + w, y + h)]
    poly(s, (112, 114, 124), pts)
    poly(s, (84, 86, 98), [(x + w * 0.5, y + h * 0.4), (x + w, y + h * 0.5), (x + w, y + h), (x + w * 0.4, y + h)], False)
    pygame.draw.line(s, (150, 152, 164), (x + w * 0.3, y + 3), (x + w * 0.6, y + 3))
    if snow:
        poly(s, (235, 240, 248), [(x + w * 0.2, y + h * 0.3), (x + w * 0.3, y + 1), (x + w * 0.7, y + 2), (x + w * 0.85, y + h * 0.4), (x + w * 0.5, y + h * 0.3)], False)


def d_mud(s, x, y, r):
    ell(s, (58, 42, 28), x, y, 40, 20, False)
    ell(s, (76, 56, 38), x + 4, y + 3, 30, 12, False)
    for _ in range(5):
        R(s, (46, 34, 22), x + r.randrange(34), y + r.randrange(16), 2, 1)


def d_puddle(s, x, y, r):
    ell(s, (30, 44, 66), x, y, 34, 14, False)
    ell(s, (46, 70, 104), x + 2, y + 2, 30, 10, False)
    pygame.draw.line(s, (130, 160, 200), (x + 8, y + 5), (x + 16, y + 5))


def d_root(s, x, y, r):
    c = (74, 52, 34)
    pygame.draw.lines(s, c, False, [(x, y + 8), (x + 8, y + 4), (x + 18, y + 7), (x + 30, y + 2)], 3)
    pygame.draw.lines(s, c, False, [(x + 8, y + 4), (x + 12, y + 11)], 2)
    pygame.draw.lines(s, c, False, [(x + 18, y + 7), (x + 22, y + 12)], 2)


def d_bones(s, x, y, r):
    c = (226, 220, 200)
    pygame.draw.circle(s, c, (x + 5, y + 5), 4)
    R(s, DARK, x + 3, y + 4, 2, 2)
    R(s, DARK, x + 6, y + 4, 2, 2)
    pygame.draw.line(s, c, (x + 11, y + 3), (x + 21, y + 9), 2)
    for k in range(3):
        pygame.draw.arc(s, c, (x + 9 + k * 4, y + 4, 8, 8), 3.5, 6.0, 1)


def d_house(s, x, y, r):
    wall = r.choice([(128, 84, 68), (116, 100, 84)])
    top = [(x, y + 20), (x + 8, y + 14), (x + 18, y + 20), (x + 28, y + 10), (x + 40, y + 18), (x + 54, y + 8), (x + 66, y + 16), (x + 72, y + 12),
           (x + 72, y + 56), (x, y + 56)]
    poly(s, wall, top)
    for j in range(24, 56, 6):
        pygame.draw.line(s, shade(wall, 0.75), (x + 1, y + j), (x + 71, y + j))
    for i in range(0, 72, 12):
        pygame.draw.line(s, shade(wall, 0.75), (x + i, y + 24), (x + i, y + 56))
    R(s, (24, 22, 28), x + 8, y + 28, 12, 12)
    R(s, (24, 22, 28), x + 50, y + 26, 12, 12)
    box(s, (40, 30, 26), x + 30, y + 34, 12, 22)
    pygame.draw.line(s, (112, 76, 48), (x + 4, y + 4), (x + 40, y + 20), 3)  # fallen roof plank
    pygame.draw.line(s, (112, 76, 48), (x + 20, y + 2), (x + 56, y + 14), 3)
    box(s, (130, 92, 56), x + 44, y + 44, 16, 3)  # table
    R(s, (100, 70, 42), x + 46, y + 47, 2, 6)
    R(s, (100, 70, 42), x + 57, y + 47, 2, 6)
    box(s, (110, 78, 46), x + 22, y + 46, 6, 6)  # chair
    for _ in range(8):
        R(s, r.choice([(90, 86, 84), (110, 80, 64)]), x + r.randrange(70), y + 52 + r.randrange(4), 3, 2)


def d_furniture(s, x, y, r):
    c = (128, 90, 54)
    v = r.randrange(3)
    if v == 0:
        box(s, c, x + 2, y + 2, 16, 4)
        R(s, shade(c, 0.7), x + 3, y + 6, 2, 6)
        R(s, shade(c, 0.7), x + 15, y + 6, 2, 6)
    elif v == 1:
        box(s, c, x + 5, y + 2, 8, 8)
        pygame.draw.line(s, shade(c, 0.6), (x + 5, y + 2), (x + 13, y + 10))
    else:
        box(s, shade(c, 0.85), x + 2, y, 14, 12)
        pygame.draw.line(s, DARK, (x + 9, y), (x + 9, y + 12))


def d_car(s, x, y, r, w=40, h=22, col=None):
    col = col or r.choice([(140, 70, 50), (70, 90, 130), (150, 150, 156), (110, 40, 40)])
    box(s, col, x + 1, y + 8, w - 2, h - 12)
    box(s, shade(col, 0.75), x + 9, y + 2, w - 20, 9)
    R(s, (120, 150, 170), x + 11, y + 4, 7, 5)
    pygame.draw.line(s, (220, 230, 240), (x + 12, y + 4), (x + 17, y + 8))
    R(s, (60, 70, 80), x + 21, y + 4, 7, 5)
    wheel(s, x + 8, y + h - 3)
    pygame.draw.circle(s, (80, 80, 86), (x + w - 9, y + h - 3), 3, 1)  # missing wheel
    pygame.draw.line(s, shade(col, 0.5), (x + 4, y + 12), (x + 14, y + 16))
    R(s, (30, 26, 24), x + w - 8, y + 9, 6, 3)


def d_debris(s, x, y, r):
    for _ in range(5):
        a = r.randrange(0, 18)
        b = r.randrange(0, 10)
        pygame.draw.line(s, r.choice([(110, 76, 48), (96, 66, 42)]), (x + a, y + b), (x + a + r.randrange(4, 9), y + b + r.randrange(-2, 3)), 2)
    for _ in range(5):
        R(s, r.choice([(128, 84, 68), (100, 100, 108), (70, 70, 78)]), x + r.randrange(20), y + r.randrange(11), 3, 3)


# ---------------------------------------------------------------- bridge
def d_barrel(s, x, y, r):
    c = (110, 72, 40)
    box(s, c, x + 1, y + 3, 10, 10)
    ell(s, shade(c, 1.2), x + 1, y + 1, 10, 5)
    R(s, (50, 50, 56), x + 1, y + 6, 10, 1)
    R(s, (50, 50, 56), x + 1, y + 10, 10, 1)


def d_plant(s, x, y, r):
    for i in range(5):
        bx = x + 2 + i * 2
        pygame.draw.line(s, (60, 130, 66), (bx, y + 17), (bx + r.randrange(-3, 4), y + r.randrange(0, 6)), 1)
    R(s, (110, 76, 44), x + 4, y + r.randrange(0, 4), 2, 4)


def d_platform(s, x, y, r):
    box(s, (116, 82, 50), x, y, 48, 24)
    for j in range(4, 24, 5):
        pygame.draw.line(s, (80, 56, 34), (x, y + j), (x + 47, y + j))
    for px in (x + 2, x + 43):
        R(s, (70, 48, 30), px, y + 20, 4, 4)


# ---------------------------------------------------------------- outpost
def d_flag(s, x, y, r):
    pygame.draw.line(s, (170, 170, 176), (x + 3, y), (x + 3, y + 37), 2)
    c = r.choice([(150, 40, 40), (60, 70, 50)])
    poly(s, c, [(x + 4, y + 2), (x + 20, y + 4), (x + 16, y + 9), (x + 21, y + 14), (x + 4, y + 14)])
    R(s, (230, 220, 200), x + 8, y + 6, 4, 4)


def d_sign(s, x, y, r):
    pygame.draw.line(s, (90, 90, 96), (x + 7, y + 8), (x + 7, y + 18), 2)
    poly(s, (230, 190, 40), [(x + 7, y), (x + 14, y + 12), (x, y + 12)])
    R(s, DARK, x + 6, y + 4, 2, 4)
    R(s, DARK, x + 6, y + 9, 2, 2)


def d_jeep(s, x, y, r):
    c = (82, 92, 62)
    box(s, c, x + 1, y + 8, 42, 11)
    box(s, shade(c, 0.8), x + 12, y + 2, 16, 8)
    R(s, (110, 140, 150), x + 14, y + 4, 12, 4)
    wheel(s, x + 9, y + 20, 4)
    wheel(s, x + 34, y + 20, 4)
    R(s, (230, 230, 220), x + 30, y + 11, 5, 5)
    R(s, (60, 50, 40), x + 6, y + 10, 8, 4)
    for _ in range(4):
        R(s, DARK, x + r.randrange(40), y + 9 + r.randrange(9), 1, 1)


def d_heli(s, x, y, r):
    c = (74, 82, 66)
    ell(s, c, x + 12, y + 18, 40, 22)
    poly(s, c, [(x + 50, y + 24), (x + 74, y + 18), (x + 74, y + 24), (x + 50, y + 34)])
    ell(s, (120, 150, 170), x + 16, y + 22, 14, 10, False)
    pygame.draw.line(s, (220, 230, 240), (x + 18, y + 22), (x + 28, y + 30))
    pygame.draw.line(s, (50, 56, 44), (x + 8, y + 12), (x + 44, y + 28), 3)  # bent rotor
    pygame.draw.line(s, (50, 56, 44), (x + 30, y + 6), (x + 58, y + 14), 3)
    pygame.draw.line(s, (60, 60, 66), (x + 14, y + 44), (x + 48, y + 44), 2)
    pygame.draw.line(s, (60, 60, 66), (x + 20, y + 38), (x + 20, y + 44), 1)
    pygame.draw.line(s, (60, 60, 66), (x + 42, y + 38), (x + 42, y + 44), 1)
    for _ in range(6):
        R(s, (28, 26, 28), x + 14 + r.randrange(36), y + 20 + r.randrange(18), 3, 2)


def d_tank(s, x, y, r):
    box(s, (36, 38, 34), x + 2, y + 18, 52, 14)
    for i in range(6):
        wheel(s, x + 8 + i * 8, y + 28, 3)
    box(s, (84, 90, 66), x + 6, y + 8, 44, 14)
    ell(s, (76, 82, 60), x + 16, y + 2, 24, 16)
    pygame.draw.line(s, (50, 54, 44), (x + 20, y + 12), (x + 2, y + 24), 4)  # drooping barrel
    for _ in range(6):
        R(s, (24, 22, 22), x + 8 + r.randrange(40), y + 8 + r.randrange(12), 4, 3)
    R(s, DARK, x + 28, y + 6, 5, 4)


# ---------------------------------------------------------------- mountain
def d_pine(s, x, y, r):
    box(s, (74, 52, 36), x + 11, y + 38, 4, 10)
    for i, (w, yy) in enumerate(((24, 24), (20, 12), (14, 2))):
        poly(s, (30, 70, 50), [(x + 13, y + yy), (x + 13 + w // 2, y + yy + 16), (x + 13 - w // 2, y + yy + 16)])
        poly(s, (235, 240, 248), [(x + 13, y + yy), (x + 13 + w // 4, y + yy + 7), (x + 13 - w // 4, y + yy + 7)], False)


def d_bush(s, x, y, r):
    for dx, dy, rr in ((5, 7, 5), (11, 6, 5), (8, 4, 4)):
        pygame.draw.circle(s, (46, 84, 52), (x + dx, y + dy), rr)
        pygame.draw.circle(s, DARK, (x + dx, y + dy), rr, 1)
    for _ in range(4):
        R(s, (240, 244, 250), x + 2 + r.randrange(14), y + 1 + r.randrange(6), 2, 1)


def d_ropebridge(s, x, y, r):
    box(s, (10, 10, 16), x, y + 4, 80, 20, False)
    for i in range(0, 80, 4):
        R(s, (150, 108, 64), x + i, y + 6, 3, 16)
        R(s, (100, 70, 40), x + i, y + 6, 3, 1)
    pygame.draw.line(s, (210, 190, 140), (x, y + 6), (x + 80, y + 6), 1)
    pygame.draw.line(s, (210, 190, 140), (x, y + 21), (x + 80, y + 21), 1)
    for px in (x, x + 78):
        box(s, (96, 70, 44), px, y + 1, 3, 24)


# ---------------------------------------------------------------- quarantine district
def d_apartment(s, x, y, r):
    c = r.choice([(110, 112, 122), (126, 116, 106), (96, 104, 112)])
    box(s, c, x, y + 6, 88, 66)
    box(s, shade(c, 0.7), x, y, 88, 8)
    windows(s, x + 6, y + 14, 6, 4, 8, 9, 14, 13, r, 0.12)
    box(s, (40, 36, 34), x + 38, y + 52, 12, 20)
    for k in range(0, 12, 4):
        pygame.draw.line(s, (230, 190, 30), (x + 38 + k, y + 52), (x + 44 + k, y + 72))
    pygame.draw.line(s, (50, 54, 60), (x + 2, y + 20), (x + 2, y + 66))  # fire escape
    pygame.draw.line(s, (60, 64, 72), (x + 2, y + 34), (x + 14, y + 34))
    pygame.draw.line(s, shade(c, 0.6), (x + 60, y + 8), (x + 70, y + 40))


def d_hospital(s, x, y, r):
    c = (186, 192, 198)
    box(s, c, x, y + 6, 96, 66)
    box(s, shade(c, 0.78), x, y, 96, 8)
    windows(s, x + 6, y + 14, 7, 3, 8, 9, 13, 13, r, 0.1, (40, 56, 70))
    box(s, (255, 255, 255), x + 38, y + 4, 20, 16)
    R(s, (210, 30, 40), x + 46, y + 6, 4, 12)
    R(s, (210, 30, 40), x + 41, y + 11, 14, 4)
    box(s, (120, 130, 140), x + 34, y + 44, 28, 5)
    box(s, (30, 40, 50), x + 40, y + 49, 16, 23)
    for k in range(0, 16, 4):
        pygame.draw.line(s, (230, 190, 30), (x + 40 + k, y + 49), (x + 46 + k, y + 72))


def d_shop(s, x, y, r):
    c = r.choice([(130, 82, 64), (96, 100, 112), (120, 108, 70)])
    box(s, c, x, y + 4, 72, 52)
    for i in range(0, 72, 8):
        R(s, (200, 50, 50) if (i // 8) % 2 == 0 else (235, 235, 230), x + i, y + 18, 8, 8)
    box(s, (24, 28, 36), x + 6, y + 28, 28, 20)
    for k in (0, 7, 14):
        R(s, (110, 76, 48), x + 6, y + 31 + k, 28, 2)
    box(s, (36, 30, 28), x + 44, y + 28, 14, 28)
    box(s, (230, 220, 200), x + 8, y + 6, 40, 9)
    R(s, (130, 40, 40), x + 12, y + 9, 24, 3)


def d_bus(s, x, y, r):
    c = r.choice([(214, 176, 50), (190, 192, 198)])
    box(s, c, x + 1, y + 2, 62, 18)
    for i in range(6):
        R(s, (30, 40, 56) if i != 2 else (120, 140, 160), x + 5 + i * 9, y + 5, 7, 6)
    R(s, (60, 60, 66), x + 1, y + 13, 62, 2)
    wheel(s, x + 12, y + 22, 3)
    wheel(s, x + 50, y + 22, 3)
    pygame.draw.line(s, shade(c, 0.5), (x + 20, y + 14), (x + 30, y + 18))


def d_truck(s, x, y, r):
    c = (82, 92, 62)
    box(s, (90, 98, 72), x + 2, y + 1, 36, 17)
    for i in range(3, 36, 8):
        pygame.draw.line(s, (60, 66, 46), (x + i, y + 1), (x + i, y + 18))
    box(s, c, x + 38, y + 6, 16, 12)
    R(s, (110, 140, 150), x + 46, y + 8, 6, 4)
    wheel(s, x + 10, y + 21, 3)
    wheel(s, x + 28, y + 21, 3)
    wheel(s, x + 46, y + 21, 3)
    R(s, (230, 230, 220), x + 17, y + 6, 5, 5)


def d_roadsign(s, x, y, r):
    pygame.draw.line(s, (90, 90, 96), (x + 5, y + 8), (x + 5, y + 25), 2)
    c = r.choice([(40, 90, 150), (40, 120, 60), (200, 60, 50)])
    box(s, c, x, y, 10, 9)
    R(s, (235, 235, 235), x + 2, y + 3, 6, 2)


def d_trash(s, x, y, r):
    for _ in range(4):
        pygame.draw.circle(s, r.choice([(30, 30, 34), (40, 70, 44), (70, 70, 76)]), (x + 3 + r.randrange(12), y + 7 + r.randrange(3)), 3)
    for _ in range(4):
        R(s, r.choice([(200, 200, 190), (160, 60, 50)]), x + r.randrange(16), y + r.randrange(10), 2, 2)


def d_lamp(s, x, y, r):
    pygame.draw.line(s, (70, 72, 80), (x + 5, y + 6), (x + 5, y + 30), 2)
    box(s, (90, 92, 100), x + 1, y + 2, 8, 5)
    R(s, (240, 230, 180), x + 3, y + 6, 4, 2)


# ---------------------------------------------------------------- labs / power / core
def d_labroom(s, x, y, r):
    box(s, (86, 98, 108), x, y, 96, 64)
    box(s, (60, 70, 80), x, y, 96, 8)
    for i in range(3):
        box(s, (70, 130, 150), x + 6 + i * 30, y + 14, 24, 22)
        R(s, (40, 56, 70), x + 8 + i * 30, y + 28, 20, 6)
        R(s, (90, 255, 170), x + 12 + i * 30, y + 30, 3, 2)
    box(s, (40, 46, 54), x + 40, y + 42, 16, 22)
    for k in range(0, 16, 4):
        pygame.draw.line(s, (230, 190, 30), (x + 40 + k, y + 42), (x + 46 + k, y + 64))


def d_elevator(s, x, y, r):
    box(s, (92, 98, 108), x, y, 36, 44)
    box(s, (140, 146, 156), x + 5, y + 10, 12, 32)
    box(s, (140, 146, 156), x + 19, y + 10, 12, 32)
    R(s, DARK, x + 17, y + 10, 2, 32)
    R(s, (60, 255, 90), x + 16, y + 4, 4, 3)
    R(s, (230, 190, 30), x, y + 42, 36, 2)


def d_generator(s, x, y, r):
    box(s, (78, 84, 72), x + 1, y + 6, 34, 20)
    for i in range(4):
        R(s, (56, 60, 52), x + 4 + i * 8, y + 8, 5, 14)
    box(s, (60, 64, 58), x + 24, y, 8, 8)
    R(s, (230, 190, 30), x + 3, y + 22, 12, 3)
    R(s, (255, 60, 60), x + 28, y + 12, 3, 3)


def d_spectank(s, x, y, r):
    box(s, (70, 76, 86), x, y, 24, 5)
    box(s, (70, 76, 86), x, y + 39, 24, 5)
    box(s, (40, 160, 90), x + 2, y + 5, 20, 34, False)
    for j in range(5, 39, 4):
        pygame.draw.line(s, (70, 200, 120), (x + 2, y + j), (x + 21, y + j))
    pygame.draw.line(s, (200, 255, 220), (x + 5, y + 6), (x + 5, y + 36))
    ell(s, (22, 50, 36), x + 7, y + 14, 10, 18, False)
    R(s, (255, 60, 60), x + 10, y + 18, 2, 1)
    R(s, (255, 60, 60), x + 14, y + 18, 2, 1)
    pygame.draw.rect(s, DARK, (x + 2, y + 5, 20, 34), 1)


def d_tube(s, x, y, r):
    box(s, (66, 72, 80), x, y, 10, 4)
    box(s, (66, 72, 80), x, y + 36, 10, 4)
    box(s, (50, 220, 110), x + 2, y + 4, 6, 32, False)
    pygame.draw.line(s, (200, 255, 220), (x + 3, y + 5), (x + 3, y + 34))
    pygame.draw.rect(s, DARK, (x + 2, y + 4, 6, 32), 1)


def d_cube(s, x, y, r):
    ell(s, (50, 190, 100), x + 2, y + 16, 22, 8, False)
    for pts in ([(x + 2, y + 18), (x + 6, y + 4), (x + 10, y + 16)], [(x + 12, y + 16), (x + 18, y + 2), (x + 22, y + 14)]):
        poly(s, (150, 215, 225), pts)
    for ax, ay in ((x, y + 22), (x + 22, y + 22), (x, y + 4), (x + 22, y + 6)):
        R(s, (110, 116, 126), ax, ay, 3, 3)
    pygame.draw.line(s, (220, 245, 255), (x + 8, y + 12), (x + 15, y + 20))


def d_docs(s, x, y, r):
    for k in range(3):
        px, py = x + k * 4, y + r.randrange(0, 3)
        box(s, (232, 232, 220), px, py, 8, 6)
        pygame.draw.line(s, (120, 120, 130), (px + 1, py + 2), (px + 6, py + 2))
        pygame.draw.line(s, (120, 120, 130), (px + 1, py + 4), (px + 5, py + 4))


def d_cooling(s, x, y, r):
    poly(s, (150, 150, 154), [(x + 24, y + 4), (x + 72, y + 4), (x + 90, y + 86), (x + 6, y + 86)])
    poly(s, (122, 122, 128), [(x + 52, y + 4), (x + 72, y + 4), (x + 90, y + 86), (x + 56, y + 86)], False)
    for i in range(12, 84, 12):
        pygame.draw.line(s, (110, 110, 116), (x + 26 - i // 6 + 6, y + 6 + (i * 80) // 84), (x + 70 + i // 5, y + 6 + (i * 80) // 84))
    ell(s, (60, 62, 68), x + 24, y, 48, 10)
    ell(s, (30, 32, 36), x + 30, y + 2, 36, 6, False)
    box(s, (26, 28, 30), x + 40, y + 70, 16, 16)


def d_metalplat(s, x, y, r):
    box(s, (74, 78, 88), x, y, 64, 24)
    for i in range(0, 64, 4):
        pygame.draw.line(s, (52, 56, 64), (x + i, y), (x + i, y + 23))
    R(s, (230, 190, 30), x, y, 64, 2)
    R(s, (230, 190, 30), x, y + 22, 64, 2)


def d_reactor(s, x, y, r):
    ell(s, (96, 102, 112), x, y + 6, 52, 46)
    box(s, (96, 102, 112), x + 4, y + 18, 44, 28, False)
    ell(s, (110, 118, 128), x + 2, y, 48, 22)
    ell(s, (30, 160, 70), x + 16, y + 20, 20, 14)
    ell(s, (130, 255, 160), x + 20, y + 23, 12, 8, False)
    for bx in (6, 20, 34, 44):
        R(s, (60, 64, 72), x + bx, y + 40, 3, 3)
    R(s, (230, 190, 30), x + 10, y + 46, 32, 3)


def d_turbine(s, x, y, r):
    box(s, (70, 90, 110), x + 4, y + 6, 40, 20)
    ell(s, (88, 108, 130), x, y + 4, 12, 24)
    for i in range(5):
        pygame.draw.line(s, (50, 60, 76), (x + 3, y + 8 + i * 4), (x + 9, y + 8 + i * 4))
    box(s, (58, 62, 70), x + 44, y + 10, 14, 12)
    R(s, (230, 190, 30), x + 14, y + 22, 24, 2)


def d_pipe(s, x, y, r):
    box(s, (120, 80, 56), x, y + 1, 64, 6)
    pygame.draw.line(s, (160, 112, 80), (x, y + 2), (x + 63, y + 2))
    for i in range(6, 64, 18):
        box(s, (80, 84, 92), x + i, y, 3, 8)


def d_crate(s, x, y, r):
    box(s, (104, 94, 64), x, y, 20, 20)
    pygame.draw.line(s, (72, 64, 42), (x, y), (x + 19, y + 19))
    pygame.draw.line(s, (72, 64, 42), (x + 19, y), (x, y + 19))
    R(s, (230, 190, 30), x + 2, y + 2, 4, 2)


def d_panel(s, x, y, r):
    box(s, (50, 54, 62), x, y + 4, 24, 16)
    box(s, (20, 40, 28), x + 3, y + 6, 12, 7)
    for i in range(3):
        pygame.draw.line(s, (80, 255, 130), (x + 4, y + 8 + i * 2), (x + 12, y + 8 + i * 2))
    for i in range(3):
        R(s, r.choice([(255, 60, 60), (255, 220, 60), (70, 220, 100)]), x + 17, y + 6 + i * 4, 3, 3)


def d_pillar(s, x, y, r):
    box(s, (44, 38, 62), x + 2, y, 24, 56)
    box(s, (66, 58, 90), x, y, 28, 6)
    box(s, (66, 58, 90), x, y + 50, 28, 6)
    for j in range(10, 48, 8):
        pygame.draw.line(s, (120, 70, 220), (x + 8, y + j), (x + 20, y + j + 3))
    pygame.draw.line(s, (80, 230, 200), (x + 14, y + 6), (x + 14, y + 50))


def d_core(s, x, y, r):
    ell(s, (30, 26, 44), x, y + 36, 72, 36)
    ell(s, (60, 52, 84), x + 4, y + 40, 64, 28, False)
    for i in range(8):
        a = i * 0.785
        pygame.draw.line(s, (90, 90, 120), (x + 36 + math.cos(a) * 20, y + 40 + math.sin(a) * 10), (x + 36 + math.cos(a) * 32, y + 50 + math.sin(a) * 14), 2)
    box(s, (50, 56, 76), x + 24, y + 18, 24, 34)
    ell(s, (150, 80, 230), x + 14, y, 44, 44)
    ell(s, (60, 220, 150), x + 24, y + 10, 24, 24, False)
    ell(s, (230, 255, 240), x + 31, y + 17, 8, 8, False)
    pygame.draw.circle(s, DARK, (x + 36, y + 22), 22, 1)


def d_energygen(s, x, y, r):
    box(s, (50, 54, 78), x + 1, y + 10, 26, 14)
    for i in range(3):
        box(s, (60, 100, 150), x + 4 + i * 8, y + 2, 6, 10)
        R(s, (120, 220, 255), x + 6 + i * 8, y + 3, 2, 8)
    R(s, (230, 190, 30), x + 3, y + 22, 22, 2)


def d_switch(s, x, y, r, on=False):
    box(s, (60, 64, 76), x + 1, y + 2, 12, 16)
    pygame.draw.line(s, (200, 200, 210), (x + 7, y + 10), (x + (4 if not on else 10), y + 5), 2)
    R(s, (70, 255, 110) if on else (255, 60, 60), x + 5, y + 14, 4, 3)


def d_bigrock(s, x, y, r):
    d_rock(s, x, y, r, 40, 30, True)


def d_tree_forest(w, h, leaf, trunk):
    return lambda s, x, y, r: tree(s, x, y, w, h, leaf, trunk, True, r)


# name: (w, h, solid, draw, anims)   solid: full | trunk | half | None
PROPS = {
    "tent": (48, 34, "full", d_tent, []),
    "cave": (112, 64, "full", d_cave, []),
    "campfire": (20, 20, "half", d_campfire, [("fire", 10, 12, None)]),
    "sleepbag": (24, 12, None, d_sleepbag, []),
    "tree": (30, 40, "trunk", lambda s, x, y, r: tree(s, x, y, 30, 40, (36, 78, 44), (80, 56, 36), False, r), []),
    "rock": (20, 14, "full", d_rock, []),
    "mud": (40, 20, None, d_mud, []),
    "puddle": (34, 14, None, d_puddle, []),
    "tree_tall": (36, 64, "trunk", d_tree_forest(36, 64, (34, 62, 36), (64, 46, 32)), []),
    "tree_med": (28, 48, "trunk", d_tree_forest(28, 48, (46, 74, 40), (72, 52, 34)), []),
    "tree_small": (20, 32, "trunk", d_tree_forest(20, 32, (58, 84, 44), (80, 58, 38)), []),
    "root": (30, 12, None, d_root, []),
    "bones": (22, 12, None, d_bones, []),
    "house": (72, 56, "full", d_house, []),
    "furniture": (20, 14, None, d_furniture, []),
    "car": (40, 22, "half", d_car, []),
    "debris": (24, 14, None, d_debris, []),
    "barrel": (12, 14, "full", d_barrel, []),
    "plant": (14, 18, None, d_plant, []),
    "platform": (48, 24, None, d_platform, []),
    "flag": (22, 38, None, d_flag, []),
    "sign": (14, 18, None, d_sign, []),
    "jeep": (44, 24, "half", d_jeep, [("smoke", 16, 6, None)]),
    "heli": (76, 56, "half", d_heli, [("smoke", 30, 20, None), ("smoke", 52, 24, None)]),
    "tank": (56, 34, "half", d_tank, [("smoke", 24, 8, None)]),
    "bigrock": (40, 30, "full", d_bigrock, []),
    "pine": (26, 48, "trunk", d_pine, []),
    "bush": (18, 12, None, d_bush, []),
    "ropebridge": (80, 28, None, d_ropebridge, []),
    "apartment": (88, 72, "full", d_apartment, [("lamp", 24, 20, (255, 230, 150))]),
    "hospital": (96, 72, "full", d_hospital, [("lamp", 48, 10, (255, 90, 90))]),
    "shop": (72, 56, "full", d_shop, [("lamp", 28, 12, (255, 235, 170))]),
    "bus": (64, 26, "half", d_bus, []),
    "truck": (56, 26, "half", d_truck, []),
    "roadsign": (10, 26, None, d_roadsign, []),
    "trash": (18, 12, None, d_trash, []),
    "lamp": (10, 30, None, d_lamp, [("lamp", 5, 8, (255, 240, 190))]),
    "labroom": (96, 64, "full", d_labroom, [("lamp", 48, 4, (190, 240, 255))]),
    "elevator": (36, 44, "full", d_elevator, [("blink", 18, 5, (60, 255, 90))]),
    "generator": (36, 28, "full", d_generator, [("blink", 29, 13, (255, 60, 60))]),
    "spectank": (24, 44, "full", d_spectank, [("bubbles", 12, 36, (170, 255, 200)), ("glow", 12, 22, (60, 255, 140))]),
    "tube": (10, 40, None, d_tube, [("glow", 5, 20, (60, 255, 130))]),
    "cube": (26, 26, None, d_cube, []),
    "docs": (16, 10, None, d_docs, []),
    "cooling": (96, 88, "full", d_cooling, [("steam", 48, 4, None)]),
    "metalplat": (64, 24, None, d_metalplat, []),
    "reactor": (52, 54, "full", d_reactor, [("pulse", 26, 27, (80, 255, 120))]),
    "turbine": (60, 30, "full", d_turbine, []),
    "pipe": (64, 8, None, d_pipe, []),
    "crate": (20, 20, "full", d_crate, []),
    "panel": (24, 22, "full", d_panel, [("blink", 18, 8, (255, 220, 60)), ("blink", 19, 16, (80, 255, 120))]),
    "pillar": (28, 56, "full", d_pillar, [("glow", 14, 28, (110, 200, 230))]),
    "core": (72, 72, "half", d_core, [("pulse", 36, 22, (190, 100, 255))]),
    "energygen": (28, 26, "full", d_energygen, [("pulse", 14, 10, (90, 200, 255))]),
}
# destructible objects (rendered dynamically): name -> (w, h, draw)
BREAKABLE = {
    "breakgen": (28, 26, d_energygen),
    "switch": (14, 20, d_switch),
}
SOLID_AREA_LIMIT = 0.3


def sprite_for(kind, on=False):
    w, h, fn = BREAKABLE[kind]
    s = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    if kind == "switch":
        fn(s, 0, 0, random.Random(1), on)
    else:
        fn(s, 0, 0, random.Random(1))
    return s


# ---------------------------------------------------------------- layout
class Layout:
    def __init__(self):
        self.placed = []      # (kind, x, y)
        self.walls = []       # collision rects
        self.solid_art = []   # art rects of solids (spacing)
        self.water = []
        self.bridges = []
        self.anims = []       # (kind, x, y, color)
        self.breaks = []      # (kind, rect, pos)


ZONES = {
    "any": (0.0, 0.0, 1.0, 1.0), "top": (0.0, 0.0, 1.0, 0.32), "bottom": (0.0, 0.6, 1.0, 0.4),
    "left": (0.0, 0.0, 0.3, 1.0), "right": (0.7, 0.0, 0.3, 1.0), "center": (0.3, 0.3, 0.4, 0.4),
    "centerc": (0.4645, 0.36, 0.0, 0.0), "topc": (0.4, 0.0, 0.2, 0.04),
}


def _pick(zone, w, h, mw, mh, rnd):
    if zone == "edge":
        side = rnd.choice("tblr")
        if side == "t":
            x, y = rnd.uniform(0, mw - w), rnd.uniform(0, 50)
        elif side == "b":
            x, y = rnd.uniform(0, mw - w), rnd.uniform(mh - 50 - h, mh - h)
        elif side == "l":
            x, y = rnd.uniform(0, 50), rnd.uniform(0, mh - h)
        else:
            x, y = rnd.uniform(mw - 50 - w, mw - w), rnd.uniform(0, mh - h)
    else:
        zx, zy, zw, zh = ZONES[zone]
        x = zx * mw + rnd.uniform(0, max(1, zw * mw - w))
        y = zy * mh + rnd.uniform(0, max(1, zh * mh - h))
    x = int(max(4, min(mw - w - 4, x)) // 4 * 4)
    y = int(max(4, min(mh - h - 4, y)) // 4 * 4)
    return x, y


def build_layout(data, bounds, spawn, rnd):
    L = Layout()
    mw, mh = bounds.size
    for op in data.get("ground", []):
        if op[0] == "river":
            ry, rh = int(op[1] * mh), op[2]
            L.water.append(pygame.Rect(0, ry, mw, rh))
        elif op[0] == "bridge":
            river = L.water[0]
            L.bridges.append(pygame.Rect(int(op[1] * mw) - 24, river.y - 8, 48, river.h + 16))
    keep = pygame.Rect(0, 0, 170, 130)
    keep.center = (int(spawn.x), int(spawn.y))
    for spec in data.get("props", []):
        kind, count = spec[0], spec[1]
        zone = spec[2] if len(spec) > 2 else "any"
        if kind in BREAKABLE:
            w, h = BREAKABLE[kind][:2]
            solid = "full"
        else:
            w, h, solid, _, anims = PROPS[kind]
        for _ in range(count):
            for _try in range(80):
                x, y = _pick(zone, w, h, mw, mh, rnd)
                art = pygame.Rect(x, y, w, h)
                if art.colliderect(keep):
                    continue
                if solid:
                    if art.inflate(14, 14).collidelist(L.solid_art) != -1:
                        continue
                    if art.collidelist(L.water) != -1 or art.inflate(10, 10).collidelist(L.bridges) != -1:
                        continue
                else:
                    if art.collidelist(L.solid_art) != -1 or art.collidelist(L.bridges) != -1:
                        continue
                if kind in BREAKABLE:
                    L.solid_art.append(art)
                    L.walls.append(art.copy())
                    L.breaks.append((kind, L.walls[-1], V(art.center)))
                    break
                L.placed.append((kind, x, y))
                if solid:
                    L.solid_art.append(art)
                    if solid == "full":
                        L.walls.append(art.copy())
                    elif solid == "trunk":
                        L.walls.append(pygame.Rect(x + w * 0.38, y + h - 10, max(4, w * 0.24), 8))
                    else:
                        L.walls.append(pygame.Rect(x + 2, y + h * 0.4, w - 4, h * 0.6))
                for k, ox, oy, col in anims:
                    L.anims.append((k, x + ox, y + oy, col))
                break
    return L


# ---------------------------------------------------------------- floor rendering
def render_floor(data, bounds, L, tile, rnd):
    mw, mh = bounds.size
    s = pygame.Surface((mw, mh))
    for x in range(0, mw, 16):
        for y in range(0, mh, 16):
            s.blit(tile, (x, y))
    base = tile.get_at((3, 3))[:3]
    for op in data.get("ground", []):
        k = op[0]
        if k == "mud":
            for _ in range(op[1]):
                d_mud(s, rnd.randrange(mw - 40), rnd.randrange(mh - 20), rnd)
        elif k == "puddle":
            for _ in range(op[1]):
                d_puddle(s, rnd.randrange(mw - 34), rnd.randrange(mh - 14), rnd)
        elif k == "road":
            ry = int(op[1] * mh)
            pygame.draw.rect(s, (46, 48, 54), (0, ry, mw, 60))
            pygame.draw.rect(s, (96, 98, 104), (0, ry, mw, 3))
            pygame.draw.rect(s, (96, 98, 104), (0, ry + 57, mw, 3))
            for x in range(0, mw, 32):
                pygame.draw.rect(s, (220, 190, 60), (x, ry + 29, 18, 2))
            for _ in range(10):
                pygame.draw.line(s, (30, 30, 34), (rnd.randrange(mw), ry + rnd.randrange(60)), (rnd.randrange(mw), ry + rnd.randrange(60)))
        elif k == "grid":
            c = shade(base, 0.7)
            for x in range(0, mw, 32):
                pygame.draw.line(s, c, (x, 0), (x, mh))
            for y in range(0, mh, 32):
                pygame.draw.line(s, c, (0, y), (mw, y))
            for x in range(0, mw, 32):
                for y in range(0, mh, 32):
                    R(s, shade(base, 1.35), x + 2, y + 2, 2, 2)
        elif k == "stripes":
            for yy in (int(mh * 0.5), int(mh * 0.8)):
                for x in range(0, mw, 12):
                    pygame.draw.line(s, (200, 170, 40), (x, yy), (x + 8, yy + 8), 3)
                    pygame.draw.line(s, (20, 20, 24), (x + 6, yy), (x + 14, yy + 8), 3)
        elif k == "river":
            r = L.water[0]
            pygame.draw.rect(s, (86, 70, 46), (0, r.y - 8, mw, r.h + 16))
            pygame.draw.rect(s, (36, 64, 102), r)
            for _ in range(r.w * r.h // 200):
                x, y = r.x + rnd.randrange(r.w), r.y + rnd.randrange(r.h)
                pygame.draw.line(s, (86, 128, 176), (x, y), (x + 6, y))
            for x in range(0, mw, 6):
                R(s, (48, 38, 26), x, r.y - 8 + rnd.randrange(3), 3, 2)
                R(s, (48, 38, 26), x, r.bottom + 5 + rnd.randrange(3), 3, 2)
        elif k == "conduits":
            c = (mw // 2, int(mh * 0.36) + 54)
            for fx, fy in CAPSULE_SPOTS:
                p = (int(fx * mw), int(fy * mh))
                pygame.draw.line(s, (20, 18, 30), c, p, 9)
                pygame.draw.line(s, (50, 150, 170), c, p, 3)
                pygame.draw.circle(s, (30, 28, 44), p, 20)
                pygame.draw.circle(s, (80, 230, 200), p, 20, 2)
                pygame.draw.circle(s, (50, 150, 170), p, 12, 1)
    for br in L.bridges:
        pygame.draw.rect(s, (60, 44, 28), br.inflate(4, 0))
        for yy in range(br.y, br.bottom, 4):
            pygame.draw.rect(s, (136, 98, 60) if (yy // 4) % 2 else (120, 84, 50), (br.x, yy, br.w, 3))
        for yy in range(br.y, br.bottom, 14):
            R(s, (80, 56, 34), br.x - 2, yy, 4, 5)
            R(s, (80, 56, 34), br.right - 2, yy, 4, 5)
        pygame.draw.line(s, (96, 70, 44), (br.x, br.y), (br.x, br.bottom), 2)
        pygame.draw.line(s, (96, 70, 44), (br.right - 1, br.y), (br.right - 1, br.bottom), 2)
    for kind, x, y in sorted(L.placed, key=lambda p: p[2] + PROPS[p[0]][1]):
        w, h = PROPS[kind][:2]
        if PROPS[kind][2]:
            sh = pygame.Surface((w, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (0, 0, 0, 90), (0, 0, w, 8))
            s.blit(sh, (x + 3, y + h - 5))
        PROPS[kind][3](s, x, y, random.Random(x * 7919 + y * 31))
    for kind, rect, pos in L.breaks:   # soft shadow under destructibles
        sh = pygame.Surface((rect.w, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 90), (0, 0, rect.w, 8))
        s.blit(sh, (rect.x + 2, rect.bottom - 4))
    pygame.draw.rect(s, DARK, s.get_rect(), 3)
    return s


# ---------------------------------------------------------------- ambient animation
class Ambient:
    def __init__(self, anims, water, rnd):
        self.items = [{"k": k, "p": V(x, y), "c": c, "ph": rnd.random() * 6.28, "on": True, "tm": rnd.random() * 2, "sp": rnd.random()}
                      for k, x, y, c in anims]
        self.puffs = []
        self.water = water
        self.t = 0.0
        self.rnd = rnd

    def visible(self, p, cam, pad=60):
        return -pad < p.x - cam.x < 480 + pad and -pad < p.y - cam.y < 270 + pad

    def update(self, dt, cam):
        self.t += dt
        for it in self.items:
            if not self.visible(it["p"], cam, 100):
                continue
            k = it["k"]
            if k in ("smoke", "steam"):
                it["sp"] -= dt
                if it["sp"] <= 0:
                    it["sp"] = 0.18 if k == "smoke" else 0.1
                    light = k == "steam"
                    self.puffs.append([V(it["p"]) + V(self.rnd.uniform(-3, 3), 0), V(self.rnd.uniform(-6, 6), -self.rnd.uniform(14, 26)),
                                       0.0, 2.6 if k == "smoke" else 3.2, light])
            elif k == "lamp":
                it["tm"] -= dt
                if it["tm"] <= 0:
                    it["on"] = self.rnd.random() > 0.3
                    it["tm"] = self.rnd.uniform(0.05, 0.5) if not it["on"] else self.rnd.uniform(0.3, 2.0)
        for pf in self.puffs:
            pf[0] += pf[1] * dt
            pf[2] += dt
        self.puffs = [pf for pf in self.puffs if pf[2] < pf[3]]

    def draw_ground(self, surf, cam):
        for r in self.water:
            n = r.w * r.h // 700
            for i in range(n):
                x = r.x + (i * 37 + self.t * (14 + (i % 3) * 8)) % r.w
                y = r.y + (i * 13) % r.h
                sx, sy = x - cam.x, y - cam.y
                if -8 < sx < 488 and -4 < sy < 274:
                    pygame.draw.line(surf, (150, 190, 230), (sx, sy), (sx + 5, sy))
        for it in self.items:
            p = it["p"] - cam
            if not (-30 < p.x < 510 and -30 < p.y < 300):
                continue
            k = it["k"]
            if k == "fire":
                f = math.sin(self.t * 12 + it["ph"])
                pygame.draw.polygon(surf, (230, 90, 20), [(p.x - 5, p.y), (p.x + 5, p.y), (p.x + f * 2, p.y - 11 - f * 2)])
                pygame.draw.polygon(surf, (255, 190, 50), [(p.x - 3, p.y), (p.x + 3, p.y), (p.x - f, p.y - 7)])
                pygame.draw.polygon(surf, (255, 245, 170), [(p.x - 1, p.y), (p.x + 1, p.y), (p.x, p.y - 4)])
                if self.rnd.random() < 0.1:
                    pygame.draw.rect(surf, (255, 200, 80), (p.x + self.rnd.randint(-6, 6), p.y - 12 - self.rnd.randint(0, 8), 1, 1))
            elif k == "blink" and math.sin(self.t * 6 + it["ph"]) > 0:
                pygame.draw.rect(surf, it["c"], (p.x - 1, p.y - 1, 3, 3))
            elif k == "bubbles":
                for b in range(3):
                    ph = (self.t * 0.7 + b * 0.33 + it["ph"]) % 1.0
                    pygame.draw.circle(surf, it["c"], (p.x - 5 + b * 5 + math.sin(ph * 9) * 2, p.y - ph * 28), 1)
            elif k == "lamp" and it["on"] is False:
                pass

    def draw_glow(self, layer, cam):
        for it in self.items:
            p = it["p"] - cam
            if not (-60 < p.x < 540 and -60 < p.y < 330):
                continue
            k, c = it["k"], it["c"]
            if k == "fire":
                f = 1 + 0.2 * math.sin(self.t * 11 + it["ph"])
                for rad, a in ((46, 22), (32, 36), (18, 56)):
                    pygame.draw.circle(layer, (255, 150, 40, a), p, int(rad * f))
            elif k == "lamp" and it["on"]:
                col = c or (255, 240, 190)
                for rad, a in ((34, 24), (20, 44)):
                    pygame.draw.circle(layer, (*col, a), p, rad)
            elif k == "pulse":
                f = 0.5 + 0.5 * math.sin(self.t * 3 + it["ph"])
                for rad, a in ((46, 16), (30, 26), (16, 40)):
                    pygame.draw.circle(layer, (*c, int(a * (0.6 + f * 0.8))), p, int(rad * (0.85 + f * 0.3)))
            elif k == "glow":
                pygame.draw.circle(layer, (*c, 30), p, 22)
                pygame.draw.circle(layer, (*c, 44), p, 12)
            elif k == "blink" and math.sin(self.t * 6 + it["ph"]) > 0:
                pygame.draw.circle(layer, (*it["c"], 60), p, 7)

    def draw_smoke(self, surf, cam):
        for pos, vel, age, life, light in self.puffs:
            k = age / life
            r = int(3 + k * 11)
            a = int(150 * (1 - k))
            if a <= 4:
                continue
            tmp = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            col = (220, 224, 230, a) if light else (70, 70, 76, a)
            pygame.draw.circle(tmp, col, (r, r), r)
            surf.blit(tmp, (pos.x - cam.x - r, pos.y - cam.y - r))
