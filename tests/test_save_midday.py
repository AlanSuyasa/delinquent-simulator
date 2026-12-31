"""Saving in the middle of a school day (the user, 2026-12-29: "a save option which actually saves you
instead of restarting your day when you go to the main menu")."""

import random
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import test_places as tp
from test_places import choose
from test_school import Now, SchoolCase

from delinquent_game import school, title
from delinquent_game.life import Life
from delinquent_game.science import Science
from fakes import press


class SaveMiddayTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.folder = tempfile.TemporaryDirectory()
        self.life = self.s.life
        self.life.path = Path(self.folder.name) / "save.json"
        self.no_principal()

    def tearDown(self):
        self.folder.cleanup()

    def save_here(self):
        press(self.app, "escape")
        choose(self.app, "Save and stop here")
        self.assertEqual(self.app.stack, [])

    def pick_up(self):
        life = Life.load(self.life.path)
        s = school.School(random.Random(4), Now, life)
        self.app.push(s)
        self.s, self.day = s, s.day
        return s

    def test_it_saves_where_you_are_and_what_you_had(self):
        self.period(4)  # lunch
        self.day.t = 100.0
        self.day.score, self.day.hits, self.day.skipped = 340, 5, 1
        points = self.life.points
        self.put(22.0, 0.0, "cafeteria")
        self.save_here()
        self.assertIsNotNone(Life.load(self.life.path).paused)
        s = self.pick_up()
        self.assertEqual((s.room, s.x, s.height), ("cafeteria", 22.0, 0.0))
        self.assertEqual((self.day.now, self.day.t), (4, 100.0))
        self.assertEqual((self.day.score, self.day.hits, self.day.skipped), (340, 5, 1))
        self.assertEqual(s.life.points, points, "no second lunch money")
        self.assertIn("Back where you saved.", self.app.speech.last)
        self.assertIsNone(Life.load(self.life.path).paused, "picked up once")

    def test_the_pause_menu_says_which_stop_loses_the_day(self):
        press(self.app, "escape")
        texts = [i.text() for i in self.app.stack[-1].items]
        self.assertIn("Save and stop here", texts)
        self.assertIn("Stop here without saving", texts)

    def test_continue_says_its_the_saved_day(self):
        self.period(5)
        self.save_here()
        load, path = Life.load, self.life.path
        with mock.patch.object(title.Life, "load", lambda p=None: load(path)):
            self.assertIn("Back to school where you saved", title.Continue().text())
            self.assertIn("third period, math", title.Continue().text())

    def test_in_class_youre_back_in_class(self):
        self.period(1)
        self.s.go_to_class()
        self.assertIsInstance(self.app.stack[-1], Science)
        press(self.app, "escape")
        choose(self.app, "Save and stop here")
        self.assertEqual(self.app.stack, [])
        self.pick_up()
        self.assertIsInstance(self.app.stack[-1], Science)
        self.assertEqual(self.day.late, 0, "you were there already")

    def test_out_the_window_youre_back_by_it(self):
        o = tp.SneakingOutTest.out(self)
        press(self.app, "escape")
        choose(self.app, "Save and stop here")
        self.assertEqual(self.app.stack, [])
        s = self.pick_up()
        self.assertEqual(s.room, "bathroom")

    def test_bank_transfer_points_arent_counted_twice(self):
        self.life.points = 500
        self.day.transfer(200)
        self.save_here()
        life = Life.load(self.life.path)
        self.assertEqual(life.points, 300)
        s = self.pick_up()
        self.assertEqual(self.day.score, 200)


if __name__ == "__main__":
    unittest.main()
