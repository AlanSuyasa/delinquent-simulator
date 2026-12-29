"""Walking the test hallway, without a sound card."""

import unittest

from test_bench import School  # also sets up the paths

from delinquent_game import play, title, world
from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp
from fakes import FakeSounds, FakeSpeech, press, release


class LevelTest(unittest.TestCase):
    def setUp(self):
        self.level = world.load("hallway")

    def test_a_sweep_finds_the_other_side(self):
        found = self.level.sweep(11.7, 0.0, 1)
        self.assertEqual([t.kind for t in found], ["air", "hook"])
        self.assertEqual(found[-1].x, 15.0)

    def test_from_too_far_back_there_is_no_catch(self):
        self.assertNotIn("hook", [t.kind for t in self.level.sweep(6.0, 0.0, 1)])

    def test_a_sweep_stops_at_a_wall_and_rings_the_ladder(self):
        found = self.level.sweep(20.5, 0.0, 1)
        self.assertEqual([t.kind for t in found], ["floor", "ladder", "floor", "floor", "floor", "wall"])

    def test_mistakes_name_the_line(self):
        for text, words in (
            ("floor: 0, 5", "line 1: floor takes 4 values, not 2"),
            ("start: 1, 0\nflor: 1", "line 2: 'flor'"),
            ("floor: 5, 0, 0, tile", "left to right"),
            ("floor: 0, 5, 0, tile\nstart: 9, 0", "start is not on a floor"),
            ("floor: 0, 5, 0, tile\nladder: 1, 0, 3", "ladder at 1"),
        ):
            with self.assertRaises(ValueError) as e:
                world.parse(text)
            self.assertIn(words, str(e.exception))


class PlayTest(unittest.TestCase):
    def setUp(self):
        self.app = DelinquentApp(School(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.app.settings = dict(DEFAULT_SETTINGS)
        self.app.push(title.main_menu(self.app))
        for letter in "pt":  # Practice, Test hallway
            press(self.app, letter, char=letter)
            press(self.app, "return")
        self.play = self.app.stack[-1]
        self.assertIsInstance(self.play, play.Play)
        self.made = self.app.engine.made

    def names(self):
        return [m[0] for m in self.made]

    def run_timers(self):
        while self.app.timers:
            due, self.app.timers = sorted(self.app.timers, key=lambda t: t[0]), []
            for _, fn in due:
                fn()

    def wait(self, seconds):
        for _ in range(int(seconds * 60)):
            self.play.update(self.app, 1 / 60)

    def hold(self, key, seconds, *with_keys):
        for k in with_keys + (key,):
            press(self.app, k)
        self.wait(seconds)
        for k in (key,) + with_keys:
            release(self.app, k)

    def sweep(self):
        press(self.app, "c")
        release(self.app, "c")
        self.run_timers()

    def test_the_whole_hallway(self):
        self.hold("right", 15)
        self.assertEqual(self.play.x, 11.5)  # the last whole step before the edge
        self.assertEqual(self.app.speech.last, "Edge, right.")
        self.sweep()
        self.assertEqual(self.names()[-2:], ["swish", "hook"])
        press(self.app, "space")
        self.wait(1.5)
        self.assertEqual(self.play.x, 15.5)  # landed on the grid
        while self.play.x < 21.6:
            self.hold("right", 0.1)
        self.hold("up", 5)
        self.assertEqual((self.play.x, self.play.height), (22.0, 3.0))
        self.assertEqual(self.app.speech.last, "Top.")
        self.hold("left", 12)
        self.assertIn("Glass door, left", self.app.speech.last)
        press(self.app, "return")
        self.assertIn("You made it out", self.app.speech.last)
        press(self.app, "escape")
        self.assertEqual(len(self.app.stack), 2)
        self.assertEqual(self.app.engine.stood, (0.0, 0.0, 0.0))

    def test_you_can_climb_back_down(self):
        self.play.x, self.play.height = 22.2, 3.0
        self.hold("down", 5)
        self.assertEqual((self.play.x, self.play.height, self.play.climbing), (22.0, 0.0, None))

    def test_you_cannot_fall_or_hook_on_nothing(self):
        self.hold("right", 15, "left shift")
        self.assertEqual(self.play.x, 11.5)  # the last whole step before the edge
        press(self.app, "space")
        self.assertIsNone(self.play.flight)
        self.assertNotIn("pull_across", self.names())

    def test_stepping_away_lets_go_of_the_catch(self):
        self.hold("right", 15)
        self.sweep()
        self.assertIsNotNone(self.play.catch)
        self.hold("left", 0.3)
        press(self.app, "space")
        self.assertIsNone(self.play.flight)

    def test_an_edge_is_said_once(self):
        self.hold("right", 20)
        self.assertEqual(self.app.speech.said.count("Edge, right."), 1)

    def test_running_is_faster_than_sneaking(self):
        self.hold("right", 2, "left ctrl")
        slow = self.play.x - 2.0
        self.play.x = 2.0
        self.hold("right", 2, "left shift")
        self.assertGreater(self.play.x - 2.0, 1.8 * slow)  # every step is as long: only quicker

    def test_a_folded_cane_is_silent(self):
        press(self.app, "f")
        before = len(self.made)
        self.sweep()
        self.assertEqual(len(self.made), before)
        self.hold("right", 8)
        self.assertNotIn("tap", self.names())

    def test_holding_c_checks_above_without_climbing(self):
        self.play.x = 22.0
        press(self.app, "c")
        press(self.app, "up")
        self.assertEqual(self.made[-1][:2], ("tap", "ladder"))
        self.assertIsNone(self.play.climbing)

    def test_stairs_ding_like_a_ladder_but_climb_like_stairs(self):
        stairs = self.play.level.ladder_at(22.0, self.play.height)
        self.addCleanup(setattr, stairs, "material", stairs.material)
        stairs.material = "stairs"
        self.play.x = 22.0
        press(self.app, "c")
        press(self.app, "up")
        self.assertEqual(self.made[-1][:2], ("tap", "ladder"))  # the old ding
        release(self.app, "c")
        self.hold("up", 3)
        self.assertIn(("step", "stairs"), [m[:2] for m in self.made])

    def test_pausing_lets_go_of_everything(self):
        press(self.app, "right")
        press(self.app, "backspace")
        press(self.app, "escape")
        self.assertEqual(self.made[-1], ("release",))
        press(self.app, "escape")
        x = self.play.x
        self.wait(1)
        self.assertEqual(self.play.x, x)

    def test_start_again_and_leave(self):
        self.hold("right", 2)
        press(self.app, "escape")
        press(self.app, "s")
        press(self.app, "s", char="s")
        press(self.app, "return")
        self.assertIsNot(self.app.stack[-1], self.play)
        self.assertEqual((len(self.app.stack), self.app.stack[-1].x), (3, 2.0))
        press(self.app, "escape")
        press(self.app, "l", char="l")
        press(self.app, "return")
        self.assertEqual(len(self.app.stack), 2)

    def test_look_around(self):
        press(self.app, "l")
        self.assertEqual(self.app.speech.last, "Facing right. Left: brick wall, 3 metres. Right: edge, 19 metres.")


if __name__ == "__main__":
    unittest.main()
