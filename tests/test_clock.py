"""The clock (the user, 2026-12-29: "The y key tell time"; the read-back moved to U)."""

import unittest

from test_school import SchoolCase

from delinquent_game import day as dy
from delinquent_game.street import Street
from fakes import press


class TimeOfDayTest(unittest.TestCase):
    def test_it_reads_like_a_clock(self):
        self.assertEqual(dy.time_of_day(0), "12:00 AM")
        self.assertEqual(dy.time_of_day(7 * 60 + 5), "7:05 AM")
        self.assertEqual(dy.time_of_day(12 * 60), "12:00 PM")
        self.assertEqual(dy.time_of_day(15 * 60 + 47.9), "3:47 PM")
        self.assertEqual(dy.time_of_day(22 * 60), "10:00 PM")
        self.assertEqual(dy.time_of_day(25 * 60), "1:00 AM")


class ClockTest(SchoolCase):
    def test_y_says_the_time_by_the_bells(self):
        press(self.app, "y")
        self.assertIn("7:30 AM.", self.app.speech.last)
        self.assertIsNone(self.app.stopped, "Y doesn't stop the world any more")
        self.day.now, self.day.t = 1, 90.0  # halfway through first period
        press(self.app, "y")
        self.assertIn("8:45 AM.", self.app.speech.last)
        self.day.now, self.day.t = 4, 0.0
        self.assertEqual(self.day.time(), "11:10 AM")

    def test_the_bells_hold_the_clock_at_school(self):
        self.day.now, self.day.t = 1, 0.0
        self.run_for(2)
        self.assertEqual(self.day.time(), "8:01 AM", "two seconds of a three minute period")
        self.assertIsNone(self.day.minute)

    def test_out_of_school_it_runs_by_itself(self):
        self.day.now = len(self.day.periods) - 1
        self.day.t = self.day.period.seconds
        self.day.why_over = "They locked the building and walked you out."
        street = Street(self.s.life, self.day, "", self.s.rng, self.s.make_reader)
        self.assertEqual(self.day.time(), "3:20 PM")
        self.day.pass_time(dy.MINUTE * 60)
        self.assertEqual(self.day.time(), "4:20 PM")
        self.assertIsNotNone(street)

    def test_u_still_stops_the_world(self):
        press(self.app, "u")
        self.assertIsNotNone(self.app.stopped)
        press(self.app, "u")
        self.assertIsNone(self.app.stopped)


if __name__ == "__main__":
    unittest.main()
