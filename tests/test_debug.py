"""The debug menu, on Delete."""

import random
import tempfile
import unittest
from pathlib import Path

from test_home import HomeCase
from test_science import Now

from delinquent_game import debug, drive, family, fight, guitar, house, math_class, outside, school, science, sounder, street, strip, talk
from delinquent_game.life import WEEK, Life
from fakes import press
from medbox_engine.menu import Menu


class DebugCase(HomeCase):
    def setUp(self):
        super().setUp()
        random.seed(5)
        self.life = Life(day=3, money=50)
        self.menu = Menu("Main", [])
        self.app.push(self.menu)
        self.s = school.School(self.rng, Now, self.life)
        self.app.push(self.s)

    def pick(self, *labels):
        """Open it and choose these, one inside the other."""
        press(self.app, "delete")
        self.assertIsInstance(self.app.stack[-1], debug.Debug)
        for label in labels:
            m = self.app.stack[-1]
            m.pos = next(i for i, it in enumerate(m.items) if it.text().startswith(label))
            press(self.app, "return")

    def top(self):
        return self.app.stack[-1]


class DebugTest(DebugCase):
    def test_delete_opens_and_shuts_it_and_the_clock_stops(self):
        self.pick("Teleport somewhere")
        t = self.s.day.t
        self.run_for(2)
        self.assertEqual(self.s.day.t, t)
        press(self.app, "delete")
        self.assertEqual(self.app.stack, [self.menu, self.s])

    def test_every_teleport_from_everywhere(self):
        kinds = [school.School, science.Science, school.School, school.School, school.School, school.School, math_class.Math, school.School, school.School, school.School, school.School, strip.Strip,
                 school.School, school.School, street.Street, house.House, outside.Outside, drive.Drive, strip.Strip, guitar.GuitarCenter, house.House, house.House, family.Montage, family.BongPass]
        rooms = {0: "school", 2: "school", 3: "bathroom", 4: "office", 5: "cafeteria", 7: "music", 8: "band", 9: "gym", 10: "bleachers", 12: "club", 13: "school"}
        for a in range(len(kinds)):
            for b in range(len(kinds)):
                self.setUp()
                for k in (a, b):
                    press(self.app, "delete")
                    self.top().pos = next(i for i, it in enumerate(self.top().items) if it.text().startswith("Teleport somewhere"))
                    press(self.app, "return")
                    self.top().pos = k
                    press(self.app, "return")
                    self.assertIsInstance(self.top(), kinds[k], (a, b))
                    if k in rooms:
                        self.assertEqual(self.top().room, rooms[k])
                    self.run_for(1.5)
                    self.assertIs(self.app.stack[0], self.menu)
                    self.assertGreaterEqual(self.life.money, 0)
                press(self.app, "delete")
                press(self.app, "delete")
                self.assertIsInstance(self.top(), kinds[b])

    def test_from_the_main_menu(self):
        real, self.app.stack[1:] = debug.Life.load, []
        try:
            debug.Life.load = lambda: Life(day=4)
            self.pick("Teleport somewhere", "Braille club")
            self.assertEqual((self.top().room, self.top().life.day), ("club", 4))
        finally:
            debug.Life.load = real

    def test_what_you_have_comes_with_you(self):
        self.s.day.score, self.s.day.cash, self.s.day.jobs = 500, 40, 3
        money = self.life.money
        self.pick("Teleport somewhere", "Math class")
        self.assertEqual((self.top().day.score, self.top().day.cash, self.life.money), (500, 40, money))
        self.pick("Teleport somewhere", "Your house")
        self.assertEqual((self.life.points, self.life.money, self.life.jobs), (500, money + 40, 3))
        self.pick("Teleport somewhere", "Your house")
        self.assertEqual((self.life.points, self.life.money), (500, money + 40), "only once")

    def test_skipping_days(self):
        self.pick("Skip to tomorrow")
        self.assertEqual((self.life.day, self.life.weekday), (4, "Tuesday"))
        self.assertIsInstance(self.top(), school.School)
        for w in WEEK:
            before = self.life.day
            self.pick("Skip to another", w)
            self.assertEqual(self.life.weekday, w)
            self.assertTrue(0 < self.life.day - before <= 7)
            self.assertIsInstance(self.top(), house.House if w in ("Saturday", "Sunday") else school.School)

    def test_the_weekend(self):
        for label, day in (("Saturday morning", 8), ("Saturday morning", 8), ("Sunday morning", 9), ("Sunday steaks", 9), ("Sunday morning", 9), ("Saturday morning", 15)):
            self.pick("Teleport somewhere", label)
            self.assertEqual(self.life.day, day, label)
            if label == "Sunday morning":
                self.assertTrue(self.top().alone)

    def test_the_next_bell_costs_nothing(self):
        self.s.day.score = 500
        for n in range(1, 9):
            self.pick("Skip to the next bell")
            self.run_for(1)
            self.assertEqual(self.s.day.now, n)
        self.assertEqual((self.s.day.skipped, self.s.day.score), (0, 500))

    def test_something_in_this_room(self):
        self.pick("Teleport to something", "Braille club")
        self.assertEqual((self.s.x, self.s.height), (34.0, 3.5))
        self.assertIs(self.top(), self.s)
        self.assertIn("Braille club", self.app.speech.last)

    def test_making_things_happen(self):
        for where in ("Science class", "The hallway", "The bathroom", "Your TVI's", "The cafeteria", "Braille club", "The walk home", "Your house", "The neighborhood", "The strip, by", "Guitar Center"):
            self.setUp()
            self.app.beat = lambda kind, seed: None
            self.pick("Teleport somewhere", where)
            self.pick("Make something happen")
            labels = [i.text() for i in self.top().items]
            press(self.app, "delete")
            for label in labels:
                self.setUp()
                self.app.beat = lambda kind, seed: None
                self.pick("Teleport somewhere", where)
                self.pick("Make something happen", label)
                self.run_for(8)
                self.assertTrue(self.app.stack, (where, label))

    def test_the_principal_and_nobody_catching_you(self):
        for ghost in (False, True):
            self.setUp()
            self.app.ghost = ghost
            self.pick("Teleport somewhere", "The hallway")
            s = self.top()
            self.pick("Make something happen", "The principal")
            press(self.app, "backspace")
            self.run_for(8)
            self.assertEqual(s.day.strikes, 0 if ghost else 1)

    def test_fighting(self):
        self.pick("Make something happen", "Somebody fights")
        self.assertIsInstance(self.top(), fight.Fight)

    def test_gifts_and_feelings(self):
        self.pick("Give me")
        for _ in self.top().items:
            press(self.app, "return")
            press(self.app, "down")
        press(self.app, "delete")
        life = self.life
        self.assertEqual((self.s.day.cash, life.stash, life.jar, life.kreteks, life.gun, life.points), (120, [[100, 0.95]], 6, 1, True, 1000))
        self.assertEqual((life.rank, self.s.day.left["yart"]), (1, 100.0))
        self.pick("How you feel", "Swimming")
        self.assertEqual(self.app.high, 1.1)

    def test_putting_the_save_back(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "save.json"
            self.life.path = path
            self.life.save()
            before = path.read_text(encoding="utf-8")
            self.pick("Give me", "1000 points")
            press(self.app, "delete")
            self.pick("Skip to another", "Friday")
            self.assertNotEqual(path.read_text(encoding="utf-8"), before)
            self.pick("Put my save back")
            self.top().pos = 1
            press(self.app, "return")
            self.assertEqual(self.app.stack, [self.menu])
            self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_a_rest_in_your_tune_is_still_delete(self):
        self.app.push(sounder.Tune(self.s, sounder.new_song()))
        press(self.app, "delete")
        self.assertIsInstance(self.top(), sounder.Tune)
        self.assertEqual(self.top().song["notes"][0], -1)

    def test_the_text_it_sends_is_a_real_one(self):
        self.assertTrue(all(len(t) == 2 for t in talk.HUNGRY))


if __name__ == "__main__":
    unittest.main()
