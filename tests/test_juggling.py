"""Three asks of the user's (2026-12-29): the phone's Bank transfer, the clock in club after the strip
("it says the time is like 405"), and doing more than one mission at a time."""

import json
import tempfile
import unittest
from pathlib import Path

import test_places as tp
import test_story as tst
from test_places import choose
from test_school import SchoolCase

from delinquent_game import phone, story
from delinquent_game.day import Day
from delinquent_game.life import Life
from fakes import press


class ClockAfterTheStripTest(SchoolCase):
    out = tp.SneakingOutTest.out

    def test_back_in_the_window_the_bells_have_the_time(self):
        self.period(4)  # lunch, 11:10
        o = self.out()
        self.assertIsNone(self.day.minute, "out the window on a school day the bells keep the time")
        self.run_for(60)
        o.x = 1.0
        press(self.app, "return")
        choose(self.app, "Back through the bathroom window")
        self.period(7)  # braille club, 1:40
        self.assertEqual(self.day.time(), "1:40 PM")

    def test_an_old_clock_from_the_strip_is_dropped(self):
        self.day.minute = 16 * 60 + 5.0  # what it said: 4:05 in club
        self.out()
        self.assertIsNone(self.day.minute)


class BankTransferTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "save.json"
        self.life = Life(points=700, path=self.path)
        self.day = Day(life=self.life)

    def tearDown(self):
        self.folder.cleanup()

    def test_it_moves_your_savings_onto_you(self):
        self.assertEqual(self.day.transfer(200), 200)
        self.assertEqual((self.life.points, self.day.score), (500, 200))
        self.assertEqual(self.day.transfer(9999), 500, "no more than you've got")
        self.assertEqual((self.life.points, self.day.score), (0, 700))
        self.assertEqual(self.day.transfer(50), 0)

    def test_what_you_moved_isnt_what_you_made_today(self):
        self.day.transfer(300)
        self.day.score += 40  # a hit
        self.assertEqual(self.day.earned(), 40)
        self.life.bring_home(self.day)
        self.assertEqual((self.life.points, self.life.today), (740, 40))

    def test_spending_takes_the_moved_points_first(self):
        self.day.transfer(300)
        self.day.score += 40
        self.day.spend(100)
        self.assertEqual(self.day.earned(), 40)

    def test_quit_with_them_on_you_and_theyre_back_in_the_shoebox(self):
        self.day.transfer(300)
        self.assertEqual(json.loads(self.path.read_text())["out"], 300)
        again = Life.load(self.path)
        self.assertEqual((again.points, again.out), (700, 0))

    def test_a_robber_can_have_them(self):
        self.day.transfer(300)
        self.day.lose(300)
        self.life.bring_home(self.day)
        self.assertEqual(self.life.points, 400)


class BankAppTest(SchoolCase):
    def test_its_on_the_phone(self):
        self.s.life.points = 600
        self.day.score = 0
        menu = phone.bank(self.s)
        texts = [i.text() for i in menu.items]
        self.assertIn("Move 500", texts)
        self.assertNotIn("Move 1000", texts, "only what you've got")
        self.assertIn("Move all of it", texts)
        menu.items[texts.index("Move all of it")].fn(self.app)
        self.assertEqual((self.s.life.points, self.day.score), (0, 600))


class SideBySideTest(tst.StoryCase):
    def test_the_acts_branch(self):
        tst.story_life(self.life, "braille_club")
        self.assertEqual([m.id for m in story.available(self.life) if m.act == 2],
                         ["braille_club", "out_window", "henley"])

    def test_the_story_still_ends_in_one_place(self):
        life = tst.story_life(type("L", (), {"met": {}})())
        while True:
            nxt = [m for m in story.available(life) if m.act]
            if not nxt:
                break
            life.story["done"].append(nxt[0].id)
        self.assertIn("two_rings", life.story["done"])
        self.assertEqual(len([m for m in story.MISSIONS if m.act if m.id in life.story["done"]]), len([m for m in story.MISSIONS if m.act]))

    def test_starting_another_keeps_the_first(self):
        self.on("braille_club")
        story.start(self.s, story.BY_ID["out_window"])
        self.assertEqual(self.mission(), "out_window")
        self.assertIn("braille_club", story.parked(self.life))
        self.assertEqual([m.id for m in story.going(self.life)], ["out_window", "braille_club"])
        self.assertNotIn(story.BY_ID["braille_club"], story.available(self.life))

    def test_what_you_do_counts_for_the_one_waiting(self):
        self.on("braille_club")
        story.start(self.s, story.BY_ID["out_window"])
        self.ev("asked_club")
        self.assertEqual(story.parked(self.life)["braille_club"]["step"], 1)
        self.assertEqual((self.mission(), self.step()), ("out_window", 0), "the one you're on didn't move")

    def test_when_one_is_done_the_other_comes_back(self):
        self.on("braille_club")
        story.start(self.s, story.BY_ID["henley"])
        story.finish(self.s, story.BY_ID["henley"])
        self.assertEqual(self.mission(), "braille_club")
        self.assertEqual(story.parked(self.life), {})
        self.assertTrue(self.run_for(45, lambda: any("Back on Braille club." in x for x in self.app.speech.said)))

    def test_switching_in_the_missions_app(self):
        self.on("braille_club")
        self.ev("asked_club")
        story.start(self.s, story.BY_ID["henley"])
        items = [i.text() for i in story.menu(self.s).items]
        switch = next(t for t in items if t.startswith("Switch to Braille club"))
        self.assertIn("Go to braille club", switch, "where you left it")
        said = story.switch_to(self.s, "braille_club")
        self.assertEqual((self.mission(), self.step()), ("braille_club", 1))
        self.assertIn("henley", story.parked(self.life))
        self.assertTrue(said.startswith("On Braille club."))

    def test_giving_up_brings_back_the_other(self):
        self.on("braille_club")
        story.start(self.s, story.BY_ID["henley"])
        said = story.give_up(self.s)
        self.assertEqual(self.mission(), "braille_club")
        self.assertIn("Back on Braille club.", said)

    def test_asking_at_her_desk_is_offered_for_a_waiting_one(self):
        self.on("braille_club")
        story.start(self.s, story.BY_ID["henley"])
        self.assertIsNotNone(story.waiting_for(self.life, "asked_club"))

    def test_every_one_that_opens_texts_you(self):
        tst.story_life(self.life, "braille_club")
        self.life.story["done"].append("tactile")
        story.offer(self.s)
        said = " ".join(self.app.speech.said)
        for title in ("Braille club", "Out the window", "Henley"):
            self.assertIn(f"New in Missions: {title}", said)


if __name__ == "__main__":
    unittest.main()
