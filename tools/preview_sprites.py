import os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pygame
import sprites
pygame.init(); pygame.display.set_mode((1, 1))
frames = {}
for name, anim, i, surf in sprites.all_characters():
    frames.setdefault(name, []).append(surf)
names = sys.argv[2:] or list(frames)
rows = []
for n in names:
    rows.append(frames[n])
cell = 100
maxn = max(len(r) for r in rows)
sheet = pygame.Surface((cell * maxn, cell * len(rows)))
sheet.fill((70, 90, 60))
for ry, row in enumerate(rows):
    for cx, f in enumerate(row):
        sc = 1 if f.get_width() > 50 else 2
        f2 = pygame.transform.scale(f, (f.get_width() * sc, f.get_height() * sc))
        sheet.blit(f2, (cx * cell + (cell - f2.get_width()) // 2, ry * cell + cell - f2.get_height() - 2))
pygame.image.save(sheet, sys.argv[1])
print(names)
