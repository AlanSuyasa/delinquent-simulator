"""Lung for lung, and people losing their minds when you hit it. No sound card."""

import random
import unittest

from test_school import SchoolCase

from delinquent_game import chicken, debug, school, talk
from fakes import press, release


class ChickenCase(SchoolCase):
    def setUp(self):
        super().setUp()
        self.period(4)
        self.s.check_in = 1e9
        self.s.bully = self.s.friend = self.s.fiend = None
        self.s.crowd.scatter()
        self.kid = self.s.stalls.kids[0]
        self.put(self.kid.x, room="bathroom")

    def begin_at(self, level=0, kind="pride", amount=0, shoes=None):
        self.s.life.chicken = level
        self.kid = self.s.stalls.crown()
        chicken.start(self.s, self.kid, kind, amount)
        self.c = self.app.stack[-1]
        self.c.shoes_at = shoes
        press(self.app, "backspace")

    def last(self, seconds, swallow=True):
        """Keep at it, swallowing in time."""
        for _ in range(int(seconds * 30)):
            if self.app.stack[-1] is not self.c:
                return
            if swallow and self.c.tickle is not None and self.c.tickle < 0.5:
                press(self.app, "left ctrl")
            self.tick()


class ContestTest(ChickenCase):
    def test_at_lunch_one_of_them_wants_to(self):
        self.assertTrue(self.kid.champ)
        self.s.notice()
        self.assertIn("Kyle is in it", self.app.speech.last)
        press(self.app, "return")
        texts = [i.text() for i in self.app.stack[-1].items]
        self.assertTrue(texts[0].startswith("Bet 100"))
        press(self.app, "return")
        self.assertIsInstance(self.app.stack[-1], chicken.Chicken)
        self.assertEqual((self.app.stack[-1].kind, self.app.stack[-1].amount), ("cash", 100))

    def test_swallowing_in_time_beats_kyle_and_pays(self):
        cash = self.day.cash
        self.begin_at(0, "cash", 100)
        self.last(12)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual((self.day.cash, self.day.score, self.s.life.chicken), (cash + 200, 200, 1), "100 for winning and the 100 bet")
        self.assertIn("Next lunch, it's the one from Chick-fil-A", self.app.speech.last)
        self.assertFalse(self.kid.champ or self.s.fighting)
        self.assertEqual(self.engine.limits, (10.0, 0.35), "your lungs are back to normal")

    def test_everybody_on_the_ladder_can_be_beaten(self):
        for level in range(len(chicken.LADDER)):
            self.begin_at(level)
            self.last(30)
            self.assertEqual(self.s.life.chicken, level + 1)
        self.assertIn("champion of the whole school", self.app.speech.last)

    def test_not_swallowing_loses_the_bet(self):
        self.begin_at(3, "yart")
        self.last(10, swallow=False)
        self.assertIn("yart", self.day.gone)
        self.assertEqual((self.day.strikes, self.s.life.chicken), (0, 3))
        self.assertIn("You cough first", self.app.speech.last)

    def test_letting_go_loses_and_mashing_control_does_not_help(self):
        self.begin_at(3)
        self.tick()
        press(self.app, "left ctrl")
        self.assertGreater(self.c.clumsy, 0)
        release(self.app, "backspace")
        self.assertIn("let go first", self.app.speech.last)

    def test_kicking_the_wall_shortens_them_three_times(self):
        self.begin_at(3)
        self.tick()
        lungs = self.c.lungs
        for _ in range(4):
            press(self.app, "space")
        self.assertLess(self.c.lungs, lungs - 0.8)
        self.assertIn("foot hurts", self.app.speech.last)

    def test_the_shoes_and_carrying_on_after(self):
        self.begin_at(3, shoes=1.0)
        self.c.foe = chicken.Rung("tvi", "your TVI", 19, 1.1, 0, "", "", "")
        self.last(1.2)
        self.assertEqual(self.c.state, "shoes")
        self.assertIn("Shoes", self.app.speech.last)
        release(self.app, "backspace")
        self.engine.phase = "holding"
        self.last(3)
        self.assertEqual(self.c.state, "silent")
        self.last(4.6)
        self.assertEqual(self.c.state, "again")
        press(self.app, "backspace")
        self.last(1)
        self.assertEqual(self.c.state, "going")
        self.assertEqual(self.day.strikes, 0)

    def test_still_bubbling_when_he_walks_in(self):
        self.begin_at(3, shoes=1.0)
        self.last(5)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual((self.day.strikes, self.day.gone), (1, set()), "it was theirs")

    def test_they_crack_in_front_of_him(self):
        self.begin_at(0, shoes=1.0)
        self.c.foe.nerve, nerve = -1.0, self.c.foe.nerve
        self.last(1.2)
        release(self.app, "backspace")
        self.engine.phase = "holding"
        self.last(9)
        self.c.foe.nerve = nerve
        self.assertIn("right in front of the principal", " ".join(self.app.speech.said))
        self.assertEqual((self.day.strikes, self.s.life.chicken), (0, 1))

    def test_tyler_keeps_the_shoes_away(self):
        self.day.goose = 60.0
        self.begin_at(2, shoes=1.0)
        self.last(4)
        self.assertEqual(self.c.state, "going")

    def test_the_bell_calls_it_off(self):
        self.begin_at(3, "cash", 10)
        cash = self.day.cash
        self.day.t = self.day.period.seconds - 0.5
        self.last(2)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.day.cash, cash)

    def test_from_the_debug_menu(self):
        found = {i.text(): i for i in debug.events(debug.Here(self.app))}
        found["Lung for lung with your TVI"].fn(self.app)
        self.assertIsInstance(self.app.stack[-1], chicken.Chicken)
        self.assertEqual(self.app.stack[-1].foe.who, "tvi")


class LoseItTest(SchoolCase):
    def crowd(self, room, x):
        self.no_principal()
        self.s.friend = self.s.fiend = None
        self.s.crowd.scatter()
        self.s.crowd.groups = [(room, x, 0.0, 0, 3), (room, x + 2, 0.0, 6, 7)]
        self.s.crowd.until_chat = 1e9
        self.s.stalls.kids = []
        self.put(x, room=room)
        self.day.left.update(yart=90.0, geekbar=90.0)

    def hit(self, seconds):
        press(self.app, "backspace")
        self.run_for(seconds)
        release(self.app, "backspace")
        self.run_for(4)

    def test_they_go_wild(self):
        """In every period, wherever there are people."""
        for n, room, x in ((0, "school", 30.0), (1, "bathroom", 9.0), (2, "school", 65.0), (4, "bathroom", 2.0), (7, "bathroom", 15.0)):
            for vape in ("yart", "geekbar"):
                self.begin(5)
                if n:
                    self.period(n)
                self.no_principal()
                self.s.check_in = 1e9
                self.put(x, room=room)
                self.app.settings["vape"] = ["geekbar", "yart"].index(vape)
                self.day.left.update(yart=90.0, geekbar=90.0)
                self.engine.made.clear()
                self.hit(4)
                wild = set(talk.HIT_WILD + talk.HIT_AFTER + talk.HIT_HALL + talk.HIT_BATHROOM + talk.HIT_LONG + talk.HIT_WITH[vape])
                lines = [t for t in self.heard() if t in wild]
                self.assertIn(lines[0], talk.HIT_WITH[vape], "somebody sees what it is first")
                self.assertGreaterEqual(len(lines), 12, (n, room, vape))
                self.assertEqual(len(lines), len(set(lines)))

    def test_the_bathroom_only_talks_about_the_geek(self):
        self.period(1)
        self.no_principal()
        self.s.check_in = 1e9
        self.put(8.0, room="bathroom")
        self.s.fiend, self.s.stalls.kids = None, []
        self.engine.made.clear()
        self.run_for(60)
        geek = {t for chat in talk.GEEK for t in chat}
        self.assertGreater(len(self.heard()), 25)
        self.assertEqual([t for t in self.heard() if t not in geek], [])

    def test_everybody_says_something_different_and_not_at_once(self):
        self.crowd("bathroom", 5.0)
        self.s.check_in = 1e9
        when = []
        play = self.engine.play_made
        self.engine.play_made = lambda sound, *a, **k: (when.append((self.app.clock, sound.text)), play(sound, *a, **k))[1]
        self.hit(2)
        lines = [t for _, t in when]
        self.assertGreater(len(lines), 6)
        self.assertEqual(len(set(lines)), len(lines))
        times = [c for c, _ in when]
        self.assertGreater(sum(b - a > 0.05 for a, b in zip(times, times[1:])), len(times) * 0.7)
        self.assertTrue(any("for the crowd" in t for t in self.app.speech.said))

    def test_nobody_there_nobody_cares(self):
        self.crowd("school", 30.0)
        self.s.crowd.groups = []
        self.hit(2)
        self.assertFalse(any("crowd" in t for t in self.app.speech.said))

    def test_it_is_loud(self):
        self.crowd("bathroom", 5.0)
        self.s.check_in = 20.0
        press(self.app, "backspace")
        self.run_for(1)
        self.assertLess(self.s.check_in, 16.5)

    def test_nobody_sees_you_in_a_stall(self):
        self.crowd("bathroom", 13.0)
        press(self.app, "return")
        self.hit(2)
        self.assertEqual(self.s.seen_by, 0)

    def test_taking_out_the_kretek_is_enough(self):
        self.crowd("school", 30.0)
        self.s.life.kreteks = 1
        for _ in range(3):
            if self.s.current() == "kretek":
                break
            press(self.app, "v")
        self.run_for(3)
        self.assertTrue(any(t in talk.HIT_WITH["kretek"] for t in self.heard()))


class VoicesTest(SchoolCase):
    def test_no_two_say_it_at_the_same_speed_or_time(self):
        speeds = []
        real = self.s.voice
        self.s.voice = lambda text, who, breath=0, speed=78, excited=0: (speeds.append(speed), real(text, who, breath, speed, excited))[1]
        self.s.chorus("Ohhh!")
        self.assertEqual(len(set(speeds)), 5)
        self.s.sing()
        times = sorted(t for t, _ in self.s.coming)
        self.assertGreaterEqual(min(b - a for a, b in zip(times, times[1:])), 0.079)


if __name__ == "__main__":
    assert random and school
    unittest.main()
