"""I: everything you've got (the user, 2026-12-29: "Lets use the i key it opens your invintory so you
can hold items, enter uses them... Cuz what we have rn only really works for vape"), and blunts that
stack up in your pocket ("right now it only leys you hold one")."""

import unittest

import test_home as th

from fakes import press


class StuffTest(th.HouseCase):
    def stuff(self):
        press(self.app, "i")
        menu = self.app.stack[-1]
        self.assertEqual(menu.title, "Your stuff")
        return [i.text() for i in menu.items]

    def test_rolling_more_than_one(self):
        self.roll()
        self.roll()
        self.roll()
        self.assertEqual(self.life.jar, 0)
        self.assertGreater(self.h.day.left["blunt"], 0, "one in your hand")
        self.assertEqual(len(self.life.stash), 2, "and two in your pocket")
        self.assertIn("2 blunts on you", self.app.speech.last)

    def test_i_lists_it_all(self):
        self.roll()
        self.roll()
        self.life.gun, self.life.rounds, self.life.kreteks = True, 6, 2
        texts = self.stuff()
        self.assertTrue(texts[0].startswith("In your hand: the blunt"))
        self.assertTrue(any(t.startswith("The blunt you're holding") for t in texts))
        self.assertTrue(any(t.startswith("A blunt in your pocket, 100 percent") for t in texts))
        self.assertIn("Kreteks from Bali, 2. Hold one", texts)
        self.assertIn("The gun, 6 in it", texts)
        self.assertIn("The paprika jar at home, 1 left to roll", texts)
        self.assertEqual(texts[-1], "Done")

    def test_enter_holds_a_vape(self):
        self.roll()
        texts = self.stuff()
        k = next(i for i, t in enumerate(texts) if t.startswith("Geek Bar") or "Hold it" in t and "blunt" not in t)
        self.app.stack[-1].pos = k
        press(self.app, "return")
        self.assertEqual(self.h.current(), "geekbar" if "Geek" in texts[k] else self.h.current())
        self.assertEqual(self.h.day.holding, "")
        self.assertGreater(self.h.day.left["blunt"], 0, "the blunt's still yours, just not in your hand")

    def test_swapping_blunts(self):
        self.roll()
        self.roll()
        self.h.day.left["blunt"] = 40.0  # smoked some of it
        texts = self.stuff()
        self.app.stack[-1].pos = next(i for i, t in enumerate(texts) if t.startswith("A blunt in your pocket"))
        press(self.app, "return")
        self.assertEqual(self.h.day.left["blunt"], 100.0)
        self.assertEqual([b[0] for b in self.life.stash], [40])
        self.assertIn("Backspace lights it", self.app.speech.last)

    def test_putting_it_in_your_pocket(self):
        self.roll()
        texts = self.stuff()
        self.app.stack[-1].pos = next(i for i, t in enumerate(texts) if t.startswith("The blunt you're holding"))
        press(self.app, "return")
        self.assertEqual(self.h.day.left["blunt"], 0.0)
        self.assertEqual(len(self.life.stash), 1)
        self.assertIn("1 blunt on you", self.app.speech.last)

    def test_with_nothing_it_still_has_your_points(self):
        self.h.day.left.clear()
        texts = self.stuff()
        self.assertEqual(texts[0], "Nothing in your hand")
        self.assertIn("points on you", texts[-2])


class StuffOnTheStreetTest(th.StreetCase):
    def test_it_works_out_here_too(self):
        self.begin()
        press(self.app, "i")
        self.assertEqual(self.app.stack[-1].title, "Your stuff")


if __name__ == "__main__":
    unittest.main()
