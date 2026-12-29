"""The walk home, your house, what lasts between days, and your phone. No sound card, no model."""

import json
import random
import tempfile
import unittest
from pathlib import Path

from test_school import Engine  # also sets up the paths
from test_bench import Adult, Line, Paper, Ping, Said
from test_science import Now

from delinquent_game import drive, fight, house, outside, phone, school, sounder, street, talk
from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp
from delinquent_game.day import Day
from delinquent_game.life import JAR, LUNCH_MONEY, RANKS, SHOP, Life
from fakes import FakeSounds, FakeSpeech, brawl, press, release

PARTS = (["None", "Slow", "Boom", "Line"], ["None", "Pipe"], ["Bar", "Bell"], ["Stop", "Bell"])


class Song:
    text = "sounder"
    seconds = 5.0

    def __init__(self, *args):
        self.args = args


class HomeCase(unittest.TestCase):
    def setUp(self):
        self.app = DelinquentApp(Engine(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.app.settings = dict(DEFAULT_SETTINGS)
        self.app.preach, self.app.classmate, self.app.grownup = Line, Said, Adult
        self.app.ping, self.app.embosser = Ping, Paper
        self.app.sounder, self.app.sounder_parts = Song, lambda: PARTS
        self.engine = self.app.engine
        self.rng = random.Random(5)
        self.life = Life()

    def quiet_phone(self):
        self.app.phone.next = 1e9

    def tick(self, dt=1 / 30):
        self.engine.tick(dt)
        self.app.tick(dt)

    def run_for(self, seconds, until=None):
        for _ in range(int(seconds * 30)):
            if until and until():
                return True
            self.tick()
        return bool(until and until())

    def made(self, name):
        return [m for m in self.engine.made if m[0] == name or m[:2] == ("fx", name)]

    def heard(self):
        return [m[1] for m in self.engine.made if m[0] == "say"]

    def choose(self, start):
        menu = self.app.stack[-1]
        menu.pos = next(i for i, it in enumerate(menu.items) if it.text().startswith(start))
        press(self.app, "return")


class StreetCase(HomeCase):
    def begin(self, met=True, people=()):
        self.life.met_jar = met
        self.day = Day(self.rng, self.life)
        self.day.score = 500
        self.s = street.Street(self.life, self.day, "", self.rng, Now)
        self.s.people = [street.Stranger(kind, x, self.rng) for kind, x in people]
        self.app.push(self.s)
        self.quiet_phone()

    def no_cars(self):
        for r in self.s.roads:
            r.next, r.passing = 1e9, []


class WalkTest(StreetCase):
    def test_all_the_way_home_on_foot(self):
        self.begin(met=False)
        self.no_cars()
        press(self.app, "left")
        self.assertTrue(self.run_for(20, lambda: self.s.person() == "her"))
        release(self.app, "left")
        press(self.app, "return")
        self.assertEqual((self.day.jar, self.life.met_jar), (JAR, True))
        curbs = 0
        for _ in range(8):
            press(self.app, "left")
            self.run_for(120, lambda: "left" not in self.app.stack[-1].held or self.s.x < 1.5)
            curbs += self.app.speech.last.startswith("Curb")
            release(self.app, "left")
            if self.s.x < 1.5:
                break
        self.assertEqual(curbs, 2)
        press(self.app, "return")
        h = self.app.stack[-1]
        self.assertIsInstance(h, house.House)
        self.assertEqual((self.life.points, self.life.jar, self.life.home), (500, JAR, True))
        self.assertIn("500 points, safe", self.app.speech.last)

    def test_a_car_hits_you_if_you_cross_in_front_of_it_and_not_otherwise(self):
        self.begin()
        self.no_cars()
        r = self.s.roads[0]
        self.s.x = 85.0
        r.passing = [1.6]
        self.run_for(1)
        self.assertEqual(len(self.made("horn")), 1, "it honks first")
        self.run_for(1)
        self.assertGreater(self.s.x, r.right)
        self.assertEqual(self.day.score, 450)
        self.s.x = 85.0
        r.passing = [4.0]
        self.run_for(3)
        self.s.x = 81.0
        self.run_for(3)
        self.assertEqual(self.day.score, 450)

    def test_there_is_always_a_gap_long_enough_to_run(self):
        self.begin()
        r = self.s.roads[0]
        self.s.x = 91.0
        passes = []
        for k in range(30 * 300):
            before = list(r.passing)
            self.tick()
            passes += [k / 30 for t in before if t > 0 >= t - 1 / 30]
        gaps = [b - a for a, b in zip(passes, passes[1:])]
        self.assertGreater(len(gaps), 20)
        self.assertGreater(min(gaps), 2.4 + 2 * street.HIT, "7 metres at a run takes 2.1 seconds")

    def test_the_dog(self):
        self.begin()
        self.no_cars()
        self.s.x = street.DOG + 2
        self.run_for(4)
        self.assertGreater(len(self.made("bark")), 1)
        self.assertGreater(len(self.made("fence")), 0)

    def test_running_clinks_and_a_case_protects(self):
        self.begin()
        self.no_cars()
        self.day.jar = JAR
        press(self.app, "left shift")
        press(self.app, "left")
        self.run_for(2)
        self.assertGreater(len([m for m in self.engine.made if m == ("tap", "glass", 0.15)]), 3)
        self.life.owned.append("case")
        self.s.break_jar()
        self.assertEqual(self.day.jar, JAR)
        self.life.owned.clear()
        self.s.break_jar()
        self.assertEqual(self.day.jar, 0)


class TrackingTest(StreetCase):
    """The user, 2026-12-29: J tracked the road on the way home."""

    def test_j_is_people_and_t_has_the_roads(self):
        self.begin(met=False, people=[("wise", 98.0)])
        self.no_cars()
        self.s.x = 100.0
        people = [name for _, name in self.s.track_people()]
        self.assertFalse([n for n in people if "road" in n or "car" in n], people)
        things = [name for _, name in self.s.track_things()]
        self.assertIn("the first road", things)
        self.assertIn("the second road", things)
        self.assertIn("your TVI's car", things)
        key = next(k for k, name in self.s.track_things() if name == "the first road")
        self.assertIsNotNone(self.s.track_where("thing", key))


class PeopleTest(StreetCase):
    def meet(self, kind):
        self.begin(people=[(kind, 98.0)])
        self.no_cars()
        self.s.x = 98.0 if kind != "robber" else 102.0
        self.s.near = None

    def test_a_robber_stops_you_and_you_can_pay(self):
        self.meet("robber")
        press(self.app, "left")
        self.assertTrue(self.run_for(10, lambda: self.app.stack[-1] is not self.s))
        self.choose("Give them half")
        self.assertEqual(self.day.score, 250)
        self.assertIs(self.app.stack[-1], self.s)
        self.run_for(3)
        self.assertIs(self.app.stack[-1], self.s, "only once")

    def test_the_hidden_pocket_keeps_half(self):
        self.life.owned.append("pocket")
        self.meet("robber")
        self.s.robbed(1.0)
        self.assertEqual(self.day.score, 250)

    def test_fighting_a_robber(self):
        self.life.owned.append("cane")
        self.meet("robber")
        self.s.x = 98.0
        self.tick()
        self.choose("Swing")
        f = self.app.stack[-1]
        self.assertIsInstance(f, fight.Fight)
        self.assertEqual(f.needed, fight.THEIR_HITS - 1, "the steel cane is one sooner")
        brawl(self, f)
        self.assertEqual(self.day.fights, 1)
        self.assertGreaterEqual(self.day.score, 700)
        self.assertGreater(self.day.cash, 49)
        self.assertFalse(self.s.fighting)
        self.assertNotIn(talk.CHANT, self.heard())

    def test_running_for_it_ends_one_way_or_the_other(self):
        seen = set()
        for seed in range(12):
            self.rng = random.Random(seed)
            self.setUp()
            self.rng.seed(seed)
            self.meet("robber")
            self.s.x = 98.0
            self.tick()
            press(self.app, "escape")
            seen.add(type(self.app.stack[-1]).__name__)
        self.assertEqual(seen, {"Street", "Fight"})

    def test_everyone_else_is_only_strange(self):
        self.meet("seller")
        press(self.app, "return")
        self.choose("Buy it")
        self.assertEqual(self.day.score, 510, "60 for meeting him, 50 for the cane")
        self.meet("wise")
        press(self.app, "return")
        self.tick()
        self.assertIn("194 metres, straight ahead", self.heard()[-1])
        self.assertIn("The road is 18 metres", self.heard()[-1])
        self.meet("cart")
        left = self.day.left["geekbar"]
        press(self.app, "return")
        self.choose("Share")
        self.assertAlmostEqual(self.day.left["geekbar"], left - 15.0)

    def test_you_can_walk_past_anybody_else(self):
        for kind in ("seller", "wise", "cart"):
            self.meet(kind)
            self.s.x = 101.0
            press(self.app, "left")
            self.run_for(5)
            release(self.app, "left")
            self.assertIs(self.app.stack[-1], self.s)
            self.assertLess(self.s.x, 97.0)


class HouseCase(HomeCase):
    def setUp(self):
        super().setUp()
        self.life.jar, self.life.met_jar, self.life.money, self.life.home = 3, True, 100, True
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()

    def use(self, x):
        self.h.x = x
        press(self.app, "return")

    def test_at_home_he_talks_about_home(self):
        """The user, 2026-12-29: at home he said he should be in class."""
        self.assertEqual(self.h.cq_where(), "home")

    def roll(self):
        self.use(17.0)
        for k in range(house.TURNS):
            press(self.app, "left" if k % 2 else "right")
            self.run_for(0.3)
        for _ in range(4):
            press(self.app, "down")
        press(self.app, "space")
        self.run_for(1.75)
        release(self.app, "space")

    def smoke(self, seconds):
        press(self.app, "backspace")
        self.run_for(seconds)
        release(self.app, "backspace")
        self.run_for(1.5)


class BluntTest(HouseCase):
    def test_rolling_well(self):
        self.roll()
        self.assertIs(self.app.stack[-1], self.h)
        self.assertGreater(self.h.day.quality, 0.9)
        self.assertEqual((self.life.jar, self.day_left()), (2, 100.0))
        self.assertIn("perfect", self.app.speech.last)
        self.assertEqual(len(self.made("grind")), house.TURNS)

    def day_left(self):
        return self.h.day.left["blunt"]

    def test_smoking_it_by_the_window(self):
        self.roll()
        self.use(22.0)
        self.assertTrue(self.h.window)
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.assertEqual(len(self.made("lighter")), 1)
        self.app.settings["coughs"] = 1
        self.smoke(2.0)
        self.assertGreater(self.h.day.score, 40)
        self.assertGreater(self.app.high, 0.1)
        self.assertLess(self.day_left(), 90)
        self.assertLess(self.h.alert, house.SNIFF)
        press(self.app, "down")
        self.assertFalse(self.h.lit)
        self.assertEqual(self.h.current(), "blunt", "there's some left")

    def test_your_mom_with_the_window_shut(self):
        self.roll()
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.assertTrue(self.run_for(40, lambda: self.h.mom is not None))
        self.assertTrue(any(x in talk.MOM_SMELLS for x in self.heard()))
        self.run_for(8)
        self.assertLess(self.day_left(), 40, "she had most of it")
        self.assertEqual((self.life.jar, self.h.day.score), (2, 20))
        self.run_for(20)
        self.assertIsNone(self.h.mom, "she goes back")

    def test_stubbing_it_out_in_time(self):
        self.roll()
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.run_for(40, lambda: self.h.mom is not None)
        press(self.app, "down")
        self.use(24.5)
        self.choose("Hide the blunt")
        self.run_for(12)
        self.assertEqual(len(self.life.stash), 1)
        self.assertTrue(any(x in talk.MOM_SUSPECTS for x in self.heard()))
        self.assertEqual(self.life.jar, 2)

    def test_nothing_to_roll(self):
        self.life.jar = 0
        self.use(17.0)
        self.assertIn("nothing to roll", self.app.speech.last)


class HouseTest(HouseCase):
    def test_the_fridge_the_shoebox_and_mom(self):
        self.app.high = 0.5
        self.use(3.0)
        self.assertEqual(self.h.day.score, 60)
        self.app.high = 0.0
        self.use(5.5)
        self.choose("What's up?")
        self.tick()
        self.assertIn(talk.MOM_TALKS[0], self.heard())
        press(self.app, "escape")
        self.life.points = SHOP["speakers"][1] + 100
        self.use(24.5)
        self.choose("Studio speakers")
        self.assertEqual((self.life.points, self.life.owned), (100, ["speakers"]))
        self.use(24.5)
        self.choose("A steel cane")
        self.assertEqual(self.life.owned, ["speakers"], "too dear")

    def test_making_a_sounder_and_hearing_it_on_the_news(self):
        self.life.day = 3  # a Monday
        self.use(19.5)
        self.choose("Hide a cough")
        self.choose("Beat")
        press(self.app, "escape")
        self.choose("Say something over it")
        for c in "yo":
            press(self.app, c, char=c)
        press(self.app, "return")
        self.choose("Tune")
        self.choose("Write your own")
        press(self.app, "right")
        press(self.app, "up")
        press(self.app, "delete")
        press(self.app, "return")
        press(self.app, "escape")
        self.choose("Play it")
        self.tick()
        self.assertIn("sounder", self.heard())
        self.choose("Send it")
        song = self.life.song
        self.assertEqual((song["shout"], song["cough"], song["notes"][:3]), ("yo", True, [7, -1, 4]))
        self.use(27.5)
        press(self.app, "return")
        s = self.app.stack[-1]
        self.assertIsInstance(s, school.School)
        self.assertEqual(self.life.day, 4)
        self.quiet_phone()
        s.principal.calm = 1e9
        self.engine.made.clear()
        self.run_for(45)  # the day's own news comes first
        self.assertIn("Good morning. This is the news.", self.heard())
        self.assertIn("sounder", self.heard())
        self.assertIn("yo", self.heard())
        self.assertEqual(s.day.score, 50 + 75 + 40 + 100)
        self.assertIsNone(self.life.song)

    def test_going_to_bed_banks_the_evening(self):
        self.life.day = 3
        self.h.day.score = 70
        self.life.points = self.life.today = 500
        self.app.high = 0.9
        self.use(27.5)
        press(self.app, "return")
        s = self.app.stack[-1]
        self.assertEqual((self.life.points, self.life.day, self.life.home), (570 + LUNCH_MONEY, 4, False))
        self.assertEqual(self.app.settings["best_day"], 570)
        self.assertGreater(s.day.t, 40, "slept in")
        self.assertEqual((s.day.score, s.day.cash), (0, 570 + LUNCH_MONEY), "lunch money spends like the rest")


class LifeTest(unittest.TestCase):
    def test_it_comes_back_and_a_broken_one_starts_again(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "save.json"
            a = Life.load(path)
            a.day, a.points, a.owned, a.song = 4, 77, ["cane"], sounder.new_song()
            a.save()
            b = Life.load(path)
            self.assertEqual((b.day, b.points, b.owned, b.song), (4, 77, ["cane"], sounder.new_song()))
            b.expelled()
            self.assertEqual(Life.load(path).day, 1)
            path.write_text('{"day": "many", "money": 5, "nonsense": 1}', encoding="utf-8")
            c = Life.load(path)
            self.assertEqual((c.day, c.points), (1, 50), "an old save's dollars are ten points each")
            path.write_text("[]", encoding="utf-8")
            self.assertEqual(Life.load(path).day, 1)

    def test_moving_up(self):
        life, day = Life(), Day(random.Random(1))
        self.assertEqual(life.rank, 0)
        day.jobs = 50
        self.assertIn(RANKS[2][1], life.bring_home(day))
        self.assertEqual(life.rank, 2)

    def test_a_clean_day_forgives_a_strike(self):
        life = Life(strikes=2)
        day = Day(random.Random(1), life)
        self.assertEqual(day.strikes, 2)
        life.sleep(day)
        self.assertEqual(life.strikes, 1)
        day = Day(random.Random(1), life)
        day.caught("yart")
        life.bring_home(day)
        life.sleep(day)
        self.assertEqual((life.strikes, life.gone), (2, ["yart"]))

    def test_the_same_sounder_is_worth_less(self):
        song = sounder.new_song()
        self.assertGreater(sounder.worth(song, None)[0], sounder.worth(song, song)[0])
        self.assertTrue(sounder.fits(song))
        self.assertFalse(sounder.fits({"beat": 1}))


class PhoneTest(HouseCase):
    def test_texting_somebody(self):
        self.h.day.left["geekbar"] = 43.0
        press(self.app, "p")
        self.choose("Devin")
        self.choose("Send a text")
        self.choose("What percent")
        self.assertEqual(self.app.speech.last, "Sent.")
        self.run_for(5)
        self.assertIn("43 percent", self.app.speech.last)
        self.assertEqual(len(self.made("phone")), 1)

    def test_everything_you_can_say_has_answers_in_every_state(self):
        for contact in [*phone.CONTACTS, phone.CART]:
            for topic in contact.topics:
                for gone, jar, waiting in ((set(), 0, []), ({"geekbar"}, 2, ["yart"])):
                    self.h.day.gone, self.life.jar, self.h.day.volume_23 = gone, jar, waiting
                    for _ in range(3):
                        self.assertTrue(self.app.phone.reply(self.h, contact, topic))
            fixed = next(t for t in contact.topics if not callable(t[1]) and len(t[1]) > 1)
            a, b = (self.app.phone.reply(self.h, contact, fixed) for _ in range(2))
            self.assertNotEqual(a, b)

    def test_facetime_talks_in_their_voice(self):
        press(self.app, "p")
        self.choose("Mama Johnson")
        self.choose("FaceTime")
        press(self.app, "return")
        self.assertEqual(self.app.phone.logs["tvi"], [], "still ringing")
        self.run_for(5)
        self.assertTrue(any(x in phone.CONTACTS[1].hello for x in self.heard()))
        self.choose("I got caught")
        self.run_for(2.5)  # after their hello: one line at a time
        answers = dict(phone.CONTACTS[1].topics)["I got caught"]
        self.assertTrue(any(x in answers for x in self.heard()))
        press(self.app, "tab")
        self.assertIn(self.app.speech.last, answers)
        press(self.app, "escape")
        self.assertNotIsInstance(self.app.stack[-1], phone.Call)

    def test_people_text_you_first_but_not_during_class(self):
        p = self.app.phone
        p.next = 0.5
        self.run_for(1)
        self.assertEqual(len(p.unread), 1)
        self.h.lesson = object()
        p.next = 0.5
        self.run_for(5)
        self.assertEqual(sum(map(len, p.logs.values())), 1)


class OutsideCase(HouseCase):
    def setUp(self):
        super().setUp()
        self.go_out()

    def go_out(self):
        self.use(1.0)
        self.o = self.app.stack[-1]
        self.assertIsInstance(self.o, outside.Outside)
        self.o.people = [p for p in self.o.people if p.kind == "cart"]
        for r in self.o.roads:
            r.next = 1e9

    def there(self, x):
        self.o.x, self.o.near = x, None
        press(self.app, "return")

    def home(self):
        self.there(1.0)
        self.assertIs(self.app.stack[-1], self.h)


class OutsideTest(OutsideCase):
    def test_out_and_back_banks_what_you_found(self):
        self.assertEqual((self.life.points, self.o.day.score, self.o.day.cash), (100, 0, 100))
        self.o.day.score = 50
        self.o.day.cash += 7
        self.home()
        self.assertEqual((self.life.points, self.life.today, self.h.day.score, self.h.day.cash), (157, 57, 0, 157))
        self.assertIn("safe", self.app.speech.last)

    def test_stopping_there_goes_to_the_main_menu_with_everything(self):
        press(self.app, "escape")
        self.choose("Stop here")
        self.assertEqual((self.life.money, self.app.stack), (100, []))

    def test_being_good_to_the_crackhead_gets_you_the_can(self):
        self.there(61.0)
        self.assertFalse(self.life.gun)
        for trip in range(2):
            self.there(outside.CORNER)
            self.choose("Talk")
            self.assertIsInstance(self.app.stack[-1], phone.FaceToFace)
            self.choose("Tell me about the boat")
            self.choose("Got any advice")
            self.choose("Say goodbye")
            self.choose("Share")
            self.there(outside.CORNER)
            self.choose("Share")
            self.home()
            self.go_out()
        self.assertEqual(self.life.trust, street.TRUST)
        self.there(61.0)
        self.assertEqual((self.life.gun, self.life.rounds), (True, 6))

    def test_the_gun_scares_robbers_and_brings_the_police(self):
        press(self.app, "g")
        self.assertIn("don't have a gun", self.app.speech.last)
        self.life.gun, self.life.rounds = True, 1
        self.o.x, self.o.facing = 50.0, 1
        self.o.people.append(street.Stranger("robber", 56.0, self.rng))
        press(self.app, "g")
        self.assertEqual(self.app.sounds.played.count("dat/stp"), 0, "not sounds.dat's: it isn't a pistol")
        self.assertIn(("fx", "shot"), [m[:2] for m in self.engine.made], "the made pistol")
        self.assertGreater(self.o.day.cash, 29)
        release(self.app, "g")
        press(self.app, "g")
        self.assertEqual(self.app.speech.last, "Empty.")
        self.assertTrue(self.run_for(10, lambda: self.o.cop))
        self.run_for(0.2)
        self.assertTrue(any(x in talk.STOP for x in self.heard()))
        self.assertGreater(len(self.made("siren")), 0)

    def test_the_police_catch_you_if_you_stand_there(self):
        self.life.gun, self.life.rounds = True, 5
        self.o.x = 50.0
        self.o.crime(1, 0.1)
        self.there(53.0)  # in a menu, in the store
        self.assertTrue(self.run_for(20, lambda: self.app.stack[-1] is self.h))
        self.assertEqual((self.life.gun, self.life.points), (False, 100), "they take what's on you, not the shoebox")
        self.assertIn("Your mom drives you home", self.app.speech.last)

    def test_you_can_outrun_them_or_hide(self):
        self.o.x = 68.0
        self.o.crime(1, 0.1)
        self.run_for(0.2)
        press(self.app, "left shift")
        press(self.app, "left")
        self.assertTrue(self.run_for(30, lambda: not self.o.wanted or "left" not in self.o.held))
        self.assertFalse(self.o.wanted, "lost before the first road")
        release(self.app, "left")
        self.o.x = 61.0
        self.o.crime(1, 0.1)
        self.run_for(0.2)
        self.there(61.0)
        self.assertTrue(self.o.hidden)
        self.assertTrue(self.run_for(15, lambda: not self.o.wanted))

    def test_the_gun_never_goes_to_school(self):
        self.life.gun, self.life.rounds, self.life.day = True, 6, 3
        self.home()
        self.use(27.5)
        press(self.app, "return")
        s = self.app.stack[-1]
        self.assertIsInstance(s, school.School)
        press(self.app, "g")
        self.assertEqual((self.life.rounds, self.made("shot")), (6, []))


class DriveTest(OutsideCase):
    def setUp(self):
        super().setUp()
        self.there(34.0)
        self.choose("Get in")
        self.d = self.app.stack[-1]
        self.assertIsInstance(self.d, drive.Drive)

    def robot(self, seconds):
        """Drives by what can be heard: the rattle and the horns."""
        d = self.d

        def hold(k, on):
            if on != (k in d.held):
                (press if on else release)(self.app, k)

        for _ in range(int(seconds * 30)):
            if self.app.stack[-1] is not d:
                return
            hold("up", True)
            goal = -0.3 * d.oncoming[0] if d.oncoming else 0.0
            off = d.y - goal
            hold("left", off > 0.15)
            hold("right", off < -0.15)
            self.tick()

    def test_it_can_be_driven_to_the_garage(self):
        self.robot(120)
        self.assertIs(self.app.stack[-1], self.o)
        self.assertIn("The garage", self.app.speech.last)
        self.assertEqual(self.d.wrecks, 0)
        self.assertGreaterEqual(self.o.day.score, drive.PAYS + 100)
        self.assertGreater(len(self.made("gear5")), 5)
        self.assertGreater(len(self.made("horn")), 1)
        self.there(34.0)
        self.assertIn("empty space", self.app.speech.last)

    def test_not_steering_wrecks_it(self):
        press(self.app, "up")
        self.run_for(120, lambda: self.app.stack[-1] is not self.d)
        self.assertEqual(self.d.wrecks, drive.WRECKS)
        self.assertFalse(self.o.fighting)

    def test_the_police_catch_a_slow_car(self):
        self.d.seconds = drive.POLICE_AFTER
        self.assertTrue(self.run_for(10, lambda: self.app.stack[-1] is self.h))
        self.assertIn("calling your mother", self.app.speech.last)


class MashTest(HomeCase):
    def test_mashing_keys_through_whole_evenings(self):
        keys = ["left", "right", "left", "up", "down", "return", "space", "backspace", "left shift", "v", "l", "o", "r", "p", "g", "escape", "tab"]
        nights = 0
        for seed in range(25):
            self.setUp()
            rng = self.rng = random.Random(seed)
            life = self.life = Life(day=1 + seed % 6)
            day = Day(rng, life)
            day.cash = 30
            self.app.push(street.Street(life, day, "", rng, Now))
            down = set()
            for _ in range(9000):
                if not self.app.stack:
                    break
                top = self.app.stack[-1]
                if rng.random() < 0.3:
                    k = rng.choice(keys)
                    if k == "p" and rng.random() < 0.9:
                        continue
                    if isinstance(top, (sounder.LiveEntry, phone.Call)) or getattr(top, "title", "") == "Phone":
                        k = rng.choice(["escape", k])
                    if k == "escape" and isinstance(top, (street.Street, house.House, school.School)):
                        continue
                    if getattr(top, "title", "") == "Paused":
                        self.app.pop()
                    elif k in down:
                        release(self.app, k)
                        down.discard(k)
                    else:
                        press(self.app, k)
                        down.add(k)
                if rng.random() < 0.01 and self.app.stack and isinstance(self.app.stack[-1], (street.Street, house.House)):
                    here = self.app.stack[-1]
                    here.x = rng.choice([p.x for p in here.level.places])
                self.tick(1 / 10)
                self.assertGreaterEqual(life.money, 0)
                self.assertGreaterEqual(life.jar, 0)
                self.assertGreaterEqual(day.cash, 0)
            nights += life.day - (1 + seed % 6)
        self.assertGreater(nights, 2)  # there are a lot of places to wander off to now


if __name__ == "__main__":
    unittest.main()


class DreamTest(HouseCase):
    def setUp(self):
        super().setUp()
        from delinquent_game import dreams
        self.dreams = dreams
        self.folder = Path(tempfile.mkdtemp())
        self.listed = [{"file": f"ep{e}_{k}.ogg", "episode": f"anime_ep{e}", "title": "A scene", "seconds": 3.0} for e in (1, 2, 3) for k in (1, 2)]
        for p in self.listed:
            (self.folder / p["file"]).write_bytes(b"")
        (self.folder / "dreams.json").write_text(json.dumps(self.listed), encoding="utf-8")
        self.engine.load = lambda path: path
        self.engine.play = lambda key, **kw: self.engine.made.append(("play", key)) or len(self.engine.made)

    def test_two_or_three_scenes_from_different_episodes(self):
        for seed in range(20):
            chosen = self.dreams.pick(random.Random(seed), self.dreams.pieces(self.folder))
            self.assertIn(len(chosen), (2, 3))
            self.assertEqual(len({c["episode"] for c in chosen}), len(chosen))

    def plays(self, what="play"):
        return sum(1 for m in self.engine.made if m[0] == what)

    def dream(self, chosen):
        woke = []
        d = self.dreams.Dream(chosen, lambda: woke.append(1) or self.h, self.folder)
        self.app.push(d)
        return d, woke

    def test_it_plays_them_one_after_another_and_wakes_you(self):
        d, woke = self.dream(self.listed[:2])
        self.assertIn("dream", self.app.speech.last)
        self.run_for(2.6)
        self.assertEqual(self.plays(), 1)
        self.run_for(4.8)
        self.assertEqual(self.plays(), 2)
        self.assertFalse(woke)
        self.run_for(5.0)
        self.assertTrue(woke)
        self.assertIs(self.app.stack[-1], self.h)

    def test_right_skips_and_enter_wakes_you(self):
        d, woke = self.dream(self.listed[:3])
        self.run_for(2.6)
        press(self.app, "right")
        self.run_for(0.5)
        self.assertEqual(self.plays(), 2)
        self.assertIsNotNone(d.playing, "the second one, a long way before the first had ended")
        press(self.app, "return")
        self.assertTrue(woke)

    def test_every_night_you_dream_before_the_morning(self):
        self.app.settings["dreams"] = 2
        old = self.dreams.FOLDER
        self.dreams.FOLDER = self.folder
        try:
            self.use(27.5)
            press(self.app, "return")
            self.assertIsInstance(self.app.stack[-1], self.dreams.Dream)
            press(self.app, "return")
            self.assertNotIsInstance(self.app.stack[-1], self.dreams.Dream)
        finally:
            self.dreams.FOLDER = old
