"""More vapes than the Geek Bar and the yart (the user, 2026-12-27): real disposables, refillable pods
and their e-juice, and THC carts, from the smoke shop and the arcade's hustler."""

import random
import unittest

import test_places as tp
from test_places import choose

from delinquent_game.vapes import VAPES
from delinquent_game import bench, vapes
from delinquent_game.day import Day
from delinquent_game.life import Life
from fakes import press


class CatalogTest(unittest.TestCase):
    def test_you_start_with_the_geek_bar_and_the_yart(self):
        day = Day(random.Random(1))
        self.assertEqual(sorted(i for i in vapes.VAPES if day.owns(i)), ["geekbar", "yart"])

    def test_thc_gets_you_high_and_nicotine_doesnt(self):
        for v in ("yart", "boutiq", "ace", "muha", "stiiizy", "blunt"):
            self.assertTrue(vapes.thc(v), v)
        for v in ("geekbar", "elfbar", "lostmary", "raz", "xros", "caliburn", "dragx", "kretek"):
            self.assertFalse(vapes.thc(v), v)

    def test_coughs(self):
        self.assertLess(bench.cough_chance("xros", 4.0), bench.cough_chance("boutiq", 4.0))
        self.assertGreater(bench.cough_chance("dragx", 4.0), bench.cough_chance("geekbar", 4.0))

    def test_a_pod_fills_from_a_bottle_and_drains_fast(self):
        day = Day(random.Random(1))
        day.get("xros")
        self.assertFalse(day.works("xros"), "a new pod is empty")
        day.juice["nkdsalt"] = 30.0
        said = vapes.refill(day, "xros", "nkdsalt")
        self.assertIn("NKD 100 Salt", said)
        self.assertEqual(day.left["xros"], 100.0)
        self.assertAlmostEqual(day.juice["nkdsalt"], 28.0)
        self.assertEqual(vapes.refill(day, "xros", "nkdsalt"), "It's full.")
        seconds = 0.0
        while not day.drain("xros", 0.1):
            seconds += 0.1
        self.assertLess(seconds, 15.0, "two milliliters doesn't last")

    def test_the_wrong_juice(self):
        day = Day(random.Random(1))
        day.get("dragx")
        day.juice = {"nkdsalt": 30.0, "lavaflow": 60.0}
        self.assertIn("throat", vapes.refill(day, "dragx", "nkdsalt"))
        self.assertEqual(vapes.worth(day, "dragx"), 2 * vapes.WORTHS["dragx"])
        self.assertNotIn("throat", vapes.refill(day, "dragx", "lavaflow"))
        self.assertEqual(day.tanks["dragx"], "lavaflow")
        self.assertEqual(vapes.worth(day, "dragx"), vapes.WORTHS["dragx"])
        self.assertAlmostEqual(day.juice["nkdsalt"], 25.5, msg="you tip out the salt and start again")

    def test_the_boutiq_on_infinity(self):
        day = Day(random.Random(1))
        day.get("boutiq")
        normal = vapes.worth(day, "boutiq")
        day.dial = len(vapes.DIAL) - 1
        self.assertGreater(vapes.worth(day, "boutiq"), normal)
        day.drain("boutiq", 1.0)
        self.assertAlmostEqual(day.left["boutiq"], 100.0 - 3 * vapes.DRAINS["boutiq"])

    def test_they_go_home_and_come_back_tomorrow(self):
        life = Life()
        day = Day(random.Random(1), life)
        day.get("caliburn")
        day.juice["allmelon"] = 60.0
        vapes.refill(day, "caliburn", "allmelon")
        day.dial = 2
        life.bring_home(day)
        life.sleep(day)
        tomorrow = Day(random.Random(2), life)
        self.assertTrue(tomorrow.owns("caliburn"))
        self.assertEqual(tomorrow.tanks["caliburn"], "allmelon")
        self.assertEqual(tomorrow.dial, 2)
        self.assertAlmostEqual(tomorrow.juice["allmelon"], 58.0)


class BuyingThemTest(tp.StripTest):
    def test_a_vaporesso_and_a_bottle_at_the_smoke_shop(self):
        day = self.s.day
        day.cash = 2000
        self.at(72.0)
        self.s.fake_id = True
        self.s.rng = random.Random(1)
        self.s.rng.random = lambda: 0.0
        self.at(5.0)
        choose(self.app, "Vaporesso XROS")
        choose(self.app, "Show him your fake ID")
        self.assertTrue(day.owns("xros"))
        self.assertIn("empty", self.app.speech.last)
        self.at(5.0)
        choose(self.app, "NKD 100 Salt")
        choose(self.app, "Show him your fake ID")
        self.assertEqual(day.juice["nkdsalt"], 30.0)
        self.at(5.0)
        names = [it.text() for it in self.app.stack[-1].items]
        self.assertFalse(any(n.startswith("Vaporesso") for n in names), "you've got one: now it's only juice")
        while self.app.stack[-1] is not self.s:
            press(self.app, "escape")
        press(self.app, "v", ctrl=True)
        choose(self.app, "Vaporesso XROS, empty")
        choose(self.app, "Fill it with NKD 100 Salt")
        self.assertEqual(day.left["xros"], 100.0)
        press(self.app, "v", ctrl=True)
        choose(self.app, "Vaporesso XROS")
        choose(self.app, "Hold this one")
        self.assertEqual(self.s.current(), "xros")

    def test_the_hustler_sells_carts(self):
        day = self.s.day
        day.cash = 1000
        self.at(112.0)
        self.at(17.0)
        choose(self.app, "See what's in his backpack")
        choose(self.app, "Boutiq Switch V5")
        self.assertTrue(day.owns("boutiq"))
        self.assertEqual(day.cash, 1000 - VAPES["boutiq"]["price"])
        while self.app.stack[-1] is not self.s:
            press(self.app, "escape")
        press(self.app, "v", ctrl=True)
        choose(self.app, "Boutiq Switch V5")
        choose(self.app, "Turn the dial to Infinity")
        self.assertEqual(day.dial, 3)
        self.assertIn("All three", self.app.speech.last)

    def test_the_engine_has_a_sound_for_every_one(self):
        self.assertEqual({i for i, _ in self.s.engine.vapes()}, set(vapes.VAPES))

    def test_shift_v_goes_back(self):
        self.s.day.get("raz")
        start = self.s.current()
        press(self.app, "v")
        press(self.app, "v", shift=True)
        self.assertEqual(self.s.current(), start)

    def test_v_goes_round_only_what_you_own(self):
        self.s.day.get("raz")
        seen = set()
        for _ in range(5):
            press(self.app, "v")
            seen.add(self.s.current())
        self.assertEqual(seen, {"geekbar", "yart", "raz"})


if __name__ == "__main__":
    unittest.main()
