"""Money out of the shoebox, and the arcade full of kids (the user, 2026-12-28)."""

import random
import unittest

import test_home as th
import test_places as tp
from test_places import choose

from delinquent_game import arcade_crowd, friends, paige, school
from delinquent_game.life import Life
from fakes import press


class PointsTest(unittest.TestCase):
    """Points are the money now (the user, 2026-12-28): ten points a dollar, M says how many."""

    def day(self, score, saved):
        from delinquent_game.day import Day
        life = Life()
        life.points = saved
        d = Day(random.Random(1), life)
        d.score = score
        return life, d

    def test_spending_takes_what_is_on_you_first(self):
        life, d = self.day(70, 500)
        self.assertEqual(d.cash, 570)
        d.cash -= 100
        self.assertEqual((d.score, life.points), (0, 470))
        d.cash += 40
        self.assertEqual((d.score, life.points), (40, 470))

    def test_never_below_nothing(self):
        life, d = self.day(10, 20)
        d.spend(1000)
        self.assertEqual((d.score, life.points), (0, 0))

    def test_the_wallet_says_both(self):
        _, d = self.day(70, 500)
        self.assertEqual(d.wallet(), "70 points on you, 500 saved at home. 570 in all.")

    def test_an_old_save_turns_dollars_into_points(self):
        import json, tempfile, pathlib
        from delinquent_game import life as life_module
        path = pathlib.Path(tempfile.mkdtemp()) / "save.json"
        path.write_text(json.dumps({"day": 3, "money": 45, "points": 100}), encoding="utf-8")
        self.assertEqual(Life.load(path).points, 100 + 45 * life_module.DOLLAR)


class MKeyTest(th.OutsideCase):
    def test_m_says_your_points(self):
        self.o.day.score = 30
        press(self.app, "m")
        self.assertEqual(self.app.speech.last, self.o.day.wallet())
        self.assertIn("30 points on you", self.app.speech.last)


class ArcadeCrowdTest(th.OutsideCase):
    def setUp(self):
        super().setUp()
        self.there(17.0)
        choose(self.app, "The strip")
        self.s = self.app.stack[-1]
        self.s.people = []
        self.s.roads[0].next = 1e9

    at = tp.StripTest.at

    def into_the_arcade(self):
        self.at(112.0)
        self.assertEqual(self.s.room, "arcade")
        return self.s.arcade

    def test_saturday_is_packed(self):
        crowd = self.into_the_arcade()
        self.assertTrue(crowd.saturday)
        self.assertIn("packed", self.app.speech.said[-1] if hasattr(self.app.speech, "said") else self.app.speech.last)
        self.assertEqual(len(crowd.mates), 5)
        self.assertIn(paige.PAIGE, [m[0] for m in crowd.mates])
        self.assertEqual(len({m[1] for m in crowd.mates}), 5, "each at their own spot")
        for m in crowd.mates:
            self.assertIsNone(self.s.level.place_at(m[1], 0.0), "out of reach of the machines")

    def test_they_yell_and_the_machines_go(self):
        self.into_the_arcade()
        fx = len([c for c in self.s.engine.calls if c[0] == "fx"]) if hasattr(self.s.engine, "calls") else None
        self.run_for(20.0)
        heard = self.heard()
        self.assertTrue(any(line in heard for line in arcade_crowd.KIDS), "kids you don't know")
        if fx is not None:
            self.assertGreater(len([c for c in self.s.engine.calls if c[0] == "fx"]), fx + 5)

    def test_talking_to_a_classmate(self):
        crowd = self.into_the_arcade()
        m = next(m for m in crowd.mates if m[0] is not paige.PAIGE)
        self.at(m[1])
        self.assertIsInstance(self.app.stack[-1], school.Chat)
        self.assertIs(crowd.talking_to, m[0])
        choose(self.app, "What's your name?")
        self.run_for(3.0)
        self.assertTrue(friends.known(self.life, m[0].cid))
        press(self.app, "escape")
        self.assertIsNone(crowd.talking_to)
        self.assertIs(self.app.stack[-1], self.s)

    def test_l_names_them(self):
        crowd = self.into_the_arcade()
        names = [n for n, _ in self.s.others()]
        self.assertEqual(len([n for n in names if "from school" in n or "flute" in n]), len(crowd.mates))

    def test_sunday_is_quieter_and_school_days_have_none(self):
        self.life.day = 2
        self.assertEqual(self.life.weekday, "Sunday")
        quiet = arcade_crowd.Crowd(self.s, False)
        self.assertLessEqual(len(quiet.mates), 2)
        self.assertGreater(quiet.yells[0], arcade_crowd.BUSY["Saturday"][1][1])
        self.assertEqual(arcade_crowd.Crowd(self.s, True).mates, [])

    def test_every_machine_and_club_sound_is_real(self):
        try:
            import delinquent_engine
        except ImportError:
            self.skipTest("no engine")
        for name in [*arcade_crowd.MACHINES, "defacto", "defacto_out", "gtr57", "egtr79", "key60"]:
            delinquent_engine.made(name, 1)

    def test_never_jayden_or_his_sister(self):
        for v in arcade_crowd.stranger_voices():
            self.assertNotIn(v, (1, 2))
        for m in friends.ROSTER:
            self.assertNotIn(m.voice, arcade_crowd.STRANGERS)


if __name__ == "__main__":
    unittest.main()
