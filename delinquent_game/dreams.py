"""Dreams: some nights you dream two or three scenes from the show, out of order and from
different episodes, as dreams go (the user, 2026-12-26). The idea of dreaming when you sleep is
from Puerto Bravo by hxebolax; the dreams are cut from our own anime by tools/make_dreams.py.
"""

import json
import random
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "sounds" / "dreams"
CHANCE = [0.0, 0.35, 1.0]  # the main menu's Dreams: off, some nights, every night
GAP = 1.6  # seconds of nothing between one scene and the next
SWIM = 0.25  # how much the world swims while you dream
GAIN = 0.85

_pieces = {}  # folder: what's in it


def pieces(folder=None):
    """What there is to dream, from dreams.json: [{file, episode, title, seconds}]."""
    folder = folder or FOLDER
    if folder not in _pieces:
        try:
            listed = json.loads((folder / "dreams.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            listed = []
        _pieces[folder] = [p for p in listed if (folder / p["file"]).is_file()]
    return _pieces[folder]


def tonight(app, rng=random):
    """Whether you dream tonight, by the main menu's setting."""
    mode = max(0, min(len(CHANCE) - 1, int(app.setting("dreams"))))
    return len(pieces()) >= 2 and rng.random() < CHANCE[mode]


def pick(rng=random, among=None):
    """Two or three scenes, each from a different episode."""
    among = list(among if among is not None else pieces())
    rng.shuffle(among)
    chosen, episodes = [], set()
    want = rng.choice((2, 3))
    for p in among:
        if p["episode"] not in episodes:
            chosen.append(p)
            episodes.add(p["episode"])
        if len(chosen) == want:
            break
    return chosen


class Dream:
    """Asleep. Right skips to the next scene, and Enter or Escape wakes you up."""

    def __init__(self, chosen, then, folder=None):
        self.chosen, self.then, self.folder = list(chosen), then, folder or FOLDER
        self.k = -1
        self.left = 0.0  # seconds more of this scene
        self.gap = 2.5  # seconds before the next one starts
        self.playing = None
        self.awake = False

    def enter(self, app):
        app.engine.swim = SWIM
        app.say("You fall asleep, and you dream. Right skips ahead. Enter wakes you up.")
        from . import story

        story.event(type("Dreamer", (), {"app": app, "life": None})(), "dream")

    def resume(self, app):
        pass

    def key_up(self, app, key):
        pass

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "right":
            self.stop(app)
            self.left, self.gap = 0.0, 0.3
        elif key.name in ("return", "escape"):
            self.wake(app)

    def update(self, app, dt):
        if self.awake:
            return
        if self.left > 0:
            self.left -= dt
            if self.left <= 0:
                self.stop(app)
                self.gap = GAP
            return
        self.gap -= dt
        if self.gap <= 0:
            self.next(app)

    def next(self, app):
        self.k += 1
        if self.k >= len(self.chosen):
            self.wake(app)
            return
        piece = self.chosen[self.k]
        try:
            key = app.engine.load(str(self.folder / piece["file"]))
        except Exception as e:  # a missing file is only a scene you don't remember
            print(f"could not dream {piece['file']}: {e}")
            self.left, self.gap = 0.0, 0.1
            return
        # Its rooms are already in it, so it plays dry, as the menus do, and as loud as the world.
        louder = 1.0 / max(0.1, float(app.setting("interface")))
        self.playing = app.engine.play(key, gain=GAIN * min(3.0, louder), pos=None, interface=True)
        self.left = float(piece["seconds"])

    def stop(self, app):
        if self.playing is not None:
            app.engine.stop(self.playing)
            self.playing = None

    def wake(self, app):
        if self.awake:
            return
        self.awake = True
        self.stop(app)
        app.engine.swim = getattr(app, "swum", 0.0)
        app.replace(self.then())
