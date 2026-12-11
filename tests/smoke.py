"""Headless smoke test: python tests/smoke.py"""
import os
import sys
import random
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame
from src.game import Game
from src.play import PlayScene
from src.scenes import LevelSelectScene, SettingsScene, LoadoutScene, EndingScene, StoryScene
from src.settings import MAX_LEVEL
from src.story import INTRO

g = Game()
g.save["unlocked"] = ["pistol", "rifle", "grenade", "melee", "shotgun"]
g.save["max_level"] = MAX_LEVEL
for sc in (LevelSelectScene(g), SettingsScene(g, g.goto_menu), LoadoutScene(g, 1), StoryScene(g, INTRO[1], lambda: None)):
    g.set_scene(sc)
    for _ in range(30):
        sc.update(0.03)
        sc.draw(g.screen)
g.goto_menu(); g.play_menu(); g.pause_ok = True
for lid in range(1, MAX_LEVEL + 1):
    g.save["primary"] = random.choice(["rifle", "shotgun"])
    sc = PlayScene(g, lid)
    g.set_scene(sc)
    sc.player.max_hp = sc.player.hp = 10 ** 9
    done = [False]
    g.level_complete = lambda l, d=done: d.__setitem__(0, True)
    frames = 0
    while not done[0] and frames < 60 * 240:
        frames += 1
        p = sc.player
        for slot in (1, 2, 3, 4):
            if random.random() < 0.01:
                p.key(pygame.K_1 + slot - 1, sc)
        if random.random() < 0.02:
            p.key(pygame.K_q, sc)
        p.fire_pressed = random.random() < 0.3
        # cheat: damage nearest enemy so test progresses
        if frames % 10 == 0 and sc.enemies:
            e = min(sc.enemies, key=lambda e: (e.pos - p.pos).length())
            e.hurt(40, sc)
        if frames % 30 == 0 and sc.enemies:
            p.pos = sc.enemies[0].pos.copy() + pygame.math.Vector2(20, 0)
        sc.update(1 / 60)
        sc.draw(g.screen)
    print("level", lid, "done", done[0], "frames", frames)
    assert done[0], "level %d did not finish" % lid
e = EndingScene(g, lambda: None)
g.set_scene(e)
for _ in range(60 * 30):
    e.update(0.02); e.draw(g.screen)
    if e.stage in (0, 2):
        e.story.i = len(e.story.pages) - 1
        e.story.n = 999
        e.story.advance()
print("ending stage", e.stage)

# Voss boss fight: exercise every attack, summon stage and the potion transition
g.save["primary"] = "rifle"
sc = PlayScene(g, MAX_LEVEL)
g.set_scene(sc)
p = sc.player
p.max_hp = p.hp = 10 ** 9
sc.spawn("voss", pygame.math.Vector2(sc.bounds.w / 2, 120))
voss = sc.enemies[0]
seen = set()
kinds_seen = set()
for f in range(60 * 90):
    p.fire_pressed = True
    p.aim = (voss.pos - p.pos).normalize() if (voss.pos - p.pos).length() else p.aim
    if f == 60 * 5:
        voss.hp = 1
        voss.hurt(5, sc)  # triggers potion
    for en in sc.enemies:
        kinds_seen.add(en.kind)
        if en.atk:
            seen.add(en.atk)
    if f == 60 * 9:
        assert len(sc.capsules) == 4, len(sc.capsules)
        sc.capsules[0].hurt(999, sc)  # break the armored guard capsule
        assert sc.capsules[0].dead
    if f % 4 == 0:
        voss.hp = max(voss.hp, 100)  # keep Voss alive for the test
    sc.update(1 / 60)
    sc.draw(g.screen)
print("attacks seen:", sorted(seen), "guards:", sorted(k for k in kinds_seen if k.endswith("guard")))
assert voss.bars == 1 and voss.sprite == "voss2"
assert "armored_guard" not in kinds_seen, "destroyed capsule must not spawn its guard"
assert {"sniper_guard", "fast_guard", "fly_guard"} <= kinds_seen
print("SMOKE OK")
