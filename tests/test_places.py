"""Saturdays, the shoebox, sneaking out, Chick-fil-A, the TVI's closet and Dr. McMillan's room."""

import random
import tempfile
import unittest
from pathlib import Path

from test_bench import Paper
from test_home import HomeCase, HouseCase, OutsideCase
from test_school import SchoolCase
from test_science import Now

from delinquent_game import closet, house, music_room, outside, phone, school, street, strip, talk, title, world
from delinquent_game.life import WEEK, Life
from fakes import press, release


class Band(Paper):
    text = "band"
    seconds = 40.0

    def __init__(self, seed):
        pass


def choose(app, start):
    menu = app.stack[-1]
    menu.pos = next(i for i, it in enumerate(menu.items) if it.text().startswith(start))
    press(app, "return")


class VapeAndBluntTest(HouseCase):
    def test_v_goes_round_all_three_and_back(self):
        self.h.rolled_one(0.9)
        seen = [self.h.current()]
        for _ in range(3):
            press(self.app, "v")
            seen.append(self.h.current())
        self.assertEqual(seen[0], "blunt")
        self.assertEqual(seen[3], "blunt")
        self.assertEqual(set(seen), {"blunt", "geekbar", "yart"})

    def test_changing_from_a_lit_one_stubs_it_out(self):
        self.h.rolled_one(0.9)
        press(self.app, "backspace")
        release(self.app, "backspace")
        self.assertTrue(self.h.lit)
        press(self.app, "v")
        self.assertFalse(self.h.lit)
        self.assertIn("stub it out", self.app.speech.last)
        self.smoke(1.0)
        self.assertGreater(self.h.day.score, 0, "the vape works, with a blunt in your pocket")

    def test_with_the_vapes_taken(self):
        self.h.rolled_one(0.9)
        self.h.day.gone = {"geekbar", "yart"}
        press(self.app, "v")
        self.assertIn("only have the blunt", self.app.speech.last)
        self.h.day.gone = {"geekbar"}
        press(self.app, "v")
        self.assertEqual(self.h.current(), "yart")
        press(self.app, "v")
        self.assertEqual(self.h.current(), "blunt")

    def test_outside_too(self):
        self.h.rolled_one(0.9)
        self.use(1.0)
        for _ in range(5):
            press(self.app, "v")
        self.assertIn(self.app.stack[-1].current(), {"blunt", "geekbar", "yart"})


class ShoeboxTest(HouseCase):
    def test_hiding_and_taking_out(self):
        self.h.rolled_one(0.9)
        self.h.day.left["blunt"] = 60.0
        self.use(24.5)
        choose(self.app, "Hide the blunt")
        self.assertEqual((self.life.stash, self.h.blunt()), ([[60, 0.9]], False))
        self.h.rolled_one(0.4)
        self.use(24.5)
        choose(self.app, "Take out a blunt, 60 percent")
        self.assertIn("one out already", self.app.speech.last)
        choose(self.app, "Hide the blunt")
        self.use(24.5)
        choose(self.app, "Take out a blunt, 60 percent")
        self.assertEqual((self.h.day.left["blunt"], self.h.day.quality), (60.0, 0.9))
        self.assertEqual(self.life.stash, [[100, 0.4]])

    def test_your_mom_only_finds_what_is_not_hidden(self):
        self.h.rolled_one(0.9)
        self.h.alert = 2.0
        self.run_for(12)
        self.assertEqual(self.h.day.left["blunt"], 60.0, "she had some")
        self.h.rolled_one(0.9)  # goes in your pocket: you're holding the one she had some of
        self.h.put_away()
        self.h.alert = 2.0
        self.run_for(20)
        self.assertEqual(len(self.life.stash), 2, "both hidden, and she finds neither")

    def test_overnight(self):
        self.h.rolled_one(0.9)
        self.h.put_away()
        self.h.rolled_one(0.9)
        self.use(27.5)
        self.assertIn("sitting out", self.app.speech.last)
        press(self.app, "return")
        self.assertIn("nightstand", self.app.speech.last)
        self.assertEqual(len(self.life.stash), 1)

    def test_stopping_puts_it_away(self):
        self.h.rolled_one(0.9)
        press(self.app, "escape")
        choose(self.app, "Stop here")
        self.assertEqual((self.app.stack, len(self.life.stash)), ([], 1))


class WeekTest(HomeCase):
    def test_a_new_life_starts_on_a_monday_at_school(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "save.json"
            life = Life.load(path)
            self.assertEqual((life.day, life.weekday), (1, "Monday"))
            self.assertIsInstance(house.morning(life, self.rng, Now), school.School)
            life.day = 6
            life.save()
            self.assertEqual(Life.load(path).weekday, "Saturday")
            life.expelled()
            self.assertEqual(Life.load(path).weekday, "Monday")
            path.write_text('{"day": 17}', encoding="utf-8")
            self.assertEqual(Life.load(path).weekday, "Monday", "an old save keeps its days")
            path.write_text('{"day": 1}', encoding="utf-8")
            self.assertEqual(Life.load(path).weekday, "Saturday")

    def test_what_there_is_to_do_depends_on_the_day(self):
        said = {}
        for day in range(1, 8):
            h = house.House(Life(day=day, jar=2), None, "", self.rng, Now)
            said[h.life.weekday] = h.to_do()
        self.assertEqual(len(set(said.values())), 7)
        for w in ("Friday", "Saturday", "Sunday"):
            self.assertNotIn("sounder", said[w])
        self.assertIn("Eat something, roll one up, make tomorrow's news sounder, and go to bed.", said["Tuesday"])
        done = house.House(Life(day=4, song={"x": 1}), None, "", self.rng, Now)
        done.ate = 1
        self.assertTrue(done.to_do().endswith("Go to bed."))
        sunday = Life(day=2, cooked=2)
        self.assertIn("living room", house.House(sunday, None, "", self.rng, Now).to_do())
        sunday.passed = 2
        self.assertIn("School's tomorrow. Make tomorrow's news sounder", house.House(sunday, None, "", self.rng, Now).to_do())

    def test_a_saturday_is_at_home_with_money(self):
        h = house.morning(Life(), self.rng, Now)
        self.assertIsInstance(h, house.House)
        self.assertEqual((h.life.points, h.life.home), (house.ALLOWANCE, True))
        self.app.push(h)
        self.assertIn("Saturday", self.app.speech.last)

    def test_the_week(self):
        self.assertEqual([Life(day=d).weekday for d in range(1, 9)], [*WEEK, "Saturday"])
        for d in range(3, 8):
            self.assertIsInstance(house.morning(Life(day=d), self.rng, Now), school.School)
        self.assertIsInstance(house.morning(Life(day=8), self.rng, Now), house.House)

    def test_going_to_bed_on_friday(self):
        self.life = Life(day=7, home=True, today=300)
        self.app.push(house.House(self.life, None, "", self.rng, Now))
        self.app.stack[-1].x = 27.5
        press(self.app, "return")
        press(self.app, "return")
        self.assertIsInstance(self.app.stack[-1], house.House)
        self.assertEqual((self.life.day, self.life.today), (8, 0))

    def test_the_main_menu_says_so(self):
        real = title.Life.load
        try:
            for life, words in ((Life(), "Wake up"), (Life(day=3), "Monday"), (Life(day=2), "It's Sunday"), (Life(day=3, home=True), "Go home")):
                title.Life.load = lambda life=life: life
                self.assertIn(words, title.Continue().text())
        finally:
            title.Life.load = real


class StripTest(OutsideCase):
    """By bus, on a Saturday."""

    def setUp(self):
        super().setUp()
        self.there(17.0)
        choose(self.app, "The strip")
        self.s = self.app.stack[-1]
        self.assertIsInstance(self.s, strip.Strip)
        self.s.people = []
        self.s.roads[0].next = 1e9

    def at(self, x):
        self.s.x, self.s.near = x, None
        press(self.app, "return")

    def test_there_and_home_again_keeps_what_you_did(self):
        self.s.day.score = 90
        self.at(1.0)
        self.assertIs(self.app.stack[-1], self.o)
        self.home()
        self.assertEqual(self.life.points, 100 + 90)

    def test_the_bench(self):
        self.at(34.0)
        self.assertIn(0, self.s.friends, "Devin is off on Saturdays")
        choose(self.app, "Sit down")
        self.assertEqual(self.s.day.score, 25)
        left = self.s.day.left[self.s.current()]
        self.at(34.0)
        choose(self.app, "Pass it")
        self.assertLess(self.s.day.left[self.s.current()], left)
        for _ in range(len(talk.DARES) + 1):
            self.at(34.0)
            choose(self.app, "Take a dare")
        self.assertIn("out of dares", self.app.speech.last)
        self.assertTrue(self.s.birthday)

    def test_eating_and_thanking_them_until_they_crack(self):
        self.at(43.0)
        self.assertEqual(self.s.room, "chicken")
        self.at(6.0)
        choose(self.app, "A chicken sandwich")
        self.assertEqual(self.s.day.cash, 100 - strip.MENU[0][1])
        choose(self.app, "Say thank you")
        for _ in range(len(talk.PLEASURE) - 2):
            press(self.app, "return")
        self.assertIn("broke them", self.app.speech.last)
        score = self.s.day.score
        press(self.app, "return")
        self.assertEqual(self.s.day.score, score, "once is enough")
        press(self.app, "escape")
        self.assertEqual(len(self.s.bag), 2)
        self.at(11.0)
        self.run_for(10)
        self.assertEqual((self.s.bag, self.s.day.score), ([], score + 80))
        self.assertGreater(len(self.made("munch")), 3)

    def test_the_road_is_not_inside(self):
        self.at(43.0)
        self.s.x = 15.5
        press(self.app, "right")
        self.run_for(2)
        release(self.app, "right")
        self.assertNotIn("Curb", self.app.speech.last)
        self.at(1.0)
        self.assertEqual((self.s.room, self.s.x, len(self.s.roads)), ("street", 43.0, 1))

    def test_vaping_inside_gets_you_walked_out(self):
        self.at(43.0)
        press(self.app, "backspace")
        self.run_for(1)
        release(self.app, "backspace")
        self.run_for(2)
        self.assertEqual((self.s.room, self.s.day.score), ("street", 0))

    def test_the_shopping_cart_and_the_slide(self):
        self.at(57.0)
        self.run_for(6)
        self.assertGreater(len(self.made("cart")), 3)
        self.at(43.0)
        self.at(15.5)
        self.at(15.5)
        self.assertEqual(self.s.day.score, 110)

    def test_stopping_there_keeps_everything(self):
        self.s.day.score = 40
        press(self.app, "escape")
        choose(self.app, "Stop here")
        self.assertEqual((self.app.stack, self.life.points), ([], 100 + 40))


class SneakingOutTest(SchoolCase):
    def out(self, period=0):
        if period:
            self.period(period)
        self.put(10.5, 0.0, "bathroom")
        self.s.inside, self.s.check_in = 0.0, 1e9
        press(self.app, "return")
        o = self.app.stack[-1]
        self.assertIsInstance(o, strip.Strip)
        o.people = []
        o.roads[0].next = o.curious = 1e9
        self.app.phone.next = 1e9
        return o

    def test_the_day_goes_on_without_you(self):
        o = self.out()
        self.run_for(125)
        self.assertEqual(self.day.now, 1)
        self.assertTrue(any("that was the bell" in x for x in self.app.speech.said))
        self.assertEqual(o.risk_here, 1.5)
        self.day.score = 500
        self.run_for(180)
        self.assertEqual((self.day.skipped, self.day.score), (1, 400))
        o.x = 1.0
        press(self.app, "return")
        choose(self.app, "Back through the bathroom window")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.s.room, "bathroom")

    def test_the_principal_is_sometimes_at_the_sinks(self):
        ends = set()
        for seed in range(20):
            self.begin(seed)
            o = self.out(1)
            o.x = 1.0
            press(self.app, "return")
            choose(self.app, "Back through the bathroom window")
            ends.add(type(self.app.stack[-1]).__name__)
        self.assertEqual(ends, {"School", "Science"})

    def test_the_police_take_you_back_to_class(self):
        o = self.out(1)
        self.day.score = 300
        o.curious = 0.1
        self.assertTrue(self.run_for(60, lambda: self.app.stack[-1] is not o))
        self.assertEqual(type(self.app.stack[-1]).__name__, "Science")
        self.assertLessEqual(self.day.score, 200)
        self.assertEqual(self.day.strikes, 0)

    def test_chick_fil_a_hides_you(self):
        o = self.out(1)
        o.x = 43.0
        o.crime(1, 0.1)
        self.run_for(0.3)
        self.assertIsNotNone(o.cop)
        press(self.app, "return")
        self.assertEqual(o.room, "chicken")
        self.assertTrue(self.run_for(10, lambda: not o.wanted))

    def test_staying_out_past_the_last_bell(self):
        o = self.out(8)
        self.run_for(95, lambda: self.app.stack[-1] is not o)
        self.tick()
        self.assertIsInstance(self.app.stack[-1], street.Street)
        self.assertIn("without you", " ".join(self.app.speech.said))

    def test_stopping_there(self):
        self.out()
        press(self.app, "escape")
        choose(self.app, "Stop here")
        self.assertEqual(self.app.stack, [])


class ClosetCase(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()

    def at(self, x):
        self.put(x, 0.0, "office")
        press(self.app, "return")

    def type(self, text):
        for c in text:
            press(self.app, "return" if c == "\n" else c, char=c)
            release(self.app, "return" if c == "\n" else c)
        self.tick()


class ComputerTest(ClosetCase):
    def test_fixing_it(self):
        self.at(closet.COMPUTER)
        says, tries = self.s.tickets[0]
        choose(self.app, tries[1][0])
        self.assertIn("still doesn't work", self.app.speech.last)
        choose(self.app, tries[0][0])
        self.assertIs(self.app.stack[-1], self.s)
        self.assertEqual(self.day.score, closet.FIXED + closet.PAY - closet.BLAME)
        for _ in range(2):
            self.at(closet.COMPUTER)
            choose(self.app, self.s.tickets[0][1][0][0])
        self.at(closet.COMPUTER)
        self.assertIs(self.app.stack[-1], self.s, "nothing left to fix")


class MachinesTest(ClosetCase):
    def test_the_calculator(self):
        self.at(closet.CLOSET)
        choose(self.app, "The talking calculator")
        for typed, said in (("7*8\n", "Equals 56."), ("c10/4\n", "Equals 2.5."), ("c3-5\n", "Equals minus 2."), ("c2+3*4\n", "Equals 20.")):
            self.type(typed)
            self.assertEqual(self.heard()[-1], said)
        self.type("c5/0\n")
        self.assertTrue(any("Error" in x for x in self.heard()))
        self.type("c8008\n")
        self.run_for(3)  # she finishes whatever she was saying first
        self.assertTrue(any(x in talk.MATURE for x in self.heard()))
        press(self.app, "escape")
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.s)

    def test_the_talking_box_and_the_reading_machine(self):
        self.at(closet.CLOSET)
        choose(self.app, "The talking box")
        self.type("i am the yart\n")
        self.assertEqual(self.heard()[-1], "i am the yart")
        press(self.app, "escape")
        choose(self.app, "The reading machine")
        choose(self.app, "Your hand")
        self.run_for(3)
        self.assertIn("Five sausages", self.heard()[-1])

    def test_the_print_feeler(self):
        for shape in closet.SHAPES.values():
            self.assertEqual([len(row) for row in shape], [5] * 5)
        self.at(closet.CLOSET)
        choose(self.app, "The print feeler")
        g = self.app.stack[-1]
        g.letter = "L"
        g.feel("L")
        self.engine.made.clear()
        self.run_for(1.5)
        self.assertEqual(sum(m[0] == "fx" and m[1].startswith("pin") for m in self.engine.made), 9)
        for _ in range(closet.FELT_ALL):
            self.type(g.letter.lower())
        self.assertEqual(self.day.score, closet.FELT_POINTS)

    def test_the_embosser_stopping_does_not_shut_the_closet(self):
        self.put(3.2, 0.0, "office")
        self.s.embossing = 1.0
        self.at(closet.CLOSET)
        menu = self.app.stack[-1]
        self.run_for(2)
        self.assertIs(self.app.stack[-1], menu)


class RaceTest(ClosetCase):
    def cell(self, letter):
        keys = [k for k, d in closet.KEY_DOTS.items() if d in closet.DOTS[letter]]
        for k in keys:
            press(self.app, k)
        self.tick(0.2)
        for k in keys:
            release(self.app, k)

    def test_the_alphabet(self):
        self.assertEqual(len(closet.LETTERS), 26)
        for c, d in {"k": "13", "t": "2345", "u": "136", "w": "2456", "y": "13456", "z": "1356"}.items():
            self.assertEqual(closet.DOTS[c], frozenset(map(int, d)))

    def test_four_words(self):
        self.at(closet.TYPEWRITER)
        r = self.app.stack[-1]
        press(self.app, "tab")
        self.assertIn("dot", self.app.speech.last)
        self.cell("q" if r.words[0][0] != "q" else "a")
        self.assertIn("You want", self.app.speech.last)
        while self.app.stack[-1] is r:
            self.cell(r.words[0][r.at])
        self.assertGreater(self.day.score, 100)
        self.assertGreater(self.s.life.braille, 1)
        score = self.day.score
        self.at(closet.TYPEWRITER)
        r = self.app.stack[-1]
        while self.app.stack[-1] is r:
            self.cell(r.words[0][r.at])
        self.assertEqual(self.day.score, score, "once a day")


class MusicTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.app.combo = Band

    def go_in(self, period=0):
        if period:
            self.period(period)
        self.put(11.0)
        self.s.friend = None
        press(self.app, "return")
        self.tick()
        self.assertEqual(self.s.room, "music")

    def at(self, x):
        self.s.x, self.s.near = x, None
        press(self.app, "return")

    def play(self, midi):
        k = next(k for k, off in music_room.KEYS.items() if off == midi - 60)
        press(self.app, k)
        release(self.app, k)

    def test_skipping_there_costs_nothing(self):
        self.go_in(1)
        self.assertIn("writes you a pass", self.app.speech.last)
        self.day.score = 200
        self.run_for(181)
        self.assertEqual((self.day.skipped, self.day.score, self.day.now), (0, 200, 2))

    def test_being_there_when_the_bell_goes(self):
        self.go_in()
        self.run_for(121)
        self.assertTrue(self.day.here and self.day.hall_pass)

    def test_the_band_plays_until_you_leave_or_vape(self):
        self.go_in()
        self.assertEqual(len(self.engine.looping), 1)
        press(self.app, "backspace")
        self.run_for(1)
        release(self.app, "backspace")
        self.run_for(0.5)
        self.assertEqual((len(self.engine.looping), self.day.score, self.day.strikes), (0, 0, 0))
        self.run_for(11)
        self.assertEqual(len(self.engine.looping), 1)
        self.at(1.0)
        self.assertEqual((self.s.room, len(self.engine.looping)), ("school", 0))

    def test_playing_with_them(self):
        self.go_in()
        self.at(music_room.PIANO)
        choose(self.app, "Play with the band")
        for k in range(music_room.CHORUS):
            self.play([65, 68, 70, 72][k % 4])
        self.assertEqual(self.day.score, music_room.JAM_POINTS)
        for _ in range(60):
            self.play(65)
        self.assertEqual(self.day.score, music_room.JAM_POINTS, "one note isn't a solo")
        press(self.app, "right")
        self.play(60)
        self.assertEqual(len(self.made("key72")), music_room.CHORUS // 4 + 1)

    def made(self, name):
        return [m for m in self.engine.made if m[:2] == ("fx", name)]

    def test_trading_licks(self):
        self.go_in()
        self.at(music_room.PIANO)
        choose(self.app, "Trade licks")
        t = self.app.stack[-1]
        self.assertTrue(self.run_for(10, lambda: not t.showing))
        for length in (3, 4, 5):
            self.assertEqual(len(t.lick), length)
            for midi in list(t.lick):
                self.play(midi)
        self.assertEqual(self.day.score, 15 * (3 + 4 + 5))
        for _ in range(3):
            self.play(66)
        self.assertIsNot(self.app.stack[-1], t)
        self.assertIn("5 notes", self.app.speech.last)

    def test_talking_to_him(self):
        self.go_in()
        self.at(music_room.HIS_SPOT)
        call = self.app.stack[-1]
        self.assertIsInstance(call, phone.FaceToFace)
        choose(self.app, "How do I get good")
        self.run_for(5)  # after he says come in, and his hello: one line at a time
        self.assertIn(self.heard()[-1], dict(music_room.CONTACT.topics)["How do I get good?"])
        choose(self.app, "Say goodbye")
        self.assertIs(self.app.stack[-1], self.s)

    def test_the_couch(self):
        self.go_in()
        self.at(13.0)
        self.run_for(13)
        self.assertEqual(self.day.score, 50)

    def test_every_lick_can_be_played(self):
        self.assertTrue(set(music_room.LICK) <= {60 + k for k in music_room.KEYS.values()})


class MashTest(unittest.TestCase):
    def test_mashing_keys_in_the_new_places(self):
        keys = ["left", "right", "up", "down", "return", "return", "space", "backspace", "left shift", "v", "l", "o", "r", "p", "a", "f", "d", "j", "7", "tab", "escape"]
        for seed in range(30):
            case = SneakingOutTest("test_stopping_there")
            case.begin(seed)
            app, s, rng = case.app, case.s, random.Random(seed)
            app.combo = Band
            down = set()
            for _ in range(4000):
                if s.done or not app.stack:
                    break
                top = app.stack[-1]
                if rng.random() < 0.3:
                    k = rng.choice(keys)
                    if getattr(top, "title", "") == "Paused":
                        app.pop()
                    elif k == "escape" and top in (s,) or k == "escape" and isinstance(top, strip.Strip):
                        continue
                    elif k in down:
                        release(app, k)
                        down.discard(k)
                    else:
                        press(app, k, char=k if len(k) == 1 else "")
                        down.add(k)
                if rng.random() < 0.02 and app.stack and app.stack[-1] is top:
                    if top is s and not s.climbing and not s.flight:
                        room = rng.choice(["music", "office", "bathroom"])
                        p = rng.choice(s.levels[room].places)
                        s.hush()
                        case.put(p.x, p.height, room)
                    elif isinstance(top, strip.Strip):
                        top.x = rng.choice(top.level.places).x
                case.tick(1 / 10)
                case.assertGreaterEqual(case.day.cash, 0)
                case.assertGreaterEqual(case.day.score, 0)
                case.assertLessEqual(len(case.engine.looping), 1)


class NewLevelsTest(unittest.TestCase):
    def test_everything_you_can_use_does_something(self):
        for name, cls in (("strip", strip.Strip), ("chicken", strip.Strip), ("town", outside.Outside), ("music", school.School), ("office", school.School), ("bathroom", school.School), ("house", house.House)):
            for p in world.load(name).places:
                if p.kind == "spot":
                    self.assertTrue(hasattr(cls, "use_" + p.to), (name, p.to))


if __name__ == "__main__":
    unittest.main()


class MoreOfTheStripTest(StripTest):
    """The user, 2026-12-27: the smoke shop, the parking lot, the arcade and the car wash."""

    def run_for(self, seconds):
        for _ in range(int(seconds * 30)):
            self.app.tick(1 / 30)

    def test_every_place_inside_and_back_out(self):
        for x, room in ((72.0, "smoke"), (112.0, "arcade"), (128.0, "carwash")):
            self.at(x)
            self.assertEqual(self.s.room, room)
            self.assertIn(self.s.tone, __import__("delinquent_game.app", fromlist=["HUMS"]).HUMS)
            self.at(1.0)
            self.assertEqual(self.s.room, "street")
            self.assertEqual(self.s.x, x)

    def test_nobody_on_the_bench_has_your_voice(self):
        self.assertNotIn(2, self.s.friends)

    def test_the_clerk_cards_you_and_a_fake_id_gets_past_him(self):
        self.s.day.cash = 1000
        self.s.day.gone.add("geekbar")
        self.at(72.0)
        self.s.rng = random.Random(1)
        self.at(5.0)
        choose(self.app, "A Geek Bar")
        choose(self.app, "Show him your fake ID")
        self.assertIn("don't have one", self.app.speech.last)
        self.s.fake_id = True
        self.s.rng.random = lambda: 0.0
        self.at(5.0)
        choose(self.app, "A Geek Bar")
        choose(self.app, "Show him your fake ID")
        self.assertTrue(self.s.day.works("geekbar"))
        self.assertEqual(self.s.day.cash, 800 + __import__("delinquent_game.strip_places", fromlist=["BOUGHT"]).BOUGHT)
        self.assertTrue(self.s.got_past)

    def test_pocketing_one_only_while_hes_watching_his_show(self):
        self.at(72.0)
        self.s.watching, self.s.show = True, 100.0
        self.at(9.0)
        self.assertEqual(self.s.pocketed, 1)
        self.s.watching = False
        self.at(9.0)
        self.run_for(2.0)
        self.assertIn("smoke", self.s.banned)
        self.assertEqual(self.s.room, "street")
        self.at(72.0)
        self.assertEqual(self.s.room, "street")  # they know you

    def test_kicking_a_parked_car_sets_off_its_alarm_once(self):
        self.at(89.0)
        made = [m for m in self.app.engine.made if m[:2] == ("fx", "caralarm")]
        self.assertEqual(len(made), 1)
        self.assertGreater(self.s.wanted, 0)
        self.at(89.0)
        self.assertEqual(len([m for m in self.app.engine.made if m[:2] == ("fx", "caralarm")]), 1)

    def test_simon_by_ear(self):
        self.s.day.cash = 50
        self.at(112.0)
        self.at(5.0)
        simon = self.app.stack[-1]
        self.assertIsInstance(simon, __import__("delinquent_game.strip_places", fromlist=["Simon"]).Simon)
        keys = {v: k for k, v in __import__("delinquent_game.strip_places", fromlist=["SIMON_KEYS"]).SIMON_KEYS.items()}
        for _ in range(3):  # three rounds right
            self.run_for(4.0)
            self.assertEqual(simon.state, "yours")
            for tone in list(simon.seq):
                press(self.app, keys[tone])
        self.run_for(4.0)
        wrong = (simon.seq[0] + 1) % 4
        press(self.app, keys[wrong])
        self.assertIsNot(self.app.stack[-1], simon)
        self.assertEqual(self.s.best_simon, 3)
        self.assertEqual(self.life.points, 40, "a go is ten points")

    def test_whack_a_mole_by_ear(self):
        from delinquent_game import strip_places

        self.s.day.cash = 50
        self.at(112.0)
        self.at(9.0)
        moles = self.app.stack[-1]
        self.assertIsInstance(moles, strip_places.Moles)
        keys = {0: "left", 1: "down", 2: "right"}
        for _ in range(30 * 31):
            if self.app.stack[-1] is not moles:
                break
            if moles.mole and moles.mole[1] > 0.1:
                press(self.app, keys[moles.mole[0]])
            self.app.tick(1 / 30)
        self.assertIsNot(self.app.stack[-1], moles)
        self.assertGreaterEqual(moles.hits, 15)

    def test_the_hustler_sells_a_fake_id(self):
        self.s.day.cash = 400
        self.at(112.0)
        self.at(17.0)
        choose(self.app, "Buy a fake ID")
        self.assertTrue(self.s.fake_id)
        self.assertEqual(self.s.day.cash, 100)

    def test_the_car_wash_keys_and_the_equipment_room(self):
        self.at(128.0)
        self.at(22.0)
        self.assertIn("locked", self.app.speech.last)
        self.at(8.0)
        self.assertFalse(self.s.keys)  # he's right there
        self.s.manager_out, self.s.manager_in = True, 30.0
        self.at(8.0)
        self.assertTrue(self.s.keys)
        self.at(22.0)
        choose(self.app, "Start the tunnel")
        self.assertIsNotNone(self.s.running)
        self.at(14.0)
        self.assertTrue(self.s.soaked)
        self.at(22.0)
        choose(self.app, "Get on the car wash's speakers")
        from delinquent_game import pa

        self.assertIsInstance(self.app.stack[-1], pa.Console)
        for c in "the lava shield is a scam":
            press(self.app, "x", char=c)
        press(self.app, "return")
        self.run_for(2.0)
        self.assertEqual(self.s.wash_pa.said, 1)
        press(self.app, "escape")
        self.s.manager_in = 0.01  # he comes back to all that
        self.run_for(3.0)
        self.assertFalse(self.s.keys)
        self.assertIn("carwash", self.s.banned)
        self.assertEqual(self.s.room, "street")
