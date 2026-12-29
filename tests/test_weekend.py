"""Hums, nicotine, your family's weekend, Guitar Center, the TVI's phone and your IEP."""

import random
import unittest

from test_bench import Paper
from test_home import HouseCase, HomeCase
from test_places import choose
from test_school import SchoolCase
from test_science import Now

from delinquent_game import app as app_module
from delinquent_game import closet, crowd, family, guitar, house, outside, phone, science, strip, talk, world
from delinquent_game.life import JAR, Life
from fakes import press, release


class Hum(Paper):
    text = "hum"

    def __init__(self, *args):
        pass


class HumTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.app.room_tone = lambda name, seed: Hum()
        self.gains = {}
        self.engine.sound_gain = lambda i, g: self.gains.__setitem__(i, g)

    def settle(self, room):
        for _ in range(60):
            self.tick()
            if self.app.maker:
                self.app.hums[self.app.top("tone")].result()
        self.assertEqual(list(self.app.humming), [room])
        return self.app.humming[room][1]

    def test_every_room_has_one_and_the_bathroom_is_the_loudest(self):
        loud = {}
        for room, tone in (("school", "hallway"), ("bathroom", "bathroom"), ("office", "office"), ("cafeteria", "cafeteria"), ("music", "music"), ("club", "classroom"), ("gym", "gym")):
            self.put(2.0, 0.0, room)
            loud[tone] = self.settle(tone)
        self.assertEqual(max(loud, key=loud.get), "bathroom")
        self.assertGreater(min(loud.values()), 0)
        self.assertEqual(set(app_module.HUMS), set(loud) | {"house", "street", "night", "chicken", "guitar"})

    def test_class_has_an_air_conditioner_and_the_menu_does_not(self):
        self.period(1)
        self.s.go_to_class()
        self.assertIsInstance(self.app.stack[-1], science.Science)
        self.settle("classroom")
        self.app.stack.clear()
        self.app.stack.append(type("Menu", (), {"update": lambda *a: None})())
        self.run_for(2)
        self.assertEqual(self.app.humming, {})

    def test_it_can_be_turned_off(self):
        self.app.settings["hum"] = 0.0
        self.assertEqual(self.settle("hallway"), 0.0)


class NicotineTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()

    def test_it_makes_you_quick_and_the_yart_does_not(self):
        self.app.toke("yart", 5)
        self.assertEqual(self.app.quick(), 1.0)
        self.app.toke("geekbar", 5)
        self.assertGreater(self.app.quick(), 1.1)
        press(self.app, "right")
        self.tick()
        self.assertLess(self.s.wait, 0.5)

    def hurl(self):
        self.app.toke("geekbar", 11)
        self.assertIn("watering", self.app.speech.last)
        self.app.toke("geekbar", 5)
        self.run_for(3)

    def test_too_much(self):
        self.day.score = 100
        self.hurl()
        self.assertEqual(self.day.score, 70)
        self.assertIn(("fx", "hurl"), self.engine.made)
        self.assertLess(self.app.nic, 0.2)

    def test_on_the_principal(self):
        self.s.principal.x, self.s.principal.height, self.s.principal.room = self.s.x + 1, 0.0, "school"
        self.s.principal.walk = lambda dt: False
        self.hurl()
        self.assertEqual((self.day.score, self.day.strikes), (500, 0))

    def test_in_class_gets_you_out_of_it(self):
        self.period(1)
        self.s.go_to_class()
        self.hurl()
        self.assertIs(self.app.stack[-1], self.s)
        self.assertTrue(self.day.hall_pass)
        self.assertIn("back row", self.app.speech.last)

    def test_food_helps(self):
        self.app.toke("geekbar", 10)
        self.app.sober_up(0.6)
        self.assertLess(self.app.nic, 0.3)


class KretekTest(HouseCase):
    def test_lighting_one(self):
        self.life.kreteks = 2
        while self.h.current() != "kretek":
            press(self.app, "v")
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.assertEqual((self.life.kreteks, len(self.made("lighter"))), (1, 1))
        self.h.alert = 0.5
        self.smoke(2.0)
        self.assertGreater(len(self.made("clove")), 5)
        self.assertGreater(self.h.day.score, 50)
        self.run_for(10)
        self.assertLess(self.h.alert, 0.2)

    def test_the_principal_thinks_it_is_a_ham(self):
        case = SchoolCase("run")
        case.begin(3)
        case.s.vape, case.s.phase, case.s.pulled = "kretek", "exhaling", 2.0
        case.s.seen(5.0)
        self.assertEqual((case.day.strikes, case.day.score), (0, 100))


class StoveTest(HouseCase):
    def test_it_is_only_for_sundays(self):
        self.assertFalse(self.life.sunday)
        self.use(family.STOVE)
        self.assertIs(self.app.stack[-1], self.h)
        self.assertIn("steaks are for Sunday", self.app.speech.last)
        self.assertEqual(self.life.cooked, 0)


class SundayCase(HouseCase):
    def setUp(self):
        super().setUp()
        self.life.day = 2
        self.assertTrue(self.life.sunday)

    def church(self):
        self.assertTrue(self.run_for(160, lambda: not self.h.alone))


class SundayTest(SundayCase):
    def test_the_house_to_yourself_until_mass_is_over(self):
        self.use(5.5)
        self.assertIn("at Mass", self.app.speech.last)
        self.use(family.STOVE)
        self.assertIn("Nobody's home", self.app.speech.last)
        self.h.rolled_one(0.9)
        self.h.lit = True
        self.run_for(20)
        self.assertEqual(self.h.alert, 0.0)
        self.church()
        self.run_for(1)
        self.assertTrue(any(x in talk.FROM_MASS for x in self.heard()))

    def steak(self):
        self.use(family.STOVE)
        self.assertTrue(self.run_for(60, lambda: self.app.stack[-1] is self.h))

    def test_steaks_and_a_kretek_for_the_cook(self):
        self.church()
        before = self.life.kreteks
        self.steak()
        self.assertEqual((self.h.day.score, self.life.kreteks), (200, before + 1))
        self.assertIn("from Bali", self.app.speech.last)
        self.run_for(3)
        self.assertTrue(any(x in talk.MOM_KRETEK for x in self.heard()))
        self.use(family.STOVE)
        self.assertIn("already cooked", self.app.speech.last)

    def test_skipping_them(self):
        self.church()
        self.use(family.STOVE)
        press(self.app, "return")
        self.assertIs(self.app.stack[-1], self.h)
        self.assertEqual(self.life.cooked, self.life.day)

    def test_being_late(self):
        self.h.day.back, self.h.day.out = True, family.TOO_LATE + 1
        self.steak()
        self.assertEqual((self.h.day.score, self.life.kreteks), (40, 0))
        self.assertTrue(any("boiling" in x for x in self.heard()))

    def test_the_bong_goes_round(self):
        self.use(family.COUCH)
        self.assertIn("Steaks first", self.app.speech.last)
        self.life.cooked = self.life.day
        self.life.cables = 3
        self.use(family.COUCH)
        b = self.app.stack[-1]
        self.assertIsInstance(b, family.BongPass)
        for lap in range(family.LAPS):
            self.assertTrue(self.run_for(60, lambda: b.mine), lap)
            press(self.app, "space")
            self.run_for(family.KNOCK + 0.3)
            release(self.app, "space")
        self.assertIs(self.app.stack[-1], self.h)
        self.assertEqual(b.cleared, family.LAPS)
        self.assertEqual(self.h.day.score, sum(30 + 10 * k for k in range(1, 6)))
        self.assertIn("Most cables: you, with 3", self.app.speech.last)
        self.assertEqual(sum("80 points" in x for x in self.app.speech.said), 1, "the last one is only said once")
        self.run_for(4)
        self.assertGreater(self.app.high, 0.6)
        self.use(5.5)
        choose(self.app, "What's up?")
        self.run_for(0.2)
        self.assertIn(self.heard()[-1], talk.MOM_HIGH)
        press(self.app, "escape")
        for name in ("bong0", "bong1", "bong2", "bong3"):
            self.assertTrue(self.made(name), name)
        self.use(family.COUCH)
        self.assertIn("next Sunday", self.app.speech.last)

    def test_any_day_your_mom_breaks_it_out(self):
        self.life.day = 3
        self.use(family.COUCH)
        self.assertIn("Ask her", self.app.speech.last)

    def test_monday_comes_after(self):
        self.app.high = 0.9
        self.use(27.5)
        press(self.app, "return")
        self.assertEqual(self.life.weekday, "Monday")
        self.assertGreater(self.app.stack[-1].day.t, 40)


class SisterTest(HouseCase):
    def test_she_leaves_an_iou(self):
        taken = 0
        for seed in range(12):
            self.setUp()
            self.life.day = 3
            self.h.rng = random.Random(seed)
            self.life.stash = [[100, 0.9], [50, 0.5]]
            self.use(27.5)
            press(self.app, "return")
            taken += self.life.ious
            self.assertEqual(len(self.life.stash) + self.life.ious, 2)
        self.assertTrue(0 < taken < 12)

    def test_talking_to_her(self):
        self.use(9.6)
        self.assertIsInstance(self.app.stack[-1], phone.FaceToFace)
        choose(self.app, "We did Leviticus")
        self.run_for(2.5)  # after their hello: one line at a time
        said = [h for h in self.heard() if h not in talk.MOM_HOME]  # your mom says what's up when you come in
        self.assertIn(said[-1], dict(phone.SISTER.topics)["We did Leviticus. In science"])


class GuitarCase(SundayCase):
    def setUp(self):
        super().setUp()
        self.use(1.0)
        self.o = self.app.stack[-1]
        self.assertIsInstance(self.o, outside.Outside)
        self.o.people = []
        for r in self.o.roads:
            r.next = 1e9
        self.o.x = 17.0
        press(self.app, "return")
        choose(self.app, "Guitar Center")
        self.g = self.app.stack[-1]
        self.assertIsInstance(self.g, guitar.GuitarCenter)
        self.g.reeds = False

    def at(self, x):
        self.g.x, self.g.near = x, None
        press(self.app, "return")


class GuitarTest(GuitarCase):
    def test_everybody_plays_at_once(self):
        self.run_for(20)
        for name in ("riff0", "pads", "strum"):
            self.assertGreater(len(self.made(name)), 2)

    def test_finishing_the_riff(self):
        self.at(guitar.RIFF)
        self.assertEqual(self.g.day.score, 100)
        self.engine.made.clear()
        self.run_for(7)
        self.assertEqual(self.made("riff0"), [], "they've all stopped")
        self.assertIn("There's more?", self.heard())
        self.at(guitar.RIFF)
        self.assertEqual(self.g.day.score, 100)

    def test_playing_until_they_stop(self):
        self.at(guitar.KEYS_AT)
        for k in range(60):
            c = "adgkfhlj"[k % 8]
            press(self.app, c)
            release(self.app, c)
        self.assertEqual(self.g.day.score, 150)
        self.assertGreater(self.g.quiet, 20)
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.g)

    def test_the_back_room(self):
        self.at(guitar.BACK)
        self.assertIn("Employees only", self.app.speech.last)
        self.at(guitar.COUNTER)
        choose(self.app, "Ask for left handed")
        self.g.reeds = True
        self.at(guitar.BACK)
        self.assertIsNone(self.g.tone)
        self.run_for(8)
        self.assertIn(talk.REEDS, self.heard())
        before = self.g.day.cash
        choose(self.app, "The warm one")
        self.assertEqual((self.life.stash, self.g.day.cash), ([[100, 0.95]], before - 120))
        self.assertEqual(self.g.tone, "guitar")

    def test_you_always_leave_with_a_cable(self):
        self.at(1.0)
        self.assertIs(self.app.stack[-1], self.o)
        self.assertEqual(self.life.cables, 1)

    def test_your_sister_texts_and_then_it_is_too_late(self):
        self.run_for(family.TOO_LATE + 5)
        texts = " ".join(self.app.speech.said)
        for _, text in talk.HUNGRY:
            self.assertIn(text, texts)
        self.assertGreater(self.g.day.out, family.TOO_LATE)

    def test_chick_fil_a_is_closed(self):
        self.at(1.0)
        self.o.near = None
        press(self.app, "return")
        choose(self.app, "The strip")
        s = self.app.stack[-1]
        self.assertIsInstance(s, strip.Strip)
        s.x = 43.0
        press(self.app, "return")
        self.assertEqual(s.room, "street")
        self.assertIn("closed", self.app.speech.last)


class PhoneCallTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.app.beat = lambda kind, seed: Paper(1, 1)

    def pick_up(self):
        self.put(closet.PHONE, 0.0, "office")
        self.assertTrue(self.run_for(12, lambda: self.s.caller))
        self.s.x = closet.PHONE
        press(self.app, "return")

    def test_the_state_hears_from_a_student(self):
        self.pick_up()
        self.assertIn(("fx", "ring"), self.engine.made)
        choose(self.app, "Let me let you speak")
        choose(self.app, "Something from the West")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual((self.day.score, self.s.life.state, self.s.life.coast), (100, 1, "west"))
        self.run_for(13)
        self.assertTrue(any(x in talk.STATE_COOL for x in self.heard()))
        self.s.called, self.s.caller = False, "state"
        press(self.app, "return")
        self.run_for(2.5)  # after their hello: one line at a time
        self.assertIn(talk.STATE_HELLO[1], self.heard())
        choose(self.app, "Let me let you speak")
        choose(self.app, "Something from the East")
        self.assertEqual(self.day.score, 250, "both coasts")

    def test_everybody_else(self):
        for call in closet.CALLS:
            for label, _, points in call[3]:
                self.s.called, self.s.caller, self.day.score = False, call, 0
                self.put(closet.PHONE, 0.0, "office")
                press(self.app, "return")
                choose(self.app, label)
                self.assertEqual(self.day.score, points)
        press(self.app, "return")
        self.assertIn("dial tone", self.app.speech.last)


class IepTest(SchoolCase):
    def add(self, thing):
        self.no_principal()
        self.put(21.8, 0.0, "office")
        press(self.app, "return")
        choose(self.app, closet.IEP[thing][0])
        self.assertEqual(self.s.iep, thing)

    def test_one_a_day(self):
        self.add("snacks")
        press(self.app, "return")
        self.assertIs(self.app.stack[-1], self.s)
        score = self.day.score
        self.period(2)
        self.assertEqual(self.day.score, score + 40)

    def test_what_they_do(self):
        self.add("unseen")
        self.assertLess(self.s.principal.sight, 4)
        self.period(2)
        self.assertLess(self.s.principal.sight, 5)
        self.begin(4)
        before = sum(p.seconds for p in self.day.periods)
        self.add("extended")
        self.assertGreater(sum(p.seconds for p in self.day.periods), before + 100)
        self.begin(5)
        self.add("cough")
        self.s.coughing = 2.0
        self.assertFalse(self.s.loud_cough())
        self.begin(6)
        self.add("leave")
        self.s.crowd.helper = [1, crowd.HELP_TIME, 6.0]
        self.run_for(2)
        self.assertIsNone(self.s.crowd.helper)


class AlenaTest(SchoolCase):
    def test_she_is_only_there_for_second_period_and_lunch(self):
        self.no_principal()
        where = []
        for n in range(9):
            self.period(n)
            where.append(self.s.alena and self.s.alena[0])
        self.assertEqual(where, [None, None, None, "office", "cafeteria", None, None, None, None])

    def test_she_deals_with_him(self):
        self.period(4)
        self.no_principal()
        self.s.bully = ("cafeteria", 17.0, 0.0)
        self.put(22.4, 0.0, "cafeteria")
        press(self.app, "return")
        choose(self.app, "That guy wants to fight me")
        self.assertIsNone(self.s.bully)
        self.run_for(2.5)  # after their hello: one line at a time
        self.assertTrue(any("volcano" in x for x in self.heard()))


class WholeWeekendTest(HomeCase):
    def test_saving_and_coming_back(self):
        life = Life(day=2, home=True, kreteks=1, jar=JAR)
        self.app.push(house.House(life, None, "", self.rng, Now))
        self.assertTrue(self.app.stack[-1].alone)
        self.app.stack.clear()
        life.cooked = 2
        self.app.push(house.House(life, None, "", self.rng, Now))
        self.assertFalse(self.app.stack[-1].alone)

    def test_everything_at_home_and_there_does_something(self):
        for name, cls in (("house", house.House), ("guitar", guitar.GuitarCenter)):
            for p in world.load(name).places:
                self.assertTrue(hasattr(cls, "use_" + p.to), p.to)

    def test_mashing_keys_all_weekend(self):
        keys = ["left", "right", "up", "down", "return", "return", "space", "backspace", "v", "l", "o", "r", "a", "f", "left shift", "escape"]
        for seed in range(30):
            self.setUp()
            rng = self.rng = random.Random(seed)
            life = Life(day=1 + seed % 2, home=True, jar=3, met_jar=True, points=600, kreteks=seed % 3, cooked=0)
            self.app.push(house.House(life, None, "", rng, Now))
            down = set()
            for _ in range(4000):
                if not self.app.stack:
                    break
                top = self.app.stack[-1]
                if rng.random() < 0.3:
                    k = rng.choice(keys)
                    if getattr(top, "title", "") == "Paused":
                        self.app.pop()
                    elif k == "escape" and isinstance(top, (outside.Street, house.House)):
                        continue
                    elif k in down:
                        release(self.app, k)
                        down.discard(k)
                    else:
                        press(self.app, k, char=k if len(k) == 1 else "")
                        down.add(k)
                if rng.random() < 0.02 and self.app.stack and self.app.stack[-1] is top and isinstance(top, (outside.Street, house.House)):
                    top.x = rng.choice([p.x for p in top.level.places if p.to != "bed"])
                self.tick(1 / 10)
                self.assertGreaterEqual(min(life.money, life.jar, life.kreteks), 0)


if __name__ == "__main__":
    unittest.main()
