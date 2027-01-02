"""The decks (the user, 2027-01-01: "a dj minigame... a made drum beat and the real AHH sample djs
use if thats in the pub domain"). It isn't: the "ahh" everybody scratches is off a 1982 record.
So the engine makes its own "ahh" (engine/src/dj.rs), and its own boom bap beat at 92.

You get eight bars. The record is under your hand: Right pushes it, Left pulls it back, Space lets
the ahh play through, Up is a chirp, Down a transformer, Shift Right a stab and Shift Left a tear.
Each scratch is made once, when you step up, so it comes out the moment you press. A scratch on
the grid (the sixteenths, swung a little like the beat) counts; the more kinds you use, the more
the room likes it.
"""

import random

from .closet import Gadget
from .science import pick

TEMPO = 92.0  # the engine's dj::TEMPO
STEP = 15.0 / TEMPO  # a sixteenth
SWING = STEP * 0.16
BAR = 16 * STEP
BARS = 8
ON_GRID = 0.06  # seconds either side of a sixteenth that still counts
LEAD_IN = 0.6  # seconds before the beat drops
LOUD = 0.6  # the record
BEAT_LOUD = 0.55
POINTS_A_CUT = 6
POINTS_A_KIND = 25
MOST = 400
STREAK = 6  # on the grid in a row, and the room goes

# (key, shift, name, where the needle starts, [(seconds, speed from, speed to)], [(fader open from, to)])
MOVES = [
    ("right", False, "push", 0.02, [(0.09, 0.3, 2.0), (0.09, 2.0, 0.2)], []),
    ("left", False, "pull", 0.23, [(0.09, -0.3, -2.0), (0.09, -2.0, -0.2)], []),
    ("space", False, "the ahh", 0.0, [(0.55, 1.0, 1.0)], []),
    ("up", False, "a chirp", 0.02, [(0.08, 0.5, 2.2), (0.08, -2.2, -0.4)], [(0.0, 0.075)]),
    ("down", False, "a transformer", 0.02, [(0.34, 0.75, 0.75)], [(0.0, 0.04), (0.085, 0.125), (0.17, 0.21), (0.255, 0.295)]),
    ("right", True, "a stab", 0.0, [(0.03, 0.6, 3.2), (0.04, 3.2, 0.0)], [(0.0, 0.05)]),
    ("left", True, "a tear", 0.3, [(0.05, -0.4, -1.8), (0.04, -0.15, -0.15), (0.06, -1.8, -0.2)], []),
]
HELP = ("The decks. Eight bars. Right pushes the record, Left pulls it back, Space lets the ahh play, Up is a chirp, "
        "Down a transformer, Shift Right a stab, Shift Left a tear. Cut on the beat, and mix it up. Escape steps off.")
HOT = ["Ayo he cutting!", "Okay okay okay! The cane kid on the decks!", "Run that back!", "He scratching blind! He scratching BLIND!",
       "That's a transformer! He know what a transformer is!", "Who taught him that!"]
HOW_IT_WENT = [
    (0.0, "You barely touched the record. The beat plays itself, and that's about it."),
    (0.35, "Some of it landed. Some of it was a kid rubbing a record. The room claps anyway."),
    (0.6, "You were in the pocket more than out of it. Heads are nodding."),
    (0.8, "Clean. On the beat, cut after cut. Somebody yells your name."),
]


def on_grid(t):
    """How far t is from the nearest sixteenth (swung), in seconds. t is from the first beat."""
    k = round(t / STEP)
    best = 1e9
    for j in (k - 1, k, k + 1):
        at = j * STEP + (SWING if j % 2 else 0.0)
        best = min(best, abs(t - at))
    return best


def score(good, cuts, kinds):
    """Points for a set."""
    if cuts == 0:
        return 0
    return min(MOST, POINTS_A_CUT * good + POINTS_A_KIND * kinds)


def verdict(good, cuts):
    share = good / cuts if cuts else 0.0
    return [words for least, words in HOW_IT_WENT if share >= least][-1] if cuts >= 4 else HOW_IT_WENT[0][1]


class DjSet(Gadget):
    """Eight bars on the decks. done(points, good, cuts, kinds, words) when it's over; hot(line) for
    the room when you get going (a line and whoever says it is the scene's business)."""

    def __init__(self, scene, x, done, hot=None, bars=BARS):
        super().__init__(scene)
        self.x = x
        self.done_fn = done
        self.hot_fn = hot
        self.bars = bars
        self.good = self.cuts = self.streak = 0
        self.kinds = set()
        self.sounds = {}
        self.beat_id = None
        self.start = None  # when the first beat lands, in scene.now
        self.over = False

    def enter(self, app):
        self.app = app
        s = self.scene
        rng = getattr(s, "rng", random)
        made = app.made
        ahh = made("dj_ahh", rng.randrange(1 << 32)) if made else None
        scratch = getattr(app, "scratch", None)
        if ahh is not None and scratch:
            for key, shift, name, start, moves, fader in MOVES:
                self.sounds[(key, shift)] = scratch(ahh, start, moves, fader, rng.randrange(1 << 32))
        self.start = s.now + LEAD_IN
        if made:
            beat = made("dj_beat", rng.randrange(1 << 32))
            s.soon(LEAD_IN, lambda: self.drop(beat))
        app.say(HELP)

    def drop(self, beat):
        if not self.over:
            self.beat_id = self.engine.play_made(beat, BEAT_LOUD, None, looping=True)

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "escape":
            self.finish()
            return
        move = next((m for m in MOVES if m[0] == key.name and m[1] == bool(key.shift)), None)
        if move is None:
            move = next((m for m in MOVES if m[0] == key.name), None)
        if move is None:
            return
        s = self.scene
        sound = self.sounds.get((move[0], move[1]))
        if sound is not None:
            self.engine.play_made(sound, **s.heard(self.x, 0.0, LOUD))
        t = s.now - self.start
        if t < -ON_GRID:
            return  # before the beat: a practice cut
        self.cuts += 1
        self.kinds.add(move[2])
        if on_grid(t) <= ON_GRID:
            self.good += 1
            self.streak += 1
            if self.streak == STREAK and self.hot_fn:
                self.hot_fn(pick(getattr(s, "rng", random), HOT))
        else:
            self.streak = 0

    def work(self, dt):
        if self.start is not None and self.scene.now >= self.start + self.bars * BAR:
            self.finish()

    def leave(self, app):
        self.stop()

    def stop(self):
        if self.beat_id is not None:
            self.engine.stop(self.beat_id)
            self.beat_id = None

    def finish(self):
        if self.over:
            return
        self.over = True
        self.stop()
        if self.app.stack and self.app.stack[-1] is self:
            self.app.pop(sound=False)
        points = score(self.good, self.cuts, len(self.kinds))
        self.done_fn(points, self.good, self.cuts, len(self.kinds), verdict(self.good, self.cuts))


def playing(app):
    """Whether you're on the decks right now: the room's own music goes quiet."""
    return bool(app.stack) and isinstance(app.stack[-1], DjSet)
