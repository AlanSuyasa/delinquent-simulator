"""The sound bench's logic, without a sound card. Run: python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from delinquent_game import bench  # noqa: E402
from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp  # noqa: E402
from fakes import FakeSounds, FakeSpeech, press, release  # noqa: E402
from delinquent_game import dreams  # noqa: E402

dreams.CHANCE[1] = 0.0  # "some nights" never comes in tests: a test that wants a dream asks for every night


class School:
    """Stands in for the engine, noting every sound asked for."""

    master = interface = 0.5
    pulled = 0.0

    def __init__(self):
        self.made = []

    def materials(self):
        return [("tile", "Hallway tile", True), ("locker", "Locker", False)]

    def shoes(self):
        return [("sneakers", "Sneakers")]

    def vapes(self):
        from delinquent_game import vapes  # the real engine's twelve, in its order (engine/src/vape.rs)

        names = {"geekbar": "Geek Bar", "yart": "Yart"}
        order = ["geekbar", "yart", "elfbar", "lostmary", "raz", "xros", "caliburn", "dragx", "boutiq", "ace", "muha", "stiiizy"]
        return [(i, names.get(i) or vapes.VAPES[i]["about"].split(".")[0]) for i in order]

    def room(self, **settings):
        self.made.append(("room", settings))

    phase = ""

    def vape_phase(self):
        return self.phase

    def play_made(self, sound, gain=1.0, pos=None, looping=False):
        self.made.append(("say", sound.text))
        return len(self.made)

    def stop(self, sound):
        self.made.append(("stop", sound))

    def stand(self, x, height, back):
        self.stood = (x, height, back)

    def pace(self, effort):
        return 0.5

    def fx_names(self):
        return [("bark", "The dog")]

    def car_pass(self):
        return 4.0

    def breath_seconds(self, pull):
        return 1.0

    def blinker_seconds(self):
        return 6.0

    def vape_limits(self, longest=10.0, hold=0.35):
        self.limits = longest, hold

    def vape_press(self, kind):
        self.made.append(("press", kind))

    def vape_release(self):
        self.made.append(("release",))
        return self.pulled

    def __getattr__(self, name):
        if name not in ("tap", "sweep", "hook", "swish", "pull_across", "step", "cough", "fold", "bell", "page", "door", "thud", "munch", "crash", "chalk", "perkins", "fx"):
            raise AttributeError(name)

        def make(*args, **kw):
            self.made.append((name, *args))
            return 0.3

        return make


class Line:
    """A spoken line, always two seconds long."""

    seconds = 2.0

    def __init__(self, text, a, b, seed):
        self.text, self.fire = text, (a, b)


class Said:
    """A classmate's line, a second long."""

    seconds = 1.0

    def __init__(self, text, who, breath, speed, seed, excited=0):
        assert isinstance(who, int), f"{who} is a grown-up"
        self.text, self.who, self.breath, self.excited = text, who, breath, excited


class Adult:
    seconds = 1.5

    def __init__(self, text, who, seed):
        self.text, self.who = text, who


class Ping:
    text = "ping"

    def __init__(self, pitch):
        self.pitch = pitch


class Paper:
    text = "embosser"

    def __init__(self, seconds, seed):
        self.seconds = seconds


class Always:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v

    def choice(self, items):
        return items[0]


class BenchTest(unittest.TestCase):
    def setUp(self):
        self.app = DelinquentApp(School(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.app.preach = Line
        self.app.classmate, self.app.grownup, self.app.ping, self.app.embosser = Said, Adult, Ping, Paper
        self.app.settings = dict(DEFAULT_SETTINGS)
        self.app.push(bench.bench_menu(self.app))
        self.made = self.app.engine.made

    def names(self):
        return [m[0] for m in self.made]

    def run_timers(self):
        while self.app.timers:
            due, self.app.timers = sorted(self.app.timers, key=lambda t: t[0]), []
            for _, fn in due:
                fn()

    def open(self, *labels):
        for label in labels:
            menu = self.app.stack[-1]
            menu.pos = next(i for i, it in enumerate(menu.items) if it.label == label)
            press(self.app, "return")

    def test_every_item_opens_or_plays_without_error(self):
        def visit(menu):
            for item in list(menu.items):
                if item.label == "Quit":
                    continue
                item.text()
                stack = list(self.app.stack)
                item.activate(menu, self.app)
                top = self.app.stack[-1]
                if top not in stack and isinstance(top, bench.Menu):
                    visit(top)
                self.run_timers()
                self.app.stack[:] = stack

        visit(self.app.stack[-1])
        for name in ("tap", "sweep", "hook", "swish", "pull_across", "step", "cough"):
            self.assertIn(name, self.names())

    def test_a_tap_says_nothing_over_itself(self):
        self.open("Cane", "Locker")
        said = len(self.app.speech.said)
        self.open("Tap")
        self.assertEqual(self.made[-1], ("tap", "locker", 0.5))
        self.assertEqual(len(self.app.speech.said), said)

    def test_backspace_pulls_in_every_menu_and_a_long_one_makes_you_cough(self):
        self.app.set_setting("vape", 1)
        self.open("Cane", "Locker")
        self.app.engine.pulled = 9.0
        press(self.app, "backspace")
        press(self.app, "backspace", repeat=True)
        self.assertEqual(self.names().count("press"), 1)
        self.assertEqual(self.made[-1], ("press", "yart"))
        bench.release(self.app, Always(0.0))
        self.run_timers()
        self.assertEqual(self.names()[-2:], ["release", "cough"])

    def test_no_cough_for_a_short_pull_or_when_turned_off(self):
        self.app.engine.pulled = 0.8
        press(self.app, "backspace")
        bench.release(self.app, Always(0.0))
        self.app.engine.pulled = 9.0
        self.app.set_setting("coughs", 0)
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.run_timers()
        self.assertNotIn("cough", self.names())

    def test_a_blinker_always_makes_you_cough(self):
        self.app.engine.pulled = 6.5
        press(self.app, "backspace")
        bench.release(self.app, Always(0.999))
        self.run_timers()
        self.assertIn("cough", self.names())

    def test_the_yart_is_harsher(self):
        for s in (2, 4, 8):
            self.assertGreater(bench.cough_chance("yart", s), bench.cough_chance("geekbar", s))

    def test_leaving_the_menu_stops_a_walk(self):
        self.open("Footsteps", "Sneakers", "Hallway tile")
        press(self.app, "escape")
        self.run_timers()
        self.assertNotIn("step", self.names())

    def test_the_class_says_amen_together(self):
        self.open("Classmates", "Everyone says amen")
        self.run_timers()
        self.assertEqual(self.made.count(("say", "Amen.")), 8)

    def test_without_their_voices_the_classmates_page_says_so(self):
        self.app.classmate = None
        self.open("Classmates")
        self.assertIn("ReLoq", self.app.stack[-1].items[0].label)

    def test_the_quiz_keeps_score(self):
        quiz = bench.Quiz(self.app, Always(0))
        self.app.push(quiz)
        self.assertIn("Right", quiz.guess("tile"))
        self.assertIn("No, that was Hallway tile. 1 of 2", quiz.guess("locker"))
        self.run_timers()
        self.assertEqual(self.names().count("tap"), 1, "only the latest question is tapped")


if __name__ == "__main__":
    unittest.main()
