"""The flute players, the band hall, the gym, and behind the bleachers. No sound card."""

import random
import unittest

from test_places import Band, choose
from test_school import SchoolCase

from delinquent_game import band, flutes, gym, music_room, talk
from fakes import press, release


class FluteCase(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.app.combo = Band
        self.s.crowd.gather(False)
        self.s.friend = self.s.bully = None
        self.f = self.s.flutes

    def play_piano(self, notes=flutes.NOTES):
        self.put(music_room.PIANO, room="music")
        press(self.app, "return")
        choose(self.app, "Play with the band")
        for k in range(notes):
            press(self.app, "asdfg"[k % 5])

    def run_to(self, x, seconds=20.0):
        """Run there, and stop."""
        key = "right" if x > self.s.x else "left"
        press(self.app, "left shift")
        press(self.app, key)
        got = self.run_for(seconds, lambda: abs(self.s.x - x) < 0.6 or not self.f.state)
        release(self.app, key)
        release(self.app, "left shift")
        return got


class FluteTest(FluteCase):
    def test_the_piano_brings_them_and_the_back_door_is_open(self):
        self.play_piano(flutes.NOTES - 1)
        self.run_for(6)
        self.assertEqual(self.f.state, "")
        press(self.app, "a")
        self.assertEqual(self.f.state, "coming")
        self.run_for(flutes.COMING + 0.5)
        self.assertEqual(self.f.state, "staring")
        self.assertTrue(set(self.heard()) & set(talk.FLUTES_COME))
        while self.app.stack[-1] is not self.s:
            press(self.app, "escape")
        self.assertTrue(self.run_to(15.0))
        press(self.app, "return")
        self.assertEqual((self.s.room, self.f.state), ("band", "chasing"))
        self.assertGreater(self.f.behind, 0)
        self.run_for(5, lambda: self.f.behind <= 0)
        self.assertAlmostEqual(self.f.x, 16.0, delta=1.0)

    def test_the_longer_you_play_the_more_of_them_come(self):
        self.play_piano()
        self.run_for(flutes.COMING + 0.5)
        self.assertEqual(self.f.count, 1)
        for k in range(flutes.ANOTHER * 4):
            press(self.app, "asdfg"[k % 5])
            self.run_for(1)
        self.assertEqual((self.f.state, self.f.count), ("staring", 5), "they only listen")
        self.assertTrue(set(self.heard()) & set(talk.FLUTES_MORE))
        self.run_for(flutes.STARING)
        self.assertEqual(self.f.state, "chasing")
        self.assertIn("All 5 flute players are after you", " ".join(self.app.speech.said))
        score = self.day.score
        self.f.escape("You lost them.")
        self.assertEqual((self.day.score - score, self.f.count), (150 + 4 * flutes.PER, 0))

    def test_when_the_room_is_full_they_stop_waiting(self):
        self.play_piano()
        self.run_for(flutes.COMING + 0.5)
        for k in range(flutes.ANOTHER * (flutes.MOST - 1)):
            self.assertEqual(self.f.state, "staring")
            press(self.app, "asdfg"[k % 5])
        self.assertEqual((self.f.state, self.f.count), ("chasing", flutes.MOST))
        self.day.score = 1000
        self.assertTrue(self.run_for(10, lambda: self.f.state == "holding"))
        self.assertEqual(self.day.score, 1000 - 140)

    def test_sitting_there_gets_you_caught_and_then_they_let_go(self):
        self.day.score = 100
        self.play_piano()
        self.assertTrue(self.run_for(20, lambda: self.f.state == "holding"))
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.day.score, 70)
        x = self.s.x
        press(self.app, "right")
        self.run_for(1)
        self.assertEqual(self.s.x, x)
        self.assertIn("still signing", self.app.speech.last)
        release(self.app, "right")
        self.run_for(flutes.HELD)
        self.assertEqual(self.f.state, "")
        self.run_for(5)
        self.assertTrue(self.app.phone.logs["alena"], "Alena hears about it, since there's no Paige yet")

    def test_running_loses_them_and_walking_does_not(self):
        self.no_principal()  # so nobody slows them down but you
        self.put(4.0)
        self.f.begin(4.0)
        self.f.x = 0.0
        self.run_to(45.0)
        self.assertEqual(self.f.state, "")
        self.assertEqual(self.day.score, 200)
        self.put(4.0)
        self.f.begin(4.0)
        press(self.app, "right")
        self.assertTrue(self.run_for(20, lambda: self.f.state == "holding"))

    def test_they_cannot_cross_the_hole_or_climb(self):
        for x, height in ((52.0, 0.0), (40.0, 3.5)):
            with self.subTest(x=x):
                self.begin(3)
                self.no_principal()
                self.put(40.0)
                self.s.flutes.begin(8.0)
                self.s.x, self.s.height = x, height
                self.run_for(flutes.STUCK + 3)
                self.assertEqual((self.s.flutes.state, self.day.score), ("", 200))

    def test_the_boys_bathroom_and_the_way_back_out(self):
        self.s.check_in = 1e9
        for stay, left in ((4.0, "chasing"), (flutes.OUTSIDE + 1, "")):
            self.put(64.0)
            self.f.begin(8.0)
            press(self.app, "return")
            self.assertEqual((self.s.room, self.f.state), ("bathroom", "outside"))
            self.run_for(stay)
            self.assertEqual(self.f.state, "outside" if left else "")
            press(self.app, "return")
            self.assertEqual((self.s.room, self.f.state), ("school", left))

    def test_nobody_follows_you_behind_the_bleachers_or_to_your_tvi(self):
        for x, room, to in ((26.0, "gym", "bleachers"), (77.0, "school", "office")):
            self.put(x, room=room)
            self.f.begin(5.0)
            press(self.app, "return")
            self.assertEqual(self.s.room, to)
            self.run_for(3)
            self.assertEqual(self.f.state, "")

    def date_paige(self):
        from delinquent_game import paige

        paige.record(self.s.life).update(talks=9, number=True, love=paige.YES_AT, dating=True)
        return paige

    def test_paige_handles_her_own_section(self):
        paige = self.date_paige()
        self.s.mates = [[paige.PAIGE, "school", 20.0, 0.0, 99.0]]
        self.put(19.0)
        self.f.begin(4.0)
        self.run_for(1)
        self.assertEqual((self.f.state, self.day.score), ("", 250))
        self.assertTrue(set(self.heard()) & set(talk.PAIGE_SAVES))

    def test_she_does_not_if_you_are_not_together(self):
        from delinquent_game import paige

        self.s.mates = [[paige.PAIGE, "school", 20.0, 0.0, 99.0]]
        self.put(19.0)
        self.f.begin(4.0)
        self.run_for(1)
        self.assertNotEqual(self.f.state, "")

    def test_telling_them_only_helps_your_conscience(self):
        self.date_paige()
        self.put(30.0)
        self.f.begin(9.0)
        press(self.app, "x")
        press(self.app, "x")
        self.assertEqual((self.f.state, self.day.score, self.s.fighting), ("chasing", 25, False))
        self.assertIn("They know", self.app.speech.last)

    def test_without_paige_they_can_tell(self):
        self.put(30.0)
        self.f.begin(9.0)
        press(self.app, "x")
        self.assertEqual((self.f.state, self.day.score, self.f.told), ("chasing", 0, True))
        self.assertIn("they can tell", self.app.speech.last)

    def test_a_cloud_backs_them_off(self):
        self.put(20.0)
        self.f.begin(4.0)
        self.f.become("holding")
        self.f.cloud()
        self.assertEqual(self.f.state, "chasing")
        self.assertGreater(self.f.slow, 0)

    def test_the_bell_and_the_limit_on_a_day(self):
        self.put(20.0)
        self.f.begin(9.0)
        self.period(1)
        self.assertEqual(self.f.state, "")
        self.f.today, self.f.rest = flutes.A_DAY, 0.0
        self.s.room = "music"
        for _ in range(50):
            self.f.hears()
        self.assertEqual(self.f.state, "")


class BandHallTest(FluteCase):
    def at(self, x, room="band"):
        self.put(x, room=room)
        press(self.app, "return")

    def test_conducting(self):
        self.assertEqual([band.style(g) for g in ([0.5] * 15, [0.5] * 14 + [2.0], [0.2] * 15, [1.5] * 15, [0.5, 0.8] * 7)], ["steady", "wild", "fast", "slow", "loose"])
        self.at(band.PODIUM)
        for again in range(2):
            for _ in range(band.MARCH):
                press(self.app, "space")
                release(self.app, "space")
                self.run_for(0.5)
            self.assertEqual(self.day.score, 80)
        self.assertIn(("fx", "band15"), [m[:2] for m in self.engine.made])

    def test_the_tuba(self):
        self.s.check_in = 1e9
        self.at(band.TUBA)
        choose(self.app, "Hit the")
        self.assertEqual(self.day.score, 150)
        self.run_for(4)
        self.assertTrue(set(self.heard()) & set(talk.TUBA_CLOUD))
        press(self.app, "return")
        choose(self.app, "Hit the")
        self.assertEqual(self.day.score, 150, "once a day")

    def test_the_principal_looks_in(self):
        self.period(2)
        self.put(9.0, room="band")
        self.s.principal.calm, self.s.check_in = 0.0, 0.1
        press(self.app, "backspace")
        self.assertTrue(self.run_for(5, lambda: self.day.strikes))


class GymTest(FluteCase):
    def test_coach_hears_you_unless_you_sneak(self):
        for sneak in (True, False):
            self.begin(3)
            self.no_principal()
            self.period(1)
            self.put(1.5, room="gym")
            if sneak:
                press(self.app, "left ctrl")
            press(self.app, "right")
            caught = self.run_for(18, lambda: self.s.lesson)
            self.assertEqual(caught, not sneak)
            if sneak:
                self.assertGreater(self.s.x, gym.COACH + gym.HEARS)

    def test_one_inhaler_a_day(self):
        self.put(8.0, room="gym")
        for strikes in (0, 1):
            press(self.app, "backspace")
            self.run_for(1.5)
            release(self.app, "backspace")
            self.run_for(4)
            self.assertEqual(self.day.strikes, strikes)
            self.s.coughing = 0.0
        self.assertTrue(self.s.wheezed)

    def shots(self, off):
        g = self.app.stack[-1]
        self.assertTrue(self.run_for(12, lambda: self.app.stack[-1] is not g or g.beat is not None and g.t >= g.beat + off))
        press(self.app, "space")
        release(self.app, "space")
        self.run_for(1.2)

    def test_free_throws(self):
        self.put(gym.LINE, room="gym")
        press(self.app, "return")
        for _ in range(3):
            self.shots(0.0)
        self.assertEqual((self.s.best_shots, self.day.score), (3, 60))
        self.assertTrue(set(self.heard()) & set(talk.HOOP_WILD))
        for _ in range(3):
            self.shots(-0.25)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("3 in a row", self.app.speech.last)

    def test_behind_the_bleachers(self):
        for n in range(len(gym.SECRETS)):
            for choice in range(3):
                self.begin(3)
                self.no_principal()
                self.s.secret = n
                self.put(8.0, room="bleachers")
                press(self.app, "return")
                menu = self.app.stack[-1]
                self.assertEqual(menu.title, gym.SECRETS[n][0])
                menu.pos = choice
                press(self.app, "return")
                self.assertIs(self.app.stack[-1], self.s)
                self.assertEqual(self.s.saw, choice < 2)
                self.assertGreaterEqual(self.day.cash, 0)
        self.s.saw = True
        press(self.app, "return")
        self.assertIn("never was", self.app.speech.last)
        self.s.x = 1.0
        press(self.app, "return")
        self.assertIn("You say, bleachers", self.app.speech.last)

    def test_the_bell_gets_you_from_back_there_to_class(self):
        self.period(1)
        self.put(5.0, room="bleachers")
        self.s.go_to_class()
        self.assertTrue(self.s.lesson)


class MashTest(unittest.TestCase):
    def test_mashing_keys(self):
        keys = ["left", "right", "up", "down", "return", "return", "space", "space", "backspace", "left shift", "left ctrl", "v", "l", "o", "x", "p", "a", "f", "c", "tab"]
        for seed in range(30):
            case = FluteCase()
            case.begin(seed)
            app, s, rng = case.app, case.s, random.Random(seed)
            app.combo = Band
            down = set()
            for _ in range(3000):
                if s.done or not app.stack:
                    break
                top = app.stack[-1]
                if rng.random() < 0.4:
                    k = rng.choice(keys)
                    if k in down:
                        release(app, k)
                        down.discard(k)
                    else:
                        press(app, k, char=k if len(k) == 1 else "")
                        down.add(k)
                if rng.random() < 0.02 and app.stack and app.stack[-1] is s and not s.climbing and not s.flight and not s.lesson:
                    room = rng.choice(["music", "gym", "band", "bleachers", "school", "bathroom"])
                    p = rng.choice(s.levels[room].places)
                    s.hush()
                    case.put(p.x, p.height, room)
                    s.flutes.over()
                    if rng.random() < 0.5 and room not in ("bathroom", "bleachers"):
                        s.flutes.begin(6.0)
                elif rng.random() < 0.01 and app.stack and app.stack[-1] is not s and not s.lesson and app.stack[-1] is top:
                    press(app, "escape")
                case.tick(1 / 10)
                case.assertGreaterEqual(case.day.score, 0)
                case.assertGreaterEqual(case.day.cash, 0)


if __name__ == "__main__":
    unittest.main()
