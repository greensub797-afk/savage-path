import json
import math
import random
import pygame
from pygame.math import Vector2 as V
from . import gfx, props
from .settings import path, W, H
from .entities import Player, Enemy, Bullet, Bomb, Pickup, Breakable, GUNS, move_with_walls, DEFS


class PlayScene:
    cursor = False

    def __init__(self, game, lid):
        self.game = game
        self.lid = lid
        self.audio = game.audio
        with open(path("levels", "level%02d.json" % lid), "r", encoding="utf-8") as f:
            self.data = json.load(f)
        mw, mh = self.data["map"]
        self.bounds = pygame.Rect(0, 0, mw, mh)
        self.rng = random.Random(lid * 77)
        spawn = V(mw / 2, mh - 50)
        self.walls = []
        self.water, self.bridges, self.ripples, self.breakables = [], [], [], []
        self.amb = None
        if "props" in self.data:
            lay = props.build_layout(self.data, self.bounds, spawn, self.rng)
            self.walls, self.water, self.bridges = lay.walls, lay.water, lay.bridges
            self.floor = props.render_floor(self.data, self.bounds, lay, gfx.img("floor_" + self.data["theme"]), self.rng)
            self.amb = props.Ambient(lay.anims, self.water, self.rng)
            self.breakables = [Breakable(k, p, r) for k, r, p in lay.breaks]
        else:
            self.build_walls(spawn)
            self.floor = self.build_floor()
        s = game.save
        self.player = Player(spawn, s["unlocked"], s["primary"])
        self.enemies, self.bullets, self.bombs, self.pickups, self.parts, self.slashes = [], [], [], [], [], []
        self.waves = []
        self.capsules = []
        self.hatched = 0
        self.guard_limit = 2
        self.special_t = 0.0
        self.cam = V(spawn.x - W / 2, mh - H)
        self.t = 0.0
        self.wave = -1
        self.next_wave = 2.5
        self.complete = False
        self.done_t = 0.0
        self.dead_t = 0.0
        self.shake = 0.0
        self.banner_txt = ""
        self.banner_t = 0.0
        self.rain = gfx.Rain() if self.data["rain"] else None
        weather = self.data.get("weather", "")
        self.flakes = gfx.Flakes(weather) if weather else None
        self.light = gfx.Lightning(self.audio) if self.data["rain"] else None
        self.layer = pygame.Surface((W, H), pygame.SRCALPHA)
        self.audio.music("level")
        self.audio.rain(self.data["rain"])
        self.banner("LEVEL %d - %s" % (lid, self.data["name"]), 3.0)

    # ---- helpers
    def banner(self, txt, t=2.5):
        self.banner_txt = txt
        self.banner_t = t

    def targets(self):
        """Destructible things the player's attacks can hit (capsules, generators, switches)."""
        return [c for c in self.capsules + self.breakables if not c.dead]

    def in_water(self, pos):
        return any(w.collidepoint(pos) for w in self.water) and not any(b.collidepoint(pos) for b in self.bridges)

    def place_capsules(self):
        """Voss's potion phase: four capsules, one per elite guard. They hatch one after another unless destroyed."""
        from .entities import Capsule
        w, h = self.bounds.size
        spots = props.CAPSULE_SPOTS
        for (fx, fy), kind, t in zip(spots, ["armored_guard", "sniper_guard", "fast_guard", "fly_guard"], [12, 24, 36, 48]):
            pos = V(w * fx, h * fy)
            for _ in range(30):
                if not any(r.inflate(30, 30).collidepoint(pos) for r in self.walls):
                    break
                pos += V(random.uniform(-20, 20), random.uniform(-20, 20))
            self.capsules.append(Capsule(pos, kind, t))
        self.hatched = 0

    def capsule_resolved(self, capsule, hatched):
        if hatched:
            self.hatched += 1
            if not self.capsules or all(c.dead for c in self.capsules):
                guards = sum(1 for e in self.enemies if not e.dead and e.d.get("guard"))
                if guards >= 3:
                    self.special_t = 14.0
                    self.banner("SPECIAL: ALL GUARDS ATTACK TOGETHER!", 3.0)

    def move(self, ent, delta):
        if getattr(ent, "fly", False):
            p = ent.pos + delta
            ent.pos = V(max(ent.r, min(self.bounds.w - ent.r, p.x)), max(ent.r, min(self.bounds.h - ent.r, p.y)))
            return
        ent.pos = move_with_walls(ent.pos, delta, ent.r, self.walls, self.bounds)

    def guard_slot(self, who):
        """Limit how many elite guards attack at once (all four only during Voss's special sequence)."""
        busy = sum(1 for e in self.enemies if e is not who and not e.dead and e.d.get("guard") and e.state in ("wind", "dash"))
        return busy < self.guard_limit

    def alive_count(self):
        return sum(1 for e in self.enemies if not e.dead)

    def fx(self, pos, color, n, speed):
        for _ in range(n):
            a = random.uniform(0, 6.28)
            v = V(math.cos(a), math.sin(a)) * random.uniform(0.2, 1) * speed
            self.parts.append([V(pos), v, random.uniform(0.2, 0.5), color, random.choice([1, 2])])

    def stain(self, pos):
        pygame.draw.circle(self.floor, (85, 12, 18), (int(pos.x), int(pos.y)), random.randint(2, 4))

    def explode(self, pos, radius, dmg, hurt_player, hurt_enemies):
        self.audio.play("explosion")
        self.shake = max(self.shake, 7)
        self.fx(pos, (255, 170, 60), 28, 150)
        self.fx(pos, (90, 90, 90), 14, 80)
        pygame.draw.circle(self.floor, (25, 22, 22), (int(pos.x), int(pos.y)), int(radius * 0.5))
        if hurt_player and (self.player.pos - pos).length() < radius + self.player.r:
            self.player.hurt(dmg, self)
        if hurt_enemies:
            for c in list(self.capsules):
                if not c.dead and (c.pos - pos).length() < radius + c.r:
                    c.hurt(dmg, self)
            for e in list(self.enemies):
                if not e.dead and (e.pos - pos).length() < radius + e.r:
                    e.hurt(dmg, self)

    def spawn(self, kind, pos=None):
        if pos is None:
            for _ in range(40):
                p = V(random.uniform(30, self.bounds.w - 30), random.uniform(30, self.bounds.h - 30))
                if (p - self.player.pos).length() > 170 and not any(w.inflate(24, 24).collidepoint(p) for w in self.walls):
                    pos = p
                    break
            if pos is None:
                pos = V(40, 40)
        pos = V(pos)
        pos.x = max(24, min(self.bounds.w - 24, pos.x))
        pos.y = max(24, min(self.bounds.h - 24, pos.y))
        e = Enemy(kind, pos)
        self.enemies.append(e)
        if DEFS[kind].get("boss"):
            self.fx(pos, (255, 80, 60), 22, 140)
            self.fx(pos, (158, 255, 72), 18, 120)
            self.shake = max(self.shake, 5)
            self.audio.play("potion", 0.55)
        elif DEFS[kind].get("guard"):
            self.fx(pos, (158, 255, 72), 14, 100)
        else:
            self.fx(pos, (110, 220, 90), 5, 55)

    def spawn_wave(self):
        wave = self.data["waves"][self.wave]
        boss = False
        for kind, n in wave.items():
            if DEFS[kind].get("boss"):
                boss = True
            for _ in range(n):
                self.spawn(kind)
        self.banner("WAVE %d/%d" % (self.wave + 1, len(self.data["waves"])), 2.0)
        if boss:
            self.audio.music("boss")
            self.banner("VOSS: \"I can't believe you survived...\"" if "voss" in wave else "BOSS!", 3.0)

    def build_walls(self, spawn):
        mw, mh = self.bounds.size
        for _ in range(60):
            if len(self.walls) >= 5 + self.lid:
                break
            w, h = 16 * self.rng.choice([1, 2, 3]), 16 * self.rng.choice([1, 2, 3])
            x = self.rng.randrange(2, (mw - w) // 16 - 1) * 16
            y = self.rng.randrange(2, (mh - h) // 16 - 1) * 16
            r = pygame.Rect(x, y, w, h)
            if r.inflate(110, 110).collidepoint(spawn):
                continue
            if r.inflate(40, 40).collidelist(self.walls) != -1:
                continue
            self.walls.append(r)

    def build_floor(self):
        th = self.data["theme"]
        mw, mh = self.bounds.size
        s = pygame.Surface((mw, mh))
        tile = gfx.img("floor_" + th)
        for x in range(0, mw, 16):
            for y in range(0, mh, 16):
                s.blit(tile, (x, y))
        if self.data["rain"]:
            for _ in range(mw * mh // 4000):
                pygame.draw.ellipse(s, tuple(max(0, c - 14) for c in tile.get_at((3, 3))[:3]),
                                    (self.rng.randrange(mw), self.rng.randrange(mh), self.rng.randint(8, 22), self.rng.randint(4, 9)))
        wt = gfx.img("wall_" + th)
        for w in self.walls:
            sh = pygame.Surface(w.size, pygame.SRCALPHA)
            sh.fill((0, 0, 0, 90))
            s.blit(sh, (w.x + 3, w.y + 3))
            for x in range(w.x, w.right, 16):
                for y in range(w.y, w.bottom, 16):
                    s.blit(wt, (x, y))
            pygame.draw.rect(s, (12, 10, 16), w, 1)
        pygame.draw.rect(s, (12, 10, 16), s.get_rect(), 3)
        return s

    # ---- scene api
    def event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.game.pause(self)
            else:
                self.player.key(ev.key, self)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.player.fire_pressed = True

    def update(self, dt):
        self.t += dt
        if self.special_t > 0:
            self.special_t -= dt
        self.guard_limit = 4 if self.special_t > 0 else 2
        if self.rain:
            self.rain.update(dt)
        if self.flakes:
            self.flakes.update(dt)
        if self.amb:
            self.amb.update(dt, self.cam)
        for rp in self.ripples:
            rp[1] += dt
        self.ripples = [rp for rp in self.ripples if rp[1] < 0.5]
        if self.light:
            self.light.update(dt)
        self.banner_t = max(0.0, self.banner_t - dt)
        p = self.player
        if not p.dead:
            p.update(dt, self)
        else:
            self.dead_t += dt
            if self.dead_t > 1.6:
                self.game.game_over(self.lid)
                return
        for e in list(self.enemies):
            if not e.dead:
                e.update(dt, self)
        live = [e for e in self.enemies if not e.dead]
        for i, a in enumerate(live):
            for b in live[i + 1:]:
                v = a.pos - b.pos
                dist = v.length()
                if 0 < dist < a.r + b.r:
                    push = v.normalize() * ((a.r + b.r - dist) * 0.5)
                    self.move(a, push)
                    self.move(b, -push)
        for lst in (self.bullets, self.bombs, self.pickups, self.waves, self.capsules, self.breakables):
            for o in list(lst):
                o.update(dt, self)
        for s in self.slashes:
            s[2] -= dt
        for q in self.parts:
            q[0] += q[1] * dt
            q[1] *= 0.92
            q[2] -= dt
        self.slashes = [s for s in self.slashes if s[2] > 0]
        self.parts = [q for q in self.parts if q[2] > 0]
        self.enemies = [e for e in self.enemies if not e.dead]
        self.bullets = [b for b in self.bullets if not b.dead]
        self.bombs = [b for b in self.bombs if not b.dead]
        self.pickups = [b for b in self.pickups if not b.dead]
        self.waves = [b for b in self.waves if not b.dead]
        self.capsules = [b for b in self.capsules if not b.dead]
        self.breakables = [b for b in self.breakables if not b.dead]
        if not self.complete and not p.dead and self.alive_count() == 0:
            self.next_wave -= dt
            if self.next_wave <= 0:
                self.wave += 1
                if self.wave >= len(self.data["waves"]):
                    self.complete = True
                    self.audio.play("win")
                    self.banner("AREA CLEARED", 3.0)
                else:
                    self.spawn_wave()
                    self.next_wave = 2.5
        if self.complete:
            self.done_t += dt
            if self.done_t > 3.2 and not self.bombs:
                self.game.level_complete(self.lid)
                return
        self.shake = max(0.0, self.shake - 30 * dt)
        target = p.pos - V(W / 2, H / 2)
        target.x = max(0, min(self.bounds.w - W, target.x))
        target.y = max(0, min(self.bounds.h - H, target.y))
        self.cam += (target - self.cam) * min(1.0, 8 * dt)

    def draw(self, surf):
        off = V(random.uniform(-1, 1), random.uniform(-1, 1)) * self.shake if self.shake else V()
        cam = V(round(self.cam.x), round(self.cam.y)) + off
        surf.blit(self.floor, (-cam.x, -cam.y))
        if self.amb:
            self.amb.draw_ground(surf, cam)
        for rp in self.ripples:
            k = rp[1] / 0.5
            pygame.draw.ellipse(surf, (170, 205, 240), (rp[0].x - cam.x - 3 - k * 7, rp[0].y - cam.y - 1 - k * 3, 6 + k * 14, 2 + k * 6), 1)
        self.layer.fill((0, 0, 0, 0))
        if self.amb:
            self.amb.draw_glow(self.layer, cam)
        for e in self.enemies:
            if e.tele and not e.dead:
                prog = 1 - max(0.0, e.t) / max(0.01, e.wind_total)
                col = (255, 30, 30, int(60 + 110 * prog))
                edge = (255, 140, 120, 230)
                if e.tele[0] == "circle":
                    c = e.tele[1] - cam
                    pygame.draw.circle(self.layer, col, c, e.tele[2])
                    pygame.draw.circle(self.layer, edge, c, e.tele[2], 1)
                else:
                    a, b = e.tele[1] - cam, e.tele[2] - cam
                    pygame.draw.line(self.layer, col if e.tele[3] > 3 else (255, 40, 40, 200), a, b, e.tele[3])
        for b in self.bombs:
            b.draw(surf, cam, self.layer)
        for w in self.waves:
            w.draw(surf, cam, self.layer)
        surf.blit(self.layer, (0, 0))
        for pk in self.pickups:
            pk.draw(surf, cam)
        for c in self.capsules + self.breakables:
            c.draw(surf, cam, self.t)
        ents = [(e.pos.y, e) for e in self.enemies] + [(self.player.pos.y, self.player)]
        for _, e in sorted(ents, key=lambda x: x[0]):
            e.draw(surf, cam, self.t)
        for b in self.bullets:
            b.draw(surf, cam)
        for s in self.slashes:
            k = s[2] / 0.15
            pts = [s[0] - cam + V(math.cos(s[1] + math.radians(a)), math.sin(s[1] + math.radians(a))) * 24
                   for a in range(-60, 61, 20)]
            pygame.draw.lines(surf, (240, 240, 255), False, pts, 2 if k > 0.5 else 1)
        for q in self.parts:
            pygame.draw.rect(surf, q[3], (q[0].x - cam.x, q[0].y - cam.y, q[4], q[4]))
        if self.amb:
            self.amb.draw_smoke(surf, cam)
        if self.rain:
            self.rain.draw(surf)
        if self.flakes:
            self.flakes.draw(surf)
        if self.light:
            self.light.draw(surf)
        self.draw_hud(surf)
        m = pygame.mouse.get_pos()
        c = (255, 80, 80)
        pygame.draw.circle(surf, c, m, 5, 1)
        pygame.draw.line(surf, c, (m[0] - 8, m[1]), (m[0] - 3, m[1]))
        pygame.draw.line(surf, c, (m[0] + 3, m[1]), (m[0] + 8, m[1]))
        pygame.draw.line(surf, c, (m[0], m[1] - 8), (m[0], m[1] - 3))
        pygame.draw.line(surf, c, (m[0], m[1] + 3), (m[0], m[1] + 8))

    def draw_hud(self, surf):
        p = self.player

        # ---- Top-left tactical player plate
        plate = pygame.Surface((152, 34), pygame.SRCALPHA)
        plate.fill((12, 10, 20, 185))
        pygame.draw.rect(plate, (76, 66, 92, 220), (0, 0, 152, 34), 1)
        pygame.draw.rect(plate, (186, 46, 52), (0, 0, 3, 34))
        surf.blit(plate, (5, 5))

        # Pixel heart + segmented HP bar
        hx, hy = 12, 11
        for ox, oy in ((0,0),(1,0),(3,0),(4,0),(0,1),(1,1),(2,1),(3,1),(4,1),(1,2),(2,2),(3,2),(2,3)):
            surf.set_at((hx + ox, hy + oy), (235, 56, 66))
        hp_x, hp_y, hp_w, hp_h = 20, 10, 102, 8
        pygame.draw.rect(surf, (32, 10, 14), (hp_x, hp_y, hp_w, hp_h))
        frac = max(0.0, p.hp / p.max_hp)
        bar_c = (218, 44, 54) if frac > 0.35 else (246, 154, 34) if frac > 0.18 else (255, 62, 62)
        pygame.draw.rect(surf, bar_c, (hp_x, hp_y, int(hp_w * frac), hp_h))
        pygame.draw.rect(surf, (255, 130, 130), (hp_x, hp_y, int(hp_w * frac), 2))
        for seg in range(1, 10):
            sx = hp_x + seg * hp_w // 10
            pygame.draw.line(surf, (14, 10, 18), (sx, hp_y), (sx, hp_y + hp_h - 1))
        pygame.draw.rect(surf, (12, 10, 16), (hp_x, hp_y, hp_w, hp_h), 1)
        gfx.text(surf, "%d" % max(0, int(p.hp)), (126, 9), 13, (240, 225, 225))

        # Dash charge bar + [Q] tag
        k = max(0.0, min(1.0, 1.0 - p.dash_cd / 1.6))
        pygame.draw.rect(surf, (20, 26, 44), (20, 23, 74, 5))
        pygame.draw.rect(surf, (96, 182, 255) if k >= 1 else (56, 96, 158), (20, 23, int(74 * k), 5))
        pygame.draw.rect(surf, (38, 48, 76), (20, 23, 74, 5), 1)
        gfx.text(surf, "Q", (11, 20), 12, (140, 205, 255) if k >= 1 else (90, 105, 130))
        gfx.text(surf, "DASH" if k >= 1 else "...", (98, 21), 11, (150, 200, 245) if k >= 1 else (110, 120, 145))
        if p.poison_t > 0:
            gfx.text(surf, "POISON!", (12, 42), 12, (158, 255, 72))

        # ---- Top-right mission & wave plate
        if self.wave >= 0 and not self.complete:
            rplate = pygame.Surface((132, 26), pygame.SRCALPHA)
            rplate.fill((12, 10, 20, 185))
            pygame.draw.rect(rplate, (76, 66, 92, 220), (0, 0, 132, 26), 1)
            pygame.draw.rect(rplate, (212, 166, 56), (129, 0, 3, 26))
            surf.blit(rplate, (W - 137, 5))
            gfx.text(surf, "WAVE %d / %d" % (self.wave + 1, len(self.data["waves"])), (W - 12, 8), 13, (255, 225, 135), right=True)
            gfx.text(surf, "HOSTILES: %d" % self.alive_count(), (W - 12, 19), 11, (200, 195, 215), right=True)

        # ---- Bottom weapon hotbar with actual weapon sprites
        labels = {1: p.primary.upper() if p.primary else "-", 2: "PISTOL", 3: "KNIFE", 4: "GREN x%d" % p.grenades}
        wkeys = {1: p.primary, 2: "pistol", 3: "knife", 4: "grenade"}
        for n in (1, 2, 3, 4):
            x = 6 + (n - 1) * 74
            y = H - 30
            has = p.has_slot(n)
            active = p.slot == n
            col = (255, 220, 110) if active else (130, 132, 150) if has else (56, 56, 66)
            slot_s = pygame.Surface((70, 25), pygame.SRCALPHA)
            slot_s.fill((28, 20, 34, 215) if active else (12, 10, 18, 185))
            pygame.draw.rect(slot_s, col, (0, 0, 70, 25), 2 if active else 1)
            if active:
                pygame.draw.rect(slot_s, (220, 56, 56), (2, 2, 66, 2))
            surf.blit(slot_s, (x, y))
            gfx.text(surf, "%d %s" % (n, labels[n]), (x + 4, y + 4), 10, col, shadow=False)
            wk = wkeys[n]
            if has and wk and gfx.has_img("weapon_" + wk):
                wi2 = gfx.img_fit("weapon_" + wk, 24, 13)
                surf.blit(wi2, (x + 66 - wi2.get_width(), y + 23 - wi2.get_height()))
            g = p.primary if n == 1 else "pistol" if n == 2 else None
            if g and has:
                reloading = p.reload_t > 0 and p.reload_gun == g
                txt = "RELOAD" if reloading else "%d/%d" % (p.ammo[g], GUNS[g]["mag"])
                gfx.text(surf, txt, (x + 4, y + 14), 11, (255, 95, 95) if reloading else (225, 220, 145), shadow=False)

        # ---- Dramatic Centered Boss Health Bars
        bosses = [e for e in self.enemies if e.d.get("boss") and not e.dead]
        for i, e in enumerate(bosses[:2]):
            bw, bh = 250, 9
            bx = W // 2 - bw // 2
            by = 46 + i * 26
            bp = pygame.Surface((bw + 16, 24), pygame.SRCALPHA)
            bp.fill((14, 8, 16, 200))
            pygame.draw.rect(bp, (186, 46, 52) if e.bars == 1 else (232, 168, 48), (0, 0, bw + 16, 24), 1)
            surf.blit(bp, (bx - 8, by - 11))
            bname = e.d["name"] + ("  [MUTATED]" if e.sprite == "voss2" else "")
            gfx.text(surf, bname, (W // 2, by - 4), 13, (255, 200, 140) if e.bars > 1 else (255, 130, 130), center=True)
            pygame.draw.rect(surf, (32, 8, 12), (bx, by + 2, bw, bh))
            frac = max(0.0, e.hp / e.max_hp)
            bcol = (152, 232, 58) if e.sprite == "voss2" else ((238, 142, 36) if e.bars > 1 else (224, 44, 54))
            pygame.draw.rect(surf, bcol, (bx, by + 2, int(bw * frac), bh))
            pygame.draw.rect(surf, (255, 220, 190), (bx, by + 2, int(bw * frac), 2))
            for seg in range(1, 10):
                sx = bx + seg * bw // 10
                pygame.draw.line(surf, (16, 8, 14), (sx, by + 2), (sx, by + 2 + bh - 1))
            pygame.draw.rect(surf, (12, 8, 14), (bx, by + 2, bw, bh), 1)
            if e.bars > 1:
                gfx.text(surf, "x%d" % e.bars, (bx + bw + 12, by + 1), 12, (255, 220, 110))

        # ---- Event Banner
        if self.banner_t > 0:
            by = 72 if not bosses else 88
            bsurf = pygame.Surface((W - 40, 26), pygame.SRCALPHA)
            bsurf.fill((12, 8, 18, 185))
            pygame.draw.rect(bsurf, (196, 56, 56, 200), (0, 0, W - 40, 1))
            pygame.draw.rect(bsurf, (196, 56, 56, 200), (0, 25, W - 40, 1))
            surf.blit(bsurf, (20, by - 12))
            gfx.text(surf, self.banner_txt, (W // 2, by + 1), 20, (255, 232, 185), center=True)

        if p.dead:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((30, 4, 8, 130))
            surf.blit(ov, (0, 0))
            gfx.text(surf, "YOU DIED", (W // 2, H // 2), 44, (230, 45, 48), center=True)
