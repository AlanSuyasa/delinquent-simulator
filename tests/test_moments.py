"""The calendar, birthdays, holidays, Alena's last semester, dinner at Paige's, the school board and
how the ring started (the user, 2027-01-01: day 1 is August 25, Jayden's birthday October 3, Paige's
October 29)."""

import random
import unittest

import test_defacto as td
import test_places as tp
import test_story as tst
from test_home import HomeCase
from test_places import choose
from test_school import SchoolCase
from test_science import Now

from delinquent_game import dates, defacto, house, moment_lines as L, moments, phone, school, story
from delinquent_game.life import MONDAY, Life
from fakes import press

BIRTHDAY, PAIGES, HALLOWEEN, THANKSGIVING, LAST_DAY, CHRISTMAS, NEW_YEARS_EVE, BACK = 40, 66, 68, 95, 117, 123, 129, 134


def on_day(n):
    life = Life(began=MONDAY)
    life.day = n
    return life


class CalendarTest(unittest.TestCase):
    def test_day_one_is_monday_august_25(self):
        life = on_day(1)
        self.assertEqual((life.weekday, dates.spoken(life.date), life.date.year), ("Monday", "August 25", 2025))

    def test_the_birthdays(self):
        self.assertEqual((on_day(BIRTHDAY).weekday, dates.spoken(on_day(BIRTHDAY).date)), ("Friday", "October 3"))
        self.assertTrue(dates.birthday(on_day(BIRTHDAY)))
        self.assertTrue(dates.paiges_birthday(on_day(PAIGES)))
        self.assertEqual(dates.spoken(on_day(PAIGES).date), "October 29")

    def test_no_school_on_thanksgiving_or_winter_break(self):
        self.assertEqual(dates.why_off(on_day(THANKSGIVING)), "It's Thanksgiving")
        self.assertTrue(on_day(THANKSGIVING).saturday, "a day off is a Saturday to you")
        self.assertFalse(on_day(THANKSGIVING - 1).school_tomorrow)
        self.assertTrue(dates.last_day_before_break(on_day(LAST_DAY)))
        self.assertFalse(on_day(LAST_DAY).school_tomorrow)
        self.assertTrue(on_day(CHRISTMAS).saturday)
        self.assertFalse(on_day(BACK).weekend, "back on January 5")
        self.assertEqual(dates.spoken(on_day(BACK).date), "January 5")

    def test_old_saves_keep_their_weekdays(self):
        life = Life(began=0)
        life.day = 1
        self.assertEqual((life.weekday, life.date.strftime("%A")), ("Saturday", "Saturday"))

    def test_a_day_off_wakes_you_at_home(self):
        scene = house.morning(on_day(THANKSGIVING), random.Random(1), Now)
        self.assertIsInstance(scene, house.House)
        self.assertIn("Thanksgiving", scene.first)

    def test_the_news_knows_the_day(self):
        self.assertTrue(any(line in L.NEWS["birthday"] for line in moments.news(on_day(BIRTHDAY), random.Random(1))))
        self.assertTrue(any(line in L.NEWS["halloween_day"] for line in moments.news(on_day(HALLOWEEN), random.Random(1))))
        self.assertTrue(any(line in L.NEWS["last_day"] for line in moments.news(on_day(LAST_DAY), random.Random(1))))
        self.assertEqual(moments.news(on_day(10), random.Random(1)), [])


class ClockTest(SchoolCase):
    def test_y_says_the_date(self):
        self.s.life.day, self.s.life.began = BIRTHDAY, MONDAY
        self.app.tell_time()
        self.assertTrue(self.app.speech.last.startswith("Friday, October 3, "), self.app.speech.last)


class TopicsTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.life.began = MONDAY

    def said(self, contact):
        return [t[0] for t in moments.topics(self.s, contact)]

    def test_trick_or_treat_once_a_day_each(self):
        self.s.life.day = HALLOWEEN
        self.s.life.friends["marcus"] = {"talks": 1, "met": True}
        from delinquent_game import friends

        c = friends.BY_ID["marcus"].contact(self.s, True)
        trick = dict(moments.topics(self.s, c))["Trick or treat"]
        before = self.day.score
        self.assertIn(trick(self.s)[0], L.CANDY)
        self.assertIn(trick(self.s)[0], L.NO_MORE_CANDY)
        self.assertEqual(self.day.score, before + moments.CANDY_POINTS)

    def test_nothing_for_a_kid_you_dont_know(self):
        self.s.life.day = HALLOWEEN
        from delinquent_game import friends

        self.assertEqual(self.said(friends.BY_ID["marcus"].contact(self.s, False)), [])

    def test_paiges_birthday_and_a_present(self):
        self.s.life.day = PAIGES
        from delinquent_game import paige

        paige.record(self.s.life)
        topics = moments.topics(self.s, phone.Contact("paige", "Paige", 16, [], [], []))
        self.assertEqual(topics[-2][0], L.PAIGE_BIRTHDAY["hi"][0])
        gifts = dict(topics[-1].topics)
        card = next(fn for label, fn in gifts.items() if label.startswith("A card"))
        love = paige.record(self.s.life)["love"]
        self.assertIn("perfect", card(self.s)[0])
        self.assertGreater(paige.record(self.s.life)["love"], love)
        self.assertEqual(card(self.s), [L.PAIGE_GIFT_DONE])

    def test_it_is_in_the_call(self):
        self.s.life.day = BIRTHDAY
        call = phone.Call(self.app.phone, self.s, phone.SISTER)
        self.assertIn("Happy birthday to us", [i.text() for i in call.items])


class BirthdayPartyTest(HomeCase):
    def setUp(self):
        super().setUp()
        self.life = on_day(BIRTHDAY)
        self.life.home = True
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()

    def test_the_party(self):
        self.assertTrue(self.run_for(10, lambda: isinstance(self.app.stack[-1], moments.Sequence)), "the party started")
        self.assertTrue(self.run_for(120, lambda: self.app.stack[-1].title.startswith("Cake first")), "asked about the cake")
        before = self.life.points
        choose(self.app, "Presents first")
        self.assertTrue(self.run_for(240, lambda: self.app.stack[-1] is self.h), "it ended")
        self.assertIn(moments.PARTY_POINTS_DAD + 1000 + 300, [self.life.points - before])
        self.assertTrue(self.life.moments.get("dad"), "your father is in the phone now")
        self.assertIn("dad", [c.cid for c in self.app.phone.contacts()])
        self.assertTrue(any("The party's over" in x for x in self.app.speech.said))
        self.assertTrue(dates.done_this_year(self.life, "party"))

    def test_escape_skips_to_the_choice(self):
        self.assertTrue(self.run_for(10, lambda: isinstance(self.app.stack[-1], moments.Sequence)))
        press(self.app, "escape")
        self.assertTrue(self.run_for(30, lambda: self.app.stack[-1].title.startswith("Cake first")))


class HolidaysAtHomeTest(HomeCase):
    def at(self, n):
        self.life = on_day(n)
        self.life.home = True
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()

    def test_thanksgiving_dinner_at_the_stove(self):
        self.at(THANKSGIVING)
        self.h.x = 7.0
        self.h.use_stove()
        self.assertIsInstance(self.app.stack[-1], moments.Sequence)
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))
        self.assertEqual(self.life.cooked, self.life.day)
        self.assertTrue(self.run_for(5, lambda: "dad" in self.app.phone.logs and self.app.phone.logs["dad"]))

    def test_christmas_morning(self):
        self.at(CHRISTMAS)
        before, kreteks = self.life.points, self.life.kreteks
        self.assertTrue(self.run_for(10, lambda: isinstance(self.app.stack[-1], moments.Sequence)))
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))
        self.assertEqual((self.life.points - before, self.life.kreteks - kreteks), (moments.CHRISTMAS_POINTS, 2))

    def test_an_ordinary_day_has_nothing(self):
        self.at(12)
        self.run_for(6)
        self.assertIs(self.app.stack[-1], self.h)


class PaigesParentsTest(HomeCase):
    def test_the_invite_then_dinner(self):
        from delinquent_game import paige

        self.life = on_day(4)  # a Thursday
        self.life.home = True
        self.life.friends["paige"] = {"dating": True, "number": True, "love": 9, "talks": 9, "met": True}
        paige.record(self.life)
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()
        self.app.phone.meet(self.life)
        self.run_for(70)
        self.assertEqual(self.life.moments.get("paige_dinner"), "invited")
        self.assertIn(("them", L.PAIGE_INVITE), self.app.phone.logs["paige"])
        self.life.day = 6  # Saturday
        self.assertTrue(moments.paige_dinner_tonight(self.life))
        self.h.use_outside()
        choose(self.app, "Go to Paige's")
        for _ in range(len(L.PAIGE_QUESTIONS) + 1):
            self.assertTrue(self.run_for(120, lambda: not isinstance(self.app.stack[-1], moments.Sequence) and self.app.stack[-1] is not self.h), "a question")
            press(self.app, "return")
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))
        self.assertEqual(self.life.moments["paige_dinner"], "done")
        self.assertFalse(moments.paige_dinner_tonight(self.life))


class AlenaLeavesTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.life.began = MONDAY

    def test_the_last_two_weeks(self):
        self.s.life.day = 110  # December 12
        self.assertTrue(moments.alena_leaving(self.s.life))
        self.assertFalse(moments.alena_last_day(self.s.life))
        said = [t[0] for t in moments.topics(self.s, phone.ALENA)]
        self.assertIn("You're really leaving?", said)
        self.assertNotIn(L.ALENA_LAST_DAY, said)

    def test_saying_goodbye(self):
        self.s.life.day = LAST_DAY
        self.period(1)
        self.put(8.0, 0.0, "office")
        bye = dict(moments.topics(self.s, phone.ALENA))[L.ALENA_LAST_DAY]
        bye(self.s)
        self.assertTrue(self.run_for(5, lambda: isinstance(self.app.stack[-1], moments.Sequence)))
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.s))
        self.assertTrue(moments.alena_gone(self.s.life))
        self.assertIsNone(self.s.alena)
        alena = next(c for c in self.app.phone.contacts() if c.cid == "alena")
        self.assertEqual(alena.name, "Alena, at college")
        self.s.life.day = BACK
        self.period(1)
        self.assertIsNone(self.s.alena, "not in the office after the break")

    def test_no_goodbye_and_she_texts(self):
        self.s.life.day = LAST_DAY
        moments.school_over(self.s)
        self.assertTrue(moments.alena_gone(self.s.life))
        self.app.phone._moment_day = None
        moments.phone_day(self.app.phone, self.s)
        self.assertIn(L.ALENA_NO_BYE, [t for _, _, t in self.app.phone.arriving])

    def test_not_before_the_story_needs_her(self):
        tst.story_life(self.s.life)
        self.s.life.day = LAST_DAY
        self.assertFalse(moments.alena_last_day(self.s.life))


class OfficeTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.no_principal()
        self.s.life.began = MONDAY

    def test_a_birthday_card(self):
        self.s.life.day = BIRTHDAY
        before = self.s.life.points
        moments.in_office(self.s)
        self.assertEqual(self.s.life.points - before, moments.TVI_BIRTHDAY)
        moments.in_office(self.s)
        self.assertEqual(self.s.life.points - before, moments.TVI_BIRTHDAY, "once")

    def test_how_the_ring_started(self):
        asks = dict(moments.desk(self.s))
        self.assertIn(L.RING_ASK, asks)
        self.assertEqual(len(asks), 1, "the rest comes after")
        asks[L.RING_ASK](self.app)
        self.assertIsInstance(self.app.stack[-1], moments.Sequence)
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.s))
        asks = dict(moments.desk(self.s))
        self.assertIn("Who had my spot before me?", asks)

    def test_locked_in_the_story_till_act_three(self):
        tst.story_life(self.s.life, "tactile")
        self.assertEqual(moments.desk(self.s), [])


class BoardTest(tst.StoryCase):
    def test_the_school_board(self):
        tst.story_life(self.life)
        self.life.story["done"].append("goose")
        self.assertIn(story.BY_ID["tyler_board"], story.available(self.life))
        self.on("tyler_board")
        self.put(9.0)
        self.ev("talk", who="tyler")
        self.assertEqual(self.step(), 1)
        self.ev("pa", text="hello")
        self.ev("bell")
        self.assertEqual(self.step(), 1, "the board heard the PA")
        self.ev("bell")
        self.assertEqual(self.step(), 2)
        self.assertIn("board", [p["id"] for p in story.people(self.s)])
        self.ev("board_said", which=0)
        self.assertIn("tyler_board", self.life.story["done"])

    def test_they_call_out_in_grown_up_voices(self):
        """The juggling run, 2027-01-01: the story's people called with a kid's voice, and Tyler isn't one."""
        tst.story_life(self.life)
        self.life.story["done"].append("goose")
        self.on("tyler_board")
        self.put(12.0)
        self.run_for(15)
        self.life.story["step"] = 2
        self.put(36.0)
        self.run_for(15)
        self.assertEqual(self.mission(), "tyler_board")


class SkipTest(unittest.TestCase):
    """The user, 2027-01-01: "make a lot of the monotonous weeks go by fast", any night, after the first two weeks."""

    def bed(self, life):
        life.day += 1
        return moments.flash_forward(life)

    def test_the_first_two_weeks_play_through(self):
        life = on_day(1)
        for _ in range(moments.FIRST_WEEKS - 1):
            self.assertEqual(self.bed(life), "")
        self.assertEqual(life.day, moments.FIRST_WEEKS)

    def test_then_to_the_week_before_the_birthday_week(self):
        life = on_day(16)  # a Tuesday
        said = self.bed(life)
        self.assertEqual((life.weekday, dates.spoken(life.date)), ("Monday", "September 22"))
        self.assertIn("Your birthday is Friday, October 3.", said)
        self.assertIn("Two weeks go by", said)

    def test_the_saturdays_allowance(self):
        from delinquent_game.house import ALLOWANCE

        life = on_day(14)
        self.bed(life)
        self.assertEqual(life.points, 2 * ALLOWANCE)

    def test_not_in_the_week_before(self):
        life = on_day(30)  # Tuesday, September 23
        self.assertEqual(self.bed(life), "")

    def test_never_past_a_holiday(self):
        life = on_day(1)
        seen = set()
        while life.day < 200:
            self.bed(life)
            for hid in dates.season(life):
                if dates.the_day(life, hid):
                    seen.add(hid)
        self.assertLessEqual({"birthday", "paige_birthday", "halloween", "thanksgiving", "christmas", "new_year", "valentines"}, seen)

    def test_off_in_options(self):
        life = on_day(16)

        class App:
            def setting(self, name):
                return 0

        life.day += 1
        self.assertEqual(moments.flash_forward(life, App()), "")
        self.assertEqual(life.day, 17)


SPRING_BREAK, PROM, SCHOOL_OUT, JULY4, NEXT_YEAR = 204, 244, 271, 314, 365


class SpringAndSummerTest(unittest.TestCase):
    def test_the_dates(self):
        self.assertEqual(dates.spoken(on_day(SPRING_BREAK).date), "March 16")
        self.assertEqual((on_day(PROM).weekday, dates.spoken(on_day(PROM).date)), ("Saturday", "April 25"))
        self.assertEqual((on_day(SCHOOL_OUT).weekday, dates.spoken(on_day(SCHOOL_OUT).date)), ("Friday", "May 22"))
        self.assertEqual(dates.spoken(on_day(JULY4).date), "July 4")
        self.assertEqual((on_day(NEXT_YEAR).weekday, dates.spoken(on_day(NEXT_YEAR).date)), ("Monday", "August 24"))

    def test_days_off(self):
        self.assertEqual(dates.why_off(on_day(SPRING_BREAK + 2)), "It's spring break")
        self.assertEqual(dates.why_off(on_day(SCHOOL_OUT + 3)), "It's summer")
        self.assertTrue(on_day(SCHOOL_OUT + 3).saturday)
        self.assertFalse(on_day(SCHOOL_OUT).school_tomorrow)
        self.assertFalse(on_day(NEXT_YEAR).weekend, "school again")
        self.assertTrue(on_day(NEXT_YEAR - 1).school_tomorrow)

    def test_the_whole_year_by_skipping(self):
        life = on_day(1)
        seen = set()
        while life.day < 420:
            life.day += 1
            moments.flash_forward(life)
            seen |= {hid for hid in dates.season(life) if dates.the_day(life, hid)}
        self.assertLessEqual({"spring_break", "prom", "school_out", "july4", "first_day"}, seen)

    def test_summer_sounds_like_summer(self):
        life = on_day(SCHOOL_OUT + 1)
        said = moments.flash_forward(life)
        self.assertIn("Summer.", said)
        self.assertIn("The Fourth of July is", said)


class PromAndFourthTest(HomeCase):
    def at(self, n):
        self.life = on_day(n)
        self.life.home = True
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()

    def test_prom_with_the_group(self):
        self.at(PROM)
        self.h.use_outside()
        choose(self.app, "Go to prom")
        self.assertTrue(self.run_for(120, lambda: self.app.stack[-1].title == L.PROM_DANCE))
        choose(self.app, "Dance with the group")
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))
        self.assertGreaterEqual(self.h.day.score, moments.PROM_POINTS)
        self.assertIsNone(moments.front_door(self.h), "once")

    def test_prom_with_paige(self):
        from delinquent_game import paige

        self.at(PROM)
        self.life.friends["paige"] = {"dating": True, "number": True, "love": 9, "talks": 9, "met": True}
        paige.record(self.life)
        self.h.use_outside()
        choose(self.app, "Go to prom")
        self.assertTrue(self.run_for(120, lambda: self.app.stack[-1].title == L.PROM_DANCE))
        self.assertIn("Slow dance with Paige", [i.text() for i in self.app.stack[-1].items])

    def test_the_fourth(self):
        self.at(JULY4)
        self.h.use_outside()
        choose(self.app, "Watch the fireworks")
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))
        self.assertEqual(self.h.day.score, moments.JULY4_POINTS)


class PlansTest(HomeCase):
    def wake(self, n):
        self.life = on_day(n)
        self.scene = house.morning(self.life, random.Random(2), Now)
        self.app.push(self.scene)
        self.quiet_phone()

    def test_three_plans_on_a_saturday(self):
        self.wake(6)
        self.assertIn("Today's plans", self.scene.first)
        self.assertEqual(len(moments.plans_today(self.life)), 3)

    def test_none_on_a_school_day(self):
        self.life = on_day(8)
        self.assertEqual(moments.make_plans(self.life) if self.life.weekend else "", "")
        self.assertEqual(moments.plans_today(self.life), [])

    def test_doing_them(self):
        self.wake(6)
        today = moments.plans_today(self.life)
        score = self.scene.day.score
        for plan, _ in today:
            story.event(self.scene, plan[3], **plan[4])
        self.assertTrue(all(done for _, done in moments.plans_today(self.life)))
        self.assertEqual(self.scene.day.score - score, 3 * moments.PLAN_POINTS + moments.ALL_POINTS)
        self.assertEqual(self.life.moments["streak"], 1)
        self.assertIn("All three plans done", " ".join(self.app.speech.said[-3:]))

    def test_simon_needs_eight_rounds(self):
        plan = next(p for p in L.PLANS if p[0] == "simon")
        self.assertFalse(moments.plan_fits(plan, "simon", {"rounds": 5}))
        self.assertTrue(moments.plan_fits(plan, "simon", {"rounds": 8}))

    def test_a_streak_and_losing_it(self):
        self.life = on_day(6)
        moments.make_plans(self.life, random.Random(1))
        self.life.moments["plans"]["done"] = list(self.life.moments["plans"]["ids"])
        self.life.moments["streak"] = 1
        self.life.day = 7
        moments.make_plans(self.life, random.Random(1))
        self.assertEqual(self.life.moments["streak"], 1, "kept: yesterday's were all done")
        self.life.day = 13
        moments.make_plans(self.life, random.Random(1))
        self.assertEqual(self.life.moments["streak"], 0, "Sunday's weren't")

    def test_in_the_phone(self):
        self.wake(6)
        menu = self.app.phone.menu(self.scene)
        self.assertEqual(menu.items[0].text().split(",")[0], "Today's plans")

    def test_only_people_you_know_ask(self):
        self.life = on_day(6)
        tst.story_life(self.life)  # in the story, Devin too is somebody you meet
        for _ in range(20):
            self.life.moments.pop("plans", None)
            moments.make_plans(self.life, random.Random(_))
            for plan, _done in moments.plans_today(self.life):
                self.assertIn(plan[1], ("mom", "sister", "bigmark", "alena"), plan)


class CountdownTest(td.StripCase):
    def test_big_mark_counts_it_down(self):
        self.s.life.began, self.s.life.day = MONDAY, NEW_YEARS_EVE
        self.money(300)
        self.at(defacto.DOOR_AT)
        self.assertIn("New Year's Eve", " ".join(self.app.speech.said[-3:]))
        score = self.s.day.score
        self.assertTrue(self.run_for(60, lambda: self.s.day.score - score >= moments.COUNTDOWN_POINTS))
        self.assertTrue(dates.done_this_year(self.s.life, "countdown"))
        moments.countdown(self.s)
        self.run_for(20)
        self.assertEqual(self.s.day.score - score, moments.COUNTDOWN_POINTS, "once a year")


class FlowerShopTest(td.StripCase):
    def test_buy_flowers_and_carry_them(self):
        from delinquent_game import flowers

        self.s.life.began, self.s.life.day = MONDAY, 20
        self.money(1000)
        self.at(50.0)
        self.assertEqual(self.s.room, flowers.SHOP)
        self.assertIn(self.s.tone, __import__("delinquent_game.app", fromlist=["HUMS"]).HUMS)
        self.at(flowers.FLORIST_AT)
        choose(self.app, "Sunflowers")
        self.assertEqual(self.s.day.cash, 1000 - 250)
        self.assertEqual(flowers.carrying(self.s.life), ("sunflowers", True))
        self.at(flowers.FLORIST_AT)
        choose(self.app, "One red rose")
        self.assertIn("already holding", self.app.speech.last)
        self.assertEqual(self.s.day.cash, 750)
        self.s.life.day += flowers.FRESH
        self.assertEqual(flowers.carrying(self.s.life), ("sunflowers", False))
        self.assertIn("wilted", flowers.describe(self.s.life))
        self.at(1.0)
        self.assertEqual((self.s.room, self.s.x), ("street", 50.0))

    def test_too_broke(self):
        from delinquent_game import flowers

        self.money(100)
        self.at(50.0)
        self.at(flowers.FLORIST_AT)
        choose(self.app, "A dozen red roses")
        self.assertIsNone(flowers.carrying(self.s.life))


class PaigeVisitTest(HomeCase):
    def home(self, day=20, minute=None):
        from delinquent_game import paige

        self.life = on_day(day)
        self.life.home = True
        self.life.friends["paige"] = {"dating": True, "number": True, "love": 9, "talks": 9, "met": True}
        paige.record(self.life)
        self.h = house.House(self.life, None, "", self.rng, Now)
        self.app.push(self.h)
        self.quiet_phone()
        if minute is not None:
            self.h.day.minute = minute

    def go(self):
        self.h.use_outside()
        choose(self.app, "Go by Paige's house")
        for _ in range(3):
            if not self.run_for(120, lambda: self.app.stack[-1] is self.h or not isinstance(self.app.stack[-1], moments.Sequence)):
                break
            if self.app.stack[-1] is self.h:
                break
            press(self.app, "return")
        self.assertTrue(self.run_for(200, lambda: self.app.stack[-1] is self.h))

    def test_not_dating_no_visit(self):
        from delinquent_game import flowers

        self.home()
        self.life.friends["paige"]["dating"] = False
        self.assertFalse(flowers.can_visit(self.h))

    def test_without_flowers(self):
        from delinquent_game import flowers

        self.home(minute=16 * 60)
        score = self.h.day.score
        self.go()
        self.assertEqual(self.h.day.score - score, flowers.VISIT_POINTS)
        self.assertTrue(flowers.visited_today(self.life))
        self.assertFalse(flowers.can_visit(self.h), "once a day")

    def test_with_roses(self):
        from delinquent_game import flowers

        self.home(minute=16 * 60)
        self.life.moments["flowers"] = ["roses", self.life.day]
        love = self.life.friends["paige"]["love"]
        score = self.h.day.score
        self.go()
        self.assertEqual(self.h.day.score - score, flowers.VISIT_POINTS + flowers.FLOWER_POINTS)
        self.assertGreater(self.life.friends["paige"]["love"], love)
        self.assertIsNone(flowers.carrying(self.life))
        self.assertIn(flowers.FLOWERS["roses"][0], " ".join(self.heard()))

    def test_on_her_birthday(self):
        from delinquent_game import flowers

        self.home(day=PAIGES, minute=16 * 60)
        self.life.moments["flowers"] = ["orange", self.life.day]
        score = self.h.day.score
        self.go()
        self.assertEqual(self.h.day.score - score, flowers.VISIT_POINTS + flowers.FLOWER_POINTS + flowers.BIRTHDAY_POINTS)

    def test_too_late(self):
        from delinquent_game import flowers

        self.home(minute=22 * 60)
        self.life.moments["flowers"] = ["daisies", self.life.day - 10]
        score = self.h.day.score
        self.go()
        self.assertEqual(self.h.day.score, score)
        self.assertIn("Go home", " ".join(self.heard()))


class BeginPaigeTest(tp.ClosetCase):
    def test_once_after_dating(self):
        from delinquent_game import closet, paige

        self.s.life.moments = {}
        self.at(closet.CLOSET)
        choose(self.app, "The reading machine")
        choose(self.app, "Your hand")
        self.run_for(8)
        self.assertNotIn("Begin Paige", " ".join(self.app.speech.said))
        press(self.app, "escape")
        self.s.life.friends["paige"] = {"dating": True}
        paige.record(self.s.life)
        choose(self.app, "The reading machine")
        choose(self.app, "Your hand")
        self.run_for(8)
        self.assertEqual(" ".join(self.app.speech.said).count("Begin Paige"), 1)
        choose(self.app, "Nothing")
        self.run_for(8)
        self.assertEqual(" ".join(self.app.speech.said).count("Begin Paige"), 1, "only the first time")


if __name__ == "__main__":
    unittest.main()
