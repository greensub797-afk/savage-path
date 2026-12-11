import os
import sys
import json
import pygame
from .settings import W, H, MAX_LEVEL, path, load_settings, load_save, write_save, DEFAULT_SAVE
from .audio import Audio
from .play import PlayScene
from .scenes import (MenuScene, SettingsScene, LevelSelectScene, LoadoutScene, StoryScene, ResultScene, EndingScene)
from .story import INTRO
import copy


def ensure_assets():
    if (not os.path.exists(path("assets", "music", "boss.wav"))
            or not os.path.exists(path("levels", "level%02d.json" % MAX_LEVEL))
            or os.path.exists(path("levels", "level%02d.json" % (MAX_LEVEL + 1)))):
        sys.path.insert(0, path("tools"))
        import generate_assets
        generate_assets.generate()


class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Savage Path")
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
        ensure_assets()
        self.settings = load_settings()
        self.save = load_save()
        self.audio = Audio(self.settings)
        self.clock = pygame.time.Clock()
        self.running = True
        self.scene = None
        self.goto_menu()

    def set_scene(self, sc):
        self.scene = sc
        pygame.mouse.set_visible(getattr(sc, "cursor", True))

    # ---- navigation
    def goto_menu(self):
        self.audio.music("menu")
        self.audio.rain(True)
        items = []
        if self.save["started"]:
            items.append(("Continue (Level %d)" % self.save["continue_level"], lambda: self.start_level(self.save["continue_level"])))
        items += [("Play", self.play_menu),
                  ("Select Level", lambda: self.set_scene(LevelSelectScene(self))),
                  ("Settings", lambda: self.set_scene(SettingsScene(self, self.goto_menu))),
                  ("Quit", self.quit)]
        self.set_scene(MenuScene(self, "SAVAGE PATH", items, subtitle="Revenge in the rain"))

    def play_menu(self):
        items = [("New Game", self.new_game), ("Select Level", lambda: self.set_scene(LevelSelectScene(self, self.play_menu))),
                 ("Back", self.goto_menu)]
        self.set_scene(MenuScene(self, "PLAY", items, back=self.goto_menu))

    def quit(self):
        self.running = False

    def new_game(self):
        self.save = copy.deepcopy(DEFAULT_SAVE)
        self.start_level(1)

    def start_level(self, lid):
        self.save["started"] = True
        self.save["continue_level"] = lid
        write_save(self.save)
        pages = INTRO.get(lid)
        if pages:
            self.set_scene(StoryScene(self, pages, lambda: self.after_story(lid)))
        else:
            self.after_story(lid)

    def after_story(self, lid):
        u = self.save["unlocked"]
        if "rifle" in u and "shotgun" in u:
            self.set_scene(LoadoutScene(self, lid))
        else:
            self.play_level(lid)

    def play_level(self, lid):
        write_save(self.save)
        self.set_scene(PlayScene(self, lid))

    def pause(self, play):
        items = [("Resume", lambda: self.resume(play)),
                 ("Select Level", lambda: self.set_scene(LevelSelectScene(self, lambda: self.pause(play)))),
                 ("Settings", lambda: self.set_scene(SettingsScene(self, lambda: self.pause(play)))),
                 ("Main Menu", self.goto_menu)]
        self.set_scene(ResultScene(self, "PAUSED", [], items, behind=play))

    def resume(self, play):
        self.set_scene(play)

    def game_over(self, lid):
        items = [("Retry", lambda: self.play_level(lid)), ("Main Menu", self.goto_menu)]
        self.set_scene(ResultScene(self, "YOU DIED", ["Rogan's revenge is not over."], items))

    def level_complete(self, lid):
        with open(path("levels", "level%02d.json" % lid), "r", encoding="utf-8") as f:
            data = json.load(f)
        for r in data["reward"]:
            if r not in self.save["unlocked"]:
                self.save["unlocked"].append(r)
        if lid not in self.save["completed"]:
            self.save["completed"].append(lid)
        nxt = min(MAX_LEVEL, lid + 1)
        self.save["max_level"] = max(self.save["max_level"], nxt)
        self.save["continue_level"] = nxt
        if lid >= MAX_LEVEL:
            self.save["started"] = False
            write_save(self.save)
            self.audio.rain(True)
            self.set_scene(EndingScene(self, self.goto_menu))
            return
        write_save(self.save)
        items = [("Next Level", lambda: self.start_level(nxt)), ("Main Menu", self.goto_menu)]
        lines = ["Level %d cleared!" % lid]
        if data["reward_text"]:
            lines.append(data["reward_text"])
        self.set_scene(ResultScene(self, "LEVEL COMPLETE", lines, items, color=(120, 220, 120)))

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    self.running = False
                elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                else:
                    self.scene.event(ev)
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
        write_save(self.save)
        pygame.quit()
