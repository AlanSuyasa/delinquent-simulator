# SPDX-License-Identifier: GPL-3.0-or-later
"""The game window, the scene stack and the main loop.

Scenes are objects with enter(app), resume(app), key(app, key), key_up(app, key) and
update(app, dt). The top scene gets the keys. The engine is checked a few times a second:
lost sound cards reconnect, and device events are spoken.
"""

import json
import time
from dataclasses import dataclass
from pathlib import Path

GAME_DIR = Path(__file__).resolve().parent.parent
SETTINGS_FILE = GAME_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "master": 0.5,
    "interface": 0.6,
    "step_volume": 0.8,
    "ambience_volume": 0.5,
    "vocera_volume": 0.9,
    "staff_speech": 0,  # 0 their own voices, 1 the screen reader, 2 both
    "staff_chat": 1,  # talk to staff through the language model
    "staff_rate": 1.0,  # how fast everyone speaks, on top of each voice's own rate
    "staff_chatter": 2,  # how often staff speak up on their own: off, quiet, normal, chatty
    "hear_yourself": 1,  # what you type to staff is spoken in your own voice
    "guide": 1,  # talking you through your own appointments: off, the first time, every time
    "reverb": 1.0,
    "badge_reverb": 1,  # the Vocera badge, its voices and sounds, in the room's echo  # how much the rooms ring, on top of each room's own
}


@dataclass
class Key:
    name: str  # pygame's key name: "up", "return", "page up", "f2", "a"...
    char: str = ""  # the character it types, if any
    shift: bool = False
    ctrl: bool = False
    alt: bool = False
    repeat: bool = False


class App:
    caption = "medbox"

    def __init__(self, engine, speech, sounds):
        self.engine = engine
        self.speech = speech
        self.sounds = sounds
        self.stack = []
        self.running = True
        self.timers = []  # (when, fn)
        self.held = set()
        self.global_keys = {}  # key name -> fn(app), whatever scene is on top
        self.event_prefix = None  # fn(device id) -> text said before its events
        self.event_filter = None  # fn(device id) -> whether to speak its events
        self.background = []  # fn(app, dt), every frame, whatever scene is on top
        self.settings = dict(DEFAULT_SETTINGS)
        self.load_settings()
        self.apply_settings()

    # ----------------------------------------------------------------- what scenes use

    def say(self, text, interrupt=True):
        self.speech.say(text, interrupt)

    def ui(self, name, gain=1.0):
        self.sounds.ui(name, gain)

    def push(self, scene, sound=True):
        if sound and self.stack:
            self.ui("enter")
        self.stack.append(scene)
        scene.enter(self)

    def pop(self, sound=True):
        if not self.stack:
            return
        scene = self.stack.pop()
        leave = getattr(scene, "leave", None)
        if leave:
            leave(self)
        if sound:
            self.ui("back")
        if self.stack:
            self.stack[-1].resume(self)
        else:
            self.running = False

    def replace(self, scene):
        """Swap the top scene for another without reading the one below."""
        if self.stack:
            old = self.stack.pop()
            leave = getattr(old, "leave", None)
            if leave:
                leave(self)
        self.stack.append(scene)
        scene.enter(self)

    def pop_to(self, scene):
        """Pop silently until `scene` is on top, then read it."""
        while self.stack and self.stack[-1] is not scene:
            old = self.stack.pop()
            leave = getattr(old, "leave", None)
            if leave:
                leave(self)
        if self.stack:
            self.stack[-1].resume(self)

    def after(self, seconds, fn):
        self.timers.append((time.monotonic() + seconds, fn))

    def quit(self):
        self.running = False

    # ----------------------------------------------------------------- settings

    def load_settings(self):
        try:
            self.settings.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass

    def save_settings(self):
        try:
            SETTINGS_FILE.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        except OSError as e:
            print(f"could not save settings: {e}")

    def apply_settings(self):
        self.engine.master = float(self.settings["master"])
        self.engine.interface = float(self.settings["interface"])

    def setting(self, name):
        return float(self.settings[name])

    def set_setting(self, name, v):
        self.settings[name] = v
        self.apply_settings()
        self.save_settings()

    # ----------------------------------------------------------------- the window

    def window_size(self, pygame):
        return 640, 360

    def paint(self, pygame, screen, dt):
        """Draw something, for a game that has anything to look at."""

    # ----------------------------------------------------------------- loop

    def tick(self, dt):
        now = time.monotonic()
        due = [t for t in self.timers if t[0] <= now]
        if due:
            self.timers = [t for t in self.timers if t[0] > now]
            for _, fn in due:
                fn()
        if self.stack:
            self.stack[-1].update(self, dt)
        for fn in list(self.background):
            fn(self, dt)

    def poll_engine(self):
        said = self.engine.check()
        if said:
            self.say(said, interrupt=False)
        for dev in self.engine.devices():
            for e in self.engine.events(dev):
                if self.event_filter and not self.event_filter(dev):
                    continue
                prefix = self.event_prefix(dev) if self.event_prefix else ""
                self.say(prefix + e, interrupt=False)

    def key_down(self, key):
        name = ("ctrl+" if key.ctrl else "") + key.name
        if name in self.global_keys and not key.repeat:
            self.global_keys[name](self)
            return
        if self.stack:
            self.stack[-1].key(self, key)

    def key_up(self, key):
        if self.stack:
            self.stack[-1].key_up(self, key)

    def dropped(self, path):
        """A file dropped on the window."""

    def run(self, first_scene):
        import pygame

        pygame.display.init()  # Not pygame.init(): the engine owns the sound card.
        screen = pygame.display.set_mode(self.window_size(pygame))
        pygame.display.set_caption(self.caption)
        pygame.key.set_repeat(400, 50)
        screen.fill((0, 0, 0))
        pygame.display.flip()

        self.ui("open")
        self.push(first_scene, sound=False)
        clock = pygame.time.Clock()
        last_poll = 0.0
        while self.running:
            dt = clock.tick(60) / 1000.0
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    self.running = False
                elif ev.type == pygame.KEYDOWN:
                    name = pygame.key.name(ev.key)
                    mods = ev.mod
                    key = Key(
                        name=name,
                        char=ev.unicode if ev.unicode and ev.unicode.isprintable() else "",
                        shift=bool(mods & pygame.KMOD_SHIFT),
                        ctrl=bool(mods & pygame.KMOD_CTRL),
                        alt=bool(mods & pygame.KMOD_ALT),
                        repeat=name in self.held,
                    )
                    self.held.add(name)
                    if key.name == "f4" and key.alt:
                        self.running = False
                    else:
                        self.key_down(key)
                elif ev.type == pygame.KEYUP:
                    name = pygame.key.name(ev.key)
                    self.held.discard(name)
                    self.key_up(Key(name=name))
                elif ev.type == pygame.DROPFILE:
                    self.dropped(ev.file)
                elif ev.type == pygame.WINDOWFOCUSLOST:
                    # Keys released while the window is away never send KEYUP.
                    for name in list(self.held):
                        self.key_up(Key(name=name))
                    self.held.clear()
            self.tick(dt)
            self.paint(pygame, screen, dt)
            now = time.monotonic()
            if now - last_poll > 0.25:
                last_poll = now
                self.poll_engine()
        while self.stack:
            old = self.stack.pop()
            leave = getattr(old, "leave", None)
            if leave:
                leave(self)
        self.speech.stop()
        pygame.display.quit()
