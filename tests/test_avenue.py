"""First Avenue (the user, 2026-12-29: "Shots and shots. The gun will be a good use here. You
could also go on the corner and sell blunts.")."""

import unittest

from test_train import TrainCase

from delinquent_game import avenue
from delinquent_game.avenue import Avenue
from fakes import press


class AvenueCase(TrainCase):
    def setUp(self):
        super().setUp()
        self.strip = self.s
        self.strip.move_to("firstave", 2.0)
        self.at(2.0)
        self.a = self.app.stack[-1]
        self.assertIsInstance(self.a, Avenue)
        self.a.people = []
        for r in self.a.roads:
            r.next = 1e9
        self.a.until_drive_by = self.a.until_cruiser = self.a.until_shots = 1e9
        self.s = self.a  # self.at walks here now

    def post(self, blunts=3):
        self.life.stash = [[100, 0.9] for _ in range(blunts)]
        self.at(avenue.CORNER)
        self.assertTrue(self.a.posted)


class CornerTest(AvenueCase):
    def test_nothing_to_sell(self):
        self.life.stash = []
        self.at(avenue.CORNER)
        self.assertFalse(self.a.posted)
        self.assertIn("nothing to sell", self.app.speech.last)

    def test_selling_one(self):
        self.post(2)
        self.a.until_customer = 0.0
        self.run_for(3.0)
        menu = self.app.stack[-1]
        self.assertIn("wants one", menu.title)
        score = self.a.day.score
        self.choose("Sell it")
        self.assertEqual(len(self.life.stash), 1)
        self.assertGreater(self.a.day.score, score)
        self.assertEqual(self.a.sales, 1)

    def test_the_undercover(self):
        self.post(2)
        self.a.rng.random = lambda: 0.0  # he's a cop
        self.a.until_customer = 0.0
        self.run_for(3.0)
        self.assertIn("wants one", self.app.stack[-1].title)
        self.assertEqual(self.a.customer[0], "cop")
        self.choose("Not to you")
        self.assertIn("That was a cop", self.app.speech.last)
        self.assertEqual(len(self.life.stash), 2)

    def test_walking_off_the_corner(self):
        self.post()
        self.a.x = avenue.CORNER + 1.0
        self.a.step(1)
        self.a.step(1)
        self.assertFalse(self.a.posted)

    def test_the_police_car(self):
        self.post()
        self.a.until_cruiser = 0.0
        self.run_for(0.2)
        self.assertIsNotNone(self.a.cruiser)
        self.run_for(avenue.STEP_OFF + 0.5)
        self.assertFalse(self.a.posted)
        self.assertTrue(self.a.wanted)

    def test_the_ave_boys_and_the_gun(self):
        self.post(5)
        self.life.gun, self.life.rounds = True, 6
        self.a.sales = avenue.RIVAL_AFTER
        self.a.until_customer = 0.0
        self.run_for(3.0)
        self.assertIn("Ave boys", self.app.stack[-1].title)
        self.choose("Show them the gun")
        self.assertTrue(self.a.corner_mine)


class StreetTest(AvenueCase):
    def test_get_down_for_a_drive_by(self):
        self.a.day.score = 500
        press(self.app, "down")
        self.assertTrue(self.a.flat)
        self.a.until_drive_by = 0.0
        self.run_for(avenue.DUCK + 2.5)
        self.assertEqual(self.a.day.score, 550)

    def test_standing_there_you_get_grazed(self):
        self.a.day.score = 500
        self.a.until_drive_by = 0.0
        self.run_for(avenue.DUCK + 2.5)
        self.assertEqual(self.a.day.score, 500 - avenue.GRAZED)

    def test_shoot_at_the_car(self):
        self.life.gun, self.life.rounds = True, 6
        self.a.until_drive_by = 0.0
        self.run_for(0.5)
        self.assertIsNotNone(self.a.drive_by)
        self.a.facing = 1
        press(self.app, "g", char="g")
        self.assertIsNone(self.a.drive_by)
        self.assertEqual(self.life.rounds, 5)

    def test_shots_all_the_time(self):
        self.a.until_shots = 0.0
        self.engine.made.clear()
        self.run_for(3.0)
        self.assertIn(("fx", "shot"), [m[:2] for m in self.engine.made])

    def test_back_down_to_the_train(self):
        self.at(1.0)
        self.assertIs(self.app.stack[-1], self.strip)
        self.assertEqual(self.strip.room, "firstave")

    def test_arrested_takes_the_blunts(self):
        self.life.stash = [[100, 0.9], [80, 0.5]]
        self.a.arrested()
        self.assertEqual(self.life.stash, [])
        self.assertNotIn(self.a, self.app.stack)

    def test_the_og(self):
        self.at(avenue.OG_AT)
        self.assertTrue(self.a.heard_og)


if __name__ == "__main__":
    unittest.main()
