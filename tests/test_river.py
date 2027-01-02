"""Riversight's nightlife (the user, 2026-12-29)."""

import unittest

from fakes import press
from test_places import choose
from test_train import TrainCase

from delinquent_game import river
from delinquent_game.river import Riverside


class RiverCase(TrainCase):
    def setUp(self):
        super().setUp()
        self.strip = self.s
        self.strip.move_to("riversight", 2.0)
        self.at(2.0)
        self.r = self.app.stack[-1]
        self.assertIsInstance(self.r, Riverside)
        self.r.people = []
        for road in self.r.roads:
            road.next = 1e9
        self.r.until_drive_by = self.r.until_shots = 1e9
        self.s = self.r

    def evening(self, hour):
        self.r.day.minute = hour * 60


class SavoryTest(RiverCase):
    def test_seated_and_fed(self):
        self.evening(19)
        self.money(2000)
        self.at(river.DOORS[river.SAVORY])
        self.assertEqual(self.r.room, river.SAVORY)
        self.at(14.0)
        self.assertIn("seat you", self.app.speech.last)
        self.at(4.0)
        choose(self.app, "A table")
        self.at(14.0)
        choose(self.app, "Mango sticky rice")
        self.assertEqual(self.r.day.cash, 2000 - 150 + 75)

    def test_the_dj_lets_you_on_the_decks_once_you_tip(self):
        self.money(500)
        self.at(river.DOORS[river.SAVORY])
        self.at(19.0)
        choose(self.app, "Tip him")
        self.at(19.0)
        choose(self.app, "Ask to get on the decks")
        self.assertTrue(self.r.on_decks)
        from delinquent_game import dj

        g = self.app.stack[-1]
        self.assertIsInstance(g, dj.DjSet)
        self.run_for(dj.LEAD_IN + 0.1)
        g.start = self.r.now
        press(self.app, "right")
        press(self.app, "escape")
        self.assertNotIsInstance(self.app.stack[-1], dj.DjSet)
        self.assertEqual(self.r.day.score, dj.score(1, 1, 1))

    def test_back_out(self):
        self.at(river.DOORS[river.SAVORY])
        self.at(1.0)
        self.assertEqual((self.r.room, self.r.x), ("street", river.DOORS[river.SAVORY]))


class GreenToGoTest(RiverCase):
    def test_carded_without_a_fake(self):
        self.at(river.DOORS[river.GREEN])
        self.at(5.0)
        self.assertNotIn("Show the fake ID", [it.text() for it in self.app.stack[-1].items])

    def test_in_with_a_fake(self):
        self.money(1000)
        self.strip.fake_id = True
        self.r.rng.random = lambda: 0.0
        self.at(river.DOORS[river.GREEN])
        self.at(5.0)
        choose(self.app, "Show the fake ID")
        self.assertIn(river.GREEN, self.r.carded)
        self.at(5.0)
        choose(self.app, "Delta-8 gummies")
        self.assertGreater(self.app.rising, 0.0)


class GalwaysTest(RiverCase):
    def test_no_fake_no_pub(self):
        self.at(river.DOORS[river.GALWAYS])
        choose(self.app, "Ask nicely")
        self.assertEqual(self.r.room, "street")

    def test_round_the_side_when_the_cook_is_out(self):
        self.money(500)
        self.r.cook_out, self.r.cook_in = True, 1e9
        self.at(river.KITCHEN_DOOR)
        choose(self.app, "Give him 50")
        self.run_for(2.5)
        self.assertEqual(self.r.room, river.GALWAYS)
        self.assertTrue(self.r.came_round)

    def test_clocked_and_thrown_out(self):
        self.r.go_in_pub(False)
        self.r.spotted_in = 0.5
        self.run_for(3.0)
        self.assertEqual(self.r.room, "street")

    def test_the_kitchen_door_shut(self):
        self.r.cook_out, self.r.cook_in = False, 1e9
        self.at(river.KITCHEN_DOOR)
        self.assertIn("shut", self.app.speech.last)


class StreetTest(RiverCase):
    def test_the_river(self):
        self.at(78.0)
        self.assertIn("river", self.app.speech.last)

    def test_back_down(self):
        self.at(1.0)
        self.assertIs(self.app.stack[-1], self.strip)
        self.assertEqual(self.strip.room, "riversight")


if __name__ == "__main__":
    unittest.main()
