# SPDX-License-Identifier: GPL-3.0-or-later
"""Stand-ins for the engine, speech and sounds, so the game logic runs without a sound card."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from medbox_engine.app import DEFAULT_SETTINGS, App, Key  # noqa: E402


class FakeEngine:
    def __init__(self):
        self.master = 0.5
        self.interface = 0.6
        self.values = {"esp": 5.0, "talk": 0.0, "listen": 0.0, "proto": 1.0}
        self.ct_values = {"esp": 5.0, "talk": 0.0, "listen": 0.0, "proto": 1.0}
        self.acted = []
        self.placed = {}
        self.gain = {}
        self.listener_at = None
        self.played = []
        self.stopped = []
        self._events = []
        self.busy = set()  # devices that say they are scanning
        self.scans_take_time = False  # whether starting a scan makes the device busy
        self.started = []  # (device, protocol) scans started
        self.spoken = []  # (text, voice, badge)
        self.forgotten = []

    def check(self):
        return None

    def devices(self):
        return ["mri", "ct"]

    def name(self, dev):
        return "MRI scanner"

    def about(self, dev):
        return "A scanner."

    def output_name(self):
        return "Fake speakers"

    def error(self):
        return ""

    def controls(self, dev):
        return [
            ("esp", "Echo spacing", "Pulse sequence", "number", 2.0, 20.0, 0.1, 1.0, "ms", 1, []),
            ("proto", "Protocol", "Pulse sequence", "choice", 0.0, 2.0, 1.0, 1.0, "", 0, ["Brain", "Knee", "Spine"]),
            ("talk", "Talk", "Patient and intercom", "toggle", 0.0, 1.0, 1.0, 1.0, "", 0, []),
            ("listen", "Listening position", "Patient and intercom", "choice", 0.0, 2.0, 1.0, 1.0, "", 0, ["Bore", "Earplugs", "Control room"]),
        ]

    def vals(self, dev):
        return self.values if dev == "mri" else self.ct_values

    def get(self, dev, cid):
        return self.vals(dev)[cid]

    def set(self, dev, cid, v):
        lo, hi = {"esp": (2.0, 20.0), "protocol": (0.0, 10.0)}.get(cid, (0.0, 2.0))
        self.vals(dev)[cid] = max(lo, min(hi, float(v)))
        return None

    def actions(self, dev):
        return [
            ("start", "Start scan", "Scan", None),
            ("stop", "Stop scan", "Scan", None),
            ("quench", "Quench the magnet", "Magnet", "Quench the magnet?"),
        ]

    def act(self, dev, aid):
        self.acted.append(aid)
        if aid == "start":
            self.started.append((dev, self.vals(dev).get("protocol")))
            if self.scans_take_time:
                self.busy.add(dev)
        elif aid == "stop":
            self.busy.discard(dev)
        return f"did {aid}"

    def status(self, dev):
        return "Scanning, 0:01 of 0:05." if dev in self.busy else "Idle."

    def speak(self, text, voice="Steve", pitch=None, head_size=None, rate=None, badge=False):
        self.spoken.append((text, voice, badge))
        return f"speech:{len(self.spoken)}"

    def length(self, key):
        return 1.0

    def forget(self, key):
        self.forgotten.append(key)

    def events(self, dev):
        out, self._events = self._events, []
        return out

    def place(self, dev, x, y, z):
        self.placed[dev] = (x, y, z)

    def unplace(self, dev):
        self.placed[dev] = None

    def device_gain(self, dev, g):
        self.gain[dev] = g

    def listener(self, x, y, z, yaw):
        self.listener_at = (x, y, z, yaw)

    def load(self, path):
        return path

    def play(self, key, gain=1.0, pos=None, interface=False, looping=False):
        self.played.append(key)
        return len(self.played)

    def stop(self, vid):
        self.stopped.append(vid)

    def stop_all(self, interface=False):
        pass


class FakeSpeech:
    name = "fake"

    def __init__(self):
        self.said = []

    def say(self, text, interrupt=True):
        self.said.append(text)

    def stop(self):
        pass

    @property
    def last(self):
        return self.said[-1] if self.said else None


class FakeSounds:
    def __init__(self):
        self.played = []

    def ui(self, name, gain=1.0):
        self.played.append("menu/" + name)

    def play(self, name, gain=1.0, pos=None, interface=False, looping=False):
        self.played.append(name)
        return len(self.played)

    @property
    def last(self):
        return self.played[-1] if self.played else None


def make_app():
    app = App(FakeEngine(), FakeSpeech(), FakeSounds())
    app.save_settings = lambda: None  # don't touch the real settings file
    app.settings = dict(DEFAULT_SETTINGS)  # nor read it
    app.apply_settings()
    return app


def press(app, name, char="", **mods):
    app.key_down(Key(name=name, char=char, **mods))


def release(app, name):
    app.held.discard(name)
    app.key_up(Key(name=name))


# Jayden stays quiet in tests, so they hear only who they're listening for. A test of him asks for him.
from delinquent_game import app as _game  # noqa: E402

_game.DEFAULT_SETTINGS["jayden"] = 0
_game.DEFAULT_SETTINGS["story_done"] = 1  # the debug menu is open, as if you'd finished the story; a test of the lock asks
_game.DEFAULT_SETTINGS["asked_story"] = 1
_game.DEFAULT_SETTINGS["crawls"] = 0  # a test of them turns them on
_game.DEFAULT_SETTINGS["achievements_on"] = 0  # their points would throw off every score; a test of them turns them on


def brawl(test, f, good=True, seconds=150):
    """Fight f until it's over: guard each stomp, then hit back while they're open. Not good: stand there."""
    from delinquent_game import fight

    for _ in range(int(30 * seconds)):
        if test.app.stack[-1] is not f:
            return
        if good:
            if f.state == "winding" and not f.guarding:
                press(test.app, "space")
            elif f.state != "winding" and f.guarding:
                release(test.app, "space")
            cost = fight.COST.get(f.weapon, 0)
            if f.state != "winding" and f.covering <= 0 and f.breath >= cost and f.ready <= 0 and f.away() <= fight.REACH[f.weapon] and f.facing == f.toward():
                press(test.app, "left ctrl")
        test.tick()
