"""High-craft procedural pixel-art character sprites & animations for Savage Path.
Faithfully styled after assets_reference/ (dark-green & gold power armor, crimson tabards,
skull belt buckles, dripping neon-green toxic slime, horned mutants, armored werewolf,
bat-winged grenadier, treaded green/gold mech, imp monsters, tentacle mutant, and 4-arm Voss)
plus Rogan styled after cut1.png (field cap with gold badge, flowing red scarf, green field jacket,
leather harness, rucksack, blue-grey pants, combat boots).

Every sprite uses a generously padded canvas centered on CW // 2 with feet anchored at CH - 4
so wide weapons, wings, horns, and 4 arms NEVER clip.
"""
import math
import pygame

OUT = (14, 11, 18)
GOLD = (212, 166, 56)
GOLD_HI = (248, 220, 112)
GOLD_DK = (132, 94, 28)
ARMOR = (36, 68, 34)
ARMOR_HI = (68, 112, 52)
ARMOR_DK = (20, 40, 22)
RED = (148, 32, 34)
RED_HI = (192, 52, 48)
RED_DK = (88, 18, 22)
SLIME = (158, 248, 52)
SLIME_HI = (224, 255, 148)
SLIME_DK = (82, 168, 28)
BONE = (216, 198, 152)
BONE_DK = (138, 114, 74)
TENTACLE = (144, 42, 62)
TENTACLE_DK = (88, 22, 38)
STEEL = (156, 166, 178)
STEEL_DK = (62, 68, 76)
DARK_METAL = (36, 40, 44)


def _r(v):
    return int(round(v))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def line(s, c, a, b, w=1):
    pygame.draw.line(s, c, (_r(a[0]), _r(a[1])), (_r(b[0]), _r(b[1])), max(1, _r(w)))


def circ(s, c, p, r):
    pygame.draw.circle(s, c, (_r(p[0]), _r(p[1])), max(1, _r(r)))


def poly(s, c, pts):
    pygame.draw.polygon(s, c, [(_r(x), _r(y)) for x, y in pts])


def ellip(s, c, cx, cy, w, h):
    pygame.draw.ellipse(s, c, (_r(cx - w / 2), _r(cy - h / 2), max(1, _r(w)), max(1, _r(h))))


def rect(s, c, x, y, w, h, br=0):
    r = pygame.Rect(_r(x), _r(y), max(1, _r(w)), max(1, _r(h)))
    if br > 0:
        pygame.draw.rect(s, c, r, border_radius=max(1, _r(br)))
    else:
        pygame.draw.rect(s, c, r)


def outlined(s, out_col=OUT):
    """Add crisp 1px dark outline around non-transparent pixels."""
    w, h = s.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    # copy opaque pixels cleanly
    for x in range(w):
        for y in range(h):
            c = s.get_at((x, y))
            if c[3] > 50:
                out.set_at((x, y), (c[0], c[1], c[2], 255))
    # add 4-neighbor outline
    for x in range(w):
        for y in range(h):
            if out.get_at((x, y))[3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and s.get_at((nx, ny))[3] > 50:
                        out.set_at((x, y), (*out_col, 255))
                        break
    return out


def slime_drip(s, x, y, length, k, phase=0):
    """Draw dripping neon-green toxic slime strand + droplet."""
    d = math.sin(phase) * 0.6 * k
    line(s, SLIME_DK, (x, y), (x, y + length + d), max(1, 1.3 * k))
    line(s, SLIME, (x, y), (x, y + length * 0.8 + d), max(1, 0.9 * k))
    circ(s, SLIME_HI, (x, y + length + d + 0.6 * k), max(0.8, 0.9 * k))


def draw_skull(s, cx, cy, k):
    """Tiny pixel-art gold/bone skull for belt buckles & hammers."""
    circ(s, BONE, (cx, cy - 0.3 * k), 1.6 * k)
    rect(s, BONE_DK, cx - 1.1 * k, cy + 0.6 * k, 2.2 * k, 1.0 * k)
    rect(s, OUT, cx - 0.9 * k, cy - 0.5 * k, 0.7 * k, 0.7 * k)
    rect(s, OUT, cx + 0.3 * k, cy - 0.5 * k, 0.7 * k, 0.7 * k)


def draw_horn(s, base, tip, bend, k, col=BONE, col_dk=BONE_DK):
    """Draw curved bone horn from base to tip."""
    mx = (base[0] + tip[0]) / 2 + bend[0]
    my = (base[1] + tip[1]) / 2 + bend[1]
    dx = tip[0] - base[0]
    dy = tip[1] - base[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    w0 = 1.6 * k
    w1 = 0.9 * k
    pts = [
        (base[0] + nx * w0, base[1] + ny * w0),
        (mx + nx * w1, my + ny * w1),
        tip,
        (mx - nx * w1, my - ny * w1),
        (base[0] - nx * w0, base[1] - ny * w0),
    ]
    poly(s, col_dk, pts)
    line(s, col, base, (mx, my), max(1, 1.3 * k))
    line(s, col, (mx, my), tip, max(1, 0.9 * k))


# ================================================================== WEAPONS
def draw_weapon(s, kind, hand, ang, k, st, flash=False, ph=0.0):
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])

    def pt(t, off=0.0):
        return (hand[0] + d[0] * t + n[0] * off, hand[1] + d[1] * t + n[1] * off)

    glow = st.get("glow", SLIME)
    trim = st.get("trim", GOLD)
    wood = (104, 68, 38)
    wood_dk = (66, 42, 24)
    drips = st.get("drips", False)

    if kind == "sword":
        L = 20.0 * k
        # pommel & grip
        line(s, wood, pt(-4 * k), pt(2 * k), 2.1 * k)
        circ(s, trim, pt(-4.2 * k), 1.3 * k)
        # gold crossguard
        line(s, trim, pt(2 * k, -4.0 * k), pt(2 * k, 4.0 * k), 2.0 * k)
        # glowing neon-green outer aura + dark green/steel core matching elite_guard_longsword & captain voss
        poly(s, glow, [pt(2.4 * k, -2.5 * k), pt(L, -2.0 * k), pt(L + 4.2 * k, 0), pt(L, 2.0 * k), pt(2.4 * k, 2.5 * k)])
        poly(s, ARMOR_DK, [pt(2.6 * k, -1.3 * k), pt(L - 0.5 * k, -0.9 * k), pt(L + 2.2 * k, 0), pt(L - 0.5 * k, 0.9 * k), pt(2.6 * k, 1.3 * k)])
        line(s, SLIME_HI, pt(3.2 * k, -1.6 * k), pt(L + 1 * k, -1.2 * k), 0.8 * k)
        if drips:
            slime_drip(s, pt(L * 0.55)[0], pt(L * 0.55)[1], 2.8 * k, k, ph)

    elif kind == "axe":
        # Massive double-headed battleaxe with glowing neon-green blades (elite_guard_bigaxe & voss2)
        L = 19.5 * k
        line(s, wood_dk, pt(-7 * k), pt(L + 1 * k), 2.4 * k)
        line(s, wood, pt(-6 * k), pt(L), 1.4 * k)
        circ(s, trim, pt(-7 * k), 1.4 * k)
        # double crescent blade
        for sgn in (-1, 1):
            outer = [
                pt(L - 6.5 * k, sgn * 1.4 * k),
                pt(L - 8.0 * k, sgn * 7.8 * k),
                pt(L - 2.0 * k, sgn * 9.8 * k),
                pt(L + 3.5 * k, sgn * 8.2 * k),
                pt(L + 4.5 * k, sgn * 2.2 * k),
            ]
            inner = [
                pt(L - 5.2 * k, sgn * 1.4 * k),
                pt(L - 6.0 * k, sgn * 6.0 * k),
                pt(L - 1.5 * k, sgn * 7.5 * k),
                pt(L + 2.2 * k, sgn * 6.4 * k),
                pt(L + 3.0 * k, sgn * 1.8 * k),
            ]
            poly(s, glow, outer)
            poly(s, ARMOR_DK, inner)
            line(s, trim, pt(L - 2 * k, sgn * 2 * k), pt(L - 2 * k, sgn * 5.8 * k), 1.1 * k)
        circ(s, trim, pt(L - 1.5 * k), 2.0 * k)
        if drips:
            slime_drip(s, pt(L, 7 * k)[0], pt(L, 7 * k)[1], 3.2 * k, k, ph + 1.0)

    elif kind == "hammer":
        # Huge square skull-embossed toxic warhammer (elite_armored.png)
        L = 15.5 * k
        line(s, wood_dk, pt(-5 * k), pt(L), 2.6 * k)
        line(s, wood, pt(-4 * k), pt(L - 1 * k), 1.5 * k)
        circ(s, trim, pt(-5.2 * k), 1.5 * k)
        head = [pt(L - 4.5 * k, -7.2 * k), pt(L + 5.8 * k, -7.2 * k), pt(L + 5.8 * k, 7.2 * k), pt(L - 4.5 * k, 7.2 * k)]
        poly(s, ARMOR_DK, head)
        # gold end caps
        line(s, trim, pt(L - 4.5 * k, -7.2 * k), pt(L - 4.5 * k, 7.2 * k), 1.8 * k)
        line(s, trim, pt(L + 5.6 * k, -7.2 * k), pt(L + 5.6 * k, 7.2 * k), 1.8 * k)
        # slime rim on impact faces
        line(s, glow, pt(L + 6.1 * k, -6.5 * k), pt(L + 6.1 * k, 6.5 * k), 1.3 * k)
        line(s, glow, pt(L - 3.0 * k, -7.4 * k), pt(L + 4.5 * k, -7.4 * k), 1.0 * k)
        # skull emblem on side of hammer
        hc = pt(L + 0.6 * k, 0)
        draw_skull(s, hc[0], hc[1], k * 1.1)
        slime_drip(s, pt(L + 4 * k, 6.5 * k)[0], pt(L + 4 * k, 6.5 * k)[1], 3.8 * k, k, ph)

    elif kind == "club":
        line(s, wood_dk, pt(-3 * k), pt(14 * k), 3.6 * k)
        line(s, wood, pt(-2 * k), pt(13 * k), 2.2 * k)
        for t in (8, 10.5, 13):
            circ(s, STEEL, pt(t * k, 2.0 * k), 1.0 * k)
            circ(s, STEEL, pt(t * k, -1.8 * k), 0.9 * k)

    elif kind == "rifle":
        # Heavy dark-green & gold bolt rifle (elite_guard_rifle.png)
        line(s, DARK_METAL, pt(-8 * k), pt(-2 * k), 3.0 * k)
        line(s, ARMOR, pt(-3 * k), pt(12 * k), 3.4 * k)
        line(s, ARMOR_HI, pt(-2 * k, -1.2 * k), pt(10 * k, -1.2 * k), 1.0 * k)
        line(s, DARK_METAL, pt(12 * k), pt(18 * k), 2.0 * k)
        line(s, DARK_METAL, pt(4 * k, 1.5 * k), pt(4 * k, 5.2 * k), 2.2 * k)
        line(s, trim, pt(2 * k), pt(8 * k), 1.1 * k)
        if flash:
            poly(s, (255, 240, 140), [pt(18 * k), pt(24 * k, -3 * k), pt(28 * k), pt(24 * k, 3 * k)])

    elif kind == "pistol":
        line(s, DARK_METAL, pt(-1 * k), pt(7 * k), 2.8 * k)
        line(s, wood, pt(0), pt(-1.2 * k, 3.4 * k), 2.0 * k)
        line(s, STEEL, pt(1 * k, -0.8 * k), pt(6.5 * k, -0.8 * k), 0.9 * k)
        if flash:
            poly(s, (255, 235, 130), [pt(7.5 * k), pt(12 * k, -2 * k), pt(14.5 * k), pt(12 * k, 2 * k)])

    elif kind == "sniper":
        # Extra-long toxic mutant sniper rifle with glowing green scope & dripping ooze (elite_sniper.png)
        line(s, DARK_METAL, pt(-10 * k), pt(-3 * k), 3.0 * k)
        line(s, ARMOR_DK, pt(-4 * k), pt(18 * k), 3.2 * k)
        line(s, ARMOR, pt(-3 * k, -0.8 * k), pt(17 * k, -0.8 * k), 1.4 * k)
        line(s, DARK_METAL, pt(18 * k), pt(29 * k), 2.1 * k)
        line(s, trim, pt(14 * k, -1.6 * k), pt(14 * k, 1.6 * k), 1.4 * k)
        line(s, trim, pt(25 * k, -1.3 * k), pt(25 * k, 1.3 * k), 1.4 * k)
        # scope with glowing green lens
        line(s, DARK_METAL, pt(1 * k, -3.0 * k), pt(10 * k, -3.0 * k), 2.2 * k)
        circ(s, SLIME, pt(10.5 * k, -3.0 * k), 1.6 * k)
        circ(s, SLIME_HI, pt(10.8 * k, -3.2 * k), 0.7 * k)
        # tentacle wrap & slime drips
        line(s, TENTACLE, pt(17 * k, 1.4 * k), pt(22 * k, 2.8 * k), 1.3 * k)
        slime_drip(s, pt(12 * k, 1.5 * k)[0], pt(12 * k, 1.5 * k)[1], 3.5 * k, k, ph)
        slime_drip(s, pt(26 * k, 1.2 * k)[0], pt(26 * k, 1.2 * k)[1], 4.0 * k, k, ph + 1.5)
        if flash:
            poly(s, SLIME_HI, [pt(29 * k), pt(35 * k, -3 * k), pt(40 * k), pt(35 * k, 3 * k)])

    elif kind == "cannon":
        # Heavy dark-green & gold plasma cannon with glowing green barrel (captain voss.png & captain_4arms.png)
        line(s, ARMOR_DK, pt(-5 * k), pt(13 * k), 6.2 * k)
        line(s, ARMOR, pt(-4 * k, -1.2 * k), pt(12 * k, -1.2 * k), 2.4 * k)
        # gold bands
        line(s, trim, pt(1 * k, -3.2 * k), pt(1 * k, 3.2 * k), 1.6 * k)
        line(s, trim, pt(11.5 * k, -3.2 * k), pt(11.5 * k, 3.2 * k), 1.8 * k)
        # glowing green energy core & muzzle
        circ(s, SLIME, pt(4 * k), 1.5 * k)
        ellip(s, SLIME, pt(13.2 * k)[0], pt(13.2 * k)[1], 3.2 * k, 5.0 * k)
        ellip(s, SLIME_HI, pt(13.4 * k)[0], pt(13.4 * k)[1], 1.6 * k, 2.8 * k)
        if drips:
            slime_drip(s, pt(12 * k, 3.0 * k)[0], pt(12 * k, 3.0 * k)[1], 3.6 * k, k, ph)
        if flash:
            poly(s, SLIME_HI, [pt(14 * k), pt(22 * k, -5 * k), pt(27 * k), pt(22 * k, 5 * k)])

    elif kind == "shield":
        # Spiked kite shield with gold chaos star & green slime (elite_armored.png)
        pts = [
            pt(-2.5 * k, -10.5 * k),
            pt(4.5 * k, -8.5 * k),
            pt(6.2 * k, 0),
            pt(4.2 * k, 8.8 * k),
            pt(-2.0 * k, 11.2 * k),
            pt(-5.2 * k, 0),
        ]
        poly(s, ARMOR_DK, pts)
        inner = [
            pt(-1.8 * k, -8.6 * k),
            pt(3.5 * k, -7.0 * k),
            pt(4.8 * k, 0),
            pt(3.2 * k, 7.2 * k),
            pt(-1.4 * k, 9.2 * k),
            pt(-3.8 * k, 0),
        ]
        poly(s, ARMOR, inner)
        pygame.draw.polygon(s, trim, [(_r(x), _r(y)) for x, y in pts], max(1, _r(1.3 * k)))
        # gold chaos star emblem
        c0 = pt(0.5 * k, 0)
        circ(s, trim, c0, 2.4 * k)
        circ(s, ARMOR_DK, c0, 1.2 * k)
        for i_sp in range(8):
            sa = math.radians(i_sp * 45)
            line(s, trim, c0, (c0[0] + math.cos(sa) * 4.8 * k, c0[1] + math.sin(sa) * 4.8 * k), 1.0 * k)
        # bone spikes + slime on top/bottom
        draw_horn(s, pt(3.5 * k, -7.5 * k), pt(6.5 * k, -10.5 * k), (0, -1 * k), k * 0.8)
        draw_horn(s, pt(3.5 * k, 7.5 * k), pt(6.2 * k, 10.2 * k), (0, 1 * k), k * 0.8)
        slime_drip(s, pt(0, -9 * k)[0], pt(0, -9 * k)[1], 3.8 * k, k, ph)
        slime_drip(s, pt(3 * k, 7 * k)[0], pt(3 * k, 7 * k)[1], 3.0 * k, k, ph + 2)

    elif kind == "claws":
        for off in (-2.0, 0, 2.0):
            line(s, BONE, pt(0.5 * k, off * k), pt(6.5 * k, off * 1.45 * k), 1.4 * k)
        if drips:
            slime_drip(s, pt(5.5 * k)[0], pt(5.5 * k)[1], 3.2 * k, k, ph)
        else:
            circ(s, glow, pt(6.2 * k), 0.9 * k)

    elif kind == "mutant_claw":
        # Big pale-purple mutated clawed hand dripping green slime (captain_4arms.png)
        for off in (-2.2, -0.6, 0.9, 2.2):
            line(s, (156, 130, 140), pt(0.5 * k, off * k), pt(4.8 * k, off * 1.3 * k), 1.4 * k)
            line(s, BONE, pt(3.8 * k, off * 1.15 * k), pt(6.2 * k, off * 1.4 * k), 1.0 * k)
        slime_drip(s, pt(4.0 * k, 0.5 * k)[0], pt(4.0 * k, 0.5 * k)[1], 2.2 * k, k, ph)


def held_object(s, kind, hand, k, ph=0.0):
    if kind == "grenade":
        circ(s, (44, 72, 40), (hand[0] + 1.2 * k, hand[1] - 1.2 * k), 2.6 * k)
        circ(s, SLIME, (hand[0] + 1.2 * k, hand[1] - 1.2 * k), 1.3 * k)
        circ(s, (180, 186, 192), (hand[0] + 1.2 * k, hand[1] - 3.6 * k), 0.9 * k)
    elif kind == "rock":
        poly(s, (108, 108, 118), [
            (hand[0] - 2.4 * k, hand[1] - 1 * k),
            (hand[0] + 0.5 * k, hand[1] - 4.2 * k),
            (hand[0] + 3.6 * k, hand[1] - 2.4 * k),
            (hand[0] + 2.8 * k, hand[1] + 1.2 * k),
            (hand[0] - 1.4 * k, hand[1] + 1.4 * k),
        ])
        circ(s, (156, 158, 168), (hand[0] + 0.4 * k, hand[1] - 2.2 * k), 1.2 * k)
    elif kind == "bottle":
        # Glowing green mutant potion bottle!
        rect(s, (220, 240, 220), hand[0] - 1.6 * k, hand[1] - 5.8 * k, 3.4 * k, 5.4 * k, br=1)
        rect(s, SLIME, hand[0] - 1.2 * k, hand[1] - 4.4 * k, 2.6 * k, 3.6 * k)
        rect(s, SLIME_HI, hand[0] - 0.8 * k, hand[1] - 4.0 * k, 1.0 * k, 2.4 * k)
        rect(s, (140, 100, 60), hand[0] - 0.8 * k, hand[1] - 7.0 * k, 1.8 * k, 1.4 * k)


# ================================================================== HUMANOID RIG
ARM_REST = {
    "melee": (52, -52),
    "ranged": (76, -4),
    "free": (16, 0),
    "shield": (48, -90),
    "cannon": (84, -10),
    "zfree": (82, 0),
    "axe_low": (-62, -132),
}
ARM_A0 = {
    "melee": (175, -142),
    "ranged": (84, -8),
    "free": (152, 0),
    "shield": (54, -90),
    "cannon": (94, -14),
    "zfree": (156, 0),
    "axe_low": (-120, -135),
}
ARM_A1 = {
    "melee": (92, 24),
    "ranged": (88, -12),
    "free": (94, 0),
    "shield": (62, -90),
    "cannon": (78, -4),
    "zfree": (102, 0),
    "axe_low": (66, 20),
}
ARM_A2 = {
    "melee": (54, 68),
    "ranged": (68, 5),
    "free": (50, 0),
    "shield": (50, -90),
    "cannon": (72, 4),
    "zfree": (60, 0),
    "axe_low": (32, 68),
}


def arm_angles(cfg, idx, anim, i, ph, main):
    t = cfg["kind"]
    if anim == "atk" and cfg.get("acts", True):
        return {0: ARM_A0, 1: ARM_A1, 2: ARM_A2}[i][t]
    if anim == "throw" and main:
        return {0: (208, 0), 1: (132, 0), 2: (68, 0)}[i]
    if anim == "drink" and main:
        return (195 if i == 0 else 215, 0)
    rest = ARM_REST[t]
    if anim == "walk":
        side = 1 if idx % 2 == 0 else -1
        if t in ("free", "zfree"):
            return (rest[0] + math.sin(ph) * 26 * side, rest[1])
        return (rest[0] + math.sin(ph) * 6, rest[1])
    return rest


def humanoid(cw, ch, B, st, anim, i=0):
    """Draw rigged humanoid centered at cw/2, feet at ch - 4, body scale k = B / 26."""
    s = pygame.Surface((cw, ch), pygame.SRCALPHA)
    k = B / 26.0
    cx, base = cw / 2.0, ch - 4.0
    ph = i * math.pi / 2.0
    bob = abs(math.sin(ph)) * 1.0 * k if anim == "walk" else 0.0
    stride = st.get("stride", 3.2) * k if anim == "walk" else 0.0
    lean = st.get("lean", 0.0) * k
    if anim == "atk":
        atk_scale = 0.45 if st["arms"][0]["kind"] in ("ranged", "cannon") else 1.0
        lean += {0: -1.8, 1: 3.0, 2: 1.5}[i] * k * atk_scale
    elif anim == "throw":
        lean += {0: -2.0, 1: 1.8, 2: 2.8}[i] * k
    elif anim == "drink":
        lean -= (0.8 if i == 0 else 1.6) * k

    b = st.get("bulk", 1.0)
    hipy = base - 8.2 * k + bob
    hip = (cx + lean * 0.3, hipy)
    shy = hipy - 8.4 * k
    sh = (cx + lean, shy)
    head = (sh[0] + 0.7 * k + lean * 0.18, shy - 4.2 * k)

    armor = st["armor"]
    armor_hi = st.get("armor_hi", shade(armor, 1.38))
    dark = st.get("dark", shade(armor, 0.52))
    trim = st.get("trim", GOLD)
    cloth = st.get("cloth")
    drips = st.get("drips", False)

    # --- 1. Bat / demon wings (fly_guard)
    if st.get("wings"):
        flap = math.sin(ph) * 0.9 if anim == "walk" else ({0: 0.7, 1: -0.6, 2: 0.2}[i] if anim in ("atk", "throw") else 0.25)
        for sgn, wx in ((-1, -2.0), (1, 2.0)):
            root = (sh[0] + wx * k, shy + 1.0 * k)
            elbow_w = (sh[0] + sgn * 8.5 * k, shy - 7.5 * k - flap * 4.5 * k)
            tip = (sh[0] + sgn * 16.5 * k, shy - 3.5 * k - flap * 7.5 * k)
            bot1 = (sh[0] + sgn * 12.0 * k, shy + 5.5 * k - flap * 3.0 * k)
            bot2 = (sh[0] + sgn * 6.0 * k, shy + 6.5 * k - flap * 1.5 * k)
            poly(s, st.get("wing", (102, 28, 30)), [root, elbow_w, tip, bot1, bot2])
            poly(s, shade(st.get("wing", (102, 28, 30)), 0.65), [root, elbow_w, bot2])
            # bone wing frame
            line(s, BONE, root, elbow_w, 1.8 * k)
            line(s, BONE, elbow_w, tip, 1.4 * k)
            line(s, BONE_DK, elbow_w, bot1, 1.0 * k)
            line(s, BONE_DK, elbow_w, bot2, 1.0 * k)
            if drips:
                slime_drip(s, tip[0], tip[1], 3.2 * k, k, ph + sgn)
                slime_drip(s, bot1[0], bot1[1], 2.5 * k, k, ph)

    # --- 2. Wolf tail (fast_guard)
    if st.get("wolf_tail"):
        wag = math.sin(ph) * 2.2 * k if anim == "walk" else 0.5 * k
        poly(s, (78, 58, 38), [
            (hip[0] - 3 * k * b, hipy + 1 * k),
            (hip[0] - 11.5 * k, hipy + 4.5 * k + wag),
            (hip[0] - 13.5 * k, hipy + 2.5 * k + wag),
            (hip[0] - 4 * k * b, hipy - 1.5 * k),
        ])
        line(s, (112, 86, 56), (hip[0] - 4 * k, hipy), (hip[0] - 11 * k, hipy + 3 * k + wag), 1.2 * k)

    # --- 3. Cape (behind body)
    if st.get("cape") and cloth:
        sway = math.sin(ph) * 1.8 * k if anim == "walk" else 0.6 * k
        poly(s, shade(cloth, 0.72), [
            (sh[0] - 4.4 * k * b, shy),
            (sh[0] + 1.2 * k, shy),
            (hip[0] - 5.5 * k * b - sway - lean * 0.4, base - 2.5 * k),
            (hip[0] - 9.2 * k * b - sway, base - 0.8 * k),
        ])
        line(s, cloth, (sh[0] - 3.6 * k * b, shy + 1 * k), (hip[0] - 7.5 * k * b - sway, base - 1.8 * k), 1.4 * k)

    # --- 4. Backpack / rucksack (Rogan)
    if st.get("pack"):
        px0 = sh[0] - 7.2 * k
        rect(s, shade(st["pack"], 0.72), px0, shy + 0.2 * k, 4.4 * k, 7.6 * k, br=1)
        rect(s, st["pack"], px0 + 0.5 * k, shy + 0.8 * k, 3.2 * k, 6.2 * k)
        # bedroll on top of pack
        ellip(s, (98, 102, 92), px0 + 2.0 * k, shy - 0.5 * k, 4.8 * k, 2.5 * k)
        line(s, (56, 38, 24), (px0 + 0.4 * k, shy + 3.0 * k), (px0 + 3.8 * k, shy + 3.0 * k), 1.0 * k)

    # --- 5. Back arms
    arms = st["arms"]

    def draw_arm(idx, cfg):
        main = idx == 0
        th, wa = arm_angles(cfg, idx, anim, i, ph, main)
        sx = sh[0] + cfg.get("dx", 4.5) * k * b
        sy = shy + cfg.get("dy", 1.2) * k
        th_r = math.radians(th)
        dv = (math.sin(th_r), math.cos(th_r))
        alen = cfg.get("len", 8.0) * k
        hand = (sx + dv[0] * alen, sy + dv[1] * alen)
        elbow = (sx + dv[0] * alen * 0.52 + dv[1] * 1.1 * k, sy + dv[1] * alen * 0.52 - dv[0] * 1.1 * k)
        aw = cfg.get("w", 3.1) * k
        flesh_arm = cfg.get("flesh", False)
        if flesh_arm:
            arm_col = (146, 118, 128)
            fore_col = (168, 138, 146)
        else:
            arm_col = shade(armor, 0.86) if cfg.get("armored", True) else st["skin"]
            fore_col = st.get("glove", dark) if not cfg.get("armored", True) else shade(armor, 0.74)
        line(s, arm_col, (sx, sy), elbow, aw)
        line(s, fore_col, elbow, hand, aw * 0.88)
        if cfg.get("armored", True) and not flesh_arm and st.get("pads"):
            # gold cuff rings like reference marines
            circ(s, trim, elbow, aw * 0.48)
            circ(s, trim, hand, aw * 0.52)
        circ(s, st.get("glove", dark) if not flesh_arm else (162, 132, 140), hand, aw * 0.56)
        if drips and (flesh_arm or st.get("arm_drips")):
            slime_drip(s, elbow[0], elbow[1] + 1 * k, 2.6 * k, k, ph + idx)

        # Held object during throw / drink
        if anim == "throw" and main and i < 2:
            held_object(s, st.get("obj", "grenade"), hand, k, ph)
        elif anim == "drink" and main:
            held_object(s, "bottle", hand, k, ph)

        # Weapon in hand
        wk = cfg.get("w_kind")
        if wk and not (anim in ("throw", "drink") and main):
            fl = anim == "atk" and i == 1 and wk in ("rifle", "pistol", "sniper", "cannon")
            draw_weapon(s, wk, hand, wa, k, st, fl, ph)

        # Melee motion slash trail on strike frame (atk1)
        if anim == "atk" and i == 1 and wk in ("sword", "axe", "hammer", "claws", "mutant_claw") and cfg.get("trail", True):
            ex = (hand[0] + math.cos(math.radians(wa)) * 16 * k, hand[1] + math.sin(math.radians(wa)) * 16 * k)
            tc = SLIME_HI if st.get("glow") == SLIME else (240, 245, 250)
            line(s, tc, (hand[0] - 4 * k, hand[1] - 11 * k), (ex[0] + 3 * k, ex[1] + 2 * k), 1.3 * k)

    for idx, cfg in enumerate(arms):
        if cfg.get("behind"):
            draw_arm(idx, cfg)

    # --- 6. Legs & boots (or wolf paws)
    for side in (-1, 1):
        p2 = ph + (math.pi if side > 0 else 0.0)
        fx = hip[0] + side * 2.2 * k * b + math.sin(p2) * stride
        lift = max(0.0, math.cos(p2)) * stride * 0.42
        fy = base - lift
        kx = (hip[0] + side * 2.1 * k * b + fx) / 2.0 + 1.2 * k
        ky = (hipy + fy) / 2.0
        lc = shade(st.get("leg", dark), 0.78 if side < 0 else 1.0)
        line(s, lc, (hip[0] + side * 2.1 * k * b, hipy), (kx, ky), 3.6 * k * b)
        line(s, lc, (kx, ky), (fx, fy), 3.4 * k * b)
        if st.get("greaves"):
            line(s, shade(armor, 0.88 if side < 0 else 1.05), (kx, ky), (fx, fy - 1.2 * k), 3.0 * k * b)
            # gold knee & ankle bands matching reference armor
            circ(s, trim, (kx, ky), 1.3 * k * b)
            line(s, trim, (fx - 1.8 * k * b, fy - 1.8 * k), (fx + 1.8 * k * b, fy - 1.8 * k), 1.0 * k)
            if st.get("knee_horns") and side > 0:
                draw_horn(s, (kx + 0.8 * k, ky), (kx + 3.6 * k, ky - 2.6 * k), (0, -1 * k), k * 0.7)
        if st.get("wolf_feet"):
            for cl in (-1.4, 0, 1.4):
                line(s, BONE, (fx + cl * k, fy - 0.5 * k), (fx + cl * k + 1.4 * k, fy + 1.0 * k), 1.1 * k)
        else:
            rect(s, st.get("boot", (32, 26, 24)), fx - 2.0 * k * b, fy - 1.6 * k, 4.8 * k * b, 2.5 * k)
            if st.get("greaves"):
                line(s, trim, (fx - 1.6 * k * b, fy - 1.5 * k), (fx + 2.2 * k * b, fy - 1.5 * k), 0.8 * k)

    # --- 7. Torso & chest armor
    torso_pts = [
        (sh[0] - 5.4 * k * b, shy),
        (sh[0] + 5.4 * k * b, shy),
        (hip[0] + 4.4 * k * b, hipy),
        (hip[0] - 4.4 * k * b, hipy),
    ]
    poly(s, dark, torso_pts)
    poly(s, armor, [
        (sh[0] - 4.4 * k * b, shy + 0.6 * k),
        (sh[0] + 4.4 * k * b, shy + 0.6 * k),
        (hip[0] + 3.4 * k * b, hipy - 1.2 * k),
        (hip[0] - 3.4 * k * b, hipy - 1.2 * k),
    ])
    # highlight upper chest plate
    line(s, armor_hi, (sh[0] - 3.4 * k * b, shy + 1.5 * k), (sh[0] + 3.4 * k * b, shy + 1.5 * k), 1.3 * k)

    # Crimson diagonal sash (Captain Voss)
    if st.get("sash"):
        line(s, RED, (sh[0] - 3.6 * k * b, shy + 0.5 * k), (hip[0] + 3.4 * k * b, hipy - 1.0 * k), 2.1 * k)
        line(s, RED_HI, (sh[0] - 3.2 * k * b, shy + 0.8 * k), (hip[0] + 2.8 * k * b, hipy - 1.2 * k), 0.8 * k)

    # Gold chest eagle emblem (marines, elite guards, Voss)
    if st.get("eagle"):
        ex, ey = sh[0] + 0.4 * k, shy + 3.2 * k
        poly(s, GOLD, [
            (ex - 3.6 * k * b, ey - 0.6 * k),
            (ex, ey + 0.8 * k),
            (ex + 3.6 * k * b, ey - 0.6 * k),
            (ex + 2.4 * k * b, ey + 1.2 * k),
            (ex, ey + 1.8 * k),
            (ex - 2.4 * k * b, ey + 1.2 * k),
        ])
        line(s, GOLD_HI, (ex - 2.8 * k * b, ey - 0.2 * k), (ex + 2.8 * k * b, ey - 0.2 * k), 0.8 * k)
    elif st.get("emblem"):
        circ(s, st["emblem"], (sh[0] + 0.5 * k, shy + 3.6 * k), 1.6 * k)

    # Tactical harness & ammo pouches (Rogan / soldiers)
    if st.get("harness"):
        hc = st["harness"]
        line(s, hc, (sh[0] - 2.6 * k, shy + 0.4 * k), (hip[0] - 2.2 * k, hipy - 1.0 * k), 1.3 * k)
        line(s, hc, (sh[0] + 2.6 * k, shy + 0.4 * k), (hip[0] + 2.2 * k, hipy - 1.0 * k), 1.3 * k)
        # waist ammo pouches
        rect(s, hc, hip[0] - 3.6 * k, hipy - 2.8 * k, 2.2 * k, 2.4 * k)
        rect(s, hc, hip[0] + 1.4 * k, hipy - 2.8 * k, 2.2 * k, 2.4 * k)
    elif st.get("vest"):
        poly(s, st["vest"], [
            (sh[0] - 3.6 * k, shy + 1 * k),
            (sh[0] + 3.6 * k, shy + 1 * k),
            (hip[0] + 3.0 * k, hipy - 1.8 * k),
            (hip[0] - 3.0 * k, hipy - 1.8 * k),
        ])
        for q in (-1.6, 1.6):
            rect(s, shade(st["vest"], 0.62), sh[0] + q * k - 0.9 * k, shy + 3.8 * k, 1.8 * k, 2.4 * k)

    # Tattered crimson front tabard (with gold emblem)
    if cloth and st.get("tabard"):
        sway = math.sin(ph) * 1.3 * k if anim == "walk" else 0.0
        poly(s, cloth, [
            (hip[0] - 2.4 * k * b, hipy - 0.6 * k),
            (hip[0] + 2.4 * k * b, hipy - 0.6 * k),
            (hip[0] + 2.6 * k * b + sway, base - 3.2 * k),
            (hip[0] + 1.0 * k + sway, base - 1.8 * k),
            (hip[0] + sway, base - 3.0 * k),
            (hip[0] - 1.2 * k + sway, base - 1.4 * k),
            (hip[0] - 2.6 * k * b + sway, base - 3.2 * k),
        ])
        # gold V-emblem on tabard
        poly(s, trim, [
            (hip[0] - 1.4 * k + sway * 0.4, hipy + 2.0 * k),
            (hip[0] + 1.4 * k + sway * 0.4, hipy + 2.0 * k),
            (hip[0] + sway * 0.5, hipy + 3.8 * k),
        ])

    # Belt & skull buckle
    rect(s, st.get("belt", (56, 40, 28)), hip[0] - 4.6 * k * b, hipy - 1.6 * k, 9.2 * k * b, 2.0 * k)
    if st.get("skull_belt"):
        draw_skull(s, hip[0] + 0.2 * k, hipy - 0.6 * k, k * 1.05)
    else:
        rect(s, trim, hip[0] - 1.0 * k, hipy - 1.4 * k, 2.2 * k, 1.6 * k)

    # Toxic green glowing chest crack / ooze on Voss2 & mutants
    if st.get("chest_glow"):
        circ(s, SLIME, (sh[0] + 0.4 * k, shy + 5.2 * k), 1.2 * k)
        circ(s, SLIME_HI, (sh[0] + 0.4 * k, shy + 5.2 * k), 0.5 * k)

    # --- 8. Massive Gold-Trimmed Pauldrons (space-marine style from reference)
    if st.get("pads"):
        pr = 3.2 * k * b
        for sx in (-1, 1):
            pc = (sh[0] + sx * 5.2 * k * b, shy + 0.6 * k)
            circ(s, trim, pc, pr + 0.7 * k)
            circ(s, armor, pc, pr)
            circ(s, armor_hi, (pc[0] - 0.5 * k, pc[1] - 0.8 * k), pr * 0.55)
            # curved bone horns erupting from mutant pauldrons (armored, sniper, fast)
            if st.get("pad_horns"):
                if sx < 0:
                    draw_horn(s, (pc[0] - 0.8 * k, pc[1] - pr * 0.6), (pc[0] - 4.8 * k, pc[1] - pr - 5.2 * k), (-1.5 * k, -1 * k), k * 0.95)
                    draw_horn(s, (pc[0] - pr * 0.6, pc[1]), (pc[0] - pr - 4.0 * k, pc[1] - 2.6 * k), (-1 * k, -1.5 * k), k * 0.75)
                else:
                    draw_horn(s, (pc[0] + 0.6 * k, pc[1] - pr * 0.6), (pc[0] + 3.8 * k, pc[1] - pr - 3.6 * k), (1.2 * k, -1 * k), k * 0.8)
            if st.get("pad_tentacles") and sx < 0:
                draw_horn(s, (pc[0] - pr * 0.5, pc[1] + 0.8 * k), (pc[0] - pr - 4.6 * k, pc[1] + 2.8 * k), (-1 * k, 2 * k), k * 0.75, TENTACLE, TENTACLE_DK)
                draw_horn(s, (pc[0] + 1.0 * k, pc[1] - pr), (pc[0] + 3.2 * k, pc[1] - pr - 4.6 * k), (-1.5 * k, -2 * k), k * 0.75, TENTACLE, TENTACLE_DK)
            if drips:
                slime_drip(s, pc[0] + sx * 1.2 * k, pc[1] + pr * 0.6, 3.2 * k, k, ph + sx)

    # --- 9. Flowing Crimson Scarf (Rogan - cut1.png)
    if st.get("scarf"):
        sc = st["scarf"]
        rect(s, shade(sc, 0.75), sh[0] - 3.6 * k, shy - 1.9 * k, 7.4 * k, 2.7 * k, br=1)
        rect(s, sc, sh[0] - 3.2 * k, shy - 1.6 * k, 6.6 * k, 1.8 * k)
        # flowing wind-blown scarf tail (animates smoothly during walk!)
        fl = math.sin(ph) * 1.8 * k if anim == "walk" else 0.4 * k
        poly(s, sc, [
            (sh[0] - 3.0 * k, shy - 1.2 * k),
            (sh[0] - 7.5 * k, shy - 0.2 * k + fl * 0.6),
            (sh[0] - 11.2 * k, shy + 1.6 * k + fl),
            (sh[0] - 9.8 * k, shy + 3.4 * k + fl),
            (sh[0] - 6.0 * k, shy + 1.8 * k + fl * 0.5),
            (sh[0] - 2.6 * k, shy + 1.0 * k),
        ])
        line(s, shade(sc, 1.25), (sh[0] - 3.2 * k, shy - 0.8 * k), (sh[0] - 9.5 * k, shy + 1.4 * k + fl), 0.8 * k)

    # --- 10. Head / Helmet / Officer Cap / Wolf Head
    helm = st.get("helm", "cap")
    hr = 3.5 * k * (1.08 if b > 1.2 else 1.0)

    if helm == "marine":
        # Rounded dark-green helmet with gold forehead emblem & glowing green eyes (elite_guard_*.png)
        circ(s, dark, head, hr + 0.5 * k)
        circ(s, armor, (head[0] - 0.2 * k, head[1] - 0.2 * k), hr)
        # gold forehead crest / brow band
        poly(s, GOLD, [
            (head[0] - 1.2 * k, head[1] - hr + 0.4 * k),
            (head[0] + 1.8 * k, head[1] - hr + 0.4 * k),
            (head[0] + 0.5 * k, head[1] - 0.6 * k),
        ])
        rect(s, (14, 16, 16), head[0] - 0.4 * k, head[1] - 0.4 * k, 3.8 * k, 1.8 * k)
        rect(s, st["eye"], head[0] + 0.4 * k, head[1] - 0.2 * k, 2.5 * k, 1.1 * k)
        rect(s, SLIME_HI, head[0] + 1.2 * k, head[1] - 0.1 * k, 1.1 * k, 0.7 * k)
        if st.get("horn", 0) > 0:
            hs = st["horn"]
            draw_horn(s, (head[0] - 1.8 * k, head[1] - hr + 0.6 * k), (head[0] - 4.4 * k * hs, head[1] - hr - 3.6 * k * hs), (-0.8 * k, -0.8 * k), k * 0.72)
            draw_horn(s, (head[0] + 1.6 * k, head[1] - hr + 0.6 * k), (head[0] + 4.0 * k * hs, head[1] - hr - 3.2 * k * hs), (0.8 * k, -0.8 * k), k * 0.72)
        if drips:
            slime_drip(s, head[0] + 1.2 * k, head[1] + 0.8 * k, 2.2 * k, k, ph)

    elif helm == "officer":
        # Captain Voss peaked military officer cap with gold eagle emblem & glowing green eyes (captain voss.png)
        circ(s, dark, head, hr + 0.4 * k)
        circ(s, armor, head, hr)
        # dark face mask + glowing green eyes
        rect(s, (16, 18, 18), head[0] - 0.4 * k, head[1] - 0.5 * k, 4.0 * k, 2.2 * k)
        rect(s, SLIME, head[0] + 0.4 * k, head[1] - 0.2 * k, 2.6 * k, 1.2 * k)
        rect(s, SLIME_HI, head[0] + 1.2 * k, head[1] - 0.1 * k, 1.0 * k, 0.7 * k)
        # peaked dark-green officer cap
        poly(s, ARMOR_DK, [
            (head[0] - hr - 0.6 * k, head[1] - 1.2 * k),
            (head[0] - hr - 0.2 * k, head[1] - hr - 1.8 * k),
            (head[0] + hr + 1.0 * k, head[1] - hr - 1.2 * k),
            (head[0] + hr + 0.4 * k, head[1] - 1.0 * k),
        ])
        line(s, GOLD, (head[0] - hr, head[1] - 1.3 * k), (head[0] + hr + 1.8 * k, head[1] - 1.0 * k), 1.1 * k)
        # gold eagle badge on cap front
        circ(s, GOLD_HI, (head[0] + 1.0 * k, head[1] - hr - 0.2 * k), 1.3 * k)
        if st.get("horn", 0) > 0:
            hs = st["horn"]
            draw_horn(s, (head[0] - 2.2 * k, head[1] - hr - 0.6 * k), (head[0] - 5.4 * k * hs, head[1] - hr - 4.4 * k * hs), (-1 * k, -1 * k), k * 0.75)
            draw_horn(s, (head[0] + 1.8 * k, head[1] - hr - 0.6 * k), (head[0] + 4.8 * k * hs, head[1] - hr - 4.0 * k * hs), (1 * k, -1 * k), k * 0.75)

    elif helm == "bug":
        # Fly guard horned helm with huge glowing green bug eyes (elite_fly.png)
        circ(s, ARMOR_DK, head, hr + 0.5 * k)
        circ(s, armor, head, hr)
        # big glowing green eyes
        ellip(s, SLIME, head[0] + 0.4 * k, head[1] - 0.2 * k, 2.4 * k, 2.0 * k)
        ellip(s, SLIME, head[0] + 2.4 * k, head[1] - 0.2 * k, 2.0 * k, 1.8 * k)
        circ(s, SLIME_HI, (head[0] + 0.6 * k, head[1] - 0.4 * k), 0.7 * k)
        circ(s, SLIME_HI, (head[0] + 2.6 * k, head[1] - 0.4 * k), 0.6 * k)
        # curved horns
        draw_horn(s, (head[0] - 1.2 * k, head[1] - hr + 0.5 * k), (head[0] - 3.2 * k, head[1] - hr - 4.2 * k), (0.8 * k, -1 * k), k * 0.85)
        draw_horn(s, (head[0] + 1.6 * k, head[1] - hr + 0.5 * k), (head[0] + 3.8 * k, head[1] - hr - 3.6 * k), (-0.8 * k, -1 * k), k * 0.8)

    elif helm == "wolf":
        # Armored bipedal werewolf head (elite_fast.png)
        fur = (88, 66, 44)
        fur_hi = (132, 102, 68)
        circ(s, fur, head, hr * 1.1)
        # pointed ears
        poly(s, fur, [(head[0] - 2.6 * k, head[1] - 2.4 * k), (head[0] - 3.6 * k, head[1] - 6.8 * k), (head[0] - 0.4 * k, head[1] - 3.0 * k)])
        poly(s, fur, [(head[0] + 0.6 * k, head[1] - 2.4 * k), (head[0] + 2.0 * k, head[1] - 6.6 * k), (head[0] + 2.8 * k, head[1] - 2.2 * k)])
        # wolf snout
        ellip(s, fur_hi, head[0] + 3.2 * k, head[1] + 1.2 * k, 4.8 * k, 3.4 * k)
        circ(s, OUT, (head[0] + 5.2 * k, head[1] + 0.6 * k), 0.9 * k)
        # fangs & glowing green eyes
        rect(s, BONE, head[0] + 3.6 * k, head[1] + 2.0 * k, 1.0 * k, 1.2 * k)
        rect(s, SLIME, head[0] + 0.8 * k, head[1] - 0.8 * k, 2.2 * k, 1.2 * k)
        rect(s, SLIME_HI, head[0] + 1.4 * k, head[1] - 0.7 * k, 0.9 * k, 0.8 * k)
        slime_drip(s, head[0] + 3.8 * k, head[1] + 2.6 * k, 2.2 * k, k, ph)

    elif helm == "zmarine":
        # Zombie soldier cracked marine helm oozing neon-green slime (zombie solder.png)
        circ(s, dark, head, hr + 0.4 * k)
        circ(s, armor, head, hr)
        # leaking glowing green visor ooze
        poly(s, SLIME, [
            (head[0] - 0.2 * k, head[1] - 0.6 * k),
            (head[0] + 3.4 * k, head[1] - 0.6 * k),
            (head[0] + 3.2 * k, head[1] + 0.8 * k),
            (head[0] + 1.8 * k, head[1] + 2.6 * k),
            (head[0] + 0.8 * k, head[1] + 0.8 * k),
        ])
        rect(s, SLIME_HI, head[0] + 0.4 * k, head[1] - 0.4 * k, 2.4 * k, 0.9 * k)
        line(s, GOLD, (head[0] - 1.2 * k, head[1] - hr + 0.8 * k), (head[0] + 1.8 * k, head[1] - hr + 0.8 * k), 1.0 * k)

    else:
        # Human / Zombie / Soldier head
        circ(s, shade(st["skin"], 0.85), head, hr)
        circ(s, st["skin"], (head[0] + 0.2 * k, head[1] - 0.2 * k), hr * 0.92)
        if st.get("stubble"):
            rect(s, shade(st["skin"], 0.74), head[0] - 1.2 * k, head[1] + 1.2 * k, 4.2 * k, 1.6 * k)
        if st.get("bloody_mouth"):
            rect(s, (156, 26, 30), head[0] + 0.6 * k, head[1] + 1.1 * k, 2.2 * k, 1.4 * k)
        # determined eyes + eyebrows
        rect(s, st["eye"], head[0] + 0.5 * k, head[1] - 0.4 * k, 1.2 * k, 1.2 * k)
        rect(s, st["eye"], head[0] + 2.2 * k, head[1] - 0.4 * k, 1.2 * k, 1.2 * k)
        if helm == "cap":
            # Rogan's dark field cap with gold star badge (cut1.png)
            hat = st.get("hat", (32, 34, 40))
            poly(s, hat, [
                (head[0] - hr - 0.3 * k, head[1] - 0.6 * k),
                (head[0] - hr + 0.2 * k, head[1] - hr - 1.0 * k),
                (head[0] + hr + 0.2 * k, head[1] - hr - 0.6 * k),
                (head[0] + hr + 0.4 * k, head[1] - 0.6 * k),
            ])
            line(s, shade(hat, 1.35), (head[0] - hr + 0.4 * k, head[1] - hr - 0.2 * k), (head[0] + hr - 0.4 * k, head[1] - hr - 0.2 * k), 0.9 * k)
            # visor brim
            line(s, shade(hat, 0.75), (head[0] + 0.4 * k, head[1] - 0.8 * k), (head[0] + hr + 2.4 * k, head[1] - 0.4 * k), 1.4 * k)
            # tiny gold star badge on cap
            rect(s, GOLD_HI, head[0] + 1.2 * k, head[1] - hr + 0.3 * k, 1.1 * k, 1.1 * k)
        elif helm == "helmet":
            hat = st.get("hat", (66, 74, 48))
            poly(s, hat, [
                (head[0] - hr - 0.6 * k, head[1] + 0.3 * k),
                (head[0] - hr - 0.1 * k, head[1] - hr - 0.5 * k),
                (head[0] + hr + 0.1 * k, head[1] - hr - 0.5 * k),
                (head[0] + hr + 0.6 * k, head[1] + 0.3 * k),
            ])
            line(s, shade(hat, 1.35), (head[0] - hr + 0.4 * k, head[1] - hr + 0.2 * k), (head[0] + hr - 0.4 * k, head[1] - hr + 0.2 * k), 1.0 * k)
        elif helm == "hero_hair":
            # Exposed heroic rugged face (NO helmet!) with dark eyebrows + swept tactical hair
            hat = st.get("hat", (48, 34, 24))
            hat_hi = shade(hat, 1.45)
            # stern brow line over eyes
            line(s, hat, (head[0] + 0.1 * k, head[1] - 1.1 * k), (head[0] + 3.4 * k, head[1] - 1.0 * k), 0.9 * k)
            # thick swept-back dark hair
            poly(s, hat, [
                (head[0] - hr - 0.8 * k, head[1] + 0.6 * k),
                (head[0] - hr - 1.2 * k, head[1] - 2.2 * k),
                (head[0] - 2.0 * k, head[1] - hr - 1.6 * k),
                (head[0] + 0.8 * k, head[1] - hr - 1.8 * k),
                (head[0] + hr + 0.6 * k, head[1] - 2.4 * k),
                (head[0] + hr + 0.2 * k, head[1] - 1.2 * k),
                (head[0] - 0.6 * k, head[1] - 1.4 * k),
                (head[0] - 2.2 * k, head[1] + 0.4 * k),
            ])
            line(s, hat_hi, (head[0] - 1.8 * k, head[1] - hr - 0.6 * k), (head[0] + 1.8 * k, head[1] - hr - 0.8 * k), 0.9 * k)
        elif helm == "hair":
            # Scruffy spiky zombie hair (zombie.png)
            hat = st.get("hat", (54, 40, 32))
            poly(s, hat, [
                (head[0] - hr - 0.8 * k, head[1] + 0.6 * k),
                (head[0] - hr - 1.4 * k, head[1] - 2.6 * k),
                (head[0] - 1.2 * k, head[1] - hr - 2.4 * k),
                (head[0] + 1.2 * k, head[1] - hr - 1.6 * k),
                (head[0] + hr + 0.8 * k, head[1] - 2.2 * k),
                (head[0] + 1.4 * k, head[1] - 0.8 * k),
            ])

    # --- 11. Front arms
    for idx, cfg in enumerate(arms):
        if not cfg.get("behind"):
            draw_arm(idx, cfg)

    return outlined(s)


# ================================================================== STYLES
def style_elite(weapon_main, armor=ARMOR, horn=0.0, bulk=1.08, cloth=RED, back=None,
                wings=False, drips=False, helm="marine", **kw):
    kind = {
        "sword": "melee", "axe": "melee", "hammer": "melee",
        "rifle": "ranged", "sniper": "ranged", "cannon": "cannon", "pistol": "ranged",
    }[weapon_main]
    arms = [dict(kind=kind, w_kind=weapon_main, dx=4.6, dy=1.2, len=8.4)]
    if back:
        arms.append(back)
    else:
        arms.append(dict(kind="free", dx=-4.6, dy=1.2, behind=True))
    st = dict(
        armor=armor, armor_hi=shade(armor, 1.42), dark=shade(armor, 0.52),
        trim=GOLD, cloth=cloth, skin=(112, 152, 90), eye=SLIME, helm=helm,
        cape=True, tabard=True, pads=True, greaves=True, eagle=True, skull_belt=True,
        horn=horn, bulk=bulk, arms=arms, glow=SLIME, stride=3.0,
        leg=shade(armor, 0.58), glove=shade(armor, 0.50), wings=wings, drips=drips,
    )
    st.update(kw)
    return st


def style_soldier(weapon_main="pistol", skin=(224, 178, 138), uniform=(76, 86, 56), hat=(58, 68, 44), eye=(28, 28, 34), **kw):
    kind = "ranged" if weapon_main in ("pistol", "rifle") else ("zfree" if weapon_main == "claws" else "melee")
    arms = [
        dict(kind=kind, w_kind=weapon_main, dx=4.2, dy=1.2, armored=False),
        dict(kind="ranged" if kind == "ranged" else "free", w_kind=None, dx=-4.2, dy=1.2, behind=True, armored=False, acts=False),
    ]
    st = dict(
        armor=uniform, dark=shade(uniform, 0.55), trim=(172, 148, 80), skin=skin, eye=eye,
        helm="helmet", hat=hat, arms=arms, stride=3.0, leg=shade(uniform, 0.72),
        boot=(38, 32, 28), vest=shade(uniform, 1.15), glove=shade(uniform, 0.6),
    )
    st.update(kw)
    return st


STYLES = {
    # --- Main Hero: ROGAN (Bulky elite-soldier power armor, NO helmet, rugged hair + crimson scarf & tabard!)
    "player": dict(
        armor=(42, 76, 44), armor_hi=(74, 122, 62), dark=(22, 44, 24), trim=(222, 178, 66),
        cloth=(182, 34, 38), skin=(226, 178, 142), eye=(24, 24, 30), helm="hero_hair", hat=(52, 36, 26),
        scarf=(196, 38, 40), stubble=True, pads=True, greaves=True, eagle=True, skull_belt=True,
        tabard=True, cape=False, bulk=1.18, stride=3.3, leg=(24, 46, 26), boot=(34, 28, 24),
        glove=(34, 52, 34), belt=(62, 42, 28), obj="grenade",
        arms=[
            dict(kind="free", dx=4.6, dy=1.2, armored=True, w=3.3, len=8.0),
            dict(kind="free", dx=-4.6, dy=1.2, armored=True, behind=True, w=3.3, len=8.0),
        ],
    ),
    # --- Fallen squadmate
    "friend": dict(
        armor=(64, 84, 108), armor_hi=(96, 122, 150), dark=(36, 48, 66), trim=(184, 176, 124),
        skin=(224, 178, 142), eye=(28, 28, 34), helm="helmet", hat=(54, 68, 88),
        pads=True, greaves=True, bulk=1.06, leg=(44, 56, 76), boot=(36, 30, 28),
        arms=[
            dict(kind="free", dx=4.2, dy=1.2, armored=True),
            dict(kind="free", dx=-4.2, dy=1.2, armored=True, behind=True),
        ],
    ),
    # --- Regular Soldier (matches elite-soldier dark-green & gold power armor design!)
    "soldier": dict(
        armor=ARMOR, armor_hi=ARMOR_HI, dark=ARMOR_DK, trim=GOLD, skin=(224, 178, 138),
        eye=SLIME, helm="marine", pads=True, greaves=True, eagle=True, skull_belt=False,
        cape=False, tabard=False, bulk=1.06, stride=3.0, leg=ARMOR_DK, glove=ARMOR_DK,
        boot=(34, 30, 26), belt=(56, 40, 28), glow=SLIME,
        arms=[
            dict(kind="ranged", w_kind="rifle", dx=4.4, dy=1.2, len=8.2, armored=True),
            dict(kind="ranged", w_kind=None, dx=-4.4, dy=1.2, behind=True, armored=True, acts=False),
        ],
    ),
    # --- Zombie Soldier (matches zombie solder.png: green/gold space-marine armor + leaking neon-green ooze!)
    "zombie_soldier": dict(
        armor=ARMOR, armor_hi=ARMOR_HI, dark=ARMOR_DK, trim=GOLD, skin=(134, 178, 76),
        eye=SLIME, helm="zmarine", pads=True, greaves=True, skull_belt=True, drips=True,
        arm_drips=True, lean=1.8, stride=2.3, bulk=1.08, leg=ARMOR_DK, glove=(128, 174, 72),
        arms=[
            dict(kind="zfree", w_kind="pistol", dx=4.4, dy=1.2, armored=True),
            dict(kind="zfree", w_kind="claws", dx=-4.4, dy=1.4, behind=True, armored=False),
        ],
    ),
    # --- Mutant Soldier (corrupted elite-soldier power armor + horns + glowing rift + mutated claws!)
    "mutant_soldier": dict(
        armor=(44, 64, 40), armor_hi=(76, 102, 56), dark=(24, 36, 22), trim=GOLD,
        skin=(162, 128, 138), eye=(245, 255, 76), helm="marine", horn=0.65,
        pads=True, pad_horns=True, greaves=True, skull_belt=True, chest_glow=True,
        drips=True, arm_drips=True, lean=1.5, stride=3.6, bulk=1.12, leg=(28, 42, 24),
        glove=(156, 120, 132), glow=SLIME,
        arms=[
            dict(kind="melee", w_kind="claws", dx=4.6, dy=1.2, len=8.4, armored=True, flesh=True),
            dict(kind="melee", w_kind="claws", dx=-4.6, dy=1.3, len=8.0, behind=True, armored=True, flesh=True),
        ],
    ),
    # --- Zombie (matches zombie.png: messy brown hair, rotting green face, red eyes, bloody mouth, torn shirt)
    "zombie": dict(
        armor=(124, 108, 86), armor_hi=(158, 142, 114), dark=(76, 62, 50), trim=(140, 42, 40),
        skin=(124, 152, 86), eye=(196, 34, 34), bloody_mouth=True, helm="hair", hat=(62, 42, 32),
        stride=2.1, lean=2.0, leg=(72, 62, 66), boot=(52, 46, 40), glove=(118, 148, 82),
        drips=True,
        arms=[
            dict(kind="zfree", w_kind="claws", dx=4.2, dy=1.2, armored=False),
            dict(kind="zfree", w_kind="claws", dx=-4.2, dy=1.2, behind=True, armored=False),
        ],
    ),
    # --- Elite Guards (match elite_guard_longsword / bigaxe / rifle.png!)
    "elite_guard": style_elite("sword", horn=0.0, bulk=1.08),
    "elite_guard_sword": style_elite("sword", horn=0.0, bulk=1.08),
    "elite_guard_axe": style_elite("axe", horn=0.0, bulk=1.10),
    "elite_guard_rifle": style_elite("rifle", horn=0.0, bulk=1.06),

    # --- Mini Boss (Levels 6-10)
    "mini_elite": style_elite("sword", armor=(40, 62, 36), horn=0.85, bulk=1.16, drips=True),

    # --- Level 5 BOSS: Elite Soldier (HUGE battleaxe warlord!)
    "elite_boss": style_elite(
        "axe", armor=(30, 56, 32), horn=0.9, bulk=1.22, cloth=(156, 26, 30), drips=True,
    ),

    # --- Level 10 BOSS Phase 1: CAPTAIN VOSS (matches captain voss.png: officer cap, sword + cannon!)
    "voss": style_elite(
        "sword", armor=(34, 64, 34), helm="officer", horn=0.0, bulk=1.18, sash=True,
        back=dict(kind="cannon", w_kind="cannon", dx=-2.6, dy=-2.4, behind=True, len=8.0),
        obj="rock", chest_glow=True,
    ),

    # --- 4 ELITE MUTANT GUARDS (match assets_reference/elite_mutant_gaurd/!)
    "armored_guard": style_elite(
        "hammer", armor=(38, 66, 36), horn=0.75, bulk=1.32,
        pad_horns=True, knee_horns=True, drips=True,
        back=dict(kind="shield", w_kind="shield", dx=-4.6, dy=1.8, len=5.5, armored=True),
        stride=2.4,
    ),
    "sniper_guard": style_elite(
        "sniper", armor=(34, 62, 34), horn=0.85, bulk=1.02,
        pad_horns=True, pad_tentacles=True, knee_horns=True, drips=True, stride=3.4,
    ),
    "fast_guard": dict(
        armor=ARMOR, armor_hi=ARMOR_HI, dark=ARMOR_DK, trim=GOLD, cloth=RED,
        skin=(88, 66, 44), eye=SLIME, helm="wolf", wolf_tail=True, wolf_feet=True,
        pads=True, pad_horns=True, greaves=True, tabard=True, skull_belt=True,
        drips=True, arm_drips=True, bulk=1.14, stride=4.2, lean=1.6,
        leg=(74, 56, 38), glove=(78, 58, 38), glow=SLIME,
        arms=[
            dict(kind="melee", w_kind="claws", dx=4.8, dy=1.2, len=8.6, w=3.4, armored=True),
            dict(kind="melee", w_kind="claws", dx=-4.8, dy=1.4, len=8.2, w=3.2, behind=True, armored=True),
        ],
    ),
    "fly_guard": style_elite(
        "pistol", armor=(40, 68, 38), helm="bug", horn=0.0, bulk=0.96,
        wings=True, wing=(112, 34, 34), drips=True, obj="grenade", stride=0.8,
        cape=False,
    ),
}

# --- Level 10 BOSS Phase 2: 4-ARM MUTANT CAPTAIN VOSS (matches captain voss.png + captain_4arms.png!)
_v2 = style_elite(
    "sword", armor=(30, 58, 32), helm="officer", horn=1.0, bulk=1.30,
    sash=True, pad_horns=True, knee_horns=True, drips=True, chest_glow=True, obj="rock",
)
_v2["arms"] = [
    dict(kind="melee", w_kind="sword", dx=5.2, dy=0.4, len=9.0, w=3.5),
    dict(kind="free", w_kind="mutant_claw", dx=5.2, dy=4.4, len=8.6, w=3.3, flesh=True),
    dict(kind="cannon", w_kind="cannon", dx=-3.2, dy=-2.2, len=8.2, w=3.4, behind=True),
    dict(kind="axe_low", w_kind="axe", dx=-5.4, dy=4.0, len=8.4, w=3.6, behind=True),
]
STYLES["voss2"] = _v2

# (canvas_w, canvas_h, body_height_B) — generous padding prevents ANY weapon/horn/wing clipping!
DIMS = {
    "player":            (72, 56, 34),
    "friend":            (64, 52, 32),
    "soldier":           (86, 56, 32),
    "zombie_soldier":    (74, 54, 32),
    "mutant_soldier":    (78, 58, 34),
    "zombie":            (48, 42, 25),
    "elite_guard":       (84, 62, 36),
    "elite_guard_sword": (84, 62, 36),
    "elite_guard_axe":   (96, 68, 36),
    "elite_guard_rifle": (94, 60, 36),
    "mini_elite":        (108, 80, 46),
    "elite_boss":        (150, 104, 56),
    "voss":              (144, 102, 58),
    "voss2":             (206, 132, 68),
    "armored_guard":     (116, 84, 44),
    "sniper_guard":      (142, 76, 42),
    "fast_guard":        (88, 70, 42),
    "fly_guard":         (100, 74, 40),
}


# ================================================================== CREATURES
def imp_monster(cw, ch, B, anim, i, weapon_kind=None):
    """Matches assets_reference/manster.png: stocky brown imp/goblin beast with spiky hair,
    pointed red-inner ears, glowing red eyes, white fangs, brown loincloth."""
    s = pygame.Surface((cw, ch), pygame.SRCALPHA)
    k = B / 22.0
    cx, base = cw / 2.0, ch - 4.0
    ph = i * math.pi / 2.0
    skin, skin_hi, skin_dk = (114, 96, 82), (148, 128, 108), (74, 58, 48)
    hair = (64, 44, 48)
    loin = (128, 52, 34)
    bob = abs(math.sin(ph)) * 1.1 * k if anim == "walk" else 0.0
    lunge = {0: -1.6, 1: 3.4, 2: 1.4}[i] * k if anim in ("atk", "throw") else 0.0

    # short wide legs
    for side in (-1, 1):
        p2 = ph + (math.pi if side > 0 else 0)
        fx = cx + side * 3.8 * k + (math.sin(p2) * 3.2 * k if anim == "walk" else 0)
        fy = base - (max(0, math.cos(p2)) * 2.0 * k if anim == "walk" else 0)
        line(s, skin_dk, (cx + side * 3.0 * k, base - 6.0 * k + bob), (fx, fy - 0.8 * k), 3.4 * k)
        ellip(s, skin_dk, fx + 0.6 * k, fy - 0.8 * k, 4.2 * k, 2.2 * k)

    # stocky torso + brown loincloth
    ellip(s, skin_dk, cx + lunge * 0.3, base - 8.2 * k + bob, 11.5 * k, 8.6 * k)
    ellip(s, skin, cx + lunge * 0.3, base - 8.6 * k + bob, 9.2 * k, 6.8 * k)
    poly(s, loin, [
        (cx - 4.8 * k + lunge * 0.2, base - 6.6 * k + bob),
        (cx + 4.8 * k + lunge * 0.2, base - 6.6 * k + bob),
        (cx + 2.2 * k + lunge * 0.2, base - 3.0 * k + bob),
        (cx - 2.2 * k + lunge * 0.2, base - 3.0 * k + bob),
    ])

    # big head + pointed red-inner ears + spiky dark hair
    head = (cx + 1.2 * k + lunge * 0.6, base - 13.8 * k + bob)
    # ears
    for sgn in (-1, 1):
        poly(s, skin_dk, [
            (head[0] + sgn * 3.5 * k, head[1] - 1.2 * k),
            (head[0] + sgn * 8.6 * k, head[1] - 4.4 * k),
            (head[0] + sgn * 5.2 * k, head[1] + 1.4 * k),
        ])
        poly(s, (154, 52, 42), [
            (head[0] + sgn * 4.2 * k, head[1] - 0.8 * k),
            (head[0] + sgn * 7.2 * k, head[1] - 3.2 * k),
            (head[0] + sgn * 5.0 * k, head[1] + 0.6 * k),
        ])
    ellip(s, skin, head[0], head[1], 10.6 * k, 8.8 * k)
    ellip(s, skin_hi, head[0] + 0.6 * k, head[1] - 0.6 * k, 7.2 * k, 5.4 * k)
    # spiky dark hair tuft
    poly(s, hair, [
        (head[0] - 5.2 * k, head[1] - 2.4 * k),
        (head[0] - 4.6 * k, head[1] - 6.2 * k),
        (head[0] - 1.8 * k, head[1] - 4.8 * k),
        (head[0] + 0.2 * k, head[1] - 7.6 * k),
        (head[0] + 2.2 * k, head[1] - 5.0 * k),
        (head[0] + 4.8 * k, head[1] - 6.0 * k),
        (head[0] + 5.2 * k, head[1] - 2.4 * k),
        (head[0] + 0.5 * k, head[1] - 1.4 * k),
    ])
    # glowing red eyes + white fangs
    for ex in (-1.2, 2.2):
        rect(s, (226, 44, 34), head[0] + ex * k, head[1] - 0.4 * k, 2.0 * k, 1.8 * k)
        rect(s, (255, 160, 100), head[0] + (ex + 0.5) * k, head[1] - 0.2 * k, 0.8 * k, 0.8 * k)
    for fx in (-1.4, 2.4):
        poly(s, (242, 240, 232), [
            (head[0] + fx * k, head[1] + 2.2 * k),
            (head[0] + (fx + 1.4) * k, head[1] + 2.2 * k),
            (head[0] + (fx + 0.7) * k, head[1] + 4.0 * k),
        ])

    # arms (clawing or holding spiked club)
    for side in (-1, 1):
        if anim in ("atk", "throw"):
            ang = {0: (158 if side > 0 else 118), 1: (92 if side > 0 else 72), 2: (48 if side > 0 else 42)}[i]
        elif anim == "walk":
            ang = 32 + math.sin(ph + (math.pi if side > 0 else 0)) * 34
        else:
            ang = 34 if side > 0 else -24
        r = math.radians(ang)
        dv = (math.sin(r), math.cos(r))
        s0 = (cx + side * 4.8 * k + lunge * 0.4, base - 9.8 * k + bob)
        hand = (s0[0] + dv[0] * 7.2 * k, s0[1] + dv[1] * 7.2 * k)
        line(s, skin if side > 0 else skin_dk, s0, hand, 3.0 * k)
        circ(s, skin_dk, hand, 1.6 * k)
        if weapon_kind and side > 0:
            wang = {0: -145, 1: 24, 2: 65}[i] if anim == "atk" else -48
            draw_weapon(s, weapon_kind, hand, wang, k * 0.9, dict(trim=GOLD))
        else:
            for cl in (-1, 1):
                line(s, (236, 234, 224), hand, (hand[0] + dv[0] * 2.2 * k + cl * 1.1 * k, hand[1] + dv[1] * 2.2 * k), 0.9 * k)

    return outlined(s)


def mutant_beast(cw, ch, B, anim, i):
    """Matches assets_reference/mutant manster.png: pale-skinned hunched mutant whose right side
    erupts in jagged crimson-magenta fleshy spikes & one massive mutated crimson claw arm."""
    s = pygame.Surface((cw, ch), pygame.SRCALPHA)
    k = B / 32.0
    cx, base = cw / 2.0, ch - 4.0
    ph = i * math.pi / 2.0
    pale, pale_hi, pale_dk = (168, 152, 118), (206, 192, 150), (110, 96, 74)
    crim, crim_hi, crim_dk = (146, 38, 66), (186, 62, 88), (88, 20, 40)
    bob = abs(math.sin(ph)) * 1.2 * k if anim == "walk" else 0.0
    lunge = {0: -2.4, 1: 4.8, 2: 2.0}[i] * k if anim in ("atk", "throw") else 0.0

    # legs
    for side in (-1, 1):
        p2 = ph + (math.pi if side > 0 else 0)
        fx = cx + side * 4.8 * k + (math.sin(p2) * 4.0 * k if anim == "walk" else 0)
        fy = base - (max(0, math.cos(p2)) * 2.4 * k if anim == "walk" else 0)
        line(s, pale_dk if side < 0 else pale, (cx + side * 3.6 * k, base - 9.0 * k + bob), (fx, fy - 1.2 * k), 4.0 * k)
        ellip(s, crim_dk, fx + 0.6 * k, fy - 1.0 * k, 4.8 * k, 2.4 * k)

    # back pale arm
    ba_ang = {0: 140, 1: 80, 2: 40}[i] if anim in ("atk", "throw") else (25 + math.sin(ph) * 28 if anim == "walk" else 28)
    br = math.radians(ba_ang)
    s_back = (cx - 5.2 * k + lunge * 0.3, base - 14.5 * k + bob)
    h_back = (s_back[0] - math.sin(br) * 8.5 * k, s_back[1] + math.cos(br) * 8.5 * k)
    line(s, pale_dk, s_back, h_back, 3.4 * k)
    circ(s, crim, h_back, 2.2 * k)

    # hunched torso + ragged brown loincloth
    ellip(s, pale_dk, cx + lunge * 0.3, base - 13.0 * k + bob, 14.0 * k, 11.5 * k)
    ellip(s, pale, cx - 1.0 * k + lunge * 0.3, base - 13.5 * k + bob, 10.2 * k, 9.0 * k)
    # crimson mutation creeping across right chest
    ellip(s, crim, cx + 3.2 * k + lunge * 0.3, base - 14.2 * k + bob, 7.4 * k, 8.6 * k)
    poly(s, (78, 54, 46), [
        (cx - 5.5 * k + lunge * 0.2, base - 9.5 * k + bob),
        (cx + 5.5 * k + lunge * 0.2, base - 9.5 * k + bob),
        (cx + 2.5 * k + lunge * 0.2, base - 5.2 * k + bob),
        (cx - 2.5 * k + lunge * 0.2, base - 5.2 * k + bob),
    ])

    # head: left half pale skull-like, right half exploding crimson spikes!
    head = (cx + 0.8 * k + lunge * 0.6, base - 20.0 * k + bob)
    ellip(s, pale, head[0] - 1.0 * k, head[1], 11.5 * k, 10.5 * k)
    ellip(s, pale_hi, head[0] - 2.0 * k, head[1] - 1.2 * k, 6.4 * k, 6.2 * k)
    # crimson tentacle-spikes bursting out of right/top of head
    for bx, by, tx, ty in (
        (-1, -4, -3, -9),
        (1, -4, 3, -12),
        (3, -3, 8, -10),
        (4, -1, 10, -5),
        (4, 1, 9, 1),
    ):
        draw_horn(s, (head[0] + bx * k, head[1] + by * k), (head[0] + tx * k, head[1] + ty * k), (0.8 * k, -1.2 * k), k * 1.0, crim_hi, crim_dk)
    # red eye on pale side
    circ(s, (186, 36, 44), (head[0] - 2.4 * k, head[1] + 0.5 * k), 1.8 * k)
    circ(s, (255, 130, 110), (head[0] - 2.6 * k, head[1] + 0.3 * k), 0.7 * k)
    # dark screaming maw
    ellip(s, OUT, head[0] + 0.4 * k, head[1] + 2.8 * k, 3.0 * k, 2.4 * k)

    # MASSIVE mutated crimson right claw arm!
    if anim in ("atk", "throw"):
        ang = {0: 170, 1: 86, 2: 46}[i]
    elif anim == "walk":
        ang = 44 - math.sin(ph) * 26
    else:
        ang = 46
    r = math.radians(ang)
    dv = (math.sin(r), math.cos(r))
    s_front = (cx + 5.0 * k + lunge * 0.5, base - 15.5 * k + bob)
    elbow = (s_front[0] + dv[0] * 6.5 * k, s_front[1] + dv[1] * 6.5 * k)
    hand = (s_front[0] + dv[0] * 13.0 * k, s_front[1] + dv[1] * 13.0 * k)
    line(s, crim, s_front, elbow, 5.2 * k)
    line(s, crim_hi, elbow, hand, 5.8 * k)
    # giant curved bone claws
    n = (-dv[1], dv[0])
    for off, cl_len in ((-2.4, 7.5), (0.0, 9.2), (2.4, 7.0)):
        c_base = (hand[0] + n[0] * off * k, hand[1] + n[1] * off * k)
        c_tip = (c_base[0] + dv[0] * cl_len * k, c_base[1] + dv[1] * cl_len * k)
        draw_horn(s, c_base, c_tip, (n[0] * off * 0.5 * k, n[1] * off * 0.5 * k), k * 0.9, BONE, BONE_DK)
    if anim == "atk" and i == 1:
        line(s, (255, 190, 190), (hand[0] - 4 * k, hand[1] - 10 * k), (hand[0] + dv[0] * 10 * k, hand[1] + dv[1] * 10 * k), 1.6 * k)

    return outlined(s)


def tread_robot(cw, ch, B, anim, i):
    """Matches assets_reference/robot.png: dark-green & gold armored combat mech on dual tank treads,
    domed green helmet with glowing neon-green visor slit, antenna, heavy black/gold plasma cannon."""
    s = pygame.Surface((cw, ch), pygame.SRCALPHA)
    k = B / 32.0
    cx, base = cw / 2.0, ch - 4.0
    bob = (1 if (anim == "walk" and i % 2) else 0) * 0.7 * k

    # Dual dark-grey tank treads with gold trim
    for ox, oy, shade_k in ((-3.0, -2.0, 0.78), (2.2, 0.0, 1.0)):
        tx, ty = cx + ox * k, base - 5.5 * k + oy * k
        rect(s, shade((48, 52, 56), shade_k), tx - 11.5 * k, ty - 4.2 * k, 23.0 * k, 9.2 * k, br=4 * k)
        # tread segments animate on walk
        for t_i in range(0, 22, 3):
            sh_x = ((t_i + (i * 2 if anim == "walk" else 0)) % 21)
            rect(s, (84, 88, 94), tx - 10.5 * k + sh_x * k, ty - 3.6 * k, 1.4 * k, 1.5 * k)
            rect(s, (84, 88, 94), tx - 10.5 * k + sh_x * k, ty + 2.8 * k, 1.4 * k, 1.5 * k)
        # inner armored tread guard with gold border
        rect(s, ARMOR_DK, tx - 7.5 * k, ty - 2.0 * k, 15.0 * k, 5.2 * k, br=1.5 * k)
        pygame.draw.rect(s, GOLD, (_r(tx - 7.5 * k), _r(ty - 2.0 * k), _r(15.0 * k), _r(5.2 * k)), max(1, _r(0.9 * k)))
        for wx in (-8.5, 8.5):
            circ(s, GOLD_DK, (tx + wx * k, ty + 0.6 * k), 2.1 * k)
            circ(s, DARK_METAL, (tx + wx * k, ty + 0.6 * k), 1.1 * k)

    # Armored green & gold upper mech torso
    ty0 = base - 20.5 * k + bob
    rect(s, ARMOR_DK, cx - 9.5 * k, ty0, 19.0 * k, 11.5 * k, br=2 * k)
    rect(s, ARMOR, cx - 8.2 * k, ty0 + 1.0 * k, 16.4 * k, 9.4 * k, br=1.5 * k)
    # gold chest emblem
    poly(s, GOLD, [
        (cx - 2.6 * k, ty0 + 3.0 * k),
        (cx + 2.6 * k, ty0 + 3.0 * k),
        (cx, ty0 + 6.4 * k),
    ])
    # chunky gold-trimmed shoulder pauldrons
    for sx in (-1, 1):
        pc = (cx + sx * 8.6 * k, ty0 + 2.0 * k)
        circ(s, GOLD, pc, 4.4 * k)
        circ(s, ARMOR, pc, 3.4 * k)
        circ(s, ARMOR_HI, (pc[0] - 0.6 * k, pc[1] - 0.8 * k), 1.8 * k)

    # Antenna with glowing green beacon
    line(s, DARK_METAL, (cx - 5.2 * k, ty0), (cx - 5.2 * k, ty0 - 8.5 * k), 1.8 * k)
    circ(s, SLIME, (cx - 5.2 * k, ty0 - 8.8 * k), 1.4 * k)
    circ(s, SLIME_HI, (cx - 5.2 * k, ty0 - 8.8 * k), 0.6 * k)

    # Domed green mech head with glowing green visor slit
    hc = (cx + 0.5 * k, ty0 - 3.0 * k)
    ellip(s, ARMOR_DK, hc[0], hc[1], 11.2 * k, 8.2 * k)
    ellip(s, ARMOR, hc[0], hc[1] - 0.4 * k, 9.6 * k, 6.8 * k)
    line(s, GOLD, (hc[0] - 3.6 * k, hc[1] - 3.0 * k), (hc[0] + 3.6 * k, hc[1] - 3.0 * k), 1.2 * k)
    rect(s, (14, 18, 16), hc[0] - 1.2 * k, hc[1] - 0.8 * k, 5.8 * k, 2.4 * k)
    rect(s, SLIME, hc[0] - 0.4 * k, hc[1] - 0.4 * k, 4.4 * k, 1.5 * k)
    rect(s, SLIME_HI, hc[0] + 0.6 * k, hc[1] - 0.3 * k, 2.2 * k, 0.8 * k)

    # Heavy black & gold plasma cannon with 3 glowing green power cells
    recoil = -2.2 * k if (anim == "atk" and i == 1) else 0.0
    gy = ty0 + 6.2 * k
    gx = cx + 4.0 * k + recoil
    # forearm holding gun
    line(s, ARMOR, (cx + 7.5 * k, ty0 + 4.0 * k), (gx + 3 * k, gy + 2.0 * k), 3.4 * k)
    # gun body
    rect(s, DARK_METAL, gx, gy - 2.8 * k, 17.5 * k, 5.8 * k, br=1 * k)
    rect(s, GOLD, gx + 2.0 * k, gy + 0.8 * k, 11.5 * k, 1.8 * k)
    rect(s, STEEL_DK, gx + 17.0 * k, gy - 2.0 * k, 4.5 * k, 3.8 * k)
    # 3 glowing green plasma cells
    for c_i in range(3):
        rect(s, SLIME, gx + (6.0 + c_i * 2.4) * k, gy - 1.4 * k, 1.6 * k, 1.6 * k)
    if anim == "atk" and i == 1:
        poly(s, SLIME_HI, [
            (gx + 21.5 * k, gy),
            (gx + 27.5 * k, gy - 3.4 * k),
            (gx + 31.0 * k, gy),
            (gx + 27.5 * k, gy + 3.4 * k),
        ])

    return outlined(s)


CREATURES = {
    "monster":              lambda a, i: imp_monster(44, 38, 22, a, i, None),
    "armed_monster":        lambda a, i: imp_monster(52, 42, 24, a, i, "club"),
    "mutant_monster":       lambda a, i: mutant_beast(68, 56, 34, a, i),
    "mutant_monster_axe":   lambda a, i: mutant_beast(68, 56, 34, a, i),
    "mutant_monster_sword": lambda a, i: mutant_beast(68, 56, 34, a, i),
    "robot":                lambda a, i: tread_robot(68, 54, 34, a, i),
}


# ================================================================== SPAWN FRAMES
def make_spawn_frames(base_surf, is_boss=False):
    """Generate 4 crisp pixel-art spawn materialization frames (spawn0..spawn3)
    from a character's idle surface: energy portal ring + rising emergence + sparks."""
    w, h = base_surf.get_size()
    cx, foot_y = w // 2, h - 4
    frames = []
    col_main = (158, 255, 72) if not is_boss else (255, 86, 62)
    col_core = (232, 255, 195) if not is_boss else (175, 255, 92)
    col_ring = (70, 185, 65) if not is_boss else (235, 180, 50)
    ring_rx = max(10, int(w * 0.34))
    ring_ry = max(4, int(ring_rx * 0.34))

    for step in range(4):
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        prog = (step + 1) / 4.0  # 0.25, 0.50, 0.75, 1.00
        # 1. Ground summoning portal ring
        rx = int(ring_rx * (0.65 + 0.45 * math.sin(prog * math.pi * 0.85)))
        ry = max(3, int(ring_ry * (0.65 + 0.45 * math.sin(prog * math.pi * 0.85))))
        if step < 3:
            pygame.draw.ellipse(s, (*col_ring, 90), (cx - rx, foot_y - ry, rx * 2, ry * 2))
            pygame.draw.ellipse(s, (*col_main, 220), (cx - rx, foot_y - ry, rx * 2, ry * 2), 1)
            # inner bright core ellipse
            pygame.draw.ellipse(s, (*col_core, 170), (cx - rx // 2, foot_y - ry // 2, rx, max(2, ry)))
            # vertical energy beam lines
            bh = int(h * (0.45 + 0.4 * prog))
            for bx in (-rx // 2, 0, rx // 2):
                pygame.draw.line(s, (*col_main, 120), (cx + bx, foot_y), (cx + bx, max(2, foot_y - bh)), 1)
        else:
            # landing shockwave ring
            pygame.draw.ellipse(s, (*col_main, 180), (cx - rx - 3, foot_y - ry, (rx + 3) * 2, ry * 2), 1)

        # 2. Emerging character (clipped from top down, rising out of portal)
        vis_h = max(4, int(h * (0.28 + 0.72 * prog)))
        clip_src = pygame.Rect(0, 0, w, vis_h)
        dy = foot_y - vis_h + 4
        char_slice = pygame.Surface((w, vis_h), pygame.SRCALPHA)
        char_slice.blit(base_surf, (0, 0), clip_src)
        if step == 0:
            # energy silhouette shimmer
            m = pygame.mask.from_surface(char_slice)
            tint = m.to_surface(setcolor=(*col_core, 210), unsetcolor=(0, 0, 0, 0))
            s.blit(tint, (0, dy))
        elif step == 1:
            s.blit(char_slice, (0, dy))
            m = pygame.mask.from_surface(char_slice)
            tint = m.to_surface(setcolor=(*col_main, 110), unsetcolor=(0, 0, 0, 0))
            s.blit(tint, (0, dy))
        elif step == 2:
            s.blit(char_slice, (0, dy))
            m = pygame.mask.from_surface(char_slice)
            tint = m.to_surface(setcolor=(255, 255, 255, 65), unsetcolor=(0, 0, 0, 0))
            s.blit(tint, (0, dy))
        else:
            # slight squash landing impact
            s.blit(base_surf, (0, 1))

        # 3. Rising energy sparks
        for sp_i in range(6 if is_boss else 4):
            ang = step * 1.1 + sp_i * 1.4
            sx = cx + int(math.cos(ang) * rx * 0.85)
            sy = foot_y - int(((step * 7 + sp_i * 11) % max(10, int(h * 0.65))))
            if 0 <= sx < w - 1 and 0 <= sy < h - 1:
                pygame.draw.rect(s, col_core if sp_i % 2 == 0 else col_main, (sx, sy, 2 if is_boss else 1, 2 if is_boss else 1))

        frames.append(s)
    return frames


ANIMS = [("idle", 0)] + [("walk", n) for n in range(4)] + [("atk", n) for n in range(3)] + [("throw", n) for n in range(3)]
BOSS_NAMES = {"mini_elite", "elite_boss", "voss", "voss2", "armored_guard", "sniper_guard", "fast_guard", "fly_guard"}


def all_characters():
    """Yield (name, anim, idx, surface) for every character and animation frame."""
    for name, st in STYLES.items():
        cw, ch, B = DIMS[name]
        extra = [("drink", 0), ("drink", 1)] if name in ("voss", "voss2") else []
        idle_surf = None
        for anim, i in ANIMS + extra:
            a, i2 = anim, i
            if name in ("player", "friend") and anim == "atk":
                # Rogan uses rotated weapon overlays + slight recoil/stance pose
                a, i2 = "atk", i
            surf = humanoid(cw, ch, B, st, a, i2)
            if anim == "idle" and i == 0:
                idle_surf = surf
            yield name, anim, i, surf
        # Spawn animation frames for all enemies & bosses (and player)
        for si, sf in enumerate(make_spawn_frames(idle_surf, is_boss=(name in BOSS_NAMES))):
            yield name, "spawn", si, sf

    for name, fn in CREATURES.items():
        idle_surf = None
        for anim, i in ANIMS:
            surf = fn(anim, i)
            if anim == "idle" and i == 0:
                idle_surf = surf
            yield name, anim, i, surf
        for si, sf in enumerate(make_spawn_frames(idle_surf, is_boss=False)):
            yield name, "spawn", si, sf


# ================================================================== PLAYER WEAPON OVERLAYS
def weapon_sprite(kind):
    """Crisp pixel-art weapon sprites facing right (dark-green & gold tactical style)."""
    dims = {"pistol": (22, 15), "rifle": (40, 17), "shotgun": (42, 17), "knife": (28, 11), "grenade": (15, 19)}
    w, h = dims[kind]
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    dark = (34, 36, 42)
    steel = (146, 154, 166)
    steel_dk = (74, 80, 90)
    if kind == "pistol":
        pygame.draw.rect(s, ARMOR, (4, 3, 15, 5))
        pygame.draw.rect(s, GOLD, (6, 3, 12, 2))
        pygame.draw.rect(s, dark, (4, 7, 5, 7))
        pygame.draw.rect(s, GOLD, (4, 12, 5, 2))
    elif kind == "rifle":
        pygame.draw.rect(s, ARMOR, (1, 5, 9, 5))
        pygame.draw.rect(s, dark, (9, 4, 19, 6))
        pygame.draw.rect(s, ARMOR, (11, 4, 16, 4))
        pygame.draw.rect(s, GOLD, (12, 4, 14, 1))
        pygame.draw.rect(s, steel_dk, (28, 5, 10, 3))
        pygame.draw.rect(s, dark, (16, 9, 5, 6))
        pygame.draw.rect(s, ARMOR_HI, (15, 1, 7, 3))
    elif kind == "shotgun":
        # Heavy dark-green & gold tactical combat shotgun matching rifle/pistol!
        # tactical stock
        pygame.draw.polygon(s, ARMOR_DK, [(1, 5), (10, 5), (10, 10), (1, 12)])
        pygame.draw.polygon(s, ARMOR, [(2, 6), (9, 6), (9, 9), (2, 10)])
        pygame.draw.rect(s, dark, (1, 5, 2, 7))
        # pistol grip
        pygame.draw.polygon(s, dark, [(9, 9), (13, 9), (12, 15), (8, 15)])
        pygame.draw.line(s, GOLD, (9, 14), (11, 14))
        # heavy armored receiver with gold eagle trim & top rail
        pygame.draw.rect(s, ARMOR_DK, (10, 4, 16, 7))
        pygame.draw.rect(s, ARMOR, (11, 5, 14, 5))
        pygame.draw.rect(s, GOLD, (11, 4, 14, 2))
        pygame.draw.rect(s, GOLD_HI, (15, 6, 6, 1))
        pygame.draw.rect(s, steel, (13, 6, 4, 2))
        # vented double barrel + under-barrel tube
        pygame.draw.rect(s, dark, (26, 4, 14, 3))
        pygame.draw.rect(s, steel, (26, 5, 13, 1))
        pygame.draw.rect(s, steel_dk, (26, 8, 12, 2))
        pygame.draw.rect(s, GOLD, (36, 4, 2, 6))
        # ribbed pump forend
        pygame.draw.rect(s, ARMOR_DK, (22, 8, 11, 4))
        for rx in (23, 25, 27, 29, 31):
            pygame.draw.line(s, ARMOR_HI, (rx, 9), (rx, 11))
        pygame.draw.line(s, GOLD, (22, 11), (32, 11))
    elif kind == "knife":
        pygame.draw.rect(s, ARMOR, (2, 4, 7, 3))
        pygame.draw.rect(s, dark, (9, 2, 2, 7))
        pygame.draw.polygon(s, steel, [(11, 3), (24, 3), (26, 5), (23, 7), (11, 7)])
        pygame.draw.line(s, (238, 244, 252), (12, 4), (24, 4))
    else:  # grenade
        pygame.draw.ellipse(s, ARMOR, (3, 6, 9, 11))
        pygame.draw.rect(s, steel, (5, 2, 5, 4))
        pygame.draw.circle(s, steel, (4, 5), 2, 1)
    return outlined(s)
