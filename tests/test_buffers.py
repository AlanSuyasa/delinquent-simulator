"""The message buffers (buffers.py), as the car wash simulator's, with a Dialog buffer."""

import unittest

import test_school as ts
from fakes import press

from delinquent_game.buffers import KEEP, Buffers


class BuffersTest(unittest.TestCase):
    def test_all_keeps_everything_and_each_its_own(self):
        b = Buffers()
        b.add("Game", "The late bell.")
        b.add("Dialog", "Jackson: Volume 23!")
        self.assertEqual(b.lines["All"], ["The late bell.", "Jackson: Volume 23!"])
        self.assertEqual(b.lines["Dialog"], ["Jackson: Volume 23!"])

    def test_back_and_forth_and_the_ends(self):
        b = Buffers()
        for t in "abc":
            b.add("Game", t)
        self.assertEqual(b.step(-1), ("c", False))
        self.assertEqual(b.step(-1), ("b", False))
        self.assertEqual(b.step(-1), ("a", False))
        self.assertEqual(b.step(-1), ("a", True))
        self.assertEqual(b.step(1), ("b", False))
        self.assertEqual(b.first_last(True), "c")

    def test_muted_is_kept_not_spoken(self):
        b = Buffers()
        b.current = 3  # Game
        b.toggle_mute()
        self.assertFalse(b.add("Game", "x"))
        self.assertTrue(b.add("Dialog", "y"))
        self.assertIn("x", b.lines["Game"])

    def test_it_only_keeps_so_many(self):
        b = Buffers()
        for k in range(KEEP + 10):
            b.add("Game", str(k))
        self.assertEqual(len(b.lines["All"]), KEEP)
        self.assertEqual(b.lines["All"][0], "10")


class InTheGameTest(ts.SchoolCase):
    def test_what_goes_where(self):
        app = self.app
        app.say("Passing period.", interrupt=False)
        app.heard("Jackson", "Volume 23!")
        app.phone.arrive(app.phone.contacts()[0], "yo")
        b = app.buffers.lines
        self.assertIn("Passing period.", b["Game"])
        self.assertIn("Jackson: Volume 23!", b["Dialog"])
        self.assertTrue(any(t.endswith(": yo") for t in b["Phone"]))
        self.assertEqual(len(b["All"]), 3)

    def test_the_keys(self):
        app = self.app
        app.heard("Jackson", "Volume 23!")
        press(app, "]")
        self.assertEqual(app.speech.last, "Dialog, 1 message")
        press(app, ",")
        self.assertEqual(app.speech.last, "Jackson: Volume 23!")
        n = len(app.buffers.lines["All"])
        press(app, ".")
        self.assertEqual(len(app.buffers.lines["All"]), n, "reading back isn't kept again")

    def test_muting_game_keeps_it_quiet(self):
        app = self.app
        app.buffers.current = 3
        press(app, "\\")
        app.speech.said.clear()
        app.say("Passing period.", interrupt=False)
        self.assertNotIn("Passing period.", app.speech.said)
        self.assertIn("Passing period.", app.buffers.lines["Game"])
        app.say("A menu item")  # not news: always said
        self.assertIn("A menu item", app.speech.said)


if __name__ == "__main__":
    unittest.main()
