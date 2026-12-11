import json
import os
import copy

W, H = 480, 270  # internal canvas, scaled up (4x = 1920x1080)
MAX_LEVEL = 6
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def path(*p):
    return os.path.join(BASE, *p)


DEFAULT_SETTINGS = {"music_volume": 0.6, "music_on": True, "sfx_volume": 0.8, "sfx_on": True}
DEFAULT_SAVE = {
    "started": False,
    "continue_level": 1,
    "max_level": 1,
    "unlocked": ["pistol"],
    "primary": "rifle",
    "completed": [],
}


def _load(name, default):
    data = copy.deepcopy(default)
    try:
        with open(path(name), "r", encoding="utf-8") as f:
            data.update(json.load(f))
    except (OSError, ValueError):
        pass
    return data


def _write(name, data):
    try:
        with open(path(name), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def load_settings():
    return _load("settings.json", DEFAULT_SETTINGS)


def save_settings(d):
    _write("settings.json", d)


def load_save():
    data = _load("save.json", DEFAULT_SAVE)
    data["continue_level"] = max(1, min(MAX_LEVEL, int(data.get("continue_level", 1))))
    data["max_level"] = max(1, min(MAX_LEVEL, int(data.get("max_level", 1))))
    data["completed"] = [lid for lid in data.get("completed", []) if 1 <= lid <= MAX_LEVEL]
    return data


def write_save(d):
    _write("save.json", d)
