"""Your rep (the user, 2026-12-27): giving your vapes away, perks with the principal, your TVI, and
braille club with more than five things on its agenda."""

import random

import test_school as ts

from delinquent_game import club, rep, talk
from delinquent_game.life import Life
from fakes import press, release


class GivingVapesTest(ts.ClassmatesTest):
    def test_give_one_away(self):
        chat = self.walk_up()
        said = self.say(chat, "Give them the vape in your hand")
        self.assertNotIn("geekbar", self.day.left, "it's theirs now")
        self.assertEqual(self.day.rep, rep.GIVE["geekbar"])
        self.assertTrue(any(t in said for t in rep.THANKS["geekbar"]), said)
        self.assertEqual(self.s.current(), "yart")
        again = self.say(chat, "Give them the vape in your hand")
        self.assertTrue(any(t in again for t in rep.AGAIN), again)
        self.assertIn("yart", self.day.left, "once a day each")

    def test_a_cart_is_worth_more(self):
        self.day.get("muha")
        self.app.set_setting("vape", [i for i, _ in self.engine.vapes()].index("muha"))
        chat = self.walk_up()
        self.say(chat, "Give them the vape in your hand")
        self.assertEqual(self.day.rep, rep.GIVE["thc"])

    def test_a_present_is_a_day_of_talking(self):
        chat = self.walk_up()
        self.say(chat, "Give them the vape in your hand")
        f = self.s.life.friends["nate"]
        self.assertEqual((f["talks"], f["gift"]), (1, self.s.life.day), "a present counts as a day of talking")


class RepTest(ts.SchoolCase):
    def test_levels_and_banking_it(self):
        life = self.s.life
        self.assertEqual(rep.level(life, self.day), 0)
        said = rep.gain(self.s, 45)
        self.assertIn(rep.LEVELS[1][1], said)
        self.assertIn(rep.PERKS[1], self.app.speech.said[-1])
        life.bring_home(self.day)
        self.assertEqual((life.rep, self.day.rep), (45, 0))
        self.assertIn("Your rep is 45", rep.standing(life, None))

    def test_it_survives_being_expelled(self):
        life = Life(rep=300)
        life.expelled()
        self.assertEqual(life.rep, 300)

    def test_the_principal_looks_the_other_way(self):
        self.s.life.rep = rep.LEVELS[3][0]
        self.s.vape = "geekbar"
        self.s.busted(3.0)
        self.assertTrue(self.day.owns("geekbar"))
        self.assertEqual(self.day.strikes, 0)
        self.assertIn("rep", " ".join(self.app.speech.said[-3:]))
        self.s.vape = "geekbar"
        self.s.busted(3.0)
        self.assertFalse(self.day.owns("geekbar"), "only once a day")

    def test_twice_a_day_at_the_top(self):
        self.s.life.rep = rep.LEVELS[5][0]
        for _ in range(2):
            self.s.vape = "geekbar"
            self.s.busted(3.0)
            self.run_for(4)
        self.assertEqual(self.day.strikes, 0)
        self.assertTrue(any("sir" in t.lower() for t in self.heard()))

    def test_no_rep_no_mercy(self):
        self.s.vape = "geekbar"
        self.s.busted(3.0)
        self.assertEqual(self.day.strikes, 1)

    def test_your_tvi_discount(self):
        self.s.life.rep = rep.LEVELS[2][0]
        names = [a.text() for a in self.s.deals().items]
        self.assertTrue(any("150 points" in n for n in names), names)

    def test_rep_on_the_phone(self):
        menu = self.app.phone.menu(self.s)
        self.assertEqual(menu.items[0].text(), "Your rep")


class TviSeesYourHitsTest(ts.SchoolCase):
    def test_she_reacts_and_it_counts(self):
        self.no_principal()
        self.put(4.0, room="office")
        for _ in range(rep.TVI_HITS + 2):
            self.engine.made.clear()
            press(self.app, "backspace")
            self.run_for(1.0)
            release(self.app, "backspace")
            self.run_for(5.0)
            self.assertTrue(set(self.heard()) & set(rep.TVI_SEES + rep.TVI_BLINKER + rep.TVI_THC), self.heard())
        self.assertEqual(self.day.rep, rep.TVI_HIT * rep.TVI_HITS)


class MoreClubTest(ts.ClubTest):
    def test_more_than_five_and_none_again_till_youve_heard_them_all(self):
        self.assertGreaterEqual(len(talk.AGENDA), 40)
        life, rng = Life(), random.Random(4)
        seen = []
        while len(seen) < len(talk.AGENDA):
            seen += club.fresh(life, rng)
        self.assertEqual(len(set(seen)), len(talk.AGENDA))
        self.assertLess(len(seen) - len(talk.AGENDA), club.ITEMS[1], "every one before any comes back")

    def test_the_map_and_devin_change_too(self):
        self.assertEqual(len(self.c.things), club.ON_THE_MAP)
        self.assertEqual(len(self.c.counts), club.COUNTS)
        self.assertGreater(len(talk.THINGS), club.ON_THE_MAP)

    def test_settling_one_is_rep(self):
        self.at(7.0)
        menu = self.app.stack[-1]
        menu.pos = 0
        press(self.app, "return")
        self.assertEqual(self.day.rep, rep.SETTLED)


class TubaVoiceTest(ts.SchoolCase):
    def test_tom_when_cerence_can_talk_and_the_old_voice_when_not(self):
        from delinquent_game import cerence

        self.assertEqual(cerence.tuba(self.app), cerence.TUBA_WITHOUT, "the test app has no Cerence")
        self.app.classmate.strangers = []
        self.app.settings["cerence"] = 1
        had = cerence.ENGINE.voices
        try:
            cerence.ENGINE.voices = {"Tom": {"embedded-pro": ""}}
            self.assertEqual(cerence.tuba(self.app), cerence.TUBA)
            self.app.settings["cerence"] = 0
            self.assertEqual(cerence.tuba(self.app), cerence.TUBA_WITHOUT)
        finally:
            cerence.ENGINE.voices = had
            del self.app.classmate.strangers
