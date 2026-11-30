"""Generates placeholder pixel art, sounds, music and level JSON. Safe to re-run; replace any file with your own art/audio."""
import array
import json
import math
import os
import random
import wave

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 22050


def P(*a):
    p = os.path.join(ROOT, *a)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


# ---------------------------------------------------------------- images
def outlined(s):
    w, h = s.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    for x in range(w):
        for y in range(h):
            c = s.get_at((x, y))
            if c[3] > 0:
                out.set_at((x, y), c)
            else:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and s.get_at((nx, ny))[3] > 0:
                        out.set_at((x, y), (12, 10, 16, 255))
                        break
    return out


def humanoid(sz, skin, cloth, accent, hat=None, extra=None, eye=(20, 20, 20)):
    s = pygame.Surface((sz, sz), pygame.SRCALPHA)
    u = sz / 16.0

    def R(x, y, w, h, c):
        pygame.draw.rect(s, c, (int(x * u), int(y * u), max(1, int(w * u)), max(1, int(h * u))))

    R(4, 6, 8, 6, cloth)
    R(3, 6, 2, 5, accent)
    R(11, 6, 2, 5, accent)
    R(5, 12, 2, 3, accent)
    R(9, 12, 2, 3, accent)
    R(5, 1, 6, 5, skin)
    if hat:
        R(5, 0, 6, 3, hat)
    R(6, 3, 1, 1, eye)
    R(9, 3, 1, 1, eye)
    if extra:
        extra(R)
    return outlined(s)


GREY = (160, 160, 170)
BROWN = (110, 70, 40)


def make_stills(sp):
    """Placeholder pixel-art cutscene stills. Never overwrites an existing file, so real art can replace them."""
    rnd = random.Random(11)

    def sc(name, k):
        im = sp[name]
        return pygame.transform.scale(im, (int(im.get_width() * k), int(im.get_height() * k)))

    def sky(s, top, bot):
        for y in range(135):
            f = y / 135.0
            pygame.draw.line(s, tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)), (0, y), (240, y))

    def rain(s, n=170):
        for _ in range(n):
            x, y = rnd.randrange(250), rnd.randrange(135)
            pygame.draw.line(s, (130, 150, 195), (x, y), (x - 2, y + 5))

    def bolt(s, x):
        pts = [(x, 0)]
        for y in range(8, 70, 8):
            x += rnd.randint(-7, 7)
            pts.append((x, y))
        pygame.draw.lines(s, (235, 240, 255), False, pts, 2)

    def put(s, im, cx, bottom):
        s.blit(im, (cx - im.get_width() // 2, bottom - im.get_height()))

    def end1(s):
        sky(s, (8, 10, 22), (34, 38, 62))
        bolt(s, 170)
        pygame.draw.rect(s, (38, 40, 52), (0, 100, 240, 35))
        for _ in range(8):
            pygame.draw.ellipse(s, (28, 30, 42), (rnd.randrange(240), rnd.randrange(104, 132), rnd.randint(14, 30), 5))
        put(s, pygame.transform.rotate(sc("voss2", 2.2), 90), 160, 122)
        put(s, sc("player", 4), 78, 124)
        rain(s)

    def end2(s):
        sky(s, (8, 12, 24), (26, 32, 52))
        pygame.draw.rect(s, (52, 54, 68), (10, 28, 120, 80))
        pygame.draw.rect(s, (30, 32, 44), (10, 28, 120, 80), 2)
        for wx in range(20, 120, 22):
            for wy in (38, 58, 78):
                pygame.draw.rect(s, (225, 195, 90) if rnd.random() < 0.4 else (28, 30, 40), (wx, wy, 12, 9))
        pygame.draw.rect(s, (36, 38, 48), (0, 106, 240, 29))
        pygame.draw.rect(s, (58, 58, 64), (122, 98, 10, 8))
        pygame.draw.rect(s, (255, 50, 50), (125, 95, 4, 3))
        put(s, sc("player", 3), 96, 114)
        put(s, sc("car", 2.4), 190, 112)
        rain(s)

    def end3(s):
        sky(s, (6, 8, 18), (40, 26, 30))
        for k in range(14):
            pygame.draw.circle(s, (255, 90 + k * 10, 20), (46 + (k % 4 - 2) * 14, 70 - k * 3), 22 - k)
        pygame.draw.rect(s, (30, 30, 40), (10, 78, 80, 28))
        pygame.draw.polygon(s, (40, 42, 52), [(0, 135), (240, 135), (240, 100), (0, 100)])
        pygame.draw.rect(s, (70, 70, 80), (0, 118, 240, 2))
        c = sc("car", 3.2)
        pygame.draw.polygon(s, (255, 240, 150), [(205, 112), (240, 104), (240, 124)])
        put(s, c, 160, 126)
        rain(s, 220)

    def cut4(s):
        sky(s, (8, 12, 26), (30, 36, 56))
        pygame.draw.rect(s, (36, 38, 48), (0, 96, 240, 39))
        for i, x in enumerate((172, 192, 212)):
            put(s, sc("elite_guard", 1.6), x, 98 + (i % 2) * 4)
        put(s, sc("voss", 2), 150, 100)
        for x in (12, 36, 60):
            put(s, sc("monster", 2.2), x, 128 - (x % 7))
        put(s, sc("player", 4.2), 118, 134)
        rain(s)

    for name, fn in (("end1", end1), ("end2", end2), ("end3", end3), ("cut4", cut4)):
        out = P("assets", "images", "cutscenes", name + ".png")
        if os.path.exists(out):
            continue
        s = pygame.Surface((240, 135))
        fn(s)
        pygame.image.save(pygame.transform.scale(s, (960, 540)), out)


def make_sprites():
    d = os.path.join("assets", "images")
    sp = {}
    sp["player"] = humanoid(16, (225, 180, 140), (50, 80, 60), (35, 55, 45), hat=(30, 30, 36),
                            extra=lambda R: (R(4, 6, 8, 1, (190, 40, 40)), R(12, 9, 3, 1, GREY)))
    sp["friend"] = humanoid(16, (225, 180, 140), (70, 90, 130), (50, 65, 100), hat=(60, 60, 80))
    sp["monster"] = humanoid(16, (90, 150, 70), (80, 60, 50), (70, 120, 55), eye=(255, 220, 0),
                             extra=lambda R: (R(1, 9, 1, 4, (235, 235, 235)), R(14, 9, 1, 4, (235, 235, 235))))
    sp["armed_monster"] = humanoid(16, (90, 150, 70), (90, 60, 50), (70, 120, 55), eye=(255, 220, 0),
                                   extra=lambda R: (R(14, 2, 2, 9, BROWN), R(13, 1, 4, 3, (90, 90, 95))))
    sp["zombie"] = humanoid(16, (130, 150, 120), (80, 85, 80), (110, 130, 100), eye=(200, 30, 30),
                            extra=lambda R: (R(1, 8, 1, 4, (210, 210, 200)), R(14, 8, 1, 4, (210, 210, 200))))
    sp["mutant_monster"] = humanoid(22, (130, 70, 150), (70, 40, 90), (110, 55, 130), eye=(255, 80, 80),
                                    extra=lambda R: (R(19, 2, 2, 13, BROWN), R(17, 1, 5, 5, (170, 170, 180)),
                                                     R(2, 0, 2, 3, (230, 230, 230)), R(18, 0, 2, 3, (230, 230, 230))))
    sp["soldier"] = humanoid(16, (225, 180, 140), (120, 110, 70), (95, 90, 55), hat=(80, 85, 60),
                             extra=lambda R: R(12, 9, 3, 1, (40, 40, 45)))
    sp["zombie_soldier"] = humanoid(16, (125, 150, 115), (110, 105, 70), (90, 90, 60), hat=(80, 85, 60),
                                    eye=(200, 30, 30), extra=lambda R: R(12, 9, 3, 1, (40, 40, 45)))
    sp["mutant_soldier"] = humanoid(16, (180, 80, 70), (115, 105, 70), (160, 70, 60), hat=(80, 85, 60),
                                    eye=(255, 230, 0),
                                    extra=lambda R: (R(1, 9, 1, 4, (235, 235, 235)), R(14, 9, 1, 4, (235, 235, 235))))
    sp["elite_guard"] = humanoid(18, (220, 175, 140), (35, 35, 45), (55, 55, 70), hat=(25, 25, 32),
                                 eye=(255, 40, 40), extra=lambda R: (R(5, 3, 6, 1, (255, 40, 40)), R(4, 6, 8, 2, (150, 130, 50))))
    sp["mini_elite"] = humanoid(20, (220, 175, 140), (50, 30, 30), (80, 45, 45), hat=(30, 20, 20),
                                eye=(255, 40, 40), extra=lambda R: (R(5, 3, 6, 1, (255, 40, 40)), R(4, 6, 8, 2, (190, 160, 60)), R(13, 4, 2, 9, GREY)))
    sp["elite_boss"] = humanoid(26, (220, 175, 140), (25, 25, 35), (45, 45, 60), hat=(15, 15, 20),
                                eye=(255, 40, 40), extra=lambda R: (R(4, 6, 8, 2, (210, 170, 50)), R(2, 5, 3, 3, (210, 170, 50)), R(11, 5, 3, 3, (210, 170, 50)), R(14, 2, 2, 12, GREY)))
    sp["voss"] = humanoid(26, (215, 170, 135), (30, 40, 80), (22, 28, 60), hat=(20, 20, 30),
                          eye=(255, 30, 30), extra=lambda R: (R(3, 6, 10, 2, (160, 30, 40)), R(4, 8, 8, 6, (22, 28, 60)), R(14, 2, 2, 12, (190, 190, 210)), R(5, 3, 6, 1, (255, 30, 30))))
    # robot
    r = pygame.Surface((18, 18), pygame.SRCALPHA)
    pygame.draw.rect(r, (120, 125, 135), (3, 4, 12, 10))
    pygame.draw.rect(r, (80, 85, 95), (4, 1, 10, 5))
    pygame.draw.rect(r, (255, 40, 40), (6, 3, 6, 2))
    pygame.draw.rect(r, (70, 70, 80), (1, 6, 3, 6))
    pygame.draw.rect(r, (70, 70, 80), (14, 6, 3, 6))
    pygame.draw.rect(r, (40, 40, 45), (14, 8, 4, 2))
    pygame.draw.rect(r, (60, 60, 68), (5, 14, 3, 3))
    pygame.draw.rect(r, (60, 60, 68), (10, 14, 3, 3))
    sp["robot"] = outlined(r)
    # --- elite mutant guards + mutant Voss
    sp["armored_guard"] = humanoid(24, (150, 150, 160), (90, 92, 105), (70, 72, 84), hat=(60, 62, 74), eye=(255, 60, 60),
                                   extra=lambda R: (R(0, 5, 5, 9, (140, 145, 160)), R(1, 6, 3, 7, (110, 115, 130)),
                                                    R(14, 3, 2, 11, BROWN), R(12, 1, 6, 4, (170, 170, 180))))
    sp["sniper_guard"] = humanoid(18, (170, 150, 130), (40, 44, 50), (30, 32, 38), hat=(25, 28, 32), eye=(255, 230, 60),
                                  extra=lambda R: (R(9, 8, 8, 1, (20, 20, 24)), R(8, 9, 3, 1, (60, 60, 68)), R(15, 7, 1, 2, (200, 60, 60))))
    w = pygame.Surface((22, 14), pygame.SRCALPHA)
    pygame.draw.ellipse(w, (110, 110, 120), (4, 3, 14, 8))
    pygame.draw.ellipse(w, (130, 130, 140), (14, 2, 7, 7))
    pygame.draw.polygon(w, (110, 110, 120), [(16, 2), (18, 0), (19, 3)])
    pygame.draw.polygon(w, (110, 110, 120), [(0, 5), (5, 4), (5, 8)])
    pygame.draw.rect(w, (255, 220, 0), (18, 4, 2, 1))
    for lx in (6, 9, 13, 16):
        pygame.draw.rect(w, (80, 80, 90), (lx, 10, 2, 3))
    pygame.draw.rect(w, (140, 230, 80), (20, 8, 1, 2))
    pygame.draw.rect(w, (140, 230, 80), (21, 9, 1, 2))
    sp["fast_guard"] = outlined(w)
    sp["fly_guard"] = humanoid(24, (200, 170, 190), (80, 50, 110), (60, 35, 90), hat=(40, 25, 60), eye=(255, 100, 200),
                               extra=lambda R: (R(-0, 2, 5, 9, (150, 100, 190)), R(19, 2, 5, 9, (150, 100, 190)),
                                                R(1, 3, 3, 6, (190, 140, 230)), R(20, 3, 3, 6, (190, 140, 230)), R(13, 10, 2, 2, (70, 90, 60))))
    sp["voss2"] = humanoid(34, (110, 170, 90), (30, 40, 80), (22, 28, 60), hat=(20, 20, 30), eye=(255, 30, 30),
                           extra=lambda R: (R(1, 4, 2, 7, (40, 120, 70)), R(13, 4, 2, 7, (40, 120, 70)),
                                            R(0, 9, 3, 3, (60, 150, 80)), R(13, 9, 3, 3, (60, 150, 80)),
                                            R(-0, 2, 2, 13, BROWN), R(-1, 1, 4, 4, (170, 170, 180)),
                                            R(14, 0, 2, 15, (200, 200, 220)), R(5, 3, 6, 1, (255, 30, 30)),
                                            R(3, 6, 10, 2, (160, 30, 40))))
    # car (for the ending)
    c = pygame.Surface((48, 24), pygame.SRCALPHA)
    pygame.draw.rect(c, (150, 40, 40), (2, 8, 44, 10))
    pygame.draw.rect(c, (130, 30, 30), (12, 2, 24, 8))
    pygame.draw.rect(c, (140, 190, 220), (14, 4, 9, 5))
    pygame.draw.rect(c, (140, 190, 220), (25, 4, 9, 5))
    pygame.draw.rect(c, (30, 30, 34), (7, 16, 8, 7))
    pygame.draw.rect(c, (30, 30, 34), (33, 16, 8, 7))
    pygame.draw.rect(c, (255, 240, 150), (44, 10, 3, 3))
    sp["car"] = outlined(c)
    # pickups
    h = pygame.Surface((10, 10), pygame.SRCALPHA)
    pygame.draw.rect(h, (235, 235, 235), (0, 0, 10, 10))
    pygame.draw.rect(h, (210, 30, 40), (4, 1, 2, 8))
    pygame.draw.rect(h, (210, 30, 40), (1, 4, 8, 2))
    sp["pickup_health"] = outlined(h)
    g = pygame.Surface((10, 10), pygame.SRCALPHA)
    pygame.draw.circle(g, (70, 90, 60), (5, 6), 4)
    pygame.draw.rect(g, (180, 180, 180), (4, 0, 3, 3))
    sp["pickup_grenade"] = outlined(g)
    for k, v in sp.items():
        pygame.image.save(v, P(d, k + ".png"))
    make_stills(sp)

    # tiles
    themes = {
        "camp": (62, 56, 46), "forest": (58, 52, 34), "village": (68, 62, 58), "bridge": (60, 78, 52),
        "mountain": (172, 182, 198), "fortress": (60, 56, 70), "interior": (52, 46, 54), "roof": (44, 50, 64),
        "outpost": (70, 64, 56), "quarantine": (58, 62, 66), "underlab": (44, 58, 64), "power": (68, 62, 58),
        "core": (36, 30, 50),
    }
    rnd = random.Random(5)
    for name, base in themes.items():
        t = pygame.Surface((16, 16))
        for x in range(16):
            for y in range(16):
                k = rnd.randint(-7, 7)
                t.set_at((x, y), tuple(max(0, min(255, b + k)) for b in base))
        pygame.image.save(t, P(d, "floor_" + name + ".png"))
        w = pygame.Surface((16, 16))
        wc = tuple(min(255, int(b * 1.5) + 25) for b in base)
        w.fill(wc)
        pygame.draw.rect(w, tuple(int(c * 0.6) for c in wc), (0, 0, 16, 16), 1)
        pygame.draw.line(w, tuple(int(c * 0.7) for c in wc), (0, 8), (15, 8))
        pygame.draw.line(w, tuple(int(c * 0.7) for c in wc), (8, 0), (8, 7))
        pygame.draw.line(w, tuple(int(c * 0.7) for c in wc), (4, 8), (4, 15))
        pygame.image.save(w, P(d, "wall_" + name + ".png"))


# ---------------------------------------------------------------- audio
def write_wav(rel, samples):
    with wave.open(P("assets", rel), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(array.array("h", [max(-32767, min(32767, int(x * 32767))) for x in samples]).tobytes())


def noise(dur, vol, decay, lp=0.0, rise=0.0):
    n = int(SR * dur)
    out = []
    prev = 0.0
    for i in range(n):
        t = i / SR
        v = random.uniform(-1, 1)
        prev = prev * lp + v * (1 - lp)
        e = math.exp(-decay * t)
        if rise:
            e *= min(1.0, t / rise)
        out.append(prev * e * vol)
    return out


def tone(f0, f1, dur, vol, shape="sq", decay=6):
    n = int(SR * dur)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = f0 + (f1 - f0) * (i / n)
        ph += f / SR
        if shape == "sq":
            v = 1.0 if (ph % 1) < 0.5 else -1.0
        elif shape == "saw":
            v = 2 * (ph % 1) - 1
        else:
            v = math.sin(2 * math.pi * ph)
        out.append(v * math.exp(-decay * t) * vol)
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


def cat(*tracks):
    out = []
    for t in tracks:
        out += t
    return out


def make_sfx():
    random.seed(1)
    S = write_wav
    S("sfx/pistol.wav", mix(noise(0.14, 0.7, 28, 0.3), tone(220, 60, 0.12, 0.5, "sq", 25)))
    S("sfx/rifle.wav", mix(noise(0.10, 0.6, 35, 0.4), tone(180, 50, 0.09, 0.5, "sq", 30)))
    S("sfx/shotgun.wav", mix(noise(0.35, 0.9, 11, 0.5), tone(140, 40, 0.3, 0.6, "sq", 14)))
    S("sfx/enemy_shot.wav", mix(noise(0.1, 0.4, 30, 0.5), tone(130, 60, 0.1, 0.35, "sq", 25)))
    S("sfx/slash.wav", noise(0.2, 0.55, 8, 0.8, rise=0.06))
    S("sfx/explosion.wav", noise(0.9, 1.0, 4.5, 0.9))
    S("sfx/hit.wav", tone(260, 110, 0.07, 0.45, "sq", 20))
    S("sfx/hurt.wav", tone(160, 70, 0.22, 0.6, "saw", 8))
    S("sfx/die.wav", tone(170, 40, 0.35, 0.5, "saw", 6))
    S("sfx/dash.wav", noise(0.2, 0.5, 10, 0.6, rise=0.08))
    S("sfx/click.wav", tone(900, 900, 0.04, 0.4, "sq", 40))
    S("sfx/select.wav", cat(tone(500, 500, 0.06, 0.4, "sq", 20), tone(800, 800, 0.1, 0.4, "sq", 15)))
    S("sfx/pickup.wav", tone(500, 1100, 0.15, 0.4, "sq", 10))
    S("sfx/reload.wav", cat(tone(300, 300, 0.03, 0.5, "sq", 50), [0.0] * 3000, tone(450, 450, 0.04, 0.5, "sq", 50)))
    S("sfx/beep.wav", tone(1000, 1000, 0.06, 0.35, "sq", 25))
    S("sfx/potion.wav", tone(90, 500, 1.0, 0.5, "saw", 1.5))
    S("sfx/win.wav", cat(tone(400, 400, 0.12, 0.4), tone(500, 500, 0.12, 0.4), tone(650, 650, 0.12, 0.4), tone(800, 800, 0.35, 0.4, "sq", 4)))
    S("sfx/thunder.wav", noise(2.2, 0.9, 1.6, 0.97, rise=0.15))
    S("sfx/rain.wav", noise(4.0, 0.5, 0.0, 0.55))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


def make_track(name, bpm, roots, intervals, lead_oct, drums, seed, lead_vol=0.12):
    rnd = random.Random(seed)
    beat = 60.0 / bpm
    bass, lead, drum = [], [], []
    for root in roots:
        for b in range(4):  # beats per chord
            bass += tone(midi(root - 12), midi(root - 12), beat, 0.22, "tri", 1.5)
            for h in range(2):
                note = root + lead_oct + rnd.choice(intervals)
                lead += tone(midi(note), midi(note), beat / 2, lead_vol, "sq", 5)
            if drums:
                kick = tone(120, 40, beat / 2, 0.45, "sin", 12) + [0.0] * int(SR * beat / 2)
                hat = [0.0] * int(SR * beat / 2) + noise(beat / 2, 0.12, 40, 0.2)
                drum += [a + b for a, b in zip(kick, hat)] if len(kick) == len(hat) else kick
    write_wav("music/" + name + ".wav", mix(bass, lead, drum or [0.0]))


def make_music():
    make_track("menu", 66, [57, 53, 55, 52], [0, 3, 7, 12], 12, False, 1, 0.08)
    make_track("level", 104, [57, 53, 55, 52], [0, 3, 7, 10, 12], 12, True, 2, 0.09)
    make_track("boss", 144, [50, 46, 48, 45], [0, 3, 7, 10, 12], 12, True, 3, 0.11)


# ---------------------------------------------------------------- levels
LEVELS = [
    (1, "Rainy Camp", "camp", (640, 400), True, [{"monster": 3}, {"monster": 5}, {"monster": 7}], ["rifle", "grenade"],
     "Reward: Assault Rifle (1) + Grenades (4)"),
    (2, "Muddy Forest", "forest", (700, 440), True, [{"armed_monster": 3}, {"monster": 3, "armed_monster": 3}, {"armed_monster": 7}], ["melee"],
     "Reward: Melee weapon (3)"),
    (3, "Ruined Village", "village", (740, 460), True, [{"monster": 4, "zombie": 2}, {"zombie": 5, "monster": 3}, {"zombie": 7, "monster": 4}], ["shotgun"],
     "Reward: Shotgun (1) - swap in the loadout screen"),
    (4, "River Bridge", "bridge", (800, 400), True, [{"soldier": 3, "monster": 3}, {"soldier": 4, "monster": 4}, {"soldier": 6, "monster": 5}], [], ""),
    (5, "Camp Fall - Elite Soldier", "camp", (820, 500), True, [{"soldier": 3, "mutant_soldier": 2}, {"elite_boss": 1, "soldier": 2, "mutant_soldier": 2}], [], ""),
    (6, "Mountain Pass", "mountain", (880, 520), True,
     [{"monster": 4, "zombie": 3, "soldier": 3}, {"mutant_monster": 2, "mutant_soldier": 3, "soldier": 2},
      {"mini_elite": 1, "mutant_monster": 2, "monster": 3, "zombie": 3, "mutant_soldier": 2}], [], ""),
    (7, "Fortress Outskirts", "fortress", (920, 540), True,
     [{"monster": 4, "zombie": 4, "soldier": 4}, {"mutant_monster": 3, "mutant_soldier": 3, "soldier": 3},
      {"mini_elite": 1, "mutant_monster": 3, "monster": 3, "zombie": 3, "mutant_soldier": 3, "soldier": 2}], [], ""),
    (8, "Fortress Interior", "interior", (960, 560), False,
     [{"robot": 2, "monster": 3, "zombie": 3, "soldier": 3}, {"robot": 2, "mutant_monster": 3, "mutant_soldier": 3, "soldier": 3},
      {"mini_elite": 1, "robot": 2, "mutant_monster": 3, "monster": 3, "zombie": 3, "mutant_soldier": 3}], [], ""),
    (9, "Storm Rooftop", "roof", (980, 560), True,
     [{"robot": 3, "monster": 3, "zombie": 3, "soldier": 4}, {"robot": 3, "mutant_monster": 4, "mutant_soldier": 3, "soldier": 3, "zombie": 3},
      {"mini_elite": 1, "robot": 3, "mutant_monster": 3, "monster": 3, "zombie": 3, "mutant_soldier": 3, "soldier": 3}], [], ""),
    (10, "Captain Voss", "roof", (1100, 640), True,
     [{"robot": 2, "mutant_monster": 2, "soldier": 3, "zombie": 3, "monster": 3, "mutant_soldier": 2, "mini_elite": 1}, {"voss": 1}], [], ""),
]


EXTRA = {
    1: dict(name="Rainy Camp", theme="camp", map=[760, 480], rain=True, weather="", ground=[["mud", 8]],
            props=[["cave", 1, "topc"], ["tent", 5], ["campfire", 2], ["sleepbag", 6], ["tree", 11, "edge"], ["rock", 7]]),
    2: dict(name="Muddy Forest", theme="forest", map=[800, 500], rain=True, weather="", ground=[["mud", 14], ["puddle", 12]],
            props=[["tree_tall", 8], ["tree_med", 8], ["tree_small", 8], ["root", 11], ["bones", 7], ["rock", 3]]),
    3: dict(name="Ruined Village", theme="village", map=[820, 520], rain=True, weather="", ground=[["puddle", 8]],
            props=[["house", 5], ["car", 4], ["debris", 10], ["furniture", 9], ["barrel", 3]]),
    4: dict(name="River Bridge", theme="bridge", map=[840, 480], rain=True, weather="",
            ground=[["river", 0.4, 84], ["bridge", 0.3], ["bridge", 0.7]],
            props=[["barrel", 8], ["plant", 16], ["platform", 4], ["rock", 3]]),
    5: dict(name="Abandoned Military Outpost", theme="outpost", map=[880, 540], rain=True, weather="ash", ground=[["puddle", 6]],
            props=[["flag", 6], ["sign", 7], ["jeep", 3], ["heli", 1], ["tank", 2], ["rock", 2], ["barrel", 4]]),
    6: dict(name="Mountain Pass", theme="mountain", map=[920, 540], rain=False, weather="snow", ground=[],
            props=[["bigrock", 8], ["pine", 16], ["bush", 10], ["ropebridge", 2], ["rock", 5]]),
    7: dict(name="Abandoned Quarantine District", theme="quarantine", map=[1000, 600], rain=True, weather="", ground=[["road", 0.55]],
            props=[["apartment", 3, "top"], ["hospital", 1, "top"], ["shop", 2, "top"], ["shop", 1, "bottom"], ["car", 5], ["bus", 2],
                   ["truck", 2], ["roadsign", 5], ["trash", 10], ["lamp", 8]]),
    8: dict(name="Underground Research Facility", theme="underlab", map=[1000, 600], rain=False, weather="", ground=[["grid"], ["stripes"]],
            props=[["labroom", 3, "top"], ["elevator", 2], ["generator", 4], ["spectank", 6], ["tube", 8], ["cube", 3], ["docs", 10]]),
    9: dict(name="Contaminated Power Plant", theme="power", map=[1060, 620], rain=True, weather="spores", ground=[["grid"]],
            props=[["cooling", 2, "top"], ["metalplat", 4], ["reactor", 2], ["generator", 3], ["turbine", 2], ["pipe", 9],
                   ["crate", 8], ["panel", 4]]),
    10: dict(name="The Mutation Core", theme="core", map=[1100, 660], rain=False, weather="spores", ground=[["grid"], ["conduits"]],
             props=[["core", 1, "centerc"], ["pillar", 8], ["breakgen", 3], ["switch", 3], ["energygen", 3], ["tube", 6]]),
}


def make_levels():
    for lid, name, theme, size, rain, waves, reward, rtext in LEVELS:
        d = {"id": lid, "name": name, "theme": theme, "map": list(size), "rain": rain, "waves": waves,
             "reward": reward, "reward_text": rtext}
        d.update(EXTRA[lid])
        with open(P("levels", "level%02d.json" % lid), "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)


def make_rigged_sprites():
    """Generate high-craft animated character & weapon sprites from tools/sprites.py."""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import sprites as sp_mod
    count = 0
    for name, anim, idx, surf in sp_mod.all_characters():
        if anim == "idle" and idx == 0:
            pygame.image.save(surf, P("assets", "images", name + ".png"))
        pygame.image.save(surf, P("assets", "images", "%s_%s%d.png" % (name, anim, idx)))
        count += 1
    for kind in ("pistol", "rifle", "shotgun", "knife", "grenade"):
        out = P("assets", "images", "weapon_%s.png" % kind)
        if kind == "shotgun" or not os.path.exists(out):
            pygame.image.save(sp_mod.weapon_sprite(kind), out)
    print("  rigged sprites generated: %d frames" % count)


def generate(force=False):
    pygame.init()
    pygame.display.set_mode((1, 1))
    make_levels()
    make_sprites()
    make_rigged_sprites()
    make_sfx()
    make_music()


if __name__ == "__main__":
    generate()
    print("assets generated")
