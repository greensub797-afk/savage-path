import json
import math
import os
import random
import pygame
from . import gfx
from .settings import path, W, H, MAX_LEVEL, save_settings
from .story import ENDING


def draw_panel(surf, r, accent=(196, 48, 52), alpha=205, border=(72, 64, 92)):
    """Tactical dark-glass panel with steel frame and corner brackets."""
    r = pygame.Rect(r)
    bg = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
    bg.fill((12, 10, 20, alpha))
    surf.blit(bg, r.topleft)
    pygame.draw.rect(surf, border, r, 1)
    # 4 corner L-brackets
    L = 6
    x0, y0, x1, y1 = r.left, r.top, r.right - 1, r.bottom - 1
    for a, b, c in (
        ((x0, y0 + L), (x0, y0), (x0 + L, y0)),
        ((x1 - L, y0), (x1, y0), (x1, y0 + L)),
        ((x0, y1 - L), (x0, y1), (x0 + L, y1)),
        ((x1 - L, y1), (x1, y1), (x1, y1 - L)),
    ):
        pygame.draw.line(surf, accent, a, b, 1)
        pygame.draw.line(surf, accent, b, c, 1)


def draw_title(surf, title, y=42, size=50, color=(224, 54, 58)):
    """Stylized title with heavy shadow, crimson highlight and tactical underline."""
    cx = W // 2
    for ox, oy, col in ((2, 3, (12, 6, 12)), (-1, 2, (48, 10, 16)), (1, -1, (90, 16, 22))):
        gfx.text(surf, title, (cx + ox, y + oy), size, col, center=True, shadow=False)
    r = gfx.text(surf, title, (cx, y), size, color, center=True, shadow=False)
    # decorative bar below title
    bw = min(W - 80, max(160, r.w + 26))
    uy = r.bottom + 3
    pygame.draw.line(surf, (90, 28, 36), (cx - bw // 2, uy), (cx + bw // 2, uy), 1)
    pygame.draw.line(surf, (220, 62, 62), (cx - bw // 4, uy), (cx + bw // 4, uy), 1)
    pygame.draw.polygon(surf, (238, 186, 68), [(cx, uy - 2), (cx + 3, uy), (cx, uy + 2), (cx - 3, uy)])
    return r


class Scene:
    cursor = True

    def event(self, ev):
        pass

    def update(self, dt):
        pass

    def draw(self, surf):
        pass


class Backdrop:
    """Atmospheric stormy battlefield skyline with rain, lightning, splashes and vignette."""

    def __init__(self, game, top=(10, 12, 24), bottom=(34, 24, 40), skyline=True):
        self.bg = gfx.gradient(top, bottom)
        self.t = 0.0
        self.rain = gfx.Rain(160)
        self.light = gfx.Lightning(game.audio)
        self.splashes = [[random.uniform(0, W), random.uniform(222, H - 6), random.uniform(0, 1)] for _ in range(18)]
        self.embers = [[random.uniform(0, W), random.uniform(120, H), random.uniform(12, 26), random.uniform(0, 6.28)] for _ in range(22)]
        self.skyline = skyline
        if skyline:
            self._bake_skyline()

    def _bake_skyline(self):
        s = self.bg
        # subtle storm cloud glow in upper center
        glow = pygame.Surface((W, H), pygame.SRCALPHA)
        for rad, a in ((160, 14), (110, 18), (65, 22)):
            pygame.draw.ellipse(glow, (120, 50, 62, a), (W // 2 - rad, 24 - rad // 3, rad * 2, rad))
        s.blit(glow, (0, 0))
        # distant mountain / jagged ruins layer 1
        pts1 = [(0, 230), (0, 195), (38, 174), (72, 186), (110, 162), (146, 182), (190, 170),
                (238, 184), (288, 160), (332, 178), (376, 166), (424, 182), (462, 172), (W, 188), (W, 230)]
        pygame.draw.polygon(s, (20, 18, 30), pts1)
        # closer ruined outpost / fortress silhouettes
        sil = (13, 12, 20)
        for x, y, w, h in ((14, 186, 26, 44), (48, 196, 18, 34), (92, 180, 22, 50), (356, 184, 28, 46), (402, 176, 30, 54), (446, 192, 24, 38)):
            pygame.draw.rect(s, sil, (x, y, w, h))
            # broken roofline notch
            pygame.draw.polygon(s, (20, 18, 30), [(x + 4, y), (x + w - 4, y), (x + w // 2, y + 6)])
            # occasional faint lit window
            if (x + h) % 3 == 0:
                pygame.draw.rect(s, (180, 72, 52), (x + 6, y + 10, 3, 4))
        # wet battlefield ground strip
        pygame.draw.rect(s, (12, 11, 18), (0, 222, W, H - 222))
        pygame.draw.line(s, (42, 34, 48), (0, 222), (W, 222))
        # subtle top/bottom vignette
        vig = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(18):
            a = int(110 * (1 - i / 18.0))
            pygame.draw.line(vig, (4, 4, 8, a), (0, i), (W, i))
            pygame.draw.line(vig, (4, 4, 8, a), (0, H - 1 - i), (W, H - 1 - i))
        s.blit(vig, (0, 0))

    def update(self, dt):
        self.t += dt
        self.rain.update(dt)
        self.light.update(dt)
        for sp in self.splashes:
            sp[2] += dt * 2.2
            if sp[2] >= 1.0:
                sp[0] = random.uniform(10, W - 10)
                sp[1] = random.uniform(225, H - 8)
                sp[2] = 0.0
        for e in self.embers:
            e[1] -= e[2] * dt
            e[0] += math.sin(e[3] + self.t * 2) * 10 * dt
            if e[1] < 40:
                e[1] = H + 4
                e[0] = random.uniform(0, W)

    def draw(self, surf):
        surf.blit(self.bg, (0, 0))
        if self.skyline:
            for sx, sy, p in self.splashes:
                rx = int(2 + p * 6)
                pygame.draw.ellipse(surf, (76, 86, 114), (sx - rx, sy - 1, rx * 2, 3), 1)
            for ex, ey, _, ph in self.embers:
                c = (235, 110, 56) if int(ph * 10) % 2 == 0 else (150, 240, 76)
                pygame.draw.rect(surf, c, (ex, ey, 1, 1))

    def draw_fx(self, surf):
        self.rain.draw(surf)
        self.light.draw(surf)


class MenuScene(Scene):
    def __init__(self, game, title, items, back=None, subtitle=""):
        self.game, self.title, self.items, self.back, self.subtitle = game, title, items, back, subtitle
        self.sel = 0
        self.rects = []
        self.t = 0.0
        self.bd = Backdrop(game)

    def choose(self, i):
        self.game.audio.play("select")
        self.items[i][1]()

    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(self.items)
                self.game.audio.play("click", 0.6)
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(self.items)
                self.game.audio.play("click", 0.6)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.choose(self.sel)
            elif ev.key == pygame.K_ESCAPE and self.back:
                self.back()
        elif ev.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos) and self.sel != i:
                    self.sel = i
                    self.game.audio.play("click", 0.4)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos):
                    self.choose(i)

    def update(self, dt):
        self.t += dt
        self.bd.update(dt)

    def draw(self, surf):
        self.bd.draw(surf)

        # ---- Flanking live animated character showcase (drawn under rain for atmosphere)
        bob = int(round(math.sin(self.t * 3.0) * 1.5))
        # Left: Rogan (bulky armored hero + rifle)
        p_frame = gfx.anim_frame("player", "walk", int(self.t * 3.5) % 4) if int(self.t) % 4 == 0 else "player"
        p_sc = gfx.img_fit(p_frame, 112, 88)
        px, py = 64, 224
        pygame.draw.ellipse(surf, (8, 8, 12), (px - 24, py - 4, 48, 10))
        surf.blit(p_sc, (px - p_sc.get_width() // 2, py - p_sc.get_height() + 8 + bob))
        if gfx.has_img("weapon_rifle"):
            wi2 = gfx.img_fit("weapon_rifle", 46, 24)
            surf.blit(wi2, (px - 6, py - 38 + bob))
        gfx.text(surf, "ROGAN", (px, py + 11), 12, (195, 200, 215), center=True)

        # Right: Captain Voss (large & imposing, facing left toward Rogan, toxic aura!)
        v_frame = "voss"
        vim = gfx.flipped(v_frame)
        vx, vy = W - 72, 226
        pygame.draw.ellipse(surf, (8, 8, 12), (vx - 30, vy - 5, 60, 12))
        # subtle green aura under Voss's feet
        pulse = int(4 + math.sin(self.t * 4) * 3)
        pygame.draw.ellipse(surf, (84, 180, 48), (vx - 26 - pulse, vy - 4, 52 + pulse * 2, 10), 1)
        surf.blit(vim, (vx - vim.get_width() // 2, vy - vim.get_height() + 6 - bob))
        gfx.text(surf, "CAPT. VOSS", (vx, vy + 11), 12, (168, 240, 96), center=True)

        self.bd.draw_fx(surf)

        # ---- Title emblem
        tr = draw_title(surf, self.title, y=38, size=50)
        if self.subtitle:
            gfx.text(surf, self.subtitle.upper(), (W // 2, tr.bottom + 14), 13, (195, 185, 205), center=True)

        # ---- Centered tactical menu panel
        n = len(self.items)
        row_h = 23 if n >= 5 else 25
        pw = 204
        ph = n * row_h + 16
        px0 = W // 2 - pw // 2
        py0 = 102 if n >= 5 else (104 if n >= 4 else 116)
        draw_panel(surf, (px0, py0, pw, ph), accent=(208, 52, 56), alpha=208)

        self.rects = []
        for i, (label, _) in enumerate(self.items):
            by = py0 + 8 + i * row_h
            btn = pygame.Rect(px0 + 10, by, pw - 20, row_h - 4)
            sel = i == self.sel
            lbl = label() if callable(label) else label
            if sel:
                hi = pygame.Surface((btn.w, btn.h), pygame.SRCALPHA)
                hi.fill((176, 42, 46, 120))
                surf.blit(hi, btn.topleft)
                pygame.draw.rect(surf, (238, 188, 72), btn, 1)
                pygame.draw.rect(surf, (238, 188, 72), (btn.x, btn.y, 3, btn.h))
                pulse_x = int(math.sin(self.t * 8) * 1.5)
                gfx.text(surf, ">>", (btn.x + 12 + pulse_x, btn.centery), 15, (255, 224, 110), center=True)
                gfx.text(surf, "<<", (btn.right - 12 - pulse_x, btn.centery), 15, (255, 224, 110), center=True)
            else:
                pygame.draw.rect(surf, (24, 20, 34), btn)
                pygame.draw.rect(surf, (52, 48, 68), btn, 1)
            gfx.text(surf, lbl, btn.center, 18, (255, 236, 150) if sel else (196, 198, 214), center=True)
            self.rects.append(btn)

        # ---- Footer bar
        done_n = len(self.game.save.get("completed", []))
        gfx.text(surf, "W/S: Navigate   Enter/Click: Select", (W // 2, H - 11), 11, (140, 140, 165), center=True)
        if done_n > 0:
            gfx.text(surf, "MISSIONS: %d/%d" % (done_n, MAX_LEVEL), (W - 8, H - 11), 11, (168, 225, 115), right=True)


class SettingsScene(Scene):
    ROWS = ["Background Music", "Music", "Sound Effects", "Effects", "Back"]

    def __init__(self, game, back):
        self.game, self.back = game, back
        self.sel = 0
        self.bd = Backdrop(game)
        self.rects = []

    def adjust(self, row, d):
        s = self.game.settings
        if row == 0:
            s["music_volume"] = round(max(0, min(1, s["music_volume"] + d * 0.1)), 2)
        elif row == 1 and d:
            s["music_on"] = not s["music_on"]
        elif row == 2:
            s["sfx_volume"] = round(max(0, min(1, s["sfx_volume"] + d * 0.1)), 2)
        elif row == 3 and d:
            s["sfx_on"] = not s["sfx_on"]
        self.game.audio.apply()
        save_settings(s)
        if row in (2, 3):
            self.game.audio.play("pickup")

    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % 5
                self.game.audio.play("click", 0.5)
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % 5
                self.game.audio.play("click", 0.5)
            elif ev.key in (pygame.K_LEFT, pygame.K_a):
                self.adjust(self.sel, -1)
            elif ev.key in (pygame.K_RIGHT, pygame.K_d):
                self.adjust(self.sel, 1)
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.sel == 4:
                    self.back()
                else:
                    self.adjust(self.sel, 1 if self.sel in (1, 3) else 0)
            elif ev.key == pygame.K_ESCAPE:
                self.back()
        elif ev.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos):
                    self.sel = i
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos):
                    self.sel = i
                    if i == 4:
                        self.back()
                    elif i in (1, 3):
                        self.adjust(i, 1)
                    else:
                        s = self.game.settings
                        v = round(max(0, min(1, (ev.pos[0] - 252) / 120)), 2)
                        s["music_volume" if i == 0 else "sfx_volume"] = v
                        self.game.audio.apply()
                        save_settings(s)
                        if i == 2:
                            self.game.audio.play("pickup")

    def update(self, dt):
        self.bd.update(dt)

    def draw(self, surf):
        self.bd.draw(surf)
        self.bd.draw_fx(surf)
        draw_title(surf, "SETTINGS", y=36, size=38)
        draw_panel(surf, (68, 76, 344, 162), accent=(208, 52, 56), alpha=210)
        s = self.game.settings
        self.rects = []
        for i, name in enumerate(self.ROWS):
            y = 90 + i * 27
            sel = i == self.sel
            col = (255, 234, 130) if sel else (196, 198, 214)
            if i == 4:
                btn = pygame.Rect(W // 2 - 58, y + 6, 116, 22)
                pygame.draw.rect(surf, (150, 38, 42) if sel else (26, 22, 36), btn)
                pygame.draw.rect(surf, (238, 188, 72) if sel else (68, 62, 86), btn, 1)
                gfx.text(surf, "BACK", btn.center, 17, col, center=True)
                self.rects.append(btn)
                continue
            row_r = pygame.Rect(82, y - 3, 316, 22)
            if sel:
                pygame.draw.rect(surf, (38, 26, 44), row_r)
                pygame.draw.rect(surf, (220, 170, 62), (row_r.x, row_r.y, 3, row_r.h))
            gfx.text(surf, name if i in (0, 2) else "   Audio Toggle", (92, y + 1), 16, col)
            if i in (0, 2):
                v = s["music_volume"] if i == 0 else s["sfx_volume"]
                bx, by, bw, bh = 252, y + 4, 108, 8
                pygame.draw.rect(surf, (26, 24, 38), (bx, by, bw, bh))
                pygame.draw.rect(surf, (224, 172, 58) if sel else (150, 66, 68), (bx, by, int(bw * v), bh))
                pygame.draw.rect(surf, (92, 84, 112), (bx, by, bw, bh), 1)
                # slider knob
                kx = bx + int(bw * v)
                pygame.draw.rect(surf, (255, 240, 185), (kx - 2, by - 2, 4, bh + 4))
                gfx.text(surf, "%d%%" % round(v * 100), (368, y + 2), 14, col)
            else:
                on = s["music_on"] if i == 1 else s["sfx_on"]
                pill = pygame.Rect(252, y, 48, 16)
                pygame.draw.rect(surf, (38, 104, 48) if on else (112, 32, 36), pill)
                pygame.draw.rect(surf, (132, 238, 116) if on else (238, 92, 92), pill, 1)
                gfx.text(surf, "ON" if on else "OFF", pill.center, 14, (235, 255, 225) if on else (255, 210, 210), center=True, shadow=False)
            self.rects.append(row_r)
        gfx.text(surf, "Left/Right: Adjust   Enter: Toggle   Esc: Back", (W // 2, H - 14), 12, (140, 142, 166), center=True)


BIOME_COLORS = [
    (128, 96, 64),   # 1 Rainy Camp
    (82, 140, 68),   # 2 Muddy Forest
    (168, 92, 66),   # 3 Ruined Village
    (66, 188, 178),  # 4 Underground Research Facility
    (226, 122, 48),  # 5 Contaminated Power Plant
    (152, 244, 62),  # 6 The Mutation Core (Final Boss)
]


class LevelSelectScene(Scene):
    def __init__(self, game, back=None):
        self.game = game
        self.back = back or game.goto_menu
        cur = game.save.get("continue_level", 1) if game.save.get("started") else game.save.get("max_level", 1)
        self.sel = min(MAX_LEVEL - 1, max(0, cur - 1))
        self.bd = Backdrop(game)
        self.names = []
        for i in range(1, MAX_LEVEL + 1):
            with open(path("levels", "level%02d.json" % i), "r", encoding="utf-8") as f:
                self.names.append(json.load(f)["name"])
        self.rects = [pygame.Rect(24 + (i % 2) * 222, 82 + (i // 2) * 48, 210, 36) for i in range(MAX_LEVEL)]

    def go(self, i):
        lid = i + 1
        s = self.game.save
        s["max_level"] = max(s.get("max_level", 1), lid)
        # Grant prior campaign weapon unlocks when skipping ahead to a later level
        needed = []
        if lid >= 2:
            needed += ["rifle", "grenade"]
        if lid >= 3:
            needed += ["melee"]
        if lid >= 4:
            needed += ["shotgun"]
        for item in needed:
            if item not in s["unlocked"]:
                s["unlocked"].append(item)
        self.game.audio.play("select")
        self.game.start_level(lid)

    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.back()
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 2) % MAX_LEVEL
                self.game.audio.play("click", 0.5)
            elif ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 2) % MAX_LEVEL
                self.game.audio.play("click", 0.5)
            elif ev.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                self.sel ^= 1
                self.game.audio.play("click", 0.5)
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.go(self.sel)
        elif ev.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos) and self.sel != i:
                    self.sel = i
                    self.game.audio.play("click", 0.35)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos):
                    self.go(i)

    def update(self, dt):
        self.bd.update(dt)

    def draw(self, surf):
        self.bd.draw(surf)
        self.bd.draw_fx(surf)
        draw_title(surf, "SELECT LEVEL", y=34, size=36)
        completed = set(self.game.save.get("completed", []))
        for i, r in enumerate(self.rects):
            done = (i + 1) in completed
            sel = i == self.sel
            accent = BIOME_COLORS[i]
            card = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            card.fill((34, 24, 42, 220) if sel else (16, 14, 24, 200))
            surf.blit(card, r.topleft)
            # left biome color bar
            pygame.draw.rect(surf, accent, (r.x, r.y, 4, r.h))
            border = (248, 206, 86) if sel else (98, 90, 122)
            pygame.draw.rect(surf, border, r, 2 if sel else 1)
            # level number badge
            badge = pygame.Rect(r.x + 8, r.y + 8, 20, 20)
            pygame.draw.rect(surf, accent, badge)
            gfx.text(surf, "%02d" % (i + 1), badge.center, 14, (16, 14, 20), center=True, shadow=False)
            # name & status tag
            col = (255, 236, 140) if sel else (216, 218, 232)
            lbl = self.names[i]
            fsize = 12 if len(lbl) > 22 else 14
            gfx.text(surf, lbl, (r.x + 34, r.y + (12 if fsize == 12 else 11)), fsize, col)
            if done:
                gfx.text(surf, "OK", (r.right - 14, r.centery), 11, (148, 242, 92), center=True)
            elif i == MAX_LEVEL - 1:
                gfx.text(surf, "BOSS", (r.right - 18, r.centery), 10, (244, 86, 78), center=True)
        gfx.text(surf, "All Levels Unlocked   Enter/Click: Play   Esc: Back", (W // 2, H - 13), 12, (142, 144, 168), center=True)


class LoadoutScene(Scene):
    def __init__(self, game, lid):
        self.game, self.lid = game, lid
        self.opts = [
            ("rifle", "ASSAULT RIFLE", "Auto fire, versatile range", (0.55, 0.92, 0.95)),
            ("shotgun", "SHOTGUN", "7 pellets, devastating close", (0.95, 0.35, 0.30)),
        ]
        self.sel = 0 if game.save["primary"] == "rifle" else 1
        self.bd = Backdrop(game)

    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                self.sel ^= 1
                self.game.audio.play("click")
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.game.save["primary"] = self.opts[self.sel][0]
                self.game.audio.play("select")
                self.game.play_level(self.lid)
            elif ev.key == pygame.K_ESCAPE:
                self.game.goto_menu()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i in range(2):
                if pygame.Rect(34 + i * 214, 78, 198, 144).collidepoint(ev.pos):
                    self.sel = i
                    self.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    def update(self, dt):
        self.bd.update(dt)

    def draw(self, surf):
        self.bd.draw(surf)
        self.bd.draw_fx(surf)
        draw_title(surf, "WEAPON LOADOUT", y=34, size=34)
        for i, (key, name, desc, stats) in enumerate(self.opts):
            r = pygame.Rect(34 + i * 214, 78, 198, 144)
            sel = i == self.sel
            draw_panel(surf, r, accent=(248, 200, 74) if sel else (92, 82, 108), alpha=220 if sel else 185)
            col = (255, 232, 128) if sel else (165, 168, 186)
            gfx.text(surf, name, (r.centerx, r.y + 18), 19, col, center=True)
            # weapon showcase box
            box = pygame.Rect(r.x + 18, r.y + 32, r.w - 36, 42)
            pygame.draw.rect(surf, (18, 16, 28), box)
            pygame.draw.rect(surf, (66, 62, 86), box, 1)
            if gfx.has_img("weapon_" + key):
                wi2 = gfx.img_fit("weapon_" + key, box.w - 18, box.h - 6)
                surf.blit(wi2, (box.centerx - wi2.get_width() // 2, box.centery - wi2.get_height() // 2))
            gfx.text(surf, desc, (r.centerx, r.y + 84), 12, (190, 192, 210), center=True)
            # stat bars
            for si, (sname, sval) in enumerate(zip(("DMG", "RATE", "MAG"), stats)):
                sy = r.y + 98 + si * 13
                gfx.text(surf, sname, (r.x + 18, sy), 11, (160, 162, 180), shadow=False)
                pygame.draw.rect(surf, (24, 22, 36), (r.x + 56, sy + 2, 120, 6))
                pygame.draw.rect(surf, (232, 178, 62) if sel else (120, 128, 152), (r.x + 56, sy + 2, int(120 * sval), 6))
        gfx.text(surf, "Left/Right: Pick   Enter/Click: Deploy", (W // 2, H - 14), 12, (148, 150, 174), center=True)


class StoryScene(Scene):
    def __init__(self, game, pages, done):
        self.game, self.pages, self.done = game, pages, done
        self.i = 0
        self.n = 0.0
        self.bd = Backdrop(game, (6, 8, 18), (22, 20, 34), skyline=False)
        game.audio.music("menu")
        game.audio.rain(True)

    _big = {}

    def big(self, name):
        if name not in StoryScene._big:
            if not gfx.has_img(name):
                return None
            im = gfx.img(name)
            w, h = im.get_size()
            # Keep exact integer multiples (like 960x540 -> 480x270) crisp nearest-neighbor!
            fn = pygame.transform.smoothscale if (w % W != 0 or h % H != 0) and w > W * 1.5 else pygame.transform.scale
            StoryScene._big[name] = fn(im, (W, H))
        return StoryScene._big[name]

    def advance(self):
        text = self.pages[self.i][0]
        if self.n < len(text):
            self.n = len(text)
            return
        self.i += 1
        self.n = 0
        if self.i >= len(self.pages):
            self.done()

    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.advance()
            elif ev.key == pygame.K_ESCAPE:
                self.done()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.advance()

    def update(self, dt):
        self.bd.update(dt)
        self.n += 38 * dt

    def draw(self, surf):
        self.bd.draw(surf)
        text, sprites = self.pages[self.i]
        if sprites and sprites[0].startswith("cutscenes/"):
            big = self.big(sprites[0])
            if big:
                surf.blit(big, (0, 0))
            sprites = []
        for k, name in enumerate(sprites):
            raw = gfx.img(name)
            sc = max(1.0, min(2.5, 96.0 / max(raw.get_width(), raw.get_height(), 1)))
            im = pygame.transform.scale(raw, (int(raw.get_width() * sc), int(raw.get_height() * sc)))
            x = W // 2 + (k - (len(sprites) - 1) / 2) * 110 - im.get_width() / 2
            surf.blit(im, (x, 120 - im.get_height() / 2))
        self.bd.draw_fx(surf)
        draw_panel(surf, (18, 186, W - 36, 68), accent=(208, 52, 56), alpha=220)
        shown = text[: int(self.n)]
        words, line, y = shown.split(" "), "", 195
        for w in words:
            if gfx.font(16).size(line + w)[0] > W - 64:
                gfx.text(surf, line, (30, y), 16)
                y += 16
                line = ""
            line += w + " "
        gfx.text(surf, line, (30, y), 16)
        gfx.text(surf, "Enter / Click: Next   Esc: Skip", (W - 28, 240), 11, (148, 150, 174), right=True)


class ListScene(MenuScene):
    pass


class ResultScene(Scene):
    """Level complete / game over / pause overlays."""

    def __init__(self, game, title, lines, items, behind=None, color=(224, 54, 58)):
        self.game = game
        self.menu = MenuScene(game, title, items)
        self.lines, self.behind, self.color = lines, behind, color
        self.menu.bd = Backdrop(game)

    def event(self, ev):
        self.menu.event(ev)

    def update(self, dt):
        self.menu.update(dt)

    def draw(self, surf):
        if self.behind:
            self.behind.draw(surf)
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((6, 6, 12, 185))
            surf.blit(ov, (0, 0))
        else:
            self.menu.bd.draw(surf)
            self.menu.bd.draw_fx(surf)

        n = len(self.menu.items)
        pw = 250
        ph = 64 + len(self.lines) * 16 + n * 26
        px0 = W // 2 - pw // 2
        py0 = (H - ph) // 2
        draw_panel(surf, (px0, py0, pw, ph), accent=self.color, alpha=224)
        gfx.text(surf, self.menu.title, (W // 2, py0 + 24), 34, self.color, center=True)
        pygame.draw.line(surf, (78, 66, 94), (px0 + 18, py0 + 42), (px0 + pw - 18, py0 + 42))
        y_cur = py0 + 50
        for l in self.lines:
            gfx.text(surf, l, (W // 2, y_cur), 14, (206, 208, 224), center=True)
            y_cur += 16
        y_cur += 4
        self.menu.rects = []
        for i, (label, _) in enumerate(self.menu.items):
            btn = pygame.Rect(px0 + 24, y_cur + i * 26, pw - 48, 22)
            sel = i == self.menu.sel
            lbl = label() if callable(label) else label
            pygame.draw.rect(surf, (150, 38, 42) if sel else (24, 20, 34), btn)
            pygame.draw.rect(surf, (242, 194, 76) if sel else (64, 58, 82), btn, 1)
            gfx.text(surf, ("> %s <" if sel else "%s") % lbl, btn.center, 18,
                     (255, 236, 140) if sel else (196, 198, 214), center=True)
            self.menu.rects.append(btn)


class EndingScene(Scene):
    """Three still images with text, then THE END with scrolling Assets & Credits."""

    def __init__(self, game, done):
        self.game, self.done = game, done
        self.stage = 0
        self.scroll = 0.0
        self.bd = Backdrop(game, (10, 14, 28), (30, 30, 48))
        self.story = StoryScene(game, ENDING, lambda: self._finish())
        try:
            with open(path("CREDITS.txt"), "r", encoding="utf-8") as f:
                self.credits = [ln.rstrip("\r\n") for ln in f]
        except OSError:
            self.credits = ["SAVAGE PATH - Original Art & Audio"]
        game.audio.music("menu")

    def _finish(self):
        self.stage = 1
        self.scroll = 0.0
        self.game.audio.play("win")

    def event(self, ev):
        if self.stage == 0:
            self.story.event(ev)
        elif ev.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self.done()

    def update(self, dt):
        self.bd.update(dt)
        if self.stage == 0:
            self.story.update(dt)
        else:
            self.scroll += 18.0 * dt
            total_h = len(self.credits) * 13 + 120
            if self.scroll > total_h:
                self.scroll = 0.0

    def draw(self, surf):
        if self.stage == 0:
            self.story.draw(surf)
            return
        self.bd.draw(surf)
        self.bd.draw_fx(surf)
        draw_title(surf, "THE END", y=28, size=42, color=(238, 238, 246))
        gfx.text(surf, "Thanks for playing SAVAGE PATH", (W // 2, 58), 14, (206, 208, 226), center=True)

        # Scrolling Assets & Credits panel from CREDITS.txt
        box = pygame.Rect(34, 74, W - 68, H - 102)
        draw_panel(surf, box, accent=(208, 52, 56), alpha=195)
        clip = surf.get_clip()
        surf.set_clip(box.inflate(-6, -6))
        y0 = box.bottom - int(self.scroll)
        for i, line in enumerate(self.credits):
            y = y0 + i * 13
            if y < box.top - 14 or y > box.bottom + 4:
                continue
            if line.endswith(":") or (line and line[0].isdigit() and "." in line[:4]):
                col = (248, 206, 86)
            elif line.startswith("-") or line.startswith("="):
                col = (182, 224, 152) if line.startswith("-") else (120, 70, 80)
            else:
                col = (210, 212, 226)
            gfx.text(surf, line, (box.x + 10, y), 11, col, shadow=False)
        surf.set_clip(clip)
        gfx.text(surf, "Press any key to return to menu", (W // 2, H - 14), 12, (150, 152, 178), center=True)
