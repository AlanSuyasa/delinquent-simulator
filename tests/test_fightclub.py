"""Fight club in the gym locker room, and fights that take more than spamming (the user, 2026-12-28)."""

import test_school as ts

from delinquent_game import fight, fightclub
from fakes import brawl, press, release


class FightClubTest(ts.SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.friend = None
        self.s.crowd.scatter()
        self.put(33.0, room="gym")
        press(self.app, "return")
        self.assertEqual(self.s.room, "locker")

    def test_the_room_and_its_hum(self):
        self.assertIn(self.s.tone, __import__("delinquent_game.app", fromlist=["HUMS"]).HUMS)
        self.put(16.0, room="locker")
        press(self.app, "return")
        self.assertIn("Caleb", self.app.speech.last)

    def test_x_steps_in_and_a_win_climbs_the_ladder(self):
        press(self.app, "x")
        f = self.app.stack[-1]
        self.assertIsInstance(f, fight.Fight)
        self.assertEqual(f.needed, fightclub.LADDER[0][2])
        self.assertIsNone(f.foe.busted, "nobody breaks it up")
        brawl(self, f)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.s.life.fight_club, 1)
        self.assertIn("Mason", " ".join(self.app.speech.said))
        self.assertGreaterEqual(self.day.rep, fightclub.REP)
        press(self.app, "x")
        self.assertEqual(self.app.stack[-1].needed, fightclub.LADDER[1][2], "tougher every rung")

    def test_losing_costs_nothing(self):
        press(self.app, "x")
        f = self.app.stack[-1]
        cash, score = self.day.cash, self.day.score
        brawl(self, f, good=False)
        self.assertEqual((self.day.cash, self.day.score, self.s.life.fight_club), (cash, score, 0))
        self.assertIn("claps", " ".join(self.app.speech.said))

    def test_no_fighters_with_your_voice_or_devins(self):
        for rung in range(len(fightclub.LADDER)):
            self.assertNotIn(fightclub.voice(self.s, rung), (0, 1, 2))


class HarderFightTest(ts.SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.crowd.scatter()
        self.put(12.0, room="locker")
        press(self.app, "x")
        self.f = self.app.stack[-1]
        self.f.x = self.s.x + 0.5 * self.f.toward()
        self.f.state, self.f.wait = "resting", 99.0

    def test_spamming_runs_out_of_breath(self):
        f = self.f
        f.rng.random = lambda: 0.99  # they never cover up
        swings = 0
        for _ in range(20):
            f.ready = 0.0
            press(self.app, "left ctrl")
            swings += 1
        self.assertLess(f.given, 6, "you're out of breath long before")
        self.assertIn("out of breath", " ".join(self.app.speech.said))
        self.assertLess(f.given, f.needed)

    def test_hitting_into_their_arms_is_punished(self):
        f = self.f
        f.cover_up()
        f.wait = 99.0
        for _ in range(fight.PUNISH):
            f.ready = 0.0
            press(self.app, "left ctrl")
        self.assertEqual(f.given, 0, "all blocked")
        self.assertEqual((f.state, f.kind), ("winding", "jab"))

    def test_a_hook_hits_twice_as_hard_and_a_jab_once(self):
        f = self.f
        f.wind("jab")
        f.punch()
        self.assertEqual(f.taken, 1)
        f.wind("hook")
        f.punch()
        self.assertEqual(f.taken, 3)

    def test_guarding_a_hook_opens_them_for_a_double(self):
        f = self.f
        press(self.app, "space")
        f.wind("hook")
        f.punch()
        release(self.app, "space")
        self.assertEqual(f.state, "open")
        f.ready = 0.0
        press(self.app, "left ctrl")
        self.assertEqual(f.given, 2)

    def test_fists_swing_with_both_sounds(self):
        f = self.f
        press(self.app, "w")
        self.assertEqual(f.weapon, "fists")
        f.ready = 0.0
        press(self.app, "left ctrl")
        played = self.app.sounds.played
        self.assertIn("dat/fists", played)
        self.assertTrue(any(p.startswith("dat/playerswing") for p in played))
