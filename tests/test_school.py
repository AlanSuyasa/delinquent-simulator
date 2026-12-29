"""A school day, without a sound card and with time run by hand."""

import random
import unittest

from test_bench import Adult, Line, Paper, Ping, Said, School as FakeEngine  # also sets up the paths
from test_science import Now

from delinquent_game import club, fight, friends, jayden, phone, stalls, street, math_class, school, talk, science, world
from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp
from delinquent_game.play import SPREAD
from delinquent_game.life import Life
from fakes import FakeSounds, FakeSpeech, brawl, press, release


class Engine(FakeEngine):
    """Also keeps what is looping, and works a vape while Backspace is down."""

    def __init__(self):
        super().__init__()
        self.looping = {}
        self.out = 0.0

    def play_made(self, sound, gain=1.0, pos=None, looping=False):
        i = super().play_made(sound, gain, pos)
        if looping:
            self.looping[i] = (sound, gain, pos)
        return i

    def sound_gain(self, i, gain):
        pass

    def move_sound(self, i, gain, pos):
        self.moved = getattr(self, "moved", {})
        self.moved[i] = (gain, pos)
        if i in self.looping:
            self.looping[i] = (self.looping[i][0], gain, pos)

    def stop(self, i):
        self.looping.pop(i, None)

    def vape_press(self, kind):
        self.phase = "pulling"

    def vape_release(self):
        if self.phase == "pulling":
            self.phase, self.out = "exhaling", 1.0
        return 0.0

    def tick(self, dt):
        if self.phase == "exhaling":
            self.out -= dt
            if self.out <= 0:
                self.phase = ""


class Puff:
    text, seconds = "puff", 3.0

    def __init__(self, vape, seconds, seed):
        pass


class SchoolCase(unittest.TestCase):
    def setUp(self):
        self.begin(3)

    def begin(self, seed):
        self.app = DelinquentApp(Engine(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.app.settings = dict(DEFAULT_SETTINGS)
        self.app.preach, self.app.classmate, self.app.grownup = Line, Said, Adult
        self.app.ping, self.app.embosser, self.app.puff = Ping, Paper, Puff
        self.engine = self.app.engine
        self.s = school.School(random.Random(seed), Now)
        self.app.push(self.s)
        self.day = self.s.day

    def no_principal(self):
        self.s.principal.calm = 1e9

    def tick(self, dt=1 / 30):
        self.engine.tick(dt)
        self.app.tick(dt)

    def run_for(self, seconds, until=None):
        for _ in range(int(seconds * 30)):
            if until and until():
                return True
            self.tick()
        return bool(until and until())

    def put(self, x, height=0.0, room="school"):
        self.s.room, self.s.level = room, self.s.levels[room]
        self.s.x, self.s.height, self.s.near = x, height, None

    def heard(self):
        return [m[1] for m in self.engine.made if m[0] == "say"]

    def period(self, n):
        """Jump to the start of a period."""
        while self.day.now < n:
            self.day.here = True  # so nothing is lost on the way
            self.day.ring()
        self.s.new_period()


class LevelsTest(unittest.TestCase):
    def test_every_door_has_a_way_back_and_everything_is_on_a_floor(self):
        levels = {n: world.load(n) for n in school.ROOMS}
        for name, level in levels.items():
            for p in level.places:
                if p.kind == "door" and p.to not in school.LESSONS:
                    self.assertTrue(any(q.to == name for q in levels[p.to].places), (name, p.name))
        for room, x, height in school.HANGOUTS + school.LUNCH_HANGOUTS + school.BULLIES + [("school", *c) for c in school.CUSTOMERS]:
            self.assertIsNotNone(levels[room].floor_at(x, height), (room, x, height))
        for left, right, height in school.BEATS:
            floor = levels["school"].floor_at(left, height)
            self.assertTrue(floor.left <= left and right <= floor.right)

    def test_the_cane_finds_doors_but_they_do_not_block_you(self):
        level = world.load("school")
        self.assertIn("door", [t.kind for t in level.sweep(62.0, 0.0, 1)])
        self.assertAlmostEqual(level.limit(62.0, 0.0, 1)[0], 81.7)


class FriendTest(SchoolCase):
    """Devin doesn't ping any more: you track him (the user, 2026-12-29)."""

    def track(self, key, label_start):
        press(self.app, key)
        menu = self.app.stack[-1]
        self.assertEqual(menu.items[-1].label, "Stop tracking")
        menu.pos = next(i for i, it in enumerate(menu.items) if it.label.lower().startswith(label_start.lower()))
        press(self.app, "return")
        self.assertIs(self.app.stack[-1], self.s)

    def test_no_ping_and_enter_says_the_percent(self):
        self.no_principal()
        self.s.friend = ("school", 14.0, 0.0)
        self.tick()
        self.assertEqual(self.engine.looping, {})
        press(self.app, "right")
        self.assertTrue(self.run_for(20, lambda: self.app.speech.last == "Devin."))
        release(self.app, "right")
        self.day.left["geekbar"] = 43.2
        press(self.app, "return")
        self.tick()
        self.assertIn("43 percent", self.heard()[-1])
        press(self.app, "r")
        self.assertIn("43 percent", self.app.speech.last)

    def test_j_tracks_him_and_w_says_where(self):
        self.no_principal()
        self.s.friend = ("school", 14.0, 0.0)
        self.put(4.0)
        self.track("j", "Devin")
        self.assertIn("Tracking Devin.", self.app.speech.said[-1] if "Tracking" in self.app.speech.said[-1] else " ".join(self.app.speech.said[-2:]))
        press(self.app, "w")
        self.assertEqual(self.app.speech.last, "Devin. 20 metres right.")
        self.s.friend = ("school", 49.0, 3.5)
        press(self.app, "w")
        self.assertIn("upstairs", self.app.speech.last)

    def test_through_a_door(self):
        self.no_principal()
        self.s.friend = ("bathroom", 6.0, 0.0)
        self.put(54.0)
        self.track("j", "Devin")
        press(self.app, "w")
        self.assertIn("In the bathroom. The way there is", self.app.speech.last)

    def test_t_tracks_a_door_and_stop_tracking(self):
        self.no_principal()
        self.put(4.0)
        self.track("t", "bathroom")
        press(self.app, "w")
        self.assertTrue(self.app.speech.last.startswith("Bathroom."), self.app.speech.last)
        press(self.app, "t")
        self.app.stack[-1].pos = len(self.app.stack[-1].items) - 1
        press(self.app, "return")
        self.assertEqual(self.app.speech.last, "Stopped tracking.")
        press(self.app, "w")
        self.assertIn("not tracking anything", self.app.speech.last)

    def test_t_is_only_this_room_named_as_you_step_on_it(self):
        """The user, 2026-12-29: like a teleport menu, no locker room from the hallway, S for science."""
        self.no_principal()
        self.put(4.0)
        press(self.app, "t")
        labels = [it.label for it in self.app.stack[-1].items]
        self.assertFalse([x for x in labels if "locker room" in x.lower() or ", in " in x], labels)
        self.assertTrue(any(x.startswith("Science room.") for x in labels), labels)
        self.assertTrue(any(x.startswith("First stairwell.") for x in labels), labels)
        self.assertTrue(any(x.startswith("Second stairwell.") for x in labels), labels)
        press(self.app, "s", char="s")
        self.assertTrue(self.app.stack[-1].items[self.app.stack[-1].pos].label.startswith("S"))
        press(self.app, "escape")

    def test_a_stairwell(self):
        self.no_principal()
        self.put(4.0)
        self.track("t", "first stairwell")
        press(self.app, "w")
        self.assertEqual(self.app.speech.last, "First stairwell. 52 metres right.")

    def test_pausing_stops_the_clock(self):
        self.s.friend = ("school", 14.0, 0.0)
        self.tick()
        press(self.app, "escape")
        t = self.day.t
        self.run_for(5)
        self.assertEqual(self.day.t, t)
        press(self.app, "escape")


class ScheduleTest(SchoolCase):
    def test_the_bells(self):
        self.no_principal()
        self.assertTrue(self.run_for(101, lambda: "20 seconds to first period, science." in self.app.speech.said))
        self.run_for(20.5)
        self.assertEqual(self.day.period.room, "science")
        self.assertIn("The late bell", self.app.speech.last)
        self.assertIsNone(self.s.friend)

    def test_being_early_starts_class_and_the_bell_puts_you_back_outside(self):
        self.put(41.0, 3.5)
        press(self.app, "return")
        self.assertIsInstance(self.app.stack[-1], science.Science)
        self.assertEqual((self.day.now, self.day.late), (1, 0))
        self.assertTrue(self.run_for(185, lambda: self.app.stack[-1] is self.s))
        self.assertEqual((self.day.now, self.day.skipped), (2, 0))
        self.assertEqual((self.s.x, self.s.height), (41.0, 3.5))
        self.assertIn("The bell. Passing period.", self.app.speech.last)
        self.assertIsNotNone(self.s.friend)

    def test_being_late_costs_points_and_skipping_costs_more(self):
        self.period(1)
        self.day.score = 200
        self.day.t = 30.0
        self.put(41.0, 3.5)
        press(self.app, "return")
        self.assertEqual((self.day.late, self.day.score), (1, 150))
        self.assertAlmostEqual(self.app.stack[-1].suspicion, 0.3)
        self.begin(3)
        self.period(1)
        self.day.score = 200
        self.no_principal()
        self.run_for(181)
        self.assertEqual((self.day.skipped, self.day.score, self.day.now), (1, 100, 2))

    def test_the_front_doors_only_open_at_the_end(self):
        self.put(0.4)
        press(self.app, "return")
        self.assertIn("Not until the last bell", self.app.speech.last)
        self.period(8)
        self.day.score = 500
        press(self.app, "return")
        self.tick()
        self.assertIsInstance(self.app.stack[-1], street.Street)
        self.assertEqual(len(self.app.stack), 1)
        self.assertIn("You walk out of the front doors. The walk home. You're carrying 500 points", self.app.speech.last)

    def test_the_third_catch_expels_you(self):
        self.day.strikes = 2
        self.day.score = 900
        self.s.vape = "geekbar"
        self.s.busted(3.0)
        self.tick()
        self.assertTrue(self.s.done)
        self.assertIn("expelled", self.app.speech.last)
        self.assertEqual(self.app.settings["best_day"], 0)


class VoicesTest(SchoolCase):
    def test_adults_and_students_have_different_makers(self):
        said = []
        play_made = self.engine.play_made
        self.engine.play_made = lambda sound, *a, **k: (said.append(type(sound)), play_made(sound, *a, **k))[1]
        self.s.talk(school.PRINCIPAL, "Hand it over.", 3.0, 0.0)
        self.s.talk(school.TVI, "Hey hon.", 3.0, 0.0)
        self.s.talk(school.FRIEND, "Bro.", 3.0, 0.0)
        self.s.hear_voices()
        self.assertEqual(said, [Adult, Adult, Said])


class PrincipalTest(SchoolCase):
    def face(self, gap=4.0):
        """He's coming towards you."""
        p = self.s.principal = school.Principal(school.BEATS[0], 20.0)
        p.way = -1
        p.wait = 1e9
        self.put(20.0 - gap)
        return p

    def test_he_takes_a_vape_he_sees_and_the_hit_does_not_count(self):
        self.face()
        press(self.app, "backspace")
        self.run_for(1)
        self.assertEqual((self.day.gone, self.day.strikes), ({"geekbar"}, 1))
        release(self.app, "backspace")
        self.run_for(3)
        self.assertEqual((self.day.score, self.day.strikes), (0, 1))

    def test_he_sees_nothing_behind_him_or_far_away_and_that_pays(self):
        self.face().way = 1
        self.s.crowd.scatter()  # they'd turn him round
        press(self.app, "backspace")
        self.run_for(1)
        release(self.app, "backspace")
        self.run_for(2)
        self.assertEqual(self.day.strikes, 0)
        self.assertAlmostEqual(self.day.score, 30, delta=3)  # three times over, for being near him

    def test_during_class_he_walks_you_there_unless_you_have_a_pass(self):
        self.period(1)
        self.face()
        self.tick()
        self.assertIsInstance(self.app.stack[-1], science.Science)
        self.begin(3)
        self.period(3)
        self.day.hall_pass = True
        self.face()
        self.run_for(1)
        self.assertIs(self.app.stack[-1], self.s)

    def test_he_walks_you_to_the_office_too(self):
        self.period(3)
        self.face()
        self.tick()
        self.assertEqual(self.s.room, "office")
        self.assertTrue(self.day.here and self.day.hall_pass)
        self.assertIn("The principal walks you to class. ", self.app.speech.last)

    def test_running_during_class_turns_him_round(self):
        self.period(1)
        p = self.face(gap=9.0)
        p.way = 1
        press(self.app, "left shift")
        press(self.app, "left")
        self.tick()
        self.assertEqual(p.way, -1)

    def test_the_bathroom_gives_two_seconds_of_warning(self):
        self.put(5.0, room="bathroom")
        self.s.check_in = 0.1
        self.run_for(0.3)
        self.assertIn(("step", "tile", "dress", 0.5), self.engine.made)
        press(self.app, "backspace")
        self.run_for(1.5)
        self.assertEqual(self.day.strikes, 0)
        self.run_for(1.5)
        self.assertEqual(self.day.strikes, 1)
        release(self.app, "backspace")
        self.run_for(6)
        self.assertEqual(self.day.strikes, 1)
        self.assertGreater(self.s.check_in, 5.0, "he'll be back")


class StallTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.put(15.0, room="bathroom")
        self.s.check_in = 1e9
        self.s.fiend = self.s.friend = None
        self.s.crowd.scatter()
        self.kid = stalls.Kid(4, 17.0, "yart", 1e9)
        self.s.stalls.kids = [self.kid]
        self.day.left.update(yart=50.0, geekbar=50.0)

    def test_one_is_always_free_and_somebody_is_always_in_another(self):
        for _ in range(50):
            self.s.stalls.fill()
            self.assertIn(len(self.s.stalls.kids), (1, 2))
            self.assertEqual(len({k.x for k in self.s.stalls.kids}), len(self.s.stalls.kids))

    def test_you_hear_them_until_the_shoes_come(self):
        self.kid.wait = 0.1
        self.run_for(40)
        self.assertGreater(self.heard().count("puff"), 1)
        self.engine.made.clear()
        self.kid.wait, self.s.check_in = 1.0, 0.5
        self.run_for(3.5)
        self.assertNotIn("puff", self.heard())

    def test_sharing_costs_you_some_and_they_owe_you(self):
        vape = self.s.current()
        press(self.app, "b")
        self.assertEqual((self.day.left[vape], self.day.score, self.kid.owes), (42.0, 40, 1))
        press(self.app, "n")
        self.assertIn("busy", self.app.speech.last)
        self.run_for(8)
        press(self.app, "n")
        self.assertIs(self.s.stalls.loan, self.kid)
        self.assertEqual(self.kid.owes, 0)

    def test_a_hit_of_theirs_counts_and_uses_none_of_yours(self):
        self.kid.owes = 1
        press(self.app, "n")
        left = dict(self.day.left)
        press(self.app, "backspace")
        self.assertEqual(self.s.vape, "yart")
        self.run_for(2)
        release(self.app, "backspace")
        self.run_for(3)
        self.assertEqual(self.day.left, left)
        self.assertGreater(self.day.score, 30)
        self.assertIsNone(self.s.stalls.loan)
        self.assertFalse(self.kid.mad)

    def test_a_blinker_on_theirs_and_they_never_lend_again(self):
        self.kid.owes = 1
        press(self.app, "n")
        press(self.app, "backspace")
        self.run_for(6.5)
        release(self.app, "backspace")
        self.run_for(6)
        self.assertTrue(self.kid.mad)
        press(self.app, "n")
        self.assertIsNone(self.s.stalls.loan)

    def test_caught_with_theirs_you_keep_yours(self):
        self.kid.owes = 1
        press(self.app, "n")
        press(self.app, "backspace")
        self.run_for(1)
        self.s.busted(1.5)
        self.assertEqual((self.day.strikes, self.day.gone, self.s.stalls.kids), (1, set(), []))
        self.assertIn("wasn't even yours", self.app.speech.last)

    def test_in_a_stall_he_cannot_see_you_but_he_hears_a_blinker(self):
        self.period(1)
        self.s.stalls.kids = []
        press(self.app, "return")
        self.assertEqual(self.s.stalls.mine, 15.0)
        self.s.principal.calm, self.s.check_in = 0.0, 0.1
        press(self.app, "backspace")
        self.run_for(5)
        self.assertEqual((self.day.strikes, self.s.lesson, self.s.inside > 0), (0, None, True))
        self.s.inside = 9.0
        self.run_for(2)
        self.assertEqual(self.day.strikes, 1)

    def test_he_finds_whoever_is_louder(self):
        self.kid.busy = 9.0
        self.s.principal.calm, self.s.check_in = 0.0, 0.1
        press(self.app, "backspace")
        self.run_for(4)
        self.assertEqual((self.day.strikes, self.s.stalls.kids), (0, []))

    def test_taken_stalls_and_walking_off(self):
        self.put(17.0, room="bathroom")
        press(self.app, "return")
        self.tick()
        self.assertIsNone(self.s.stalls.mine)
        self.assertIn(self.heard()[-1], talk.STALL_TAKEN)
        self.kid.owes = 1
        press(self.app, "n")
        press(self.app, "left")
        self.run_for(4)
        release(self.app, "left")
        self.assertIsNone(self.s.stalls.loan)

    def test_leaving_unlocks_everything(self):
        press(self.app, "return")
        self.s.go_through("school")
        self.assertIsNone(self.s.stalls.mine)
        press(self.app, "b")
        self.assertIn("Nobody here", self.app.speech.last)

    def test_b_feeds_the_fiend(self):
        self.put(3.0, room="bathroom")
        self.s.fiend = [3.0, 9.0]
        press(self.app, "b")
        self.assertIsNone(self.s.fiend)
        self.assertEqual(self.day.left["yart"], 32.0)


class OfficeTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.put(77.0)
        press(self.app, "return")
        self.assertEqual(self.s.room, "office")

    def use(self, x):
        self.s.x = x
        press(self.app, "return")

    def choose(self, letter):
        press(self.app, letter, char=letter)
        press(self.app, "return")

    def test_sixty_presses_on_her_computer_are_one_line(self):
        self.s.tickets = []
        self.run_for(4)
        before = self.heard().count("It's working. Don't breathe on it baby.")
        for _ in range(60):
            self.s.use_computer()
            self.tick()
        self.run_for(6)
        self.assertEqual(self.heard().count("It's working. Don't breathe on it baby.") - before, 1)

    def test_no_deal_without_the_embosser(self):
        self.use(5.4)
        self.tick()
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("Start the embosser", self.heard()[-1])

    def test_buying_a_geek_bar_out_of_volume_23(self):
        self.day.gone.add("geekbar")
        self.day.left["geekbar"] = 5.0
        self.use(3.2)
        self.assertIn("embosser", self.heard())
        self.use(5.4)
        menu = self.app.stack[-1]
        self.assertIsInstance(menu, school.Live)
        menu.pos = 1
        press(self.app, "return")
        self.assertEqual((self.day.cash, self.day.volume_23), (0, ["geekbar"]))
        self.assertFalse(self.day.works("geekbar"), "not in your hand yet")
        press(self.app, "escape")
        self.use(7.8)
        self.assertTrue(self.day.works("geekbar"))
        self.assertEqual(self.day.left["geekbar"], 100.0)

    def test_a_delivery(self):
        self.use(3.2)
        self.use(5.4)
        press(self.app, "return")  # Take a delivery
        press(self.app, "escape")
        self.use(7.8)
        self.assertTrue(self.day.package)
        self.use(1.0)
        self.assertEqual(self.s.room, "school")
        self.engine.made.clear()
        self.run_for(1.5)
        self.assertGreaterEqual(self.engine.made.count(("tap", "locker", 0.4)), 2, "he's knocking")
        self.s.friend = None
        self.s.x, self.s.height = self.s.customer
        press(self.app, "return")
        self.assertEqual((self.day.delivered, self.day.package), (1, False))
        self.assertTrue(100 + 250 <= self.day.score <= 100 + 350)

    def test_the_deal_ends_with_the_page_and_the_clock_runs_through_it(self):
        self.use(3.2)
        self.use(5.4)
        t = self.day.t
        self.run_for(26)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("The embosser stops, and so does she.", self.app.speech.said)
        self.assertGreater(self.day.t, t + 25)

    def test_being_there_at_the_bell_counts_as_second_period(self):
        self.period(2)
        self.day.t = self.day.period.seconds - 0.05
        self.run_for(0.2)
        self.assertEqual((self.day.now, self.day.here, self.day.late, self.day.hall_pass), (3, True, 0, True))
        self.assertIn("hall pass", self.app.speech.last)


class VapeTest(SchoolCase):
    def test_it_runs_down_and_dies(self):
        self.no_principal()
        self.day.left["geekbar"] = 1.7
        press(self.app, "backspace")
        self.run_for(1.2)
        self.assertIn("It died.", self.app.speech.said)
        self.run_for(2)
        release(self.app, "backspace")
        press(self.app, "backspace")
        self.assertIn("It's dead", self.app.speech.last)

    def test_it_runs_down_in_class_too_and_the_points_are_the_days(self):
        self.put(41.0, 3.5)
        press(self.app, "return")
        lesson = self.app.stack[-1]
        self.assertTrue(self.run_for(60, lambda: (lesson.fire() or 0) > 0.6))
        before = self.day.left["geekbar"]
        press(self.app, "backspace")
        self.run_for(0.6)
        release(self.app, "backspace")
        self.run_for(1.5)
        self.assertLess(self.day.left["geekbar"], before)
        self.assertGreater(self.day.score, 0)

    def test_losing_both_in_class_gets_you_a_pass_to_the_tvi(self):
        self.put(41.0, 3.5)
        press(self.app, "return")
        self.app.stack[-1].catch()
        self.run_for(1)
        self.app.stack[-1].catch()
        self.assertTrue(self.run_for(30, lambda: self.app.stack[-1] is self.s))
        self.assertEqual((self.day.strikes, self.day.hall_pass, self.s.done), (2, True, False))


class EmptyHandedTest(SchoolCase):
    def test_turning_up_with_nothing_is_not_getting_caught(self):
        for n, x in ((1, 41.0), (5, 51.0)):
            self.begin(3)
            self.day.gone.update(("geekbar", "yart"))
            self.period(n)
            self.put(x, 3.5)
            press(self.app, "return")
            lesson = self.app.stack[-1]
            self.assertIn("You don't have any vapes.", self.app.speech.last)
            press(self.app, "v")
            self.assertEqual(self.app.speech.last, "They took them all.")
            saved = dict(self.day.left)
            self.day.left.clear()
            press(self.app, "v")
            self.assertEqual(self.app.speech.last, "You don't have any vapes.", "not that he took them (the user, 2026-12-29)")
            self.day.left.update(saved)
            press(self.app, "backspace")
            release(self.app, "backspace")
            self.run_for(100)
            self.assertIs(self.app.stack[-1], lesson)
            self.assertFalse(self.day.hall_pass)
            self.assertTrue(self.run_for(90, lambda: self.app.stack[-1] is self.s))
            self.assertIn("The bell.", self.app.speech.last)


class NotPayingAttentionTest(SchoolCase):
    def sit(self, n=1, x=41.0):
        self.period(n)
        self.put(x, 3.5)
        press(self.app, "return")
        self.l = self.app.stack[-1]
        self.assertTrue(self.run_for(60, lambda: self.l.state == ("reading" if n == 1 else "writing")))

    def choose(self, start):
        menu = self.app.stack[-1]
        menu.pos = next(i for i, it in enumerate(menu.items) if it.text().startswith(start))
        press(self.app, "return")

    def test_whispering_to_devin_while_class_goes_on(self):
        self.sit()
        self.day.left["geekbar"] = 43.0
        press(self.app, "t")
        left = self.l.left
        self.choose("What percent")
        self.run_for(1)
        self.assertLess(self.l.left, left - 0.9)
        self.assertTrue(any("43 percent" in x for x in self.heard()))
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.l)
        self.assertEqual((self.l.desk, self.l.state), ("", "reading"), "he never stopped")

    def test_a_text_and_the_answer_buzzes(self):
        self.sit()
        press(self.app, "p")
        self.choose("Devin")
        self.choose("Send a text")
        self.choose("You good?")
        for _ in range(3):
            press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.l)
        self.run_for(5)
        self.assertIn(("fx", "phone"), [m[:2] for m in self.engine.made])
        self.assertEqual(self.day.strikes, 0)

    def test_being_seen_with_your_phone_costs_you_the_phone_and_not_a_vape(self):
        self.sit()
        self.day.score = 100
        press(self.app, "p")
        self.l.speaking, self.l.lines = None, []
        self.l.go("staring", 30.0)
        self.assertTrue(self.run_for(12, lambda: self.l.phone_gone))
        self.assertIs(self.app.stack[-1], self.l)
        self.assertEqual((self.day.strikes, self.day.gone, self.day.score), (0, set(), 75))
        self.assertTrue(self.run_for(20, lambda: self.l.state == "reading"))
        press(self.app, "p")
        self.assertIs(self.app.stack[-1], self.l)
        self.assertIn("have your phone", self.app.speech.last)

    def tip(self, place="in the gym"):
        press(self.app, "p")
        self.choose("Tyler")
        self.choose("Send a text")
        self.choose(f"The vapes are {place}")
        while self.app.stack[-1] not in (self.s, getattr(self, "l", None)):
            press(self.app, "escape")

    def test_tyler_runs_off_and_you_walk_out_of_class(self):
        self.sit()
        self.tip()
        self.assertGreater(self.day.goose, 50)
        self.run_for(5)
        self.assertGreater(len([m for m in self.engine.made if m[:3] == ("step", "tile", "dress")]), 10, "past the door")
        press(self.app, "escape")
        self.choose("Walk out")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("in the gym", self.app.speech.last)
        self.s.principal.x, self.s.principal.height = self.s.x + 1, self.s.height
        self.run_for(self.day.goose - 2)
        self.assertIsNone(self.s.lesson, "nobody walks you back")
        self.assertEqual(self.s.principal.room, "away")
        self.run_for(3)
        self.assertEqual(self.s.principal.room, "school")
        self.assertIn("badminton", self.app.speech.last)

    def test_he_only_looks_in_each_place_once_and_one_at_a_time(self):
        self.tip()
        left = self.day.goose
        self.tip("on the roof")
        self.assertLessEqual(self.day.goose, left)
        self.assertNotIn("on the roof", self.day.searched)
        self.run_for(62)
        self.tip()
        self.assertEqual(self.day.goose, 0)
        self.tip("on the roof")
        self.assertGreater(self.day.goose, 70)

    def test_he_leaves_the_bathroom_and_stays_gone_over_the_bell(self):
        self.put(6.0, 0.0, "bathroom")
        self.s.fiend, self.s.inside = None, 3.0
        self.s.principal.calm = 99.0
        self.tip("in the boiler room")
        self.s.check_in = 0.5
        self.run_for(10)
        self.assertLessEqual(self.s.inside, 0)
        self.period(1)
        self.assertEqual(self.s.principal.room, "away")
        self.run_for(10)
        self.assertIsNone(self.s.lesson)

    def test_nobody_breaks_up_a_fight_while_he_is_gone(self):
        self.period(4)
        self.no_principal()
        self.tip("on the roof")
        self.s.fight()
        f = self.app.stack[-1]
        f.seconds, f.wait = 44.0, 99.0
        self.run_for(5)
        self.assertIs(self.app.stack[-1], f)

    def test_facetime_in_class_is_a_bad_idea(self):
        self.sit(5, 51.0)
        press(self.app, "p")
        self.choose("Mom")
        self.choose("FaceTime")
        self.assertIsInstance(self.app.stack[-1], phone.Call)
        self.assertTrue(self.run_for(20, lambda: self.l.suspicion > 0.1))

    def test_sleeping_to_the_bell(self):
        self.sit()
        self.l.rng.random = lambda: 0.99
        self.app.high = 1.0
        press(self.app, "z")
        self.assertTrue(self.run_for(25, lambda: self.app.stack[-1] is self.s))
        self.assertIn("The bell wakes you up", self.app.speech.last)
        self.assertEqual(self.day.period.name, "Passing period")
        self.assertLess(self.app.high, 0.5)
        self.assertIn(("fx", "snore"), [m[:2] for m in self.engine.made])

    def test_waking_up_and_being_woken(self):
        self.sit()
        self.l.rng.random = lambda: 0.99
        press(self.app, "z")
        self.run_for(2)
        press(self.app, "v")
        self.assertFalse(self.l.asleep)
        self.assertTrue(self.run_for(30, lambda: self.l.state == "reading"))
        press(self.app, "z")
        self.l.rng.random = lambda: 0.0
        self.run_for(1.5)
        self.assertFalse(self.l.asleep)
        self.assertIn("snoring", " ".join(self.app.speech.said))

    def test_being_told_off_with_nothing_to_take(self):
        self.day.gone.update(("geekbar", "yart"))
        self.sit()
        self.l.catch()
        self.run_for(20)
        self.assertEqual((self.day.strikes, self.app.stack[-1]), (0, self.l))


class FiendTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.friend = None
        self.put(3.0, room="bathroom")
        self.s.check_in = 1e9
        self.s.fiend = [3.0, 0.1]
        self.day.left["yart"] = 50.0

    def test_they_want_the_yart(self):
        self.run_for(0.5)
        self.assertTrue(any(x in talk.FIENDS for x in self.heard()))
        press(self.app, "return")
        press(self.app, "return")
        self.assertEqual((self.day.left["yart"], self.day.score, self.s.fiend), (32.0, self.day.score, None))
        self.assertTrue(40 + 80 <= self.day.score <= 40 + 160)

    def test_x_fights_the_fiend_again(self):
        """The user, 2026-12-29: X stopped fighting anybody but fight club."""
        press(self.app, "return")
        press(self.app, "down")
        press(self.app, "return")
        self.assertIsNotNone(self.s.fiend)
        press(self.app, "x")
        self.assertIsInstance(self.app.stack[-1], fight.Fight)
        self.assertIsNone(self.s.fiend)

    def test_x_with_nobody_says_where_fight_club_is(self):
        self.s.fiend = None
        self.s.x = 9.0
        press(self.app, "x")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertIn("locker room", self.app.speech.last)


class CrowdTest(SchoolCase):
    def test_the_hallway_is_full_between_classes_and_empty_during_them(self):
        self.no_principal()
        self.s.friend = None
        self.engine.made.clear()
        self.run_for(20)
        self.assertGreater(self.engine.made.count(("tap", "locker", 0.9)), 1)
        self.assertGreater(len([m for m in self.engine.made if m[:3] == ("step", "tile", "sneakers")]), 20)
        self.assertGreater(len([x for x in self.heard() if x in talk.EVERYTHING]), 2, "they talk")
        self.period(1)
        self.no_principal()
        self.engine.made.clear()
        self.run_for(10)
        kids = [m for m in self.engine.made if m[0] in ("step", "tap", "say") and "dress" not in m]
        self.assertEqual(kids, [], "only the principal is out here")

    def test_they_take_turns(self):
        self.s.friend = None
        self.run_for(30)
        said = [x for x in self.heard() if x in talk.EVERYTHING]
        chat = next(c for c in talk.CHATS if c[0] == said[0])
        self.assertEqual(said[: len(chat)], chat)

    def test_nobody_starts_a_chat_with_a_line_in_it_from_the_last_30_seconds(self):
        self.s.friend = None
        ended, chats, fresh = {}, [], self.app.fresh

        def watch(options, lines=lambda chat: chat):
            found = fresh(options, lines)
            for chat in found if options is talk.CHATS else []:
                for text in chat:
                    self.assertGreaterEqual(self.app.clock - ended.get(text, -30.0), 30.0, text)
            chats.append(len(found))
            return found

        spoke = self.app.spoke
        self.app.fresh = watch
        self.app.spoke = lambda text: (ended.__setitem__(text, self.app.clock), spoke(text))
        self.run_for(60)
        self.assertGreater(len(chats), 5)
        self.assertLess(min(chats), len(talk.CHATS), "some are used up for now")

    def test_when_every_line_is_used_you_get_the_oldest(self):
        for text in talk.BYE:
            self.app.clock += 1.0
            self.app.spoke(text)
        self.assertEqual(self.app.fresh(talk.BYE, lambda t: [t]), [])
        self.assertEqual(self.s.fresh(talk.BYE), talk.BYE[0])
        self.app.clock += 29.0
        self.assertEqual(self.app.fresh(talk.BYE, lambda t: [t]), talk.BYE[:1])

    def test_the_background_never_says_what_the_kids_near_you_say(self):
        self.assertEqual(len(set(talk.BACKGROUND)), len(talk.BACKGROUND))
        self.assertEqual(set(talk.BACKGROUND) & set(talk.EVERYTHING), set())
        self.assertEqual(set(talk.BACKGROUND) & {t for chat in talk.HANG for t in chat}, set())

    def test_the_babble_fades_in_and_goes_when_the_hallway_empties(self):
        self.begin(3)
        self.app.babble_sound = Ping(1.0)
        gains = []
        self.engine.sound_gain = lambda i, gain: gains.append(gain)
        self.no_principal()
        self.s.friend = None
        self.run_for(3)
        self.assertEqual(len(self.engine.looping), 1)
        self.assertAlmostEqual(max(gains), 0.32 * self.app.settings["kids"], delta=0.02)
        self.period(1)
        self.no_principal()
        self.run_for(3)
        self.assertEqual(self.engine.looping, {})

    def bump(self):
        self.no_principal()
        c = self.s.crowd
        c.walkers = []
        c.groups = [("school", 5.0, 0.0, 2, 3)]
        c.clumsy = 0.0
        self.put(4.0)
        c.rng = random.Random(1)
        c.rng.random = lambda: 0.0
        c.stepped(1)

    def test_your_cane_hits_somebody_and_they_lose_it(self):
        self.bump()
        self.tick()
        self.assertTrue(any(x in talk.OH_MY_GOD for x in self.heard()))
        self.assertEqual(self.s.crowd.helper[0], 2)
        press(self.app, "right")
        self.run_for(8)
        release(self.app, "right")
        self.assertTrue(any(x in talk.HELPING for x in self.heard()), "they come along")
        self.run_for(12)
        self.assertIsNone(self.s.crowd.helper)
        self.assertTrue(any(x in talk.BYE for x in self.heard()))

    def test_x_fights_whoever_is_helping(self):
        self.bump()
        self.tick()
        press(self.app, "x")
        self.assertIsInstance(self.app.stack[-1], fight.Fight)
        self.assertIsNone(self.s.crowd.helper)

    def test_helping_cuts_off_their_chat(self):
        """The user, 2026-12-29: the kids talking in the hallway stop when they start helping."""
        self.no_principal()
        c = self.s.crowd
        c.walkers = []
        c.groups = [("school", 5.0, 0.0, 2, 3)]
        self.put(4.0)
        self.assertTrue(self.run_for(20, lambda: c.chat_playing is not None))
        playing, over = c.chat_playing[:2]
        stopped = []
        self.engine.stop = lambda i: stopped.append(i)
        c.clumsy = 0.0
        c.rng = random.Random(1)
        c.rng.random = lambda: 0.0
        c.stepped(1)
        self.assertEqual((c.chat, c.chat_playing), ([], None))
        if c.chat_clock < over:
            self.assertIn(playing, stopped)
        before = len(self.heard())
        self.run_for(5)
        self.assertFalse([x for x in self.heard()[before:] if x in talk.EVERYTHING], "no chat while they help")

    def test_their_talk_stays_in_the_hallway(self):
        """The user, 2026-12-29: going into the TVI's office the hallway's talk came in with you."""
        self.no_principal()
        self.put(4.0)
        self.app.set_setting("jayden", 2)
        self.s.say_kid("This is a long thing I'm saying in the hallway to nobody.", 3, 6.0)
        self.s.jay("And this is me saying something on my way in.")
        self.assertTrue(self.run_for(2, lambda: len(self.s.voices_playing) == 2))
        kid = next(v[0] for v in self.s.voices_playing if v[2] is None)
        stopped = []
        self.engine.stop = lambda i: stopped.append(i)
        self.s.go_through("office")
        self.assertIn(kid, stopped)
        self.assertNotIn(self.s.jay_voice[0], stopped)

    def test_a_folded_cane_hits_nobody(self):
        self.s.folded = True
        self.bump()
        self.assertIsNone(self.s.crowd.helper)

    def test_nobody_walks_you_to_class_while_you_are_being_helped(self):
        self.bump()
        self.period(1)
        p = self.s.principal = school.Principal(school.BEATS[0], 9.0)
        p.way, p.wait = -1, 1e9
        self.run_for(1)
        self.assertIs(self.app.stack[-1], self.s)
        self.s.crowd.helper = None
        self.tick()
        self.assertIsInstance(self.app.stack[-1], science.Science)


class LunchTest(SchoolCase):
    def test_the_lunch_lady_is_an_adult(self):
        said = []
        play_made = self.engine.play_made
        self.engine.play_made = lambda sound, *a, **k: (said.append((type(sound), sound.text)), play_made(sound, *a, **k))[1]
        self.use(6.0)
        self.run_for(0.2)
        self.assertIn((Adult, "Pizza, or the other thing?"), said)

    def setUp(self):
        super().setUp()
        self.period(4)
        self.no_principal()
        self.s.bully = self.s.friend = None
        self.put(21.0)
        press(self.app, "return")

    def use(self, x):
        self.s.x = x
        press(self.app, "return")

    def test_the_cafeteria_is_only_open_at_lunch(self):
        self.assertEqual(self.s.room, "cafeteria")
        self.begin(3)
        self.put(21.0)
        press(self.app, "return")
        self.assertEqual(self.s.room, "school")
        self.assertIn("locked", self.app.speech.last)

    def test_get_food_sit_down_and_eat_it(self):
        self.use(6.0)
        press(self.app, "return")
        self.assertEqual(self.s.tray, "the pizza")
        self.assertIn("don't run", self.app.speech.last)
        self.use(13.0)
        self.app.high = 0.5
        self.run_for(10)
        self.assertEqual((self.day.score, self.s.tray), (150, None))
        self.assertGreater(len([m for m in self.engine.made if m[0] == "munch"]), 3)
        self.assertLess(self.app.high, 0.25, "food brings you down")
        self.use(6.0)
        self.assertIs(self.app.stack[-1], self.s)

    def test_running_with_a_tray(self):
        self.use(6.0)
        press(self.app, "return")
        press(self.app, "left shift")
        press(self.app, "right")
        self.run_for(4)
        self.assertIsNone(self.s.tray)
        self.assertIn("crash", [m[0] for m in self.engine.made])
        self.assertEqual(self.heard().count("Ohhh!"), 5)

    def test_moving_gets_you_up(self):
        self.use(13.0)
        self.assertTrue(self.s.sitting)
        press(self.app, "left")
        self.run_for(0.3)
        self.assertFalse(self.s.sitting)


class FightTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.period(4)
        self.no_principal()
        self.s.friend = None
        self.s.crowd.scatter()
        self.s.bully = ("school", 36.0, 0.0)
        self.put(36.0)

    def start(self):
        press(self.app, "return")
        self.fight = self.app.stack[-1]
        self.assertIsInstance(self.fight, fight.Fight)

    def play(self, good):
        """Fight until it's over."""
        brawl(self, self.fight, good)

    def test_you_are_never_made_to(self):
        self.run_for(20)
        self.assertTrue(any(x in talk.HECKLES for x in self.heard()))
        self.assertIs(self.app.stack[-1], self.s)

    def test_guarding_and_hitting_back_wins(self):
        self.start()
        self.play(True)
        self.assertEqual((self.day.fights, self.fight.taken), (1, 0))
        self.assertGreaterEqual(self.day.score, 150)
        self.assertGreater(self.day.cash, 20)
        self.assertTrue(any("You win" in x for x in self.app.speech.said[-4:]))
        self.assertIsNone(self.s.bully)
        self.assertFalse(self.s.fighting)

    def test_doing_nothing_loses(self):
        self.day.score = 300
        self.start()
        self.play(False)
        self.assertEqual((self.day.fights, self.day.score), (0, 200), "a hundred off what's on you")
        self.assertIn("on the floor", self.app.speech.last)

    def test_they_come_to_you_and_you_can_get_out_of_reach(self):
        self.start()
        f = self.fight
        self.assertGreater(f.away(), fight.THEIR_REACH)
        self.assertTrue(self.run_for(5, lambda: f.state == "winding"))
        way = "left" if f.toward() > 0 else "right"
        press(self.app, way)
        self.run_for(0.4)
        release(self.app, way)
        self.run_for(f.warning())
        self.assertEqual(f.taken, 0, "the punch missed")

    def test_a_swing_at_nothing_and_the_fists(self):
        self.start()
        f = self.fight
        f.x = self.s.x + 1.2 * f.toward()
        f.state, f.wait = "resting", 99.0
        press(self.app, "left ctrl")
        self.assertEqual(f.given, 1, "the cane reaches")
        f.ready = 0.0
        press(self.app, "w")
        self.assertEqual(f.weapon, "fists")
        press(self.app, "left ctrl")
        self.assertEqual(f.given, 1, "your fists don't, from there")

    def test_three_in_a_row_is_a_combo(self):
        self.start()
        f = self.fight
        f.needed = 20
        f.rng.random = lambda: 0.99  # they don't cover up
        score = self.day.score
        for _ in range(3):
            f.x = self.s.x + 0.5 * f.toward()
            f.state, f.wait, f.ready = "resting", 99.0, 0.0
            press(self.app, "left ctrl")
            self.run_for(0.2)
        self.assertEqual(self.day.score, score + fight.COMBO_POINTS)
        self.assertGreater(f.away(), 1.5)

    def test_no_gun_at_school(self):
        self.s.life.gun, self.s.life.rounds = True, 6
        self.start()
        self.assertEqual(self.fight.weapons(), ["cane", "fists"])

    def test_the_noise_brings_the_principal(self):
        self.start()
        self.day.score = 300
        self.fight.seconds = fight.BUSTED - 0.1
        self.run_for(0.5)
        self.assertEqual(self.day.score, 200)
        self.assertIs(self.app.stack[-1], self.s)

    def test_backing_down_and_the_clock_running_out(self):
        self.start()
        t = self.day.t
        self.run_for(2)
        self.assertGreater(self.day.t, t + 1.9)
        press(self.app, "escape")
        self.assertIn("back down", self.app.speech.last)


class MathTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.period(4)
        self.put(51.0, 3.5)
        press(self.app, "return")
        self.m = self.app.stack[-1]
        self.assertIsInstance(self.m, math_class.Math)

    def asked(self):
        self.assertTrue(self.run_for(60, lambda: self.m.state == "asking"))

    def test_she_reads_every_character(self):
        self.assertEqual(math_class.spoken("x \\geq 7"), "ex back slash gee ee cue 7.")
        self.assertEqual(math_class.pieces("\\frac{4}{2}"), ["backslash f r a c", "open brace", "4", "close brace", "open brace", "2", "close brace"])

    def test_problems_have_one_right_answer(self):
        rng = random.Random(1)
        for _ in range(500):
            p = math_class.Problem(rng)
            self.assertEqual((len(set(p.options)), p.options.count(p.answer)), (3, 1))
            self.assertNotIn("{", p.answer)

    def test_you_tell_the_class_what_it_means(self):
        self.asked()
        self.assertIn("chalk", [m[0] for m in self.engine.made])
        p = self.m.problem
        self.assertIn(math_class.spoken(p.raw), self.heard())
        self.assertIn(p.options[0], self.app.speech.last)
        for _ in range(p.options.index(p.answer)):
            press(self.app, "down")
        self.assertIn(p.answer, self.app.speech.last)
        press(self.app, "return")
        self.assertEqual(self.day.score, 25)
        if p.check:
            self.assertIn("True or false", self.app.speech.last)
            press(self.app, "1" if p.check[1] else "2")
            self.assertEqual(self.day.score, 35)
        self.run_for(1.6)
        self.assertEqual(self.heard().count("Ohhh."), 8)

    def test_there_are_only_five_and_then_it_is_yours(self):
        self.day.t, self.day.period.seconds = 0.0, 600
        asked = 0
        for _ in range(math_class.PROBLEMS):
            self.asked()
            asked += 1
            self.m.go("settling", 0.1)
            self.run_for(0.5)
        self.assertTrue(self.run_for(5, lambda: self.m.state == "grading"))
        self.assertTrue(any("last problem" in x for x in self.app.speech.said))
        seen = set()
        for _ in range(30 * 60):
            self.tick()
            seen.add(self.m.state)
        self.assertLessEqual(seen, {"announcing", "grading", "staring", "page"})
        self.assertIn("grading", seen)

    def test_a_wrong_answer_makes_her_watch_you(self):
        self.asked()
        p = self.m.problem
        press(self.app, str(1 + next(i for i, o in enumerate(p.options) if o != p.answer)))
        self.assertGreater(self.m.suspicion, 0.1)
        self.assertIn(f"It was {p.answer}.", self.app.speech.last)
        self.assertEqual(self.m.state, "settling")

    def test_not_with_a_mouthful_and_she_can_see_you(self):
        self.asked()
        self.run_for(0.7)
        press(self.app, "backspace")
        self.tick()
        press(self.app, "return")
        self.assertIn("mouthful", self.app.speech.last)
        self.run_for(1)
        self.assertGreater(self.m.suspicion, 0.3)

    def test_the_chalk_covers_a_quick_hit(self):
        self.assertTrue(self.run_for(30, lambda: self.m.state == "writing"))
        press(self.app, "backspace")
        self.run_for(1.5)
        release(self.app, "backspace")
        self.run_for(1.5)
        self.assertEqual(self.m.suspicion, 0.0)
        self.assertGreater(self.day.score, 0)

    def test_she_catches_you_too(self):
        self.m.catch()
        self.assertIn("She takes the Geek Bar", self.app.speech.last)
        self.assertEqual(self.day.strikes, 1)
        self.assertTrue(self.run_for(20, lambda: self.m.state == "writing"))


class ClubTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.period(6)
        self.no_principal()
        self.put(34.0, 3.5)
        press(self.app, "return")  # early, so the bell rings as you come in
        self.no_principal()
        self.c = self.s.club
        self.assertEqual(self.s.room, "club")
        self.run_for(club.LESSON + 0.1)
        self.c.visit = 1e9

    def at(self, x):
        self.s.x, self.s.near = x, None
        press(self.app, "return")

    def choose(self, k):
        self.app.stack[-1].pos = k
        press(self.app, "return")

    def test_getting_there_counts_and_it_is_locked_otherwise(self):
        self.assertTrue(self.day.here and self.day.hall_pass)
        self.assertEqual(self.day.late, 0)
        self.begin(3)
        self.put(34.0, 3.5)
        press(self.app, "return")
        self.assertIn("locked", self.app.speech.last)

    def test_it_is_braille_club_until_the_door_shuts(self):
        self.assertEqual(self.heard().count("A. Dot one."), 5)
        self.run_for(3)
        self.assertTrue(any(x in talk.SHUT for x in self.heard()))
        self.begin(3)
        self.period(7)
        self.s.go_to_class()
        self.at(7.0)
        self.assertIn("doing braille", self.app.speech.last)
        self.assertIs(self.app.stack[-1], self.s)

    def test_they_talk_to_each_other_one_at_a_time(self):
        self.engine.made.clear()
        self.run_for(60)
        lines = [text for chat in talk.CLUB for _, text in chat]
        self.assertGreater(sum(x in lines for x in self.heard()), 6)

    def test_the_agenda_and_your_cut(self):
        items = len(self.c.agenda)
        self.assertTrue(club.ITEMS[0] <= items <= club.ITEMS[1])
        for k in range(items):
            n = self.c.agenda[0]
            self.at(7.0)
            self.choose(k % 3)
            self.run_for(8)
            for _, text in talk.AGENDA[n][3][k % 3][1]:
                self.assertIn(text, self.heard())
        self.assertIn("whole agenda", " ".join(self.app.speech.said))
        self.assertEqual((self.day.score, self.day.jobs), (items * (club.POINTS + club.CUT), items * club.JOBS))
        self.at(7.0)
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.c.over(), "Braille club is over.", "only paid once")

    def test_arguing_settles_nothing(self):
        self.before = len(self.c.agenda)
        self.at(7.0)
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual((len(self.c.agenda), self.day.score), (self.before, 0))

    def test_the_bell_pays_for_what_you_settled(self):
        self.at(7.0)
        self.choose(0)
        self.day.t = self.day.period.seconds - 0.1
        self.run_for(1)
        self.assertEqual(self.day.score, club.POINTS + club.CUT)
        self.assertTrue(any("Braille club is over" in x and "front doors" in x for x in self.app.speech.said))
        self.at(11.0)
        self.assertIn("packing up", self.app.speech.last)

    def test_old_business(self):
        for n, item in enumerate(talk.AGENDA):
            for k, option in enumerate(item[3]):
                self.assertEqual(club.old_business(Life(plan=[n, k])), option[2])
        for bad in ([], [99, 0], [0, 9], ["a", 1], [0]):
            self.assertIsNone(club.old_business(Life(plan=bad)))
        self.begin(3)
        self.s.life.plan = [0, 1]
        self.period(7)
        self.s.go_to_class()
        self.run_for(14)
        self.assertIn(f"Old business. {talk.AGENDA[0][3][1][2]}", self.heard())
        self.assertEqual(self.s.life.plan, [])

    def test_everybody_in_the_script_has_a_seat(self):
        lines = [line for chat in talk.CLUB for line in chat] + talk.CLUB_HITS + [(who, says) for _, who, says in talk.PLACES]
        for who, says, _, options in talk.AGENDA:
            lines += [(who, says)] + [reply for o in options for reply in o[1]]
        self.assertLessEqual({who for who, _ in lines}, set(club.SEATS))

    def test_the_map(self):
        self.at(11.0)
        self.choose(0)
        self.choose(3)
        self.assertEqual((self.c.where, self.day.score), ({"The paprika": "in the principal's office"}, club.MOVED))
        self.run_for(2)
        self.assertIn(talk.PLACES[3][2], self.heard())
        self.at(11.0)
        self.assertIn("The paprika, in the principal's office", self.app.stack[-1].items[0].text())
        self.choose(0)
        self.choose(1)
        self.assertEqual(self.day.score, club.MOVED, "once each")

    def test_the_brownies(self):
        self.app.high = 0.5
        self.at(14.5)
        self.choose(2)
        self.assertIn("So does the other one", self.app.speech.last)
        self.choose(1 - self.c.special)
        self.assertLess(self.app.high, 0.25)
        self.at(14.5)
        self.choose(0)
        self.run_for(4)
        self.assertGreater(self.app.high, 0.5)
        self.at(14.5)
        self.assertIn("empty", self.app.speech.last)

    def test_devin_loses_count(self):
        for _ in range(club.COUNTS + 2):
            self.at(18.0)
            self.run_for(2.5)
        self.assertEqual(self.day.score, 10 * club.COUNTS)
        self.assertIn(self.c.counts[-1][1], self.heard())

    def test_the_principal_is_delighted_whatever_you_do(self):
        self.c.queue, self.c.visit = [], 0.0
        self.run_for(1)
        self.assertGreater(self.c.steps, 0)
        self.at(7.0)
        self.assertIn("doing braille", self.app.speech.last)
        press(self.app, "backspace")
        self.assertTrue(self.run_for(6, lambda: self.c.inside > 0))
        self.run_for(club.STAYS + 0.5)
        release(self.app, "backspace")
        self.assertEqual((self.day.strikes, self.day.gone, self.day.score), (0, set(), club.MIST))
        self.assertEqual(self.heard().count(talk.RECITE), 5)
        self.assertTrue(any(x in talk.MIST for x in self.heard()))
        self.assertEqual(self.c.inside > 0, False)

    def test_going_out_and_coming_back(self):
        self.at(1.0)
        self.assertEqual(self.s.room, "school")
        self.run_for(1)
        press(self.app, "return")
        self.assertEqual(self.s.room, "club")
        self.assertIn("still at it", self.app.speech.last)
        self.assertEqual(self.day.late, 0)


class SwimTest(SchoolCase):
    def test_the_yart_comes_on_and_wears_off_and_the_geek_bar_does_nothing(self):
        self.no_principal()
        self.app.toke("geekbar", 5)
        self.run_for(1)
        self.assertEqual(self.app.high, 0.0)
        self.app.toke("yart", 2)
        self.run_for(3)
        self.assertAlmostEqual(self.engine.swim, 0.25, delta=0.03)
        self.assertEqual(self.app.focus(), 1.5)
        self.assertIn("You feel focused.", self.app.speech.said)
        self.app.toke("yart", 6)
        self.run_for(8)
        self.assertGreater(self.engine.swim, 0.85)
        self.assertEqual(self.app.focus(), 1.0)
        self.assertIn("Everything is swimming.", self.app.speech.said)
        self.app.feel_it(200)
        self.assertEqual((self.app.high, self.engine.swim), (0.0, 0.0))

    def test_going_home_sobers_you_up(self):
        self.app.high = 0.8
        press(self.app, "escape")
        menu = self.app.stack[-1]
        menu.items[-1].activate(menu, self.app)
        self.assertEqual(self.app.high, 0.0)


class WholeDayTest(SchoolCase):
    """A robot student, who only uses the keys."""

    def walk_to(self, x, height, give_up=60):
        s = self.s
        held = set()

        def hold(*keys):
            for k in held - set(keys):
                release(self.app, k)
            for k in set(keys) - held:
                press(self.app, k)
            held.clear()
            held.update(keys)

        for _ in range(int(give_up * 30)):
            if self.app.stack[-1] is not s:
                break
            goal = x
            if s.climbing:
                hold("up" if height > 0 else "down")
            elif s.flight:
                hold()
            else:
                if s.height != height:
                    goal = 30.0 if s.x < 47 else 55.0
                    if abs(s.x - goal) <= 0.55:
                        hold()
                        press(self.app, "up" if height > s.height else "down")
                        held.add("up" if height > s.height else "down")
                        self.tick()
                        continue
                elif abs(s.x - x) <= 0.55:
                    hold()
                    return True
                elif s.height == 0 and (s.x < 47) != (x < 47):
                    way = 1 if x > s.x else -1
                    edge = 45.5 if way > 0 else 50.0  # the last whole steps before the gap
                    goal = edge
                    if abs(s.x - edge) < 0.05:
                        hold()
                        s.facing = way
                        press(self.app, "c")
                        release(self.app, "c")
                        for _, fn in sorted(self.app.timers, key=lambda t: t[0]):
                            fn()
                        self.app.timers = []
                        press(self.app, "space")
                        self.assertIsNotNone(s.flight)
                        continue
                far = abs(goal - s.x) > 3
                hold(*(["left shift"] if far else ["left ctrl"]), "right" if goal > s.x else "left")
            self.tick()
        hold()
        return False

    def test_a_whole_day_on_foot(self):
        self.begin(11)
        self.no_principal()
        science_door, office = (41.0, 3.5), (77.0, 0.0)
        self.assertTrue(self.walk_to(*science_door))
        press(self.app, "return")
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.s))
        self.no_principal()
        room, x, height = self.s.friend
        door = 64.0 if room == "bathroom" else None
        self.assertTrue(self.walk_to(door or x, height if not door else 0.0))
        press(self.app, "return")
        if door:
            self.assertTrue(self.walk_to(x, 0.0))
            press(self.app, "return")
            self.assertTrue(self.walk_to(1.0, 0.0))
            press(self.app, "return")
        self.assertTrue(self.s.asked)
        self.no_principal()
        self.assertTrue(self.walk_to(*office))
        press(self.app, "return")
        self.assertTrue(self.run_for(240, lambda: self.day.now == 4))
        press(self.app, "return")
        self.assertEqual(self.s.room, "school")
        self.no_principal()
        self.assertTrue(self.walk_to(51.0, 3.5))
        press(self.app, "return")
        self.assertIsInstance(self.app.stack[-1], math_class.Math)
        self.assertTrue(self.run_for(190, lambda: self.app.stack[-1] is self.s))
        self.no_principal()
        self.assertTrue(self.walk_to(34.0, 3.5))
        press(self.app, "return")
        self.assertEqual(self.s.room, "club")
        self.assertTrue(self.run_for(190, lambda: self.day.now == 8))
        self.assertTrue(any("Braille club is over" in x for x in self.app.speech.said))
        press(self.app, "return")  # you never got up from the door
        self.assertEqual(self.s.room, "school")
        self.no_principal()
        self.assertTrue(self.walk_to(1.0, 0.0))
        self.walk_to(0.0, 0.0)
        press(self.app, "return")
        self.tick()
        self.assertIsInstance(self.app.stack[-1], street.Street)
        self.assertEqual((self.day.late, self.day.skipped, self.day.strikes), (0, 0, 0))

    def test_mashing_keys_never_breaks_a_day(self):
        keys = ["left", "right", "up", "down", "return", "c", "space", "backspace", "left shift", "v", "l", "o", "r", "f", "1", "2", "x", "t", "p", "z", "escape", "tab"]
        for seed in range(25):
            self.begin(seed)
            rng = random.Random(seed)
            down = set()
            for _ in range(9000):
                if self.s.done or not self.app.stack:
                    break
                if rng.random() < 0.3:
                    k = rng.choice(keys)
                    if k == "escape" and self.app.stack[-1] is self.s:
                        continue
                    if getattr(self.app.stack[-1], "title", "") == "Paused":
                        self.app.pop()
                    elif k in down:
                        release(self.app, k)
                        down.discard(k)
                    else:
                        press(self.app, k)
                        down.add(k)
                if rng.random() < 0.01:
                    # Somewhere else, as if you'd walked there.
                    if self.app.stack[-1] is self.s and not self.s.climbing and not self.s.flight:
                        room = rng.choice(["school", "bathroom", "office"] + ["cafeteria"] * self.day.period.lunch + ["club"] * (self.day.period.room == "club"))
                        p = rng.choice(self.s.levels[room].places)
                        self.put(p.x, p.height, room)
                self.tick(1 / 10)
                self.assertGreaterEqual(self.day.cash, 0)
                self.assertGreaterEqual(self.day.score, 0)
                self.assertLessEqual(len(self.engine.looping), 1)  # no babble here
            self.assertTrue(self.s.done or self.day.now > 0)


if __name__ == "__main__":
    unittest.main()


class RealStepsTest(SchoolCase):
    def told(self):
        self.engine.real = None
        self.engine.set_real_steps = lambda on: setattr(self.engine, "real", on)
        self.tick()
        return self.engine.real if self.engine.real is not None else self.app.real

    def test_off_always_and_after_a_hit_till_it_dies(self):
        self.app.settings["real_steps"] = 0
        self.assertFalse(self.told())
        self.app.settings["real_steps"] = 2
        self.assertTrue(self.told())
        self.app.settings["real_steps"] = 1
        self.assertFalse(self.told(), "not before a hit")
        self.app.toke("yart", 1.0)
        self.assertFalse(self.told(), "the yart doesn't do it")
        self.app.toke("geekbar", 0.5)
        self.assertTrue(self.told())
        self.day.left["geekbar"] = 0.0
        self.assertFalse(self.told(), "the bar died")
        self.day.left["kretek"] = 100.0
        self.app.toke("kretek", 0.5)
        self.assertTrue(self.told())
        self.app.spent("kretek")
        self.assertFalse(self.told(), "burnt out")


class DaysTest(SchoolCase):
    def day_of(self, kind):
        from delinquent_game import events
        for n in range(2, 400):
            life = Life(day=n, began=0)
            life.day = n
            if not life.weekend and events.today(life) == kind:
                return n
        self.fail(kind)

    def school_on(self, kind, news=()):
        life = Life(day=self.day_of(kind))
        life.news = list(news)
        self.s = school.School(random.Random(3), Now, life)
        self.app.stack = self.app.stack[:1]
        self.app.push(self.s)
        self.day = self.s.day
        return self.s

    def test_every_kind_of_day_comes_round(self):
        from delinquent_game import events
        seen = {events.today(Life(day=n)) for n in range(2, 200)}
        self.assertEqual(seen, set(events.EVENTS) | {""})

    def test_the_news_tells_of_yesterday_and_today(self):
        s = self.school_on("half_day", ["tuba", "late"])
        self.assertEqual(len(s.headlines), 4)
        lines = list(s.headlines)
        self.assertIn("half day", s.headlines[-1].lower())
        self.run_for(25)
        said = " ".join(self.heard())
        self.assertIn("Good morning. This is the news.", said)
        self.assertIn("tuba", said)
        self.assertEqual(s.life.news, [])
        self.day.now = next(i for i, p in enumerate(self.day.periods) if p.lunch)
        self.day.ring()
        self.assertIn("Half day", self.day.why_over)

    def test_the_principal_is_away_at_his_conference_till_lunch(self):
        s = self.school_on("conference")
        self.tick()
        self.assertEqual(s.principal.room, "away")
        while not self.day.period.lunch:
            self.period(self.day.now + 1)
        self.tick()
        self.assertEqual(s.principal.room, s.principal.home)

    def test_a_fire_drill_at_lunch(self):
        s = self.school_on("fire_drill")
        while not self.day.period.lunch:
            self.period(self.day.now + 1)
        self.run_for(65, lambda: s.drill is None)
        self.run_for(15)
        self.assertEqual(len([m for m in self.engine.made if m[:2] == ("fx", "firehorn")]), 12)
        self.assertEqual(s.principal.room, "away")
        self.run_for(62)
        self.assertNotEqual(s.principal.room, "away")

    def test_the_sub_does_not_mark_you_late(self):
        self.school_on("sub")
        while self.day.period.room != "math":
            self.period(self.day.now + 1)
        self.day.t = 60.0
        self.assertFalse(self.day.arrive())

    def test_what_you_did_is_kept_for_the_morning(self):
        from delinquent_game import events
        self.s.fogged = True
        self.day.late = 1
        self.assertEqual(events.deeds(self.s)[:1], ["tuba"])
        self.assertIn("late", events.deeds(self.s))


class ClassmatesTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.friend = None
        self.mate = friends.ROSTER[5]  # Nate
        self.s.mates = [[self.mate, "school", 5.0, 0.0, 0.5]]

    def walk_up(self):
        self.put(5.0)
        press(self.app, "return")
        return self.app.stack[-1]

    def say(self, chat, starts):
        item = next(i for i, it in enumerate(chat.items) if it.text().startswith(starts))
        chat.pos = item
        press(self.app, "return")
        self.run_for(2.5)  # they finish one line before the next
        return " ".join(self.heard()[-4:])

    def test_you_hear_them_and_can_ask_their_name(self):
        self.put(11.0)
        self.run_for(1.0)
        self.assertTrue(set(self.heard()) & set(self.mate.idle))
        chat = self.walk_up()
        self.assertIsInstance(chat, school.Chat)
        self.assertIn("Nate", self.say(chat, "What's your name?"))
        self.say(chat, "You a snitch?")
        self.assertTrue(friends.known(self.s.life, "nate"))

    def test_the_number_after_a_few_days_and_a_favor_after_more(self):
        life = self.s.life
        chat = self.walk_up()
        no = self.say(chat, "Can I get your number?")
        self.assertTrue("like that" in no or "Talk to me more" in no, no)
        press(self.app, "escape")
        life.friends["nate"]["talks"] = friends.NUMBER_AT
        chat = self.walk_up()
        self.say(chat, "Can I get your number?")
        self.assertIn("nate", [c.cid for c in self.app.phone.contacts()])
        self.assertFalse(any(it.text().startswith("Can I get a hall pass?") for it in chat.items))
        press(self.app, "escape")
        life.friends["nate"]["talks"] = friends.FRIENDS_AT
        chat = self.walk_up()
        self.say(chat, "Can I get a hall pass?")
        self.assertTrue(self.day.hall_pass)
        again = self.say(chat, "Can I get a hall pass?")
        self.assertTrue("already" in again or "One a day" in again, again)

    def test_knowing_their_name_lasts_and_is_saved(self):
        saved = []
        self.s.life.save = lambda: saved.append(True)
        chat = self.walk_up()
        self.assertIn("Nate", self.say(chat, "What's your name?"))
        press(self.app, "escape")
        self.assertTrue(saved, "saved right away, not only at the end of the day")
        self.assertTrue(friends.known(self.s.life, "nate"))
        self.assertEqual(self.s.mate_name(), "Nate")
        chat = self.walk_up()
        self.assertFalse(any(it.text().startswith("What's your name?") for it in chat.items), "you know already")

    def test_they_are_only_about_between_classes(self):
        self.period(1)
        self.assertEqual(self.s.mates, [])
        self.period(2)
        self.assertEqual(len(self.s.mates), friends.OUT)


class PaigeTest(SchoolCase):
    """You build it with her, a day at a time."""

    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.friend = None
        from delinquent_game import paige

        self.paige = paige
        self.s.mates = [[paige.PAIGE, "school", 5.0, 0.0, 99.0]]

    walk_up = ClassmatesTest.walk_up

    def find(self, chat, starts):
        """Where it is: (group's place or None, its place), looking inside her groups too."""
        from medbox_engine.menu import Submenu

        for k, it in enumerate(chat.items):
            if it.text().startswith(starts):
                return None, k
        for k, it in enumerate(chat.items):
            if isinstance(it, Submenu):
                inner = it.build()
                for j, there in enumerate(inner.items):
                    if there.text().startswith(starts):
                        return k, j
        return None

    def say(self, chat, starts):
        where = self.find(chat, starts)
        self.assertIsNotNone(where, starts)
        group, k = where
        if group is not None:
            chat.pos = group
            press(self.app, "return")
            inner = self.app.stack[-1]
            self.assertIsNot(inner, chat)
            inner.pos = k
            press(self.app, "return")
            self.run_for(2.5)
            press(self.app, "escape")
            self.assertIs(self.app.stack[-1], chat)
        else:
            chat.pos = k
            press(self.app, "return")
            self.run_for(2.5)
        return " ".join(self.heard()[-4:])

    def has(self, chat, starts):
        return self.find(chat, starts) is not None

    def next_day(self):
        press(self.app, "escape")
        self.s.life.day += 1

    def test_the_right_things_win_her_over_but_only_so_much_a_day(self):
        p, life = self.paige, self.s.life
        chat = self.walk_up()
        self.assertIn("Second chair", self.say(chat, "What's your name?"))
        self.say(chat, "You sounded good today")
        self.say(chat, "What are you doing after high school?")
        self.say(chat, "Want a hit? It's mango.")
        self.say(chat, "You sounded good today")  # once a day counts
        self.assertEqual(p.record(life)["love"], p.MOST)
        self.next_day()
        chat = self.walk_up()
        self.say(chat, "Rate me out of ten")
        self.assertEqual(p.record(life)["love"], p.MOST - 1)

    def test_her_number_then_asking_her_out(self):
        p, life = self.paige, self.s.life
        chat = self.walk_up()
        self.say(chat, "Can I get your number?")
        self.assertNotIn("paige", [c.cid for c in self.app.phone.contacts()])
        self.next_day()
        p.record(life).update(talks=3, love=p.NUMBER_AT)
        chat = self.walk_up()
        self.say(chat, "Can I get your number?")
        self.assertIn("paige", [c.cid for c in self.app.phone.contacts()])
        self.assertFalse(self.has(chat, "Will you go out with me?"))
        self.next_day()
        p.record(life)["love"] = p.ASK_AT
        chat = self.walk_up()
        self.assertIn("Not yet", self.say(chat, "Will you go out with me?"))
        self.assertFalse(p.dating(life))
        self.assertIn("already today", self.say(chat, "Will you go out with me?"))
        self.next_day()
        p.record(life)["love"] = p.YES_AT
        chat = self.walk_up()
        self.assertIn("yes", self.say(chat, "Will you go out with me?"))
        self.assertTrue(p.dating(life))
        self.assertIn("Paige, your girlfriend", [c.name for c in self.app.phone.contacts()])

    def test_her_menu_is_thick_and_in_groups(self):
        from delinquent_game import paige_lines

        chat = self.walk_up()
        groups = [it.label for it in chat.items if hasattr(it, "build")]
        for g in ("Get to know her", "Just talk", "Band and the flute", "Flirt", "Mango", "School", "Ask her"):
            self.assertIn(g, groups)
        topics = list(phone.flat(self.paige.talking(self.s).topics))
        self.assertGreater(len(topics), 50)
        count = 0
        for part in (paige_lines.KNOW, paige_lines.BAND, paige_lines.FLIRT, paige_lines.MANGO, paige_lines.SCHOOL, paige_lines.US, paige_lines.PHONE_ONLY, paige_lines.TALK):
            for _, replies, _ in part:
                if isinstance(replies, dict):
                    count += sum(len(v) for v in replies.values())
                elif replies:
                    count += len(replies)
        self.assertGreater(count + len(paige_lines.TODAY), 500)
        self.assertNotIn("Can I kiss you?", [t[0] for t in topics], "not till you're together")

    def test_she_says_every_line_before_saying_one_again_and_remembers(self):
        p, life = self.paige, self.s.life
        topic = dict(phone.flat(p.talking(self.s).topics))["Tell me something about you"]
        said = [topic(self.s)[0] for _ in range(25)]
        self.assertEqual(len(set(said)), 25)
        self.assertIn("heard", p.record(life), "kept in your save")
        topic = dict(phone.flat(p.talking(self.s).topics))["Tell me something about you"]
        self.assertNotIn(topic(self.s)[0], said, "a new day, still nothing twice")

    def test_a_different_thing_happened_every_day(self):
        p, life = self.paige, self.s.life
        seen = set()
        for _ in range(21):
            seen.add(dict(phone.flat(p.talking(self.s).topics))["Anything happen today?"](self.s)[0])
            life.day += 1
        self.assertEqual(len(seen), 21)

    def test_she_warms_up_and_her_girlfriend_menu(self):
        p, life = self.paige, self.s.life
        p.record(life).update(talks=5, love=p.YES_AT, number=True, dating=True)
        topics = dict(phone.flat(p.talking(self.s).topics))
        self.assertIn("Can I kiss you?", topics)
        self.assertIn(topics["Do you have pets?"](self.s)[0], p.lines.KNOW[8][1]["mine"])
        texting = [t[0] for t in phone.flat(p.contact(life).topics)]
        self.assertNotIn("Can I kiss you?", texting, "not over the phone")
        self.assertIn("Goodnight", texting)

    def test_alena_knows_how_it_is_going(self):
        p, life = self.paige, self.s.life
        self.assertIn("Go talk to her", " ".join(p.advice(life)))
        p.record(life).update(talks=4, love=p.YES_AT)
        self.assertIn("Ask her out", " ".join(p.advice(life)))

    def test_she_is_always_about_between_classes(self):
        self.period(2)
        self.assertIn(self.paige.PAIGE, [m[0] for m in self.s.mates])
        self.assertEqual(len(self.s.mates), friends.OUT)


class JaydenTest(SchoolCase):
    """You're Jayden: in a QSO he says his line, and they come back after his over."""

    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.friend = None
        self.s.mates = [[friends.ROSTER[5], "school", 5.0, 0.0, 99.0]]

    def test_he_says_it_and_they_answer_after(self):
        self.app.set_setting("jayden", 1)
        friends.meet(self.s.life, "nate")  # his own things only once you know him
        self.put(5.0)
        press(self.app, "return")
        chat = self.app.stack[-1]
        chat.pos = next(i for i, it in enumerate(chat.items) if it.text().startswith("You a snitch?"))
        press(self.app, "return")
        self.run_for(0.05)
        self.assertTrue(self.s.qso, "Nate waits for Jayden's over")
        self.run_for(8)
        heard = self.heard()
        self.assertIn("You a snitch?", heard)
        self.assertLess(heard.index("You a snitch?"), max(i for i, h in enumerate(heard) if "monitor" in h or "Snitching" in h))

    def test_his_voice_walks_with_him(self):
        """The user, 2026-12-29: walking, his voice was left behind on the left of the office."""
        from delinquent_game.play import SPREAD

        self.app.set_setting("jayden", 2)
        self.put(5.0)
        self.assertTrue(self.s.jay("I'm just walking here and talking to myself the whole way."))
        self.assertTrue(self.run_for(2, lambda: self.s.jay_voice is not None))
        sound = self.s.jay_voice[0]
        self.s.x = 12.0
        self.run_for(0.05)
        self.assertEqual(self.engine.moved[sound][1][0], 12.0 * SPREAD)

    def cq_pool(self):
        from delinquent_game import jayden as j

        return set(j.MUTTERING_AT.get(self.s.cq_where(), []))

    def test_he_only_says_he_should_be_in_class_when_he_should(self):
        """The user, 2026-12-29: at lunch and at home he said he should be in class."""
        from delinquent_game import jayden as j

        skipping = set(j.MUTTERING_AT["skipping"])
        self.assertEqual(self.s.cq_where(), "school")  # before school
        self.period(1)
        self.s.room = "school"
        self.assertEqual(self.s.cq_where(), "skipping")
        self.period(4)
        self.assertEqual(self.s.cq_where(), "lunch")
        self.assertFalse(self.cq_pool() & skipping)
        self.assertFalse(set(j.MUTTERING) & skipping)

    def test_never_means_never(self):
        self.app.set_setting("jayden", 0)
        self.assertFalse(self.s.jay("Hello."))
        self.app.set_setting("jayden", 1)
        self.assertFalse(self.s.jay("Hello."))
        self.assertTrue(self.s.jay("Hello.", qso=True))

    def test_a_lot_means_he_reacts_but_not_all_the_time(self):
        self.app.set_setting("jayden", 2)
        self.s.quip("wall")
        self.s.quip("caught")
        self.assertEqual(len(self.s.voices), 1, "one remark, then quiet for a bit")
        self.run_for(30 + 75)
        self.assertTrue(set(self.heard()) & set(jayden.SAYS["wall"]))


class WalkingRoundClassTest(SchoolCase):
    """When she's grading, you can get up and go and talk to people."""

    def setUp(self):
        super().setUp()
        self.no_principal()
        self.period(1)  # math

    def lesson(self):
        lesson = math_class.Math(None, None, random.Random(5), day=self.day)
        lesson.life = self.s.life
        self.app.push(lesson)
        self.run_for(0.1)
        return lesson

    def free_time(self, m):
        m.after, m.remark = "free", None
        m.go("announcing")
        self.run_for(0.1)
        self.assertEqual(m.state, "grading")
        m.long, m.shuffle = 99.0, 1e9

    def test_not_while_she_is_teaching(self):
        m = self.lesson()
        m.go("writing", 99.0)
        press(self.app, "left")
        self.assertEqual(m.x, science.SEAT)
        self.assertIn("Not now", self.app.speech.last)

    def test_up_round_the_room_and_back(self):
        m = self.lesson()
        self.free_time(m)
        press(self.app, "right")
        release(self.app, "right")
        self.assertEqual(m.x, science.SEAT + 1.0)
        self.assertIsNotNone(m.by, "the desk beside yours")
        self.assertIn("desk", self.app.speech.last)
        press(self.app, "return")
        self.assertIn("Whisper to", self.app.stack[-1].title)
        press(self.app, "escape")
        press(self.app, "left")
        release(self.app, "left")
        self.assertEqual(m.x, science.SEAT)
        self.assertIn("sit back down", self.app.speech.last)

    def test_nobody_catches_you_walking_but_free_time_ends(self):
        m = self.lesson()
        self.free_time(m)
        press(self.app, "left")
        release(self.app, "left")
        score = self.day.score
        m.go("staring", 5.0)
        self.run_for(1.0)
        self.assertEqual((m.x, self.day.score), (science.SEAT, score), "back in your seat, and no points lost")
        self.assertIn("Free time's over", " ".join(self.app.speech.said[-3:]))

    def test_do_your_work_and_time_goes_by(self):
        m = self.lesson()
        self.day.t = 10.0
        m.after, m.remark = "work", None
        m.go("announcing")
        self.run_for(0.1)
        self.assertGreater(self.day.t, 10.0 + science.SKIP - 1)
        self.assertIn("seconds go by", " ".join(self.app.speech.said[-3:]))
        press(self.app, "left")
        self.assertEqual(m.x, science.SEAT, "no walking about on work time")

    def test_whispering_in_free_time_does_not_end_it(self):
        m = self.lesson()
        self.free_time(m)
        for _ in range(8):  # whisper to somebody again and again
            m.murmuring, m.murmur_loud = 1.4, 0.22
            self.run_for(1.2)
        self.assertTrue(m.free, "still free time")
        self.assertFalse(m.warned)
        self.assertLess(m.suspicion, 0.1)
        m.coughing, m.held_in = 2.0, False  # but a cough out loud is still heard
        self.run_for(1.0)
        self.assertGreater(m.suspicion, 0.2)

    def test_the_debug_menu_makes_her_sit_down(self):
        from delinquent_game import debug

        m = self.lesson()
        m.go("writing", 99.0)
        here = debug.Here(self.app)
        found = {a.label: a for a in debug.events(here)}
        self.assertIn("The teacher sits down: you may walk around", found)
        found["The teacher sits down: you may walk around"].fn(self.app)
        self.assertEqual((m.state, m.after), ("announcing", "free"))
        self.run_for(6.0)
        self.assertTrue(m.free)
        self.assertEqual(m.state, "grading")
        self.assertGreaterEqual(m.long, science.FREE_LONG[0])
        found = {a.label: a for a in debug.events(debug.Here(self.app))}
        m.free = False
        m.go("writing", 99.0)
        found["The teacher sits down: do your work"].fn(self.app)
        self.assertEqual(m.after, "work")

    def test_who_is_in_class_changes(self):
        from delinquent_game import classmates

        seen = {tuple(classmates.roster(random.Random(k))) for k in range(10)}
        self.assertGreater(len(seen), 5)
        beside = [classmates.roster(random.Random(k))[0] for k in range(40)]
        self.assertLess(beside.count(classmates.DEVIN), 25, "not Devin beside you every single class")
        self.assertNotIn(2, [v for k in range(40) for v in classmates.roster(random.Random(k))], "2 is you")


class SpotsTest(unittest.TestCase):
    def test_classmates_stand_on_a_floor_and_out_of_the_way_of_doors(self):
        for room, x, height in friends.SPOTS + friends.LUNCH_SPOTS:
            level = world.load(room)
            self.assertIsNotNone(level.floor_at(x, height), (room, x))
            self.assertIsNone(level.place_at(x, height), (room, x))
            for p in level.places:
                if p.height == height:
                    self.assertGreater(abs(p.x - x), 1.4, (room, x, p.name))


class BoysBathroomTest(SchoolCase):
    def test_only_boys_in_the_boys_bathroom_and_never_you_or_your_sister(self):
        from delinquent_game import classmates, crowd, stalls

        classmates.STRANGERS[:], classmates.STRANGER_BOYS[:] = [100, 101, 102], [101]  # 100 and 102 have women's voices
        try:
            for _ in range(30):
                for room, x, height, a, b in self.s.crowd.regulars():
                    if room == "bathroom":
                        self.assertTrue({a, b} <= set(classmates.BOYS + [101]), (a, b))
                    self.assertFalse({a, b} & {1, 2}, "your sister, or you")
            self.assertFalse(set(stalls.KIDS) & {1, 2, 3, 5})
            self.assertNotIn(2, crowd.WALKING)
        finally:
            classmates.STRANGERS[:], classmates.STRANGER_BOYS[:] = [], []


class PrincipalsOfficeTest(SchoolCase):
    """The user, 2026-12-27: roll his vending machine in front of his door, and get on the PA."""

    def setUp(self):
        super().setUp()
        from delinquent_game import pa

        self.pa = pa
        self.period(1)  # between classes, nobody's late
        self.s.principal.room = "away_somewhere"  # out of his office, and out of sight

    def walk_in(self):
        self.put(self.pa.HALL_DOOR)
        self.s.use()
        self.assertEqual(self.s.room, "principal")

    def on_the_pa(self, text):
        self.put(self.pa.MIC, room="principal")
        self.s.use()
        console = self.app.stack[-1]
        self.assertIsInstance(console, self.pa.Console)
        for c in text:
            press(self.app, "x", char=c)
        press(self.app, "return")
        return console

    def fx(self, name):
        return [m for m in self.engine.made if m[:2] == ("fx", name)]

    def test_his_door_opens_only_when_hes_out_of_his_office(self):
        self.s.principal.room = "principal"
        self.put(self.pa.HALL_DOOR)
        self.s.use()
        self.assertEqual(self.s.room, "school")
        self.assertIn("in there", self.app.speech.last)
        self.s.principal.room = "away_somewhere"
        self.walk_in()

    def test_he_stops_you_if_he_sees_you_go_in(self):
        p = self.s.principal
        p.room, p.height, p.x, p.calm = "school", 0.0, self.pa.HALL_DOOR - 3.0, 0.0
        p.turn_to(self.pa.HALL_DOOR)
        self.put(self.pa.HALL_DOOR)
        self.s.use()
        self.assertEqual(self.s.room, "school")

    def test_the_vending_machine_blocks_the_door(self):
        self.walk_in()
        score = self.day.score
        self.put(self.pa.MACHINE, room="principal")
        self.s.use()
        self.assertTrue(self.s.pa.barricade)
        self.assertTrue(self.fx("vending"))
        self.assertEqual(self.day.score, score + self.pa.BARRICADE)
        self.run_for(4.0)
        self.assertTrue(self.fx("barricade"))
        self.put(self.pa.DOOR, room="principal")
        self.s.use()
        self.assertEqual(self.s.room, "principal")
        self.assertIn("vending machine is in front", self.app.speech.last)
        self.put(self.pa.MACHINE, room="principal")
        self.s.use()  # and back
        self.assertFalse(self.s.pa.barricade)
        self.assertEqual(self.day.score, score + self.pa.BARRICADE)  # once a day

    def test_the_pa_goes_out_and_he_comes_and_pounds_and_gets_in(self):
        self.walk_in()
        self.put(self.pa.MACHINE, room="principal")
        self.s.use()
        score = self.day.score
        console = self.on_the_pa("Good morning losers")
        self.run_for(0.5)
        self.assertIn("Good morning losers", self.heard())
        self.assertEqual(self.day.score, score + self.pa.FIRST)
        self.assertTrue(self.s.pa.busy)
        self.assertIn(console, self.app.stack)  # the microphone's still in your hand
        self.run_for(self.pa.COMING[1] + 1.0)
        self.assertIsNotNone(self.s.pa.pounding)
        self.assertTrue(self.fx("pound"))
        before = self.day.score
        self.run_for(self.pa.SIEGE + 5.0)
        self.assertEqual(self.day.score, before - self.pa.BROKE_IN)
        self.assertNotIn(console, self.app.stack)
        self.assertEqual(self.s.room, "school")
        self.assertIn("barricade", self.s_deeds())
        self.assertIn("pa", self.s_deeds())

    def s_deeds(self):
        from delinquent_game import events

        return events.deeds(self.s)

    def test_without_the_machine_he_walks_straight_in(self):
        self.walk_in()
        self.on_the_pa("hi")
        self.run_for(0.5)
        score = self.day.score
        self.run_for(self.pa.COMING[1] + 5.0)
        self.assertEqual(self.day.score, score - self.pa.CAUGHT)
        self.assertEqual(self.s.room, "school")
        self.assertNotIn("barricade", self.s_deeds())

    def test_out_of_his_window_while_hes_pounding(self):
        self.walk_in()
        self.put(self.pa.MACHINE, room="principal")
        self.s.use()
        self.on_the_pa("hi")
        self.run_for(self.pa.COMING[1] + 1.0)
        press(self.app, "escape")
        score = self.day.score
        self.put(10.0, room="principal")
        self.s.use()
        self.assertEqual(self.day.score, score + self.pa.HELD_OFF)
        self.assertFalse(self.s.pa.busy)
        self.assertTrue(self.s.pa.held_off)

    def test_walking_out_before_he_gets_there(self):
        self.walk_in()
        self.on_the_pa("hi")
        press(self.app, "escape")
        self.put(self.pa.DOOR, room="principal")
        self.s.use()
        self.assertEqual(self.s.room, "school")
        self.assertFalse(self.s.pa.busy)

    def test_tab_changes_your_voice_and_doing_him_makes_the_news(self):
        self.walk_in()
        console = self.on_the_pa("one")
        names = [n for n, _ in console.found]
        self.assertEqual(names[0], "Jayden")
        self.assertIn("Doing the principal", names)
        while console.found[console.chosen][0] != "Doing the principal":
            press(self.app, "tab")
        for c in "I love Coach":
            press(self.app, "x", char=c)
        press(self.app, "return")
        self.run_for(3.0)
        self.assertIn("pa_him", self.s_deeds())
        self.assertEqual(self.s.pa.said, 2)

    def test_speakers_come_through_his_door_the_far_ones_later(self):
        found = self.pa.speakers()
        through = [s for s in found if s[2]]
        self.assertEqual(len(through), len(self.pa.SPEAKERS))
        self.assertEqual(sorted(s[0] for s in through), [s[0] for s in through])
        self.assertTrue(all(-1 <= s[1] <= 1 for s in found))

    def test_sent_to_the_roof_he_takes_longer_to_get_back(self):
        from delinquent_game import school as sch

        self.day.goose, self.day.goose_at = 75.0, "on the roof"
        self.s.principal.room = sch.AWAY
        self.walk_in()  # he's on the roof: his door opens
        self.on_the_pa("hi")
        self.run_for(0.5)
        self.assertEqual(self.day.goose, 0.0)  # he heard it, and he's not looking any more
        self.assertGreater(self.s.pa.coming, self.pa.COMING[0] + 20.0)
        self.run_for(self.pa.COMING[1] + 1.0)
        self.assertIsNone(self.s.pa.pounding)  # still on the stairs
        self.run_for(30.0)
        self.assertNotEqual(self.s.room, "principal")  # no machine in the way: he walked in


class RoomToneTest(SchoolCase):
    def test_every_room_has_its_air(self):
        """The game crashed going into the principal's office: it had no room tone (the user, 2026-12-27)."""
        from delinquent_game.app import HUMS

        for room in school.ROOMS:
            self.put(1.0, room=room)
            self.assertIn(self.s.tone, HUMS, room)


class PaSongsAndReactionsTest(PrincipalsOfficeTest):
    """The user, 2026-12-27: paste, an edit box, DECtalk songs for points, and the hallway reacting."""

    def dectalk(self):
        made = []

        def grown(text, who, seed):
            made.append(who)
            return Adult(text, who, seed)

        grown.voices = lambda: ["dectalk", "ssi263"]
        self.app.grownup = grown
        return made

    def test_a_clean_song_is_sung_by_dectalk_for_points_once(self):
        made = self.dectalk()
        self.walk_in()
        song = "[:phoneme on][dah<300,13>dah<300,15>dah<300,17>dah<600,20>]"
        self.on_the_pa(song)
        self.run_for(2.0)
        self.assertIn("synth:dectalk", made)
        self.assertEqual(self.s.pa.songs, {song})
        self.assertTrue(any("clean DECtalk song, 4 notes" in x for x in self.app.speech.said))
        score = self.day.score
        for c in song:
            press(self.app, "x", char=c)
        press(self.app, "return")
        self.run_for(2.0)
        self.assertEqual(self.day.score, score + self.pa.EACH)  # only the line: that song's had its points

    def test_a_command_error_gets_nothing_and_says_where(self):
        made = self.dectalk()
        self.walk_in()
        self.on_the_pa("[:phoneme on][dah<300,13>hello<300,15>]")
        self.run_for(2.0)
        self.assertIn("Command error.", self.heard())
        self.assertIn("synth:dectalk", made)
        self.assertFalse(self.s.pa.songs)
        self.assertTrue(any("isn't a DECtalk phoneme" in x for x in self.app.speech.said))

    def test_without_dectalk_nobody_sings(self):
        self.walk_in()
        self.on_the_pa("[:phoneme on][dah<300,13>dah<300,15>dah<300,17>dah<600,20>]")
        self.run_for(2.0)
        self.assertEqual(self.s.pa.said, 0)
        self.assertIn("isn't here", self.app.speech.last)

    def test_the_hallway_reacts_to_what_you_said(self):
        self.walk_in()
        self.on_the_pa("I am so geeked right now")
        self.run_for(6.0)
        from delinquent_game import pa

        geeked = next(lines for words, lines in pa.REACTIONS if "geeked" in words)
        self.assertTrue(set(self.heard()) & set(geeked), self.heard())

    def test_f4_has_things_to_say(self):
        self.walk_in()
        console = self.on_the_pa("hi")
        press(self.app, "f4")
        menu = self.app.stack[-1]
        self.assertIsNot(menu, console)
        press(self.app, "return")  # the first of them
        self.assertIs(self.app.stack[-1], console)
        self.run_for(3.0)
        self.assertIn(self.pa.THINGS[0][0], self.heard())

    def test_every_song_in_the_menu_is_clean(self):
        from delinquent_game import dectalk

        for label, markup in self.pa.THINGS:
            if markup:
                self.assertTrue(dectalk.check(markup).song, label)


class EditBoxTest(unittest.TestCase):
    def setUp(self):
        from medbox_engine import menu

        self.menu = menu
        self.app = DelinquentApp(Engine(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.box = menu.TextEntry("Say what?", lambda app, text: None)
        self.app.push(self.box)

    def type(self, text):
        for c in text:
            press(self.app, "x", char=c)

    def test_the_cursor_moves_and_typing_goes_in_where_it_is(self):
        self.type("hllo")
        for _ in range(3):
            press(self.app, "left")
        self.assertEqual(self.app.speech.last, "l")
        self.type("e")
        self.assertEqual(self.box.text, "hello")
        press(self.app, "home")
        self.assertEqual(self.app.speech.last, "h")
        press(self.app, "delete")
        self.assertEqual(self.box.text, "ello")
        press(self.app, "end")
        press(self.app, "backspace")
        self.assertEqual(self.box.text, "ell")

    def test_words(self):
        self.type("one two three")
        press(self.app, "left", ctrl=True)
        self.assertEqual(self.app.speech.last, "three")
        press(self.app, "left", ctrl=True)
        self.assertEqual(self.app.speech.last, "two")
        press(self.app, "right", ctrl=True)
        self.assertEqual(self.app.speech.last, "three")
        press(self.app, "end")
        press(self.app, "backspace", ctrl=True)
        self.assertEqual(self.box.text, "one two ")

    def test_paste(self):
        self.menu.clipboard, real = (lambda: "geeked\r\nout"), self.menu.clipboard
        try:
            self.type("so ")
            press(self.app, "v", ctrl=True)
        finally:
            self.menu.clipboard = real
        self.assertEqual(self.box.text, "so geeked out")
        self.assertEqual(self.app.speech.last, "geeked out")
