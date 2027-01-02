"""The De Facto, Big Mark's club, and the music career (the user, 2026-12-28)."""

import unittest

import test_home as th
import test_places as tp
from test_places import choose
from test_science import Now

from delinquent_game import career, defacto, guitar, rep, school
from fakes import press

BY_NOTE = {midi: k for k, midi in career.KEYS.items()}


def play_back(app, jam, wrong=False):
    for k, midi in enumerate(jam.phrase):
        if wrong and k == len(jam.phrase) - 1:
            midi = next(m for m in career.ROW if m != midi)
        press(app, BY_NOTE[midi], char=BY_NOTE[midi])


class StripCase(th.OutsideCase):
    def setUp(self):
        super().setUp()
        self.there(17.0)
        choose(self.app, "The strip")
        self.s = self.app.stack[-1]
        self.s.people = []
        self.s.roads[0].next = 1e9

    at = tp.StripTest.at

    def money(self, n):
        """n points saved, none on you: what you spend comes out of the shoebox, what you earn is the day's."""
        self.life.points, self.s.day.score = n, 0

    def inside(self):
        self.money(3000)
        self.at(defacto.DOOR_AT)
        self.assertEqual(self.s.room, defacto.DEFACTO)


class DoorTest(StripCase):
    def test_the_cover(self):
        self.money(300)
        self.at(defacto.DOOR_AT)
        self.assertEqual((self.s.room, self.s.day.cash), (defacto.DEFACTO, 300 - defacto.COVER))
        self.assertIn("De Facto", self.app.speech.last)
        self.at(1.0)
        self.assertEqual(self.s.room, "street")
        self.at(defacto.DOOR_AT)
        self.assertEqual(self.s.day.cash, 300 - defacto.COVER, "you only pay once")

    def test_no_cash_no_dance(self):
        self.money(40)
        self.at(defacto.DOOR_AT)
        self.assertEqual(self.s.room, "street")
        self.run_for(1.0)
        self.assertTrue(any(line in self.heard() for line in defacto.NO_CASH))

    def test_on_the_list(self):
        self.money(50)
        self.life.rep = rep.LEVELS[defacto.LIST_LEVEL][0]
        self.at(defacto.DOOR_AT)
        self.assertEqual((self.s.room, self.s.day.cash), (defacto.DEFACTO, 50))

    def test_saturday_is_packed_with_classmates(self):
        self.inside()
        self.assertTrue(self.s.club_crowd.saturday)
        self.assertEqual(len(self.s.club_crowd.mates), 5)
        for m in self.s.club_crowd.mates:
            self.assertIsNone(self.s.level.place_at(m[1], 0.0))
        m = self.s.club_crowd.mates[0]
        self.at(m[1])
        self.assertIsInstance(self.app.stack[-1], school.Chat)

    def test_the_crowd_yells(self):
        self.inside()
        self.run_for(15.0)
        self.assertTrue(any(line in defacto.KIDS for line in self.heard()))


class InsideTest(StripCase):
    def setUp(self):
        super().setUp()
        self.inside()

    def test_the_bar_doesnt_card(self):
        self.at(defacto.BAR_AT)
        choose(self.app, "A Geek Bar")
        self.assertIn("No ID", self.app.speech.last)
        self.at(defacto.BAR_AT)
        choose(self.app, "A mocktail")
        self.assertEqual(self.s.day.score, 30)

    def test_dancing_on_the_kick(self):
        self.at(defacto.FLOOR_AT)
        d = self.app.stack[-1]
        self.assertIsInstance(d, defacto.Dance)
        while self.app.stack[-1] is d:
            wait = d.next_kick - self.s.now
            self.run_for(max(0.0, wait))
            press(self.app, "space")
            self.run_for(0.2)
        self.assertGreaterEqual(self.s.best_dance, 14)
        self.assertGreater(self.s.day.score, 100)

    def test_dancing_off_the_kick(self):
        self.at(defacto.FLOOR_AT)
        d = self.app.stack[-1]
        while self.app.stack[-1] is d:
            self.run_for(max(0.0, d.next_kick - self.s.now) + defacto.BEAT / 2)
            press(self.app, "space")
        self.assertLessEqual(self.s.best_dance, 1)

    def test_the_stage_needs_an_instrument(self):
        self.at(defacto.STAGE_AT)
        self.assertIs(self.app.stack[-1], self.s)
        self.run_for(1.0)
        self.assertTrue(any("Guitar Center" in line for line in self.heard()))

    def test_a_gig(self):
        self.life.gear, self.life.music = ["electric", "mic"], {"electric": 40}
        cash = self.s.day.cash
        pay, points, _ = career.gig_pay(self.life, "electric", career.GIG_PHRASES, career.GIG_PHRASES)
        self.assertEqual(pay, 200 + 10 * 40 + 100, "his rate and the mic")
        self.at(defacto.STAGE_AT)
        choose(self.app, "The electric")
        jam = self.app.stack[-1]
        self.assertIsInstance(jam, career.Jam)
        self.assertEqual(len(jam.phrase), 5)
        for _ in range(career.GIG_PHRASES):
            play_back(self.app, jam)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.s.day.cash, cash + pay + points, "paid for how good you were going on")
        self.assertEqual(self.life.gigged, self.life.day)
        self.assertEqual(self.life.music["electric"], 43)
        self.at(defacto.STAGE_AT)
        self.assertIs(self.app.stack[-1], self.s, "once a night")

    def test_a_gig_that_goes_badly(self):
        self.life.gear = ["acoustic"]
        self.at(defacto.STAGE_AT)
        choose(self.app, "The acoustic")
        jam = self.app.stack[-1]
        for _ in range(career.GIG_MISSES):
            play_back(self.app, jam, wrong=True)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("0 of 6", self.app.speech.last)

    def test_vip_is_a_perk(self):
        self.at(defacto.VIP_AT)
        choose(self.app, "Step away")
        self.assertFalse(self.s.vip)
        self.life.rep = rep.LEVELS[defacto.VIP_LEVEL][0]
        self.at(defacto.VIP_AT)
        self.assertTrue(self.s.vip)
        self.at(__import__("delinquent_game.vip", fromlist=["COUCH_AT"]).COUCH_AT)
        choose(self.app, "Sit on the couch")
        self.assertEqual(self.s.day.score, defacto.COUCH)

    def test_or_pay_for_it(self):
        self.at(defacto.VIP_AT)
        choose(self.app, "Pay")
        self.assertTrue(self.s.vip)
        self.assertEqual(self.s.day.cash, 3000 - defacto.COVER - defacto.VIP)

    def test_a_hit_on_the_dance_floor(self):
        self.s.x = defacto.FLOOR_AT
        press(self.app, "backspace")
        self.run_for(1.5)
        from fakes import release

        release(self.app, "backspace")
        self.run_for(4.0)
        self.assertTrue(any(line in defacto.HIT_LINES for line in self.heard()))
        self.assertGreater(self.s.day.rep, 0)

    def test_big_mark_talks(self):
        self.at(defacto.MARK_AT)
        choose(self.app, "What are the rules?")
        self.run_for(1.0)
        self.assertTrue(any(line in defacto.MARK["What are the rules?"] for line in self.heard()))


class BuskTest(StripCase):
    def test_busking_for_money(self):
        self.life.gear = ["acoustic"]
        self.s.rng.seed(3)
        cash = self.s.day.cash
        self.at(defacto.BUSK_AT)
        choose(self.app, "The acoustic")
        jam = self.app.stack[-1]
        for _ in range(12):
            play_back(self.app, jam)
        self.assertGreater(self.s.day.cash, cash)
        self.assertLessEqual(self.s.day.cash - cash, career.BUSK_MOST)
        self.assertEqual(self.life.busked[0], self.life.day)

    def test_nothing_to_play(self):
        self.at(defacto.BUSK_AT)
        self.assertIn("Guitar Center", self.app.speech.last)


class PractiseTest(th.HouseCase):
    def test_at_home_and_the_cap(self):
        self.use(15.0)
        self.assertIn("Guitar Center", self.app.speech.last)
        self.life.gear = ["keyboard"]
        self.use(15.0)
        choose(self.app, "The keyboard")
        jam = self.app.stack[-1]
        self.assertIsInstance(jam, career.Jam)
        self.assertEqual(len(jam.phrase), 3)
        for _ in range(8):
            play_back(self.app, jam)
        self.assertEqual(self.life.music["keyboard"], career.DAILY)
        self.assertIn("not getting any better today", self.app.speech.last)
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.h)

    def test_a_wrong_note(self):
        self.life.gear = ["acoustic"]
        self.use(15.0)
        choose(self.app, "The acoustic")
        play_back(self.app, self.app.stack[-1], wrong=True)
        self.assertIn("Not quite", self.app.speech.last)
        self.assertEqual(self.life.music.get("acoustic", 0), 0)

    def test_the_pedal_makes_power_chords(self):
        self.assertEqual(career.sound(self.life, "electric", 64), "egtr64")
        self.life.gear = ["electric", "pedal"]
        self.assertEqual(career.sound(self.life, "electric", 64), "pwr52")
        self.assertEqual(career.sound(self.life, "keyboard", 64), "key64")

    def test_the_words(self):
        self.assertEqual(career.how_good(0), "you can barely hold it")
        self.assertEqual(career.how_good(100), "you could go pro")
        self.assertEqual(career.length(self.life, "electric"), 3)
        self.life.music["electric"] = 100
        self.assertEqual(career.length(self.life, "electric"), 8)


class GuitarCenterTest(th.OutsideCase):
    def setUp(self):
        super().setUp()
        self.g = guitar.GuitarCenter(self.o, self.rng, Now)
        self.app.push(self.g)
        self.life.points, self.g.day.score = 3000, 0

    def at(self, x):
        self.g.x, self.g.near = x, None
        press(self.app, "return")

    def test_buying_gear(self):
        self.at(guitar.COUNTER)
        choose(self.app, "Buy gear")
        choose(self.app, "A Squier")
        self.assertEqual((self.life.gear, self.g.day.cash), (["electric"], 3000 - career.GEAR["electric"][1]))
        self.at(guitar.COUNTER)
        choose(self.app, "Buy gear")
        choose(self.app, "A Yamaha FG800")
        self.assertIn(f"you have {3000 - career.GEAR['electric'][1]}", self.app.speech.last)

    def test_a_lesson_and_the_wall(self):
        self.at(guitar.LESSONS)
        choose(self.app, "The keyboard")
        self.assertEqual(self.g.day.cash, 3000 - career.LESSON)
        jam = self.app.stack[-1]
        self.assertEqual(jam.mode, "lesson")
        play_back(self.app, jam)
        self.assertEqual(self.life.music["keyboard"], career.BETTER["lesson"])
        press(self.app, "escape")
        self.at(guitar.WALL)
        choose(self.app, "The electric")
        self.assertEqual(self.app.stack[-1].mode, "try")

    def test_the_salesman_is_a_grown_up(self):
        self.assertEqual(guitar.HELPER, "salesman")


if __name__ == "__main__":
    unittest.main()
