# SPDX-License-Identifier: GPL-3.0-or-later
"""The game's sound files, by name.

A name like "menu/move" means either the file sounds/menu/move.wav (or .ogg, .mp3, .flac),
or the folder sounds/menu/move/ holding several files, one picked at random each time. A
folder wins over a file. Drop your own sounds in to replace the generated ones; a sound
that is missing is simply not played.
"""

import random
from pathlib import Path

EXTENSIONS = (".wav", ".ogg", ".mp3", ".flac")


class Sounds:
    def __init__(self, engine, root):
        self.engine = engine
        self.root = Path(root)
        self._keys = {}  # name -> list of engine keys
        self._last = {}  # name -> index played last, so variants don't repeat back to back
        self.rng = random.Random()

    def variants(self, name):
        if name in self._keys:
            return self._keys[name]
        files = []
        folder = self.root / name
        if folder.is_dir():
            files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTENSIONS)
        else:
            for ext in EXTENSIONS:
                p = self.root / (name + ext)
                if p.is_file():
                    files = [p]
                    break
        keys = []
        for p in files:
            try:
                keys.append(self.engine.load(str(p)))
            except Exception as e:
                print(f"could not load {p}: {e}")
        self._keys[name] = keys
        return keys

    def play(self, name, gain=1.0, pos=None, interface=False, looping=False):
        """Play a sound; returns its voice id, or None if there is no such sound."""
        keys = self.variants(name)
        if not keys:
            return None
        i = self.rng.randrange(len(keys))
        if len(keys) > 1 and i == self._last.get(name):
            i = (i + 1) % len(keys)
        self._last[name] = i
        return self.engine.play(keys[i], gain=gain, pos=pos, interface=interface, looping=looping)

    def ui(self, name, gain=1.0):
        """An interface sound: menus and such, never placed in the world."""
        return self.play("menu/" + name, gain=gain, interface=True)

    def reload(self):
        self._keys.clear()
