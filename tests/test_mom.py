"""Your mom doesn't work, the bus home from the strip, and more in VIP (the user, 2026-12-28)."""

import unittest

import test_defacto as td
import test_home as th
import test_places as tp
from test_places import choose

from delinquent_game import career, defacto, family, house, paige, rep, strip, talk, vapes
from fakes import press, release


class MomTest(th.HouseCase):
    def setUp(self):
        super().setUp()
        self.life.day = 3  # a Monday
        self.assertEqual(self.life.weekday, "Monday")

    def test_she_says_whats_up_when_you_come_in(self):
        self.run_for(3.0)
        self.assertTrue(any(line in talk.MOM_HOME for line in self.heard()))

    def test_the_bong_any_day(self):
        self.use(house.KITCHEN)
        choose(self.app, "Can we break out the bong?")
        b = self.app.stack[-1]
        self.assertIsInstance(b, family.AnyDay)
        self.assertTrue(b.sister)
        for lap in range(b.laps):
            self.assertTrue(self.run_for(60, lambda: b.mine), lap)
            press(self.app, "space")
            self.run_for(family.KNOCK + 0.3)
            release(self.app, "space")
        self.assertIs(self.app.stack[-1], self.h)
        self.assertEqual(self.h.day.score, sum(30 + 10 * k for k in range(1, 4)))
        self.assertIn("3 times round", self.app.speech.last)
        self.assertNotIn("awards", self.app.speech.last)
        self.assertFalse(any("table" in x for x in self.app.speech.said), "it's the couch")
        said = [h for h in self.heard() if h in talk.MOM_COUCH]
        self.assertEqual(len(said), len(set(said)), "she doesn't say the same thing twice")
        self.assertEqual(self.life.passed, self.life.day)
        self.use(house.KITCHEN)
        choose(self.app, "Can we break out the bong?")
        self.run_for(0.5)
        self.assertIn(talk.MOM_DONE, self.heard())

    def test_sundays_are_the_big_one(self):
        self.life.day = 2
        self.h.clock = 1e9  # back from Mass
        self.use(house.KITCHEN)
        choose(self.app, "Can we break out the bong?")
        self.run_for(0.5)
        self.assertIn(talk.MOM_SUNDAY, self.heard())

    def test_money_once_a_day(self):
        before = self.life.money
        self.use(house.KITCHEN)
        choose(self.app, "Can I have some money?")
        got = self.life.money - before
        self.assertIn(got, house.MOM_GIVES)
        self.assertIn("shoebox", self.app.speech.last)
        self.use(house.KITCHEN)
        choose(self.app, "Can I have some money?")
        self.assertEqual(self.life.money - before, got)

    def test_she_never_works(self):
        self.assertTrue(any("alimony" in line for line in talk.MOM_TALKS))


class BusHomeTest(tp.SchoolCase):
    out = tp.SneakingOutTest.out

    def test_the_bus_home(self):
        o = self.out(1)
        o.day.score = 120
        saved = self.s.life.points
        o.x = 1.0
        press(self.app, "return")
        choose(self.app, "Take the bus home")
        h = self.app.stack[-1]
        self.assertIsInstance(h, house.House)
        self.assertTrue(h.early)
        self.assertEqual(self.s.life.points, saved + 120)
        self.assertIn("bus home", self.app.speech.said[-1] if self.app.speech.said else "")
        self.run_for(3.0)
        self.assertTrue(any(line in talk.MOM_EARLY for line in self.heard()))
        h.x = 9.6
        press(self.app, "return")
        self.assertIn("still at school", self.app.speech.last)
        h.x = house.KITCHEN
        press(self.app, "return")
        choose(self.app, "Can we break out the bong?")
        self.assertFalse(self.app.stack[-1].sister, "she's at school")

    def test_or_stay_out(self):
        o = self.out(1)
        o.x = 1.0
        press(self.app, "return")
        choose(self.app, "Stay out")
        self.assertIs(self.app.stack[-1], o)


class VipTest(td.StripCase):
    def setUp(self):
        super().setUp()
        self.inside()

    def through_the_rope(self):
        self.s.x, self.s.near = defacto.VIP_AT, None
        press(self.app, "return")

    def test_a_wristband_for_a_week(self):
        self.through_the_rope()
        choose(self.app, "Pay")
        self.assertEqual(self.life.vip["until"], self.life.day + defacto.WRISTBAND)
        self.assertTrue(defacto.wristband(self.life))
        self.life.day += defacto.WRISTBAND
        self.assertTrue(defacto.wristband(self.life))
        self.life.day += 1
        self.assertFalse(defacto.wristband(self.life))

    def vip(self):
        self.life.rep = rep.LEVELS[defacto.VIP_LEVEL][0]
        self.through_the_rope()
        self.assertTrue(self.s.vip)

    def test_bottle_service_once_a_night(self):
        self.vip()
        cash = self.s.day.cash
        choose(self.app, "Bottle service")
        self.assertEqual(self.s.day.cash, cash - defacto.BOTTLES + defacto.BOTTLE_POINTS)
        self.assertEqual(self.s.day.score, defacto.BOTTLE_POINTS)
        self.assertGreaterEqual(self.s.day.rep, defacto.BOTTLE_REP)
        self.through_the_rope()
        choose(self.app, "Bottle service")
        self.assertEqual(self.s.day.cash, cash - defacto.BOTTLES + defacto.BOTTLE_POINTS)
        self.assertIn("one tray a night", self.app.speech.last)

    def test_trent_and_the_shout_out(self):
        self.vip()
        cash = self.s.day.cash
        choose(self.app, "Talk to Trent")
        self.assertTrue(defacto.TRENT_GIVES[0] <= self.s.day.cash - cash <= defacto.TRENT_GIVES[1])
        before = self.s.day.score
        self.through_the_rope()
        choose(self.app, "Ask Big Mark for a shout out")
        self.assertEqual(self.s.day.score - before, defacto.SHOUT_POINTS)
        self.run_for(2.0)
        self.assertTrue(any(line in defacto.SHOUT_OUTS for line in self.heard()))

    def test_the_tower_fills_what_you_hold(self):
        self.vip()
        day = self.s.day
        day.get("xros")
        while self.s.current() != "xros":
            self.s.change_vape(1)
        choose(self.app, "Put the vape in your hand on the tower")
        self.assertEqual((day.left["xros"], day.tanks["xros"]), (100.0, "nkdsalt"))

    def test_paige_comes_in_if_youre_together(self):
        self.vip()
        names = [it.text() for it in self.app.stack[-1].items]
        self.assertFalse(any("Paige" in n for n in names))
        press(self.app, "escape")
        paige.record(self.life)["dating"] = True
        self.through_the_rope()
        love = paige.record(self.life)["love"]
        choose(self.app, "Bring Paige in")
        self.assertGreater(paige.record(self.life)["love"], love)

    def test_a_hit_in_vip_is_worth_double(self):
        self.vip()
        press(self.app, "escape")
        self.s.x = defacto.VIP_AT
        press(self.app, "backspace")
        self.run_for(1.5)
        release(self.app, "backspace")
        self.run_for(4.0)
        self.assertTrue(any(f"for VIP" in x for x in self.app.speech.said))
        self.assertTrue(any(line in defacto.VIP_HIT_LINES for line in self.heard()))

    def test_headliner_pay(self):
        self.vip()
        press(self.app, "escape")
        self.life.gear, self.life.music = ["acoustic"], {"acoustic": 40}
        cash = self.s.day.cash
        pay, points, _ = career.gig_pay(self.life, "acoustic", career.GIG_PHRASES, career.GIG_PHRASES)
        self.at(defacto.STAGE_AT)
        choose(self.app, "The acoustic")
        jam = self.app.stack[-1]
        for _ in range(career.GIG_PHRASES):
            td.play_back(self.app, jam)
        self.assertEqual(pay, 200 + 10 * 40)
        self.assertEqual(self.s.day.cash, cash + round(pay * defacto.VIP_HEADLINER) + points)


if __name__ == "__main__":
    unittest.main()
