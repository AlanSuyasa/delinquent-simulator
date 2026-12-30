"""The train (the user, 2026-12-29: "I wanna be able to walk around it and stuff")."""

import random
import unittest

from test_defacto import StripCase
from test_places import choose

from delinquent_game import train
from fakes import press


class TimetableTest(unittest.TestCase):
    def test_a_lap(self):
        self.assertEqual(train.where(0.0)[:3], ("strip", train.DWELL, "in"))
        stop, left, state, after = train.where(train.DWELL + 1.0)
        self.assertEqual((stop, state, after), ("strip", "moving", "firstave"))
        self.assertAlmostEqual(left, train.RIDE - 1.0)
        self.assertEqual(train.where(train.LEG * 2 + 1.0)[:3:2], ("riversight", "in"))

    def test_which_way_it_goes(self):
        self.assertEqual(train.heading(1.0), "Riversight")
        self.assertEqual(train.heading(train.LEG * 2 + 1.0), "The Strip", "it turns round at the end of the line")
        self.assertEqual(train.heading(train.LEG * 3 + 1.0), "The Strip")

    def test_how_long_till_the_next_one(self):
        self.assertEqual(train.until_in(1.0, "strip"), 0.0)
        self.assertAlmostEqual(train.until_in(train.DWELL + 1.0, "firstave"), train.RIDE - 1.0)
        self.assertAlmostEqual(train.until_in(train.DWELL + 1.0, "strip"), train.LAP - train.DWELL - 1.0)

    def test_cee_lo(self):
        rng = random.Random(4)
        for _ in range(200):
            strength, words, dice = train.ceelo(rng)
            self.assertEqual(len(dice), 3)
            self.assertTrue(words)


class TrainCase(StripCase):
    def to_the_station(self):
        self.at(train.STATION_AT)
        self.assertEqual(self.s.room, train.STATION)

    def wait_for(self, stop="strip"):
        """Till a train's doors are open here."""
        wait, going = self.s.next_train(stop)
        self.s.rail_t += max(0.0, wait - 0.1)
        self.run_for(0.5)
        self.assertTrue(self.s.trains_at(stop))

    def on(self):
        self.to_the_station()
        self.wait_for()
        self.at(train.YELLOW[train.STATION])
        self.assertEqual(self.s.room, train.TRAIN)


class StationTest(TrainCase):
    def test_up_the_stairs_and_down_again(self):
        self.to_the_station()
        self.assertIn("The station", self.app.speech.last)
        self.at(1.0)
        self.assertEqual((self.s.room, self.s.x), ("street", train.STATION_AT))

    def test_a_ticket(self):
        self.money(500)
        self.to_the_station()
        self.at(5.0)
        choose(self.app, "One ride")
        self.assertEqual((self.s.ticket, self.s.day.cash), (1, 500 - train.TICKET))

    def test_no_train_no_getting_on(self):
        self.to_the_station()
        if self.s.trains_at("strip"):
            self.s.rail_t += train.DWELL + 1.0
        self.at(train.YELLOW[train.STATION])
        self.assertEqual(self.s.room, train.STATION)
        self.assertIn("next one", self.app.speech.last)

    def test_the_board(self):
        self.to_the_station()
        self.at(9.0)
        self.assertTrue("next train" in self.app.speech.last or "doors open" in self.app.speech.last)


class RideTest(TrainCase):
    def test_on_and_off_at_first_avenue(self):
        self.money(500)
        self.s.ticket = 1
        self.on()
        self.assertTrue(self.s.paid)
        self.assertEqual(self.s.ticket, 0, "the ride uses it up")
        self.s.conductor_walks = lambda: None
        stop, left, state, after = self.s.mine()
        self.s.rail_t += left + 0.2  # pulling out
        self.run_for(0.5)
        self.at(27.0)
        self.assertEqual(self.s.room, train.TRAIN)
        self.assertIn("doors are shut", self.app.speech.last)
        stop, left, state, after = self.s.mine()
        self.assertEqual(after, "firstave")
        self.s.rail_t += left - 0.1
        self.run_for(0.5)
        self.assertEqual(self.s.mine()[2], "in")
        self.at(48.0)
        self.assertEqual(self.s.room, "firstave")
        self.assertIn("First Avenue", self.app.speech.last)
        self.at(2.0)
        self.assertEqual(type(self.app.stack[-1]).__name__, "Avenue", "up the stairs to First Avenue")

    def test_walking_through_the_cars(self):
        self.on()
        self.s.rail_x = 19.0
        self.s.x = 21.0
        self.s.between_cars()
        self.assertIn("Car 2", self.app.speech.last)

    def test_the_conductor_without_a_ticket(self):
        self.money(500)
        self.on()
        self.assertFalse(self.s.paid)
        self.s.conductor = self.s.x - 1.0
        self.s.checked = False
        self.run_for(1.0)
        self.assertTrue(self.s.checked)
        choose(self.app, "Pay on the train")
        self.assertTrue(self.s.paid)
        self.assertEqual(self.s.day.cash, 500 - train.ON_BOARD)

    def test_say_nothing_and_you_are_off_at_the_next_stop(self):
        self.money(500)
        self.on()
        self.s.conductor = self.s.x - 1.0
        self.run_for(1.0)
        choose(self.app, "Say nothing")
        self.assertTrue(self.s.kicked)
        stop, left, state, after = self.s.mine()
        if state == "in":
            self.s.rail_t += left + 0.2
            self.run_for(0.3)
            stop, left, state, after = self.s.mine()
        self.s.conductor = None
        self.s.conductor_walks = lambda: None
        self.s.rail_t += left - 0.1
        self.run_for(3.0)
        self.assertEqual(self.s.room, train.PLATFORMS[after])

    def test_the_bathroom_hides_you(self):
        self.on()
        self.at(train.BATH_AT)
        self.assertEqual(self.s.room, train.BATH)
        self.s.conductor = train.BATH_AT - 0.5
        self.run_for(1.5)
        self.assertFalse(self.s.checked)
        self.assertTrue(self.s.knocked)
        self.at(1.0)
        self.assertEqual((self.s.room, self.s.x), (train.TRAIN, train.BATH_AT))

    def test_the_snack_bar_and_the_booth(self):
        self.money(500)
        self.on()
        self.at(train.SNACKS_AT)
        choose(self.app, "Hot chips")
        self.assertIn("Hot chips", self.s.bag)
        self.at(52.0)
        self.assertTrue(self.s.sitting)

    def test_dice(self):
        self.on()
        self.s.day.score = 500
        self.at(train.DICE_AT)
        choose(self.app, "Roll for 50")
        self.run_for(6.0)
        self.assertIn(self.s.day.score, (450, 500, 550))

    def test_the_status_says_the_next_stop(self):
        self.on()
        press(self.app, "o", char="o")
        self.assertIn("train to", self.app.speech.last)


if __name__ == "__main__":
    unittest.main()
