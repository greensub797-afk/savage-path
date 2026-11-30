import math
import random
import pygame
from pygame.math import Vector2 as V
from . import gfx, props

GUNS = {
    "pistol": dict(label="PISTOL", dmg=14, rate=0.28, mag=12, reload=1.0, speed=300, pellets=1, spread=1.5, auto=False, sfx="pistol", life=0.9),
    "rifle": dict(label="RIFLE", dmg=10, rate=0.1, mag=30, reload=1.5, speed=360, pellets=1, spread=3.5, auto=True, sfx="rifle", life=1.0),
    "shotgun": dict(label="SHOTGUN", dmg=9, rate=0.75, mag=6, reload=1.7, speed=300, pellets=7, spread=11, auto=False, sfx="shotgun", life=0.4),
}


def move_with_walls(pos, delta, r, walls, bounds):
    pos = V(pos)
    for axis in (0, 1):
        new = V(pos)
        if axis == 0:
            new.x += delta.x
        else:
            new.y += delta.y
        new.x = max(bounds.left + r, min(bounds.right - r, new.x))
        new.y = max(bounds.top + r, min(bounds.bottom - r, new.y))
        rect = pygame.Rect(new.x - r, new.y - r, 2 * r, 2 * r)
        if rect.collidelist(walls) != -1:
            continue
        pos = new
    return pos


class Bullet:
    def __init__(self, pos, vel, dmg, friendly, life=1.2, color=(255, 230, 120), blast=0, size=2):
        self.pos = V(pos)
        self.vel = V(vel)
        self.dmg = dmg
        self.friendly = friendly
        self.life = life
        self.color = color
        self.blast = blast
        self.size = size
        self.dead = False

    def kill(self, lv):
        self.dead = True
        if self.blast:
            lv.explode(self.pos, self.blast, self.dmg, True, False)

    def update(self, dt, lv):
        self.pos += self.vel * dt
        self.life -= dt
        if self.friendly:  # destructible objects first (generators sit inside wall rects)
            for c in lv.targets():
                if (c.pos - self.pos).length() < c.r + 3:
                    c.hurt(self.dmg, lv)
                    self.dead = True
                    return
        if self.life <= 0 or not lv.bounds.collidepoint(self.pos):
            self.kill(lv)
            return
        for w in lv.walls:
            if w.collidepoint(self.pos):
                self.kill(lv)
                lv.fx(self.pos, (220, 220, 200), 3, 40)
                return
        if self.friendly:
            for e in lv.enemies:
                if not e.dead and (e.pos - self.pos).length() < e.r + 2:
                    e.hurt(self.dmg, lv)
                    lv.fx(self.pos, (200, 40, 40), 3, 50)
                    self.dead = True
                    return
        elif not lv.player.dead and (lv.player.pos - self.pos).length() < lv.player.r + self.size:
            if self.blast:
                self.kill(lv)
            else:
                lv.player.hurt(self.dmg, lv)
                self.dead = True

    def draw(self, surf, cam):
        p = self.pos - cam
        tail = p - self.vel.normalize() * (5 + self.size) if self.vel.length() else p
        pygame.draw.line(surf, self.color, tail, p, self.size)
        if self.blast:
            pygame.draw.circle(surf, (255, 200, 80), p, self.size + 1)


class Bomb:
    """Grenade, thrown boulder, or robot death-bomb. Explodes when timer runs out."""

    def __init__(self, pos, t, radius, dmg, hurt_player, hurt_enemies, vel=None, show=False, kind="grenade", start=None):
        self.pos = V(pos)
        self.t = self.total = t
        self.radius = radius
        self.dmg = dmg
        self.hurt_player = hurt_player
        self.hurt_enemies = hurt_enemies
        self.vel = V(vel) if vel is not None else V()
        self.show = show
        self.kind = kind
        self.start = V(start) if start is not None else None
        self.target = V(pos) if start is not None else None
        self.dead = False
        self.tick = 0.0

    def update(self, dt, lv):
        if self.start is None and self.vel.length() > 3:
            new = self.pos + self.vel * dt
            if any(w.collidepoint(new) for w in lv.walls) or not lv.bounds.collidepoint(new):
                self.vel = V()
            else:
                self.pos = new
            self.vel -= self.vel * min(1.0, 3.5 * dt)
        self.t -= dt
        self.tick -= dt
        if self.show and self.tick <= 0:
            lv.audio.play("beep", 0.4)
            self.tick = max(0.15, self.t / 4)
        if self.t <= 0:
            self.dead = True
            lv.explode(self.pos, self.radius, self.dmg, self.hurt_player, self.hurt_enemies)

    def draw(self, surf, cam, layer):
        p = self.pos - cam
        if self.show:
            prog = 1.0 - max(0.0, self.t) / max(0.01, self.total)
            a = 55 + int(115 * prog)
            pygame.draw.circle(layer, (255, 30, 30, max(40, min(200, a))), p, self.radius)
            pygame.draw.circle(layer, (255, 130, 120, 225), p, self.radius, 1)
        # Parabolic flight position for thrown boulders/grenades
        prog = 1.0 - max(0.0, self.t) / max(0.01, self.total)
        if self.start is not None:
            cur = self.start.lerp(self.target, min(1.0, prog)) - cam
            arc_h = math.sin(min(1.0, prog) * math.pi) * 34
            pygame.draw.ellipse(surf, (10, 10, 14), (cur.x - 5, cur.y - 1, 10, 4))
            rp = V(cur.x, cur.y - arc_h)
            if self.kind == "rock":
                pygame.draw.circle(surf, (108, 108, 118), rp, 5)
                pygame.draw.circle(surf, (164, 166, 176), rp - V(1, 1), 2)
                pygame.draw.circle(surf, (16, 14, 20), rp, 5, 1)
            else:
                pygame.draw.circle(surf, (58, 96, 48), rp, 4)
                pygame.draw.circle(surf, (158, 248, 52), rp, 2)
        else:
            arc_h = math.sin(min(1.0, prog * 1.35) * math.pi) * 14 if self.vel.length() > 12 else 0
            pygame.draw.ellipse(surf, (10, 10, 14), (p.x - 3, p.y, 6, 3))
            blink = int(self.t * 8) % 2 == 0
            gp = V(p.x, p.y - arc_h)
            if self.kind == "grenade" and not self.show and gfx.has_img("weapon_grenade"):
                gim = gfx.img_fit("weapon_grenade", 9, 10)
                surf.blit(gim, (gp.x - gim.get_width() / 2, gp.y - gim.get_height() / 2))
            else:
                col = (255, 60, 60) if blink and self.show else ((120, 235, 70) if self.kind == "mutant_grenade" else (72, 102, 58))
                pygame.draw.circle(surf, col, gp, 3)
                pygame.draw.circle(surf, (14, 12, 18), gp, 3, 1)


class Pickup:
    def __init__(self, kind, pos):
        self.kind = kind
        self.pos = V(pos)
        self.t = 0.0
        self.dead = False
        self.r = 5

    def update(self, dt, lv):
        self.t += dt
        p = lv.player
        if not p.dead and (p.pos - self.pos).length() < 12:
            if self.kind == "health":
                p.hp = min(p.max_hp, p.hp + 25)
                lv.audio.play("pickup")
                self.dead = True
            elif self.kind == "grenade" and p.grenades < 3:
                p.grenades += 1
                lv.audio.play("pickup")
                self.dead = True

    def draw(self, surf, cam):
        p = self.pos - cam
        im = gfx.img("pickup_" + self.kind)
        surf.blit(im, (p.x - im.get_width() / 2, p.y - im.get_height() / 2 + math.sin(self.t * 4) * 1.5))


class Shockwave:
    """Expanding ring from Voss's four-arm slam. Dash through it (or stay out of the band)."""

    def __init__(self, pos, dmg):
        self.pos = V(pos)
        self.r = 12.0
        self.dmg = dmg
        self.hit = False
        self.dead = False

    def update(self, dt, lv):
        self.r += 150 * dt
        p = lv.player
        if not self.hit and not p.dead and abs((p.pos - self.pos).length() - self.r) < 8 + p.r * 0.5:
            if p.dash_t <= 0:
                p.hurt(self.dmg, lv)
                self.hit = True
        if self.r > 210:
            self.dead = True

    def draw(self, surf, cam, layer):
        c = self.pos - cam
        pygame.draw.circle(layer, (255, 120, 60, 200), c, int(self.r), 5)
        pygame.draw.circle(layer, (255, 230, 160, 230), c, int(self.r), 1)


CAPSULE = {
    "armored_guard": ((150, 170, 230), "Armored"),
    "sniper_guard": ((235, 215, 80), "Sniper"),
    "fast_guard": ((120, 235, 90), "Fast"),
    "fly_guard": ((205, 110, 235), "Flying"),
}


class Capsule:
    """Containment capsule holding an elite mutant guard. Break it before the timer ends and that guard never spawns."""

    def __init__(self, pos, kind, t):
        self.pos = V(pos)
        self.kind = kind
        self.t = self.total = t
        self.hp = 70
        self.r = 10
        self.dead = False
        self.flash = 0.0

    def hurt(self, dmg, lv):
        if self.dead:
            return
        self.hp -= dmg
        self.flash = 0.1
        lv.audio.play("hit", 0.5)
        if self.hp <= 0:
            self.dead = True
            lv.fx(self.pos, CAPSULE[self.kind][0], 18, 110)
            lv.audio.play("explosion", 0.35)
            lv.banner("%s guard capsule destroyed!" % CAPSULE[self.kind][1], 2.0)
            lv.capsule_resolved(self, False)

    def update(self, dt, lv):
        self.flash = max(0.0, self.flash - dt)
        self.t -= dt
        if self.t <= 0 and not self.dead:
            self.dead = True
            lv.fx(self.pos, CAPSULE[self.kind][0], 22, 130)
            lv.audio.play("potion", 0.6)
            lv.spawn(self.kind, self.pos)
            lv.banner("%s guard released!" % CAPSULE[self.kind][1], 2.0)
            lv.capsule_resolved(self, True)

    def draw(self, surf, cam, t):
        p = self.pos - cam
        col = CAPSULE[self.kind][0]
        pygame.draw.ellipse(surf, (8, 8, 12), (p.x - 9, p.y + 6, 18, 6))
        body = pygame.Rect(p.x - 7, p.y - 14, 14, 22)
        pygame.draw.rect(surf, (20, 22, 30), body.inflate(2, 2))
        fill = (255, 255, 255) if self.flash > 0 else tuple(int(c * (0.45 + 0.25 * math.sin(t * 5))) for c in col)
        pygame.draw.rect(surf, fill, body)
        pygame.draw.rect(surf, (200, 210, 230), body, 1)
        pygame.draw.rect(surf, (60, 62, 76), (p.x - 8, p.y - 16, 16, 3))
        pygame.draw.rect(surf, (60, 62, 76), (p.x - 8, p.y + 7, 16, 3))
        k = max(0.0, self.t / self.total)
        pygame.draw.rect(surf, (30, 8, 10), (p.x - 8, p.y - 21, 16, 3))
        pygame.draw.rect(surf, col, (p.x - 8, p.y - 21, 16 * k, 3))
        w = self.hp / 70.0
        pygame.draw.rect(surf, (210, 40, 50), (p.x - 8, p.y + 12, 16 * w, 2))


class Breakable:
    """Destructible map objects: energy generators (explode) and energy switches (hit once for a health pickup)."""

    def __init__(self, kind, pos, rect):
        self.kind = kind
        self.pos = V(pos)
        self.rect = rect
        self.r = 15 if kind == "breakgen" else 10
        self.hp = self.max = 90 if kind == "breakgen" else 25
        self.dead = False
        self.flash = 0.0
        self.on = False
        self.img = props.sprite_for(kind)
        self.img_on = props.sprite_for(kind, True) if kind == "switch" else None

    def hurt(self, dmg, lv):
        if self.dead:
            return
        if self.kind == "switch":
            if not self.on:
                self.on = True
                lv.audio.play("pickup")
                lv.fx(self.pos, (80, 255, 120), 12, 90)
                lv.pickups.append(Pickup("health", self.pos + V(0, 20)))
                lv.banner("Energy switch activated!", 1.8)
            return
        self.hp -= dmg
        self.flash = 0.1
        lv.audio.play("hit", 0.6)
        if self.hp <= 0:
            self.dead = True
            if self.rect in lv.walls:
                lv.walls.remove(self.rect)
            lv.explode(self.pos, 54, 55, True, True)

    def update(self, dt, lv):
        self.flash = max(0.0, self.flash - dt)

    def draw(self, surf, cam, t):
        im = self.img_on if self.on else self.img
        surf.blit(im, (self.rect.x - cam.x, self.rect.y - cam.y))
        if self.flash > 0:
            pygame.draw.rect(surf, (255, 255, 255), self.rect.move(-cam.x, -cam.y), 2)
        if self.kind == "breakgen" and self.hp < self.max:
            x, y = self.rect.x - cam.x, self.rect.y - cam.y - 4
            pygame.draw.rect(surf, (40, 10, 10), (x, y, self.rect.w, 2))
            pygame.draw.rect(surf, (220, 40, 40), (x, y, self.rect.w * self.hp / self.max, 2))


class Player:
    def __init__(self, pos, unlocked, primary):
        self.pos = V(pos)
        self.r = 6
        self.max_hp = 100
        self.hp = 100
        self.unlocked = set(unlocked)
        self.primary = primary if primary in self.unlocked else None
        if self.primary is None:
            for g in ("rifle", "shotgun"):
                if g in self.unlocked:
                    self.primary = g
        self.slot = 1 if self.primary else 2
        self.ammo = {g: c["mag"] for g, c in GUNS.items()}
        self.grenades = 3 if "grenade" in self.unlocked else 0
        self.cool = 0.0
        self.reload_t = 0.0
        self.reload_gun = None
        self.melee_cd = 0.0
        self.dash_cd = 0.0
        self.dash_t = 0.0
        self.dash_dir = V(1, 0)
        self.iframes = 0.0
        self.aim = V(1, 0)
        self.face = 1
        self.dead = False
        self.walk = 0.0
        self.fire_pressed = False
        self.flash = 0.0
        self.moving = False
        self.poison_t = 0.0
        self.throw_t = 0.0
        self.atk_t = 0.0
        self.recoil = 0.0
        self.muzzle_t = 0.0

    def has_slot(self, n):
        return {1: self.primary is not None, 2: True, 3: "melee" in self.unlocked, 4: "grenade" in self.unlocked}[n]

    def gun(self):
        if self.slot == 1:
            return self.primary
        if self.slot == 2:
            return "pistol"
        return None

    def key(self, k, lv):
        slots = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_4: 4}
        if k in slots and self.has_slot(slots[k]) and slots[k] != self.slot:
            self.slot = slots[k]
            self.reload_t = 0
            lv.audio.play("click", 0.6)
        elif k == pygame.K_q and self.dash_cd <= 0 and not self.dead:
            mv = self.move_vec()
            self.dash_dir = mv.normalize() if mv.length() > 0 else V(self.aim)
            self.dash_t = 0.16
            self.dash_cd = 1.6
            lv.audio.play("dash")
        elif k == pygame.K_r:
            self.start_reload(lv)

    def move_vec(self):
        k = pygame.key.get_pressed()
        return V((k[pygame.K_d] or k[pygame.K_RIGHT]) - (k[pygame.K_a] or k[pygame.K_LEFT]),
                 (k[pygame.K_s] or k[pygame.K_DOWN]) - (k[pygame.K_w] or k[pygame.K_UP]))

    def start_reload(self, lv):
        g = self.gun()
        if g and self.reload_t <= 0 and self.ammo[g] < GUNS[g]["mag"]:
            self.reload_t = GUNS[g]["reload"]
            self.reload_gun = g
            lv.audio.play("reload")

    def update(self, dt, lv):
        mv = self.move_vec()
        mw = V(pygame.mouse.get_pos()) + lv.cam
        a = mw - self.pos
        if a.length() > 1:
            self.aim = a.normalize()
            self.face = 1 if self.aim.x >= 0 else -1
        for n in ("cool", "melee_cd", "dash_cd", "iframes", "flash", "throw_t", "atk_t", "muzzle_t"):
            setattr(self, n, max(0.0, getattr(self, n) - dt))
        self.recoil = max(0.0, self.recoil - 26.0 * dt)
        self.moving = False
        if self.poison_t > 0:
            self.poison_t -= dt
            self.hp -= 4 * dt
            if self.hp <= 0:
                self.hp = 0
                self.dead = True
                lv.audio.play("die")
                return
        if self.dash_t > 0:
            self.dash_t -= dt
            lv.move(self, self.dash_dir * 300 * dt)
            lv.fx(self.pos, (150, 170, 220), 1, 10)
        elif mv.length() > 0:
            self.moving = True
            water = lv.in_water(self.pos)
            lv.move(self, mv.normalize() * 95 * (0.65 if water else 1.0) * dt)
            if water and random.random() < 0.35:
                lv.ripples.append([V(self.pos) + V(random.uniform(-3, 3), 4), 0.0])
            self.walk += dt
        if self.reload_t > 0:
            self.reload_t -= dt
            if self.reload_t <= 0 and self.reload_gun:
                self.ammo[self.reload_gun] = GUNS[self.reload_gun]["mag"]
        held = pygame.mouse.get_pressed()[0]
        press = self.fire_pressed
        self.fire_pressed = False
        if self.slot in (1, 2):
            g = self.gun()
            cfg = GUNS[g]
            if ((cfg["auto"] and held) or press) and self.cool <= 0 and self.reload_t <= 0:
                if self.ammo[g] <= 0:
                    self.start_reload(lv)
                else:
                    self.shoot(g, lv)
        elif self.slot == 3 and (press or held) and self.melee_cd <= 0:
            self.swing(lv)
        elif self.slot == 4 and press and self.grenades > 0:
            self.grenades -= 1
            self.throw_t = 0.36
            lv.bombs.append(Bomb(self.pos + self.aim * 8, 1.3, 55, 90, False, True, vel=self.aim * 190, kind="grenade"))
            lv.audio.play("click")

    def shoot(self, g, lv):
        cfg = GUNS[g]
        self.cool = cfg["rate"]
        self.atk_t = 0.14
        self.recoil = 3.5 if g == "shotgun" else 2.2
        self.muzzle_t = 0.06
        self.ammo[g] -= 1
        base = math.atan2(self.aim.y, self.aim.x)
        for _ in range(cfg["pellets"]):
            ang = base + math.radians(random.uniform(-cfg["spread"], cfg["spread"]))
            d = V(math.cos(ang), math.sin(ang))
            lv.bullets.append(Bullet(self.pos + self.aim * 12, d * cfg["speed"] * random.uniform(0.92, 1.05), cfg["dmg"], True, cfg["life"]))
        lv.audio.play(cfg["sfx"])
        lv.fx(self.pos + self.aim * 14, (255, 220, 120), 3, 60)
        if self.ammo[g] <= 0:
            self.start_reload(lv)

    def swing(self, lv):
        self.melee_cd = 0.45
        self.atk_t = 0.24
        lv.audio.play("slash")
        lv.slashes.append([V(self.pos), math.atan2(self.aim.y, self.aim.x), 0.15])
        for c in lv.targets():
            if (c.pos - self.pos).length() < 34 + c.r:
                c.hurt(45, lv)
        for e in lv.enemies:
            if e.dead:
                continue
            v = e.pos - self.pos
            if v.length() < 32 + e.r:
                diff = abs((math.degrees(math.atan2(v.y, v.x) - math.atan2(self.aim.y, self.aim.x)) + 180) % 360 - 180)
                if diff < 65 or v.length() < e.r + 8:
                    e.hurt(45, lv)
                    if v.length() > 0 and not e.d.get("boss"):
                        lv.move(e, v.normalize() * 10)

    def hurt(self, d, lv):
        if self.dead or self.iframes > 0 or self.dash_t > 0:
            return
        self.hp -= d
        self.iframes = 0.45
        self.flash = 0.15
        lv.audio.play("hurt")
        lv.shake = max(lv.shake, 3)
        lv.fx(self.pos, (200, 30, 40), 6, 70)
        if self.hp <= 0:
            self.hp = 0
            self.dead = True
            lv.audio.play("die")

    def draw(self, surf, cam, t):
        p = self.pos - cam
        pygame.draw.ellipse(surf, (8, 8, 12), (p.x - 10, p.y + 3, 20, 7))
        if self.iframes > 0 and int(t * 20) % 2 == 0 and self.dash_t <= 0:
            return
        if self.throw_t > 0:
            idx = min(2, int((0.36 - self.throw_t) / 0.12))
            name = gfx.anim_frame("player", "throw", idx)
        elif self.moving or self.dash_t > 0:
            name = gfx.anim_frame("player", "walk", int(self.walk * 9) % 4)
        else:
            name = "player"
        im = gfx.img(name) if self.face >= 0 else gfx.flipped(name)
        if self.dash_t > 0:
            im = im.copy()
            im.set_alpha(145)
        # Feet anchor: sprites sit at CH - 4
        surf.blit(im, (p.x - im.get_width() / 2, p.y + 6 - (im.get_height() - 4)))
        if self.dead or self.throw_t > 0:
            return
        # Rotated pixel-art weapon sprite normalized to crisp in-game scale
        wkind = None
        if self.slot == 1 and self.primary:
            wkind = self.primary
        elif self.slot == 2:
            wkind = "pistol"
        elif self.slot == 3:
            wkind = "knife"
        elif self.slot == 4 and self.grenades > 0:
            wkind = "grenade"
        if wkind and gfx.has_img("weapon_" + wkind):
            fit = {"rifle": (28, 15), "shotgun": (26, 13), "pistol": (15, 11), "knife": (20, 8), "grenade": (9, 11)}[wkind]
            wim = gfx.img_fit("weapon_" + wkind, fit[0], fit[1])
            ang = math.degrees(math.atan2(self.aim.y, self.aim.x))
            if wkind == "knife" and self.atk_t > 0:
                prog = 1.0 - self.atk_t / 0.24
                ang += (-65 + prog * 130) * self.face
            if self.face < 0 and wkind != "grenade":
                wim = pygame.transform.flip(wim, False, True)
            rot = pygame.transform.rotate(wim, -ang) if wkind != "grenade" else wim
            dist = (9 if wkind in ("rifle", "shotgun") else 7) - self.recoil
            pivot = p + V(self.face * 3, -9) + self.aim * dist
            surf.blit(rot, (pivot.x - rot.get_width() / 2, pivot.y - rot.get_height() / 2))
            if self.muzzle_t > 0 and wkind in ("pistol", "rifle", "shotgun"):
                tip = p + V(self.face * 3, -9) + self.aim * (20 if wkind != "pistol" else 14)
                pygame.draw.circle(surf, (255, 240, 150), tip, 3)
                pygame.draw.circle(surf, (255, 255, 230), tip, 1)


DEFS = {
    "monster": dict(hp=40, speed=50, dmg=9, reach=13, wind=0.35, cd=0.9, attacks=["claw"], tele=False, sprite="monster", r=7),
    "armed_monster": dict(hp=65, speed=52, dmg=15, reach=18, wind=0.45, cd=1.0, attacks=["claw"], tele=False, sprite="armed_monster", r=7),
    "zombie": dict(hp=55, speed=32, dmg=11, reach=13, wind=0.4, cd=0.9, attacks=["claw"], tele=False, sprite="zombie", r=7),
    "mutant_monster": dict(hp=140, speed=44, dmg=30, reach=26, wind=0.85, cd=1.4, attacks=["slash"], tele=True, sprite="mutant_monster", r=10),
    "soldier": dict(hp=45, speed=46, dmg=8, range=170, wind=0.4, cd=1.4, attacks=["shoot"], tele=False, sprite="soldier", r=7),
    "zombie_soldier": dict(hp=100, speed=36, dmg=8, range=150, wind=0.45, cd=1.5, attacks=["shoot"], tele=False, sprite="zombie_soldier", r=7),
    "mutant_soldier": dict(hp=85, speed=66, dmg=20, reach=17, wind=0.5, cd=0.9, attacks=["claw"], tele=True, sprite="mutant_soldier", r=7),
    "elite_guard": dict(hp=130, speed=50, dmg=28, reach=26, range=190, wind=0.75, cd=1.2, attacks=None, burst=3, tele=True, sprite="elite_guard", r=8),
    "robot": dict(hp=110, speed=26, dmg=8, range=200, wind=0.5, cd=4.0, attacks=["burst"], burst=6, tele=True, sprite="robot", r=8),
    "elite_boss": dict(hp=450, speed=55, dmg=24, reach=34, slam=58, range=200, wind=0.55, cd=0.9, attacks=["slash", "charge", "burst", "slam"],
                       burst=4, tele=True, sprite="elite_boss", r=14, boss=True, name="ELITE SOLDIER"),
    "mini_elite": dict(hp=230, speed=50, dmg=20, reach=30, slam=48, range=190, wind=0.7, cd=1.1, attacks=["slash", "burst", "charge"],
                       burst=3, tele=True, sprite="mini_elite", r=12, boss=True, name="ELITE GUARD"),
    # Voss bar 1: long sword + cannon. Bar 2 (after the mutant potion): 4 arms, axe + sword, shockwave, throws, guard summons.
    "voss": dict(hp=520, speed=58, dmg=30, reach=38, slam=62, range=230, wind=0.55, cd=0.9, attacks=["slash", "charge", "cannon"],
                 burst=5, tele=True, sprite="voss", r=15, boss=True, name="CAPTAIN VOSS", bars=2),
    # --- elite mutant guards (summoned by Voss)
    "armored_guard": dict(hp=260, speed=28, dmg=48, reach=36, wind=1.1, cd=3.0, attacks=["slash"], tele=True,
                          sprite="armored_guard", r=13, armor=0.45, guard=True),
    "sniper_guard": dict(hp=60, speed=42, dmg=55, range=330, wind=1.0, cd=3.5, attacks=["snipe"], tele=True,
                         sprite="sniper_guard", r=9, evade=True, guard=True),
    "fast_guard": dict(hp=70, speed=110, dmg=12, reach=18, wind=0.2, cd=0.5, attacks=["claw"], tele=False,
                       sprite="fast_guard", r=10, poison=True, guard=True),
    "fly_guard": dict(hp=50, speed=50, dmg=32, range=220, wind=0.35, cd=3.0, attacks=["grenade"], tele=False,
                      sprite="fly_guard", r=10, fly=True, guard=True),
}
WM = {"claw": 1.0, "slash": 1.0, "slam": 1.3, "charge": 1.1, "shoot": 0.7, "burst": 0.9,
      "axe": 1.3, "quake": 1.5, "throw": 1.0, "cannon": 1.1, "snipe": 1.6, "grenade": 0.5}
GUARD_STAGES = [["armored_guard"], ["sniper_guard", "fast_guard"], ["fly_guard", "armored_guard"], "ALL"]
SUMMON_POOL = ["monster", "zombie", "soldier", "mutant_soldier", "zombie_soldier", "robot", "mutant_monster"]


class Enemy:
    def __init__(self, kind, pos):
        d = DEFS[kind]
        self.kind = kind
        self.d = d
        self.pos = V(pos)
        self.hp = self.max_hp = d["hp"]
        self.r = d["r"]
        self.speed = d["speed"]
        self.state = "spawn"
        self.cd = random.uniform(0.6, 1.6)
        self.spawn_total = self.t = 1.35 if d.get("boss") else (0.75 if d.get("guard") else 0.42)
        self.strike_t = 0.0
        self.flash = 0.0
        self.dead = False
        self.dir = V(1, 0)
        self.face = 1
        self.mult_dmg = self.mult_wind = self.mult_speed = 1.0
        self.attacks = d["attacks"]
        if self.attacks is None:
            self.attacks = random.choice([["slash"], ["burst"]])
        self.reach = d.get("reach", 20)
        self.slam = d.get("slam", 0)
        self.ranged_only = all(a in ("shoot", "burst", "snipe", "grenade") for a in self.attacks)
        self.fly = d.get("fly", False)
        self.evade_cd = 0.0
        self.axe_r = 46
        self.target = V()
        self.stage = 0
        self.stuck = 0.0
        self.detour = 0.0
        self.detour_dir = V()
        self.bars = d.get("bars", 1)
        self.summon_t = 6.0
        self.atk = None
        self.tele = None
        self.wind_total = 1.0
        self.burst_left = 0
        self.burst_t = 0.0
        self.bdir = V(1, 0)
        self.hit_done = False
        self.anim = random.uniform(0, 5)
        self.strafe = random.choice([-1, 1])
        if kind == "elite_guard":
            self.sprite = "elite_guard_rifle" if "burst" in self.attacks else random.choice(["elite_guard_sword", "elite_guard_axe"])
        else:
            self.sprite = d["sprite"]

    # --- combat
    def hurt(self, dmg, lv):
        if self.dead or self.state in ("potion", "spawn"):
            return
        self.hp -= dmg * self.d.get("armor", 1.0)
        self.flash = 0.08
        lv.audio.play("hit", 0.6)
        if self.hp <= 0:
            if self.bars > 1:
                self.bars -= 1
                self.hp = self.max_hp
                self.state = "potion"
                self.t = 2.5
                self.tele = None
                lv.audio.play("potion")
                lv.banner("Voss drinks a potion!", 2.5)
                lv.shake = 5
            else:
                self.die(lv)

    def die(self, lv, silent=False):
        self.dead = True
        lv.fx(self.pos, (180, 30, 40), 14, 90)
        lv.stain(self.pos)
        if silent:
            return
        lv.audio.play("die", 0.7)
        if self.kind == "robot":
            lv.bombs.append(Bomb(self.pos, 3.0, 46, 35, True, True, show=True))
        roll = random.random()
        if self.d.get("boss") or roll < 0.14:
            lv.pickups.append(Pickup("health", self.pos))
        elif roll < 0.22 and "grenade" in lv.player.unlocked:
            lv.pickups.append(Pickup("grenade", self.pos))
        if self.kind == "voss":
            lv.capsules.clear()
            for e in lv.enemies:
                if e is not self and not e.dead:
                    e.hp = 0
                    e.die(lv, silent=True)

    def pick(self, dist):
        opts = []
        for a in self.attacks:
            if a in ("claw", "slash") and dist <= self.reach + self.r + 6:
                opts.append(a)
            elif a == "slam" and dist <= self.slam + 10:
                opts.append(a)
            elif a == "charge" and 70 < dist < 200:
                opts.append(a)
            elif a in ("shoot", "burst", "grenade") and dist <= self.d.get("range", 160):
                opts.append(a)
            elif a == "snipe" and dist <= self.d["range"]:
                opts.append(a)
            elif a == "cannon" and 90 < dist <= self.d["range"]:
                opts.append(a)
            elif a == "axe" and dist <= self.reach + self.r + 18:
                opts.append(a)
            elif a == "quake" and dist <= 150:
                opts.append(a)
            elif a == "throw" and 60 < dist < 240:
                opts.append(a)
        return random.choice(opts) if opts else None

    def begin(self, a, d, lv=None):
        self.atk = a
        self.state = "wind"
        self.dir = V(d)
        self.wind_total = self.t = self.d["wind"] * WM[a] * self.mult_wind
        self.tele = None
        if self.d.get("tele"):
            if a in ("claw", "slash"):
                self.tele = ("circle", self.pos + self.dir * self.reach * 0.7, self.reach)
            elif a == "axe":
                self.tele = ("circle", self.pos + self.dir * self.axe_r * 0.7, self.axe_r)
            elif a == "quake":
                self.tele = ("circle", V(self.pos), 60)
            elif a == "throw":
                self.target = V(lv.player.pos) if lv else V(self.pos)
                self.tele = ("circle", V(self.target), 30)
            elif a == "slam":
                self.tele = ("circle", V(self.pos), self.slam)
            elif a == "charge":
                self.tele = ("line", V(self.pos), self.pos + self.dir * 150, 18)
            elif a == "cannon":
                self.tele = ("line", V(self.pos), self.pos + self.dir * 260, 4)
            elif a == "snipe":
                self.tele = ("line", V(self.pos), self.pos + self.dir * 420, 2)
            elif a == "grenade":
                self.tele = None
            else:
                self.tele = ("line", V(self.pos), self.pos + self.dir * 220, 2)

    def fire(self, lv, dirv, spread=0):
        ang = math.atan2(dirv.y, dirv.x) + math.radians(random.uniform(-spread, spread))
        dv = V(math.cos(ang), math.sin(ang))
        lv.bullets.append(Bullet(self.pos + dv * 9, dv * 135, self.d["dmg"] * self.mult_dmg, False, 2.2, (255, 120, 60)))
        lv.audio.play("enemy_shot", 0.5)

    def strike(self, lv):
        a = self.atk
        p = lv.player
        self.tele = None
        dm = self.d["dmg"] * self.mult_dmg
        if a in ("claw", "slash"):
            c = self.pos + self.dir * self.reach * 0.7
            if (p.pos - c).length() < self.reach + p.r:
                p.hurt(dm, lv)
                if self.d.get("poison"):
                    p.poison_t = 4.0
            lv.fx(c, (230, 230, 230), 5, 60)
            lv.audio.play("slash", 0.6)
        elif a == "axe":
            c = self.pos + self.dir * self.axe_r * 0.7
            if (p.pos - c).length() < self.axe_r + p.r:
                p.hurt(dm * 1.6, lv)
            lv.shake = 4
            lv.fx(c, (200, 200, 210), 10, 90)
            lv.audio.play("explosion", 0.4)
        elif a == "quake":
            lv.waves.append(Shockwave(self.pos, dm * 1.1))
            lv.shake = 7
            lv.fx(self.pos, (200, 180, 120), 20, 130)
            lv.audio.play("explosion", 0.6)
        elif a == "throw":
            lv.bombs.append(Bomb(self.target, 0.72, 32, dm * 1.1, True, False, show=True, kind="rock", start=self.pos + V(0, -14)))
            lv.fx(self.pos, (160, 160, 170), 6, 65)
            lv.audio.play("slash", 0.7)
        elif a == "cannon":
            dv = (p.pos - self.pos).normalize() if (p.pos - self.pos).length() else self.dir
            lv.bullets.append(Bullet(self.pos + dv * 14, dv * 170, dm * 1.1, False, 2.0, (158, 255, 72), blast=34, size=4))
            lv.audio.play("shotgun", 0.8)
            lv.fx(self.pos + dv * 14, (160, 255, 80), 10, 95)
        elif a == "snipe":
            dv = (p.pos - self.pos).normalize() if (p.pos - self.pos).length() else self.dir
            lv.bullets.append(Bullet(self.pos + dv * 12, dv * 460, dm, False, 1.0, (220, 255, 180), size=3))
            lv.audio.play("rifle", 0.9)
        elif a == "grenade":
            dv = (p.pos - self.pos).normalize() if (p.pos - self.pos).length() else self.dir
            lv.bombs.append(Bomb(self.pos, random.uniform(1.2, 1.9), 42, dm, True, False, vel=dv * 150, kind="mutant_grenade"))
            lv.audio.play("click", 0.6)
        elif a == "slam":
            if (p.pos - self.pos).length() < self.slam + p.r:
                p.hurt(dm * 1.2, lv)
            lv.shake = 5
            lv.fx(self.pos, (200, 180, 120), 16, 120)
            lv.audio.play("explosion", 0.5)
        elif a == "charge":
            self.state = "dash"
            self.t = 0.3
            self.hit_done = False
            return
        elif a == "shoot":
            self.fire(lv, (p.pos - self.pos).normalize() if (p.pos - self.pos).length() else self.dir, 4)
        elif a == "burst":
            self.burst_left = self.d.get("burst", 3)
            self.burst_t = 0.0
            self.bdir = (p.pos - self.pos).normalize() if (p.pos - self.pos).length() else self.dir
        self.strike_t = 0.26
        self.state = "recover"
        self.t = 0.35
        self.cd = self.d["cd"] * (0.6 if self.mult_wind < 1 else 1) * random.uniform(0.9, 1.2)
        if a == "grenade":
            self.cd = random.uniform(1.5, 6.0)  # unpredictable throw timing

    def enter_phase2(self, lv):
        """Voss drinks the mutant potion: four arms, bigger health bar, axe + sword, shockwave, throws, guard summons."""
        self.state = "spawn"
        self.spawn_total = self.t = 0.85
        self.mult_speed = 1.6
        self.mult_dmg = 1.5
        self.mult_wind = 0.6
        self.cd = 0.5
        self.sprite = "voss2"
        self.r = 18
        self.max_hp = self.hp = 900
        self.attacks = ["slash", "axe", "quake", "throw", "charge"]
        self.ranged_only = False
        self.reach = 42
        self.summon_t = 3.0
        self.stage = 0
        lv.banner("VOSS: \"Behold... the power of the mutant! My guards will rise!\"", 3.5)
        lv.place_capsules()
        lv.shake = max(lv.shake, 9)
        lv.fx(self.pos, (158, 255, 72), 40, 175)
        lv.fx(self.pos, (255, 80, 60), 18, 120)

    def _unused(self, lv):
        pass

    # --- update
    def update(self, dt, lv):
        self.flash = max(0.0, self.flash - dt)
        self.strike_t = max(0.0, self.strike_t - dt)
        self.anim += dt
        p = lv.player
        to = p.pos - self.pos
        dist = to.length() or 0.01
        d = to / dist
        if self.state == "spawn":
            self.t -= dt
            self.face = 1 if d.x >= 0 else -1
            if self.d.get("boss"):
                if random.random() < 0.65:
                    lv.fx(self.pos + V(random.uniform(-self.r, self.r), random.uniform(-16, 4)), (158, 255, 72), 1, 55)
                if random.random() < 0.35:
                    lv.fx(self.pos, (255, 90, 60), 1, 75)
            elif random.random() < 0.3:
                lv.fx(self.pos, (140, 240, 80), 1, 40)
            if self.t <= 0:
                self.state = "chase"
                if self.d.get("boss"):
                    lv.shake = max(lv.shake, 6)
                    lv.fx(self.pos, (158, 255, 72), 26, 155)
                    lv.fx(self.pos, (255, 220, 90), 12, 110)
                    lv.audio.play("explosion", 0.5)
                elif self.d.get("guard"):
                    lv.fx(self.pos, (158, 255, 72), 16, 120)
            return
        if self.state == "potion":
            self.t -= dt
            lv.fx(self.pos + V(random.uniform(-10, 10), random.uniform(-18, 2)), (158, 255, 72), 2, 55)
            if self.t <= 0:
                self.enter_phase2(lv)
            return
        if p.dead:
            return
        if self.kind == "voss" and self.bars == 2:
            self.summon_t -= dt
            if self.summon_t <= 0:
                self.summon_t = 11.0
                if lv.alive_count() < 8:
                    for _ in range(3):
                        lv.spawn(random.choice(SUMMON_POOL), self.pos + V(random.uniform(-45, 45), random.uniform(-45, 45)))
                    lv.banner("Voss calls for reinforcements!", 2.0)
        self.evade_cd = max(0.0, self.evade_cd - dt)
        if self.state == "evade":
            self.t -= dt
            lv.move(self, self.dir * 330 * dt)
            lv.fx(self.pos, (150, 150, 170), 1, 10)
            if self.t <= 0:
                self.state = "chase"
            return
        if self.state == "chase" and self.d.get("evade") and dist < 110 and self.evade_cd <= 0:
            side = V(-d.y, d.x) * random.choice([-1, 1]) * 0.6
            self.dir = (-d + side).normalize()
            self.state = "evade"
            self.t = 0.28
            self.evade_cd = 3.0
            return
        if self.state == "chase":
            sp = self.speed * self.mult_speed
            if self.ranged_only:
                rg = self.d["range"]
                if dist > rg * 0.75:
                    mv = d
                elif dist < rg * 0.4:
                    mv = -d
                else:
                    mv = V(-d.y, d.x) * self.strafe * 0.6
            else:
                mv = d if dist > self.reach * 0.6 + self.r else V()
            if self.detour > 0:  # steer around obstacles we got stuck on
                self.detour -= dt
                mv = (mv + self.detour_dir * 1.6)
                if mv.length() > 0:
                    mv = mv.normalize()
            before = V(self.pos)
            lv.move(self, mv * sp * dt)
            if mv.length() > 0 and not self.fly and (self.pos - before).length() < sp * dt * 0.3:
                self.stuck += dt
                if self.stuck > 0.25:
                    self.stuck = 0.0
                    self.detour = 0.8
                    self.detour_dir = V(-d.y, d.x) * random.choice([-1, 1])
            else:
                self.stuck = 0.0
            self.dir = d
            self.face = 1 if d.x >= 0 else -1
            self.cd -= dt
            if self.cd <= 0:
                a = self.pick(dist)
                if a and self.d.get("guard") and not lv.guard_slot(self):
                    self.cd = 0.25
                elif a:
                    self.begin(a, d, lv)
        elif self.state == "wind":
            self.t -= dt
            if self.t <= 0:
                self.strike(lv)
        elif self.state == "dash":
            self.t -= dt
            lv.move(self, self.dir * 270 * self.mult_speed * dt)
            lv.fx(self.pos, (255, 90, 60), 1, 10)
            if not self.hit_done and dist < self.r + p.r + 4:
                p.hurt(self.d["dmg"] * self.mult_dmg * 1.2, lv)
                self.hit_done = True
            if self.t <= 0:
                self.state = "recover"
                self.t = 0.5
                self.cd = self.d["cd"] * random.uniform(0.9, 1.2)
        elif self.state == "recover":
            if self.burst_left > 0:
                self.burst_t -= dt
                if self.burst_t <= 0:
                    self.fire(lv, self.bdir, 3)
                    self.burst_left -= 1
                    self.burst_t = 0.13
            else:
                self.t -= dt
                if self.t <= 0:
                    self.state = "chase"

    def draw(self, surf, cam, t):
        p = self.pos - cam
        sh_w = int(self.r * 2.4)
        sh_h = max(5, int(self.r * 0.72))
        pygame.draw.ellipse(surf, (8, 8, 12), (p.x - sh_w / 2, p.y + self.r * 0.35 - sh_h / 2, sh_w, sh_h))

        # Boss / guard ground summoning sigil + energy beam during spawn animation
        if self.state == "spawn":
            prog = 1.0 - max(0.0, self.t) / max(0.01, self.spawn_total)
            idx = min(3, int(prog * 4))
            fname = gfx.anim_frame(self.sprite, "spawn", idx)
            if self.d.get("boss") or self.d.get("guard"):
                col = (255, 80, 60) if self.d.get("boss") else (140, 255, 72)
                rx = int(self.r * (1.2 + 1.4 * math.sin(prog * math.pi)))
                ry = max(5, int(rx * 0.38))
                pygame.draw.ellipse(surf, col, (p.x - rx, p.y + self.r * 0.35 - ry, rx * 2, ry * 2), 2)
                pygame.draw.ellipse(surf, (235, 255, 160), (p.x - rx // 2, p.y + self.r * 0.35 - ry // 2, rx, max(2, ry)), 1)
                if prog < 0.85:
                    bw = max(4, int(self.r * 1.4 * (1.0 - prog)))
                    beam = pygame.Surface((bw * 2, 160), pygame.SRCALPHA)
                    beam.fill((*col, int(95 * (1.0 - prog))))
                    surf.blit(beam, (p.x - bw, p.y - 154))
        elif self.state == "potion":
            fname = gfx.anim_frame(self.sprite, "drink", int(t * 4) % 2)
        elif self.state == "wind":
            anim = "throw" if self.atk in ("throw", "grenade") else "atk"
            fname = gfx.anim_frame(self.sprite, anim, 0)
        elif self.state == "dash":
            fname = gfx.anim_frame(self.sprite, "atk", 1)
        elif self.strike_t > 0:
            anim = "throw" if self.atk in ("throw", "grenade") else "atk"
            idx = 1 if self.strike_t > 0.13 else 2
            fname = gfx.anim_frame(self.sprite, anim, idx)
        elif self.state in ("chase", "evade"):
            rate = 11 if self.kind == "fast_guard" else (5 if self.d.get("boss") else 7)
            fname = gfx.anim_frame(self.sprite, "walk", int(self.anim * rate) % 4)
        else:
            fname = self.sprite

        im = gfx.img(fname) if self.face >= 0 else gfx.flipped(fname)
        fly_off = (14 + math.sin(self.anim * 6) * 3) if self.fly else 0
        x = p.x - im.get_width() / 2
        y = p.y + self.r * 0.45 - (im.get_height() - 4) - fly_off
        surf.blit(im, (x, y))
        if self.flash > 0:
            w = gfx.white(fname)
            if self.face < 0:
                w = pygame.transform.flip(w, True, False)
            surf.blit(w, (x, y))
        if self.state == "potion":
            rad = self.r + 6 + int(math.sin(t * 18) * 3)
            pygame.draw.circle(surf, (158, 255, 72), (int(p.x), int(p.y - 14)), rad, 2)
            pygame.draw.circle(surf, (220, 255, 160), (int(p.x), int(p.y - 14)), max(4, rad - 5), 1)
        if self.state == "wind" and not self.d.get("boss"):
            gfx.text(surf, "!", (p.x, y + 4), 14, (255, 60, 60), center=True)
        if not self.d.get("boss") and self.hp < self.max_hp:
            w = 18 if self.d.get("guard") else 14
            by = p.y - self.r * 2.2 - fly_off - 8
            pygame.draw.rect(surf, (30, 8, 10), (p.x - w / 2, by, w, 3))
            pygame.draw.rect(surf, (220, 45, 50), (p.x - w / 2, by, w * self.hp / self.max_hp, 3))
