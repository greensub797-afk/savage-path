"""Renders each level's full map to PNG for a visual check: python tests/shots.py [outdir]"""
import os
import sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame
from src.game import Game
from src.play import PlayScene
from src.settings import MAX_LEVEL

out = sys.argv[1] if len(sys.argv) > 1 else "shots"
os.makedirs(out, exist_ok=True)
g = Game()
g.save["unlocked"] = ["pistol", "rifle", "grenade", "melee", "shotgun"]
for lid in range(1, MAX_LEVEL + 1):
    sc = PlayScene(g, lid)
    for _ in range(120):
        sc.update(1 / 30)
    solid = sum(w.w * w.h for w in sc.walls) / float(sc.bounds.w * sc.bounds.h)
    print("level", lid, sc.data["name"], "solids", len(sc.walls), "ratio %.2f" % solid)
    assert solid < 0.3
    assert not any(w.collidepoint(sc.player.pos) for w in sc.walls)
    big = sc.floor.copy()
    if sc.amb:
        sc.amb.draw_ground(big, pygame.math.Vector2(0, 0)) if False else None
    for b in sc.breakables:
        b.draw(big, pygame.math.Vector2(0, 0), 0)
    pygame.image.save(big, os.path.join(out, "level%02d.png" % lid))
    # an in-game frame
    sc.cam = pygame.math.Vector2(max(0, sc.bounds.w / 2 - 240), 0)
    sc.draw(g.screen)
    pygame.image.save(pygame.transform.scale(g.screen, (960, 540)), os.path.join(out, "frame%02d.png" % lid))
print("shots ok")
