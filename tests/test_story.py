"""The story's later acts, the ways of working people, and the 256 achievements (the user, 2026-12-28)."""

import re
import unittest
from pathlib import Path

import test_defacto as td
import test_school as ts
from test_places import choose

from delinquent_game import achievements, story, story_acts
from delinquent_game.life import new_story
from fakes import press

GAME = Path(__file__).resolve().parent.parent / "delinquent_game"


def story_life(life, done_up_to=None):
    """Put the story in this life, with every main mission before that one done."""
    life.story = new_story()
    life.story["flags"] = ["vapes", "ring", "yart"]
    if done_up_to:
        for m in story.MISSIONS:
            if m.id == done_up_to:
                break
            if m.act:
                life.story["done"].append(m.id)
    return life


class StoryCase(ts.SchoolCase):
    def setUp(self):
        super().setUp()
        self.life = self.s.life
        self.no_principal()

    def on(self, mid, step=0):
        """On that mission, at that step."""
        story_life(self.life, mid)
        story.start(self.s, story.BY_ID[mid])
        if step:
            self.life.story["step"] = step

    def step(self):
        return self.life.story["step"]

    def mission(self):
        m = story.current(self.life)
        return m.id if m else ""

    def menu(self):
        return [i.text() for i in self.app.stack[-1].items]

    def wait_for_menu(self, title_start, seconds=30):
        self.assertTrue(self.run_for(seconds, lambda: self.app.stack[-1] is not self.s and self.app.stack[-1].title.startswith(title_start)), title_start)

    def ev(self, name, **what):
        story.event(self.s, name, **what)


class EveryMissionTest(unittest.TestCase):
    def test_there_are_five_acts_and_lots_of_them(self):
        main = [m for m in story.MISSIONS if m.act]
        self.assertEqual(sorted({m.act for m in main}), [1, 2, 3, 4, 5])
        self.assertGreaterEqual(len(main), 38)
        friends = [m for m in story.MISSIONS if m.friend]
        for who in story.FRIENDS:
            self.assertEqual(len([m for m in friends if m.friend == who]), 6, who)

    def test_every_mission_follows_one_that_exists_and_ids_are_different(self):
        ids = [m.id for m in story.MISSIONS]
        self.assertEqual(len(ids), len(set(ids)))
        for m in story.MISSIONS:
            for a in m.after:
                self.assertIn(a, story.BY_ID, m.id)

    def test_the_main_story_is_one_chain_to_the_end(self):
        """Every act's missions follow on from the last, so nothing's left hanging."""
        life = story_life(type("L", (), {"met": {}})())
        seen = []
        while True:
            nxt = [m for m in story.available(life) if m.act]
            if not nxt:
                break
            seen.append(nxt[0].id)
            life.story["done"].append(nxt[0].id)
        self.assertEqual(seen[-1], "two_rings")
        self.assertEqual(len(seen), len([m for m in story.MISSIONS if m.act]))

    def test_every_event_a_mission_waits_for_is_one_the_game_sends(self):
        """No mission waits for an event nothing ever says: a typo would leave you stuck."""
        source = "\n".join(p.read_text(encoding="utf-8") for p in GAME.glob("*.py"))
        sent = set(re.findall(r'(?:story|S)\.event\([^,]+, "(\w+)"', source)) | set(re.findall(r'event\(scene, "(\w+)"', source))
        sent |= {"tailed", "day", "school_day", "bell", "spoof", "rumor", "pa", "talk", "notebook", "notebook_back"}
        for m in story.MISSIONS:
            for k, step in enumerate(m.steps):
                names = step.event if isinstance(step.event, tuple) else (step.event,)
                for name in names:
                    if name:
                        self.assertIn(name, sent, f"{m.id} step {k}")


class AchievementsListTest(unittest.TestCase):
    def test_there_are_256_of_them_and_each_is_named_once(self):
        every = achievements.every()
        self.assertEqual(len(every), achievements.HOW_MANY)
        self.assertEqual(len({a.aid for a in every}), len(every))
        for a in every:
            self.assertTrue(a.name and a.text, a.aid)
            self.assertIn(a.points, (achievements.SMALL, achievements.MEDIUM, achievements.BIG))

    def test_every_one_can_happen(self):
        """An achievement for an event nothing sends could never be got."""
        source = "\n".join(p.read_text(encoding="utf-8") for p in GAME.glob("*.py"))
        sent = set(re.findall(r'(?:story|S)\.event\([^,]+, "(\w+)"', source)) | {"mission_way", "hit", "talk", "room"}
        sent |= {"steaks", "bong", "dream"}  # sent in ways the pattern misses
        for a in achievements.every():
            if a.event:
                self.assertIn(a.event, sent, a.aid)
            else:
                self.assertTrue(a.check or a.aid.startswith("mission_") or "bonus" in a.aid or isinstance(a, achievements.A), a.aid)


class AchievementsTest(StoryCase):
    def setUp(self):
        super().setUp()
        self.app.settings["achievements_on"] = 1
        self.app.settings["achievements"] = []
        self.app.settings["tallies"] = {}

    def test_one_is_said_and_paid_once_across_every_save(self):
        before = self.day.score
        self.ev("piano")
        self.assertIn("piano", self.app.settings["achievements"])
        self.assertIn("Achievement: Chopsticks", self.app.speech.last)
        self.assertEqual(self.day.score, before + achievements.SMALL)
        self.ev("piano")
        self.assertEqual(self.day.score, before + achievements.SMALL)

    def test_ones_that_count_up_keep_count(self):
        for _ in range(9):
            self.ev("hit", room="school", seconds=1.0)
        self.assertNotIn("hit_10", self.app.settings["achievements"])
        self.assertEqual(self.app.settings["tallies"]["hit_10"], 9)
        self.ev("hit", room="school", seconds=1.0)
        self.assertIn("hit_10", self.app.settings["achievements"])

    def test_where_you_stand_is_looked_at_now_and_then(self):
        self.day.score = 1500
        self.run_for(achievements.LOOK_EVERY + 0.5)
        self.assertIn("points_1000", self.app.settings["achievements"])

    def test_the_list_hides_the_secret_ones(self):
        menu = achievements.menu(self.app)
        left = menu.items[2].build()
        texts = [i.text() for i in left.items]
        self.assertIn("Secret. Keep playing.", texts)
        self.assertFalse(any("Throw up" in t for t in texts))
        self.assertIn(f"0 of {achievements.HOW_MANY}", menu.items[0].text())

    def test_finishing_a_mission_and_its_bonus_goal(self):
        self.on("blind_ban")
        self.ev("strip", bus=False)
        self.ev("smoke_bought", vape="geekbar")
        self.run_for(45, lambda: "mission_blind_ban" in self.app.settings["achievements"])  # once "Mission done" is said
        got = self.app.settings["achievements"]
        self.assertIn("mission_blind_ban", got)
        self.assertIn("blind_ban_bonus1", got, "on the day it started")

    def test_tests_dont_get_them(self):
        self.app.settings["achievements_on"] = 0
        self.ev("piano")
        self.assertEqual(self.app.settings["achievements"], [])


class FrameworkTest(StoryCase):
    def test_a_step_with_ways_keeps_how_you_did_it(self):
        self.on("supply_chain", 3)
        self.ev("talk", who="nobody")
        self.assertEqual(self.step(), 3)
        self.ev("talk", who="marcus")
        self.assertIn("supply_chain", self.life.story["done"])
        self.assertEqual(story.how_done(self.life, "supply_chain"), "Marcus")

    def test_a_mission_can_wait_for_tomorrow(self):
        self.on("middleman", 2)
        story.begin_day(self.s)  # the same day: still waiting
        self.ev("talk", who="henley")
        self.assertEqual(self.step(), 2)
        self.life.day += 1
        story.begin_day(self.s)
        self.assertEqual(self.step(), 3)

    def test_something_goes_wrong_and_has_to_be_dealt_with_first(self):
        self.on("behind_bar")
        self.s.room = "defacto"
        story.go_round(self.s, "fake_customer", "One of Colton's guys.")
        self.assertIn("bouncer", story.goal(self.life))
        self.ev("served")
        self.assertEqual(self.life.story["count"], 0, "the bar waits")
        self.ev("talk", who="bouncer")
        self.assertNotIn("detour", self.life.story)
        self.ev("served")
        self.assertEqual(self.life.story["count"], 1)
        self.assertTrue(story.record(self.life).get("snagged"))

    def test_trust_only_counts_in_the_story(self):
        self.assertEqual(story.trust(self.life, "henley", 2), 0)
        story_life(self.life)
        self.assertEqual(story.trust(self.life, "henley", 2), 2)


class PeopleTest(StoryCase):
    def test_everybody_the_story_puts_about_is_somebody_you_can_find(self):
        was = self.day.period.lunch
        self.addCleanup(setattr, self.day.period, "lunch", was)  # periods may be shared
        for (mid, step), fn in story.PEOPLE.items():
            if mid == "detour":
                continue
            self.on(mid, step)
            for lunch in (False, True):
                self.day.period.lunch = lunch
                found = story.people(self.s)
                self.assertIsInstance(found, list, (mid, step))
                for p in found:
                    self.assertTrue({"id", "room", "x", "height", "name"} <= set(p), (mid, step))


class HenleyTest(StoryCase):
    def test_the_middleman_takes_your_points_for_a_dead_one(self):
        self.on("middleman")
        self.life.points = 1000
        self.ev("talk", who="henley")
        self.wait_for_menu("Henley wants")
        self.assertIn("Here. Three hundred.", self.menu())
        choose(self.app, "Half")
        self.assertEqual(self.step(), 2)
        self.assertIn("haggled", story.record(self.life)["flags"])
        self.assertEqual(self.life.story["henley_took"], 150)
        self.life.day += 1
        story.begin_day(self.s)
        self.ev("talk", who="henley")
        self.assertIn("middleman", self.life.story["done"])

    def test_you_cant_pay_what_you_dont_have(self):
        self.on("middleman", 1)
        self.life.points, self.day.score = 0, 0
        story_acts.henley_wants(self.s)
        choose(self.app, "Here")
        self.assertIn("don't have 300", self.app.speech.last)
        self.assertEqual(self.step(), 1)

    def test_sweet_talking_him(self):
        self.on("trust_fall")
        self.ev("talk", who="henley")
        for answer in ("Mad? Bro", "My mom get alimony", "Partners"):
            self.wait_for_menu(story_acts.SWEET[0][0][:5] if answer.startswith("Mad") else "")
            choose(self.app, answer)
        self.run_for(5)
        self.assertEqual(self.step(), 2)
        self.assertIn("smooth", story.record(self.life)["flags"])

    def test_saying_you_know_spooks_him(self):
        self.on("trust_fall")
        self.ev("talk", who="henley")
        self.wait_for_menu("So you ain't mad")
        choose(self.app, "I know what you did")
        self.assertEqual(self.step(), 0)

    def test_following_him_by_ear(self):
        self.on("follow_money")
        self.s.room, self.s.level = "school", self.s.levels["school"]
        self.s.x = 4.0
        self.run_for(0.2)
        t = self.s._tail
        self.assertIsNotNone(t)

        def follow():
            p = t["person"]
            self.s.x = p["x"] - 6.0
            return self.step() > 0

        done = False
        for _ in range(30 * 120):
            if follow():
                done = True
                break
            self.tick()
        self.assertTrue(done, "he got to the bathroom with you behind him")
        self.assertNotIn("close", story.record(self.life)["flags"])

    def test_too_close_and_he_turns_round(self):
        self.on("follow_money")
        self.s.room, self.s.level = "school", self.s.levels["school"]
        self.run_for(0.2)
        self.s.x = self.s._tail["person"]["x"]
        self.run_for(story.TOO_CLOSE + 0.5)
        self.assertIn("knows", " ".join(self.app.speech.said[-6:]))
        self.assertEqual(self.step(), 0)

    def test_his_phone_and_the_text_that_ends_him(self):
        self.on("his_phone")
        self.ev("phone_lifted", how="sink")
        self.assertEqual(self.step(), 1)
        whose, texts = story.phone_of(self.s)
        self.assertEqual(whose, "Henley")
        phone = self.app.phone.menu(self.s)
        self.assertIn("Henley's phone", [i.text() for i in phone.items])
        self.app.push(phone)
        self.app.push(story.spoof_menu(self.s))
        choose(self.app, "To his mom")
        self.run_for(5)
        self.assertEqual(self.step(), 1, "his mom doesn't cut him off")
        self.assertIn("to his mom", story.record(self.life)["flags"])
        self.app.push(phone)
        self.app.push(story.spoof_menu(self.s))
        choose(self.app, "To his plug: yo i been reselling")
        self.run_for(5)
        self.assertEqual(self.step(), 2)
        self.ev("talk", who="henley")
        self.assertIn("his_phone", self.life.story["done"])

    def test_rumors_go_round_the_hallway(self):
        self.on("word")
        mates = [m for m in story.topics(self.s, "marcus") if m[0].startswith("He scams")]
        self.assertEqual(len(mates), 1)
        mates[0][1](self.s)
        self.assertEqual(story.topics(self.s, "marcus")[0][1](self.s), ["You already told me bro. I already told everybody."])
        for cid in ("aaliyah", "ethan"):
            story.topics(self.s, cid)[0][1](self.s)
        self.assertEqual(self.step(), 1)
        self.assertTrue(story.gossip(self.s))
        story.bell(self.s)
        story.bell(self.s)
        self.assertEqual(self.step(), 2)
        for _ in range(story.RUMOR_BELLS):
            story.bell(self.s)
        self.assertEqual(story.gossip(self.s), [], "old news")

    def test_the_tape_goes_out_on_the_pa(self):
        self.on("on_air")
        self.assertIsNone(story.tape_ready(self.s), "you haven't got it")
        self.life.story["tapes"] = ["henley"]
        self.assertEqual(story.tape_ready(self.s), "henley")
        self.s.room = "principal"
        self.assertTrue(story.use_pa(self.s, self.s.pa))
        choose(self.app, "Play Henley's tape")
        self.run_for(30)
        self.assertIn("on_air", self.life.story["done"])
        self.assertIn("henley_banned", self.life.story["flags"])


class JacksonTest(StoryCase):
    def test_paige_calls_him_away_from_his_notebook(self):
        self.on("notebook")
        self.s.room = "school"
        self.ev("talk", who="paige")
        self.run_for(10)
        n = story.notebook_state(self.s)
        self.assertTrue(n["away"])
        self.assertEqual(n["why"], "paige")
        story.take_notebook(self.s)
        self.assertEqual(story.how_done(self.life, "notebook"), "Paige")

    def test_forging_two_pages_then_putting_it_back(self):
        self.on("forgery")
        self.wait_for_menu("Write a page")
        choose(self.app, "The principal runs the ring")
        self.wait_for_menu("Write a page", 5)
        self.assertNotIn("The principal runs the ring.", self.menu())
        choose(self.app, "Tyler vapes")
        self.assertEqual(self.step(), 1)
        self.s.room = "school"
        story.notebook_state(self.s)["away"] = False
        story.take_notebook(self.s)
        self.assertEqual(self.step(), 1, "not with him holding it... or standing there")
        story.notebook_state(self.s)["away"] = True
        story.take_notebook(self.s)
        self.assertIn("forgery", self.life.story["done"])
        self.assertIn("forged_tyler_ring", self.life.story["flags"])

    def test_the_triangle_isnt_the_end_any_more(self):
        self.on("triangle")
        self.ev("flutes")
        self.run_for(40)
        self.assertIn("triangle", self.life.story["done"])
        self.assertFalse(self.life.story.get("finished"))
        self.assertEqual(self.app.settings["story_done"], 1)  # the fakes' own


class DeFactoStoryTest(td.StripCase):
    def setUp(self):
        super().setUp()
        self.inside()
        story_life(self.life, "the_door")

    def test_the_door_listen_and_judge(self):
        story.start(self.s, story.BY_ID["the_door"])
        right = 0
        for _ in range(12):
            kid = story_acts.door_kid(self.s)[0]
            self.s.x = kid["x"]
            story.meet(self.s, kid["id"])
            choose(self.app, "Turn them away" if self.s._door["colton"] else "Let them in")
            right += 1
            if "the_door" in self.life.story["done"]:
                break
        self.assertEqual(right, 4)
        self.assertNotIn("door_wrong", self.life.story.get("m", {}).get("flags", []))

    def test_behind_the_bar_the_wrong_order_doesnt_count(self):
        story.start(self.s, story.BY_ID["behind_bar"])
        o = story_acts.bar_order(self.s)
        wrong = next(label for label, want in story_acts.SERVE if want != o["want"])
        story_acts.serve(self.s)
        choose(self.app, wrong)
        self.assertEqual(self.life.story["count"], 0)
        for _ in range(5):
            o = story_acts.bar_order(self.s)
            story_acts.serve(self.s)
            choose(self.app, next(label for label, want in story_acts.SERVE if want == o["want"]))
        self.assertIn("behind_bar", self.life.story["done"])

    def test_colton_on_the_dance_floor_is_somebody_you_can_walk_up_to(self):
        story_life(self.life, "counterfeit")
        story.start(self.s, story.BY_ID["counterfeit"])
        self.s.x, self.s.near = 12.0, None
        press(self.app, "return")
        choose(self.app, "Buy one")
        self.assertEqual(self.life.story["step"], 1)


class TheEndTest(StoryCase):
    def test_two_rings_is_the_end_and_opens_the_debug_menu(self):
        self.app.settings["story_done"] = 0
        self.on("two_rings", 2)
        self.ev("room", room="office")
        self.run_for(40)
        self.assertTrue(self.life.story["finished"])
        self.assertEqual(self.app.settings["story_done"], 1)

    def test_your_sister_is_a_little_side_bit(self):
        m = story.BY_ID["sister"]
        self.assertEqual(m.act, 0)
        self.assertEqual(m.after, ("reveal",))


if __name__ == "__main__":
    unittest.main()


class MissionDoneTest(StoryCase):
    """The debug run (2026-12-29): "Mission done" waits for the talk, and a door or a class doesn't lose it."""

    def finish_talking(self):
        self.on("blind_ban")
        self.ev("strip", bus=False)
        story.lines(self.s, [(story.MAMA, "Baby. Never let him know you know.")], 5.0, 0.0)
        self.ev("smoke_bought", vape="geekbar")

    def done_said(self):
        return any("Mission done: The blind ban" in w for w in self.app.speech.said)

    def test_through_a_door(self):
        self.finish_talking()
        self.assertFalse(self.done_said(), "not over Mama Johnson")
        self.s.go_through("office")
        self.assertTrue(self.run_for(45, self.done_said))
        offered = lambda: any(w.startswith("New in Missions") for w in self.app.speech.said)
        self.assertTrue(self.run_for(30, offered), "and the next one after it")
        said = self.app.speech.said
        self.assertLess(next(i for i, w in enumerate(said) if "Mission done" in w), next(i for i, w in enumerate(said) if w.startswith("New in Missions")))

    def test_off_to_class(self):
        self.period(1)
        self.finish_talking()
        self.s.go_to_class()
        self.assertTrue(self.done_said())


class StoryBugsTest(StoryCase):
    """What the user found on day one of the story (2026-12-29)."""

    def setUp(self):
        super().setUp()
        story_life(self.life)
        self.life.story["flags"] = []  # nothing yet: no vapes, no ring
        self.day.left.pop("geekbar", None)
        self.s.friend, self.s.asked = ("school", 20.0, 0.0), False

    def contacts(self):
        return [c.cid for c in self.app.phone.contacts()]

    def test_devin_is_nobody_till_you_have_a_geek_bar(self):
        from delinquent_game import friends

        self.assertIsNone(self.s.friend_at(), "no ping")
        self.put(20.0)
        self.assertNotEqual(self.s.person(), "friend")
        self.assertNotIn("devin", self.contacts())
        self.assertFalse(friends.knows_devin(self.life))

    def test_you_meet_him_by_finding_him(self):
        from delinquent_game import friends

        self.day.get("geekbar")
        self.assertIsNotNone(self.s.friend_at())
        self.put(20.0)
        self.s.notice()
        self.assertIn("A kid.", self.app.speech.said)
        press(self.app, "return")
        self.run_for(4)
        self.assertTrue(any("I'm Devin" in h for h in self.heard()), self.heard())
        self.assertTrue(friends.knows_devin(self.life))
        self.assertIn("devin", self.contacts())

    def test_no_geek_bar_is_no_crash(self):
        self.life.story["on"] = False
        self.s.ask()
        self.run_for(3)
        self.assertTrue(any("don't even have a Geek Bar" in h for h in self.heard()), self.heard())


class WhispersTest(unittest.TestCase):
    def test_kids_you_dont_know_are_not_all_the_same(self):
        from delinquent_game import whispers

        kinds = {whispers.kind_of(f"{v}:{seat}", 3) for v in range(3, 8) for seat in range(6)}
        self.assertGreater(len(kinds), 4)
        for kind, lines in whispers.KINDS.items():
            self.assertEqual(set(lines), set(whispers.ASK + whispers.CLASS_ONLY), kind)
        answers = [tuple(tuple(r) for _, r in whispers.topics(k)) for k in whispers.KINDS]
        self.assertEqual(len(set(answers)), len(answers))

    def test_a_classmate_you_dont_know_gives_nothing_away(self):
        from delinquent_game import friends

        life = new_life()
        for mate in friends.ROSTER:
            unknown = [t[0] for t in mate.contact(None, False).topics]
            own = [t[0] for t in mate.topics]
            self.assertIn("What's your name?", unknown)
            self.assertFalse(set(unknown) & set(own) - {"What's your name?"}, mate.cid)
            self.assertFalse(friends.known(life, mate.cid))


def new_life():
    from delinquent_game.life import Life

    life = Life()
    life.save = lambda: None
    return life


class CrawlTest(StoryCase):
    """The story's scrolling text (crawl.py), and two of the user's bugs of 2026-12-29."""

    def setUp(self):
        super().setUp()
        self.app.settings["crawls"] = 1

    def test_the_prologue_scrolls_with_the_world_stopped(self):
        from delinquent_game import crawl

        story_life(self.life)
        self.life.story["flags"] = []
        story.start(self.s, story.BY_ID["first_day"])
        top = self.app.stack[-1]
        self.assertIsInstance(top, crawl.Crawl)
        self.assertIn("Your name is Jayden.", self.app.speech.last)
        clock = self.day.now if hasattr(self.day, "now") else None
        self.run_for(20)
        self.assertGreater(len(top.items), 2, "it goes on by itself")
        press(self.app, "return")
        n = len(top.items)
        press(self.app, "up")
        self.assertEqual(top.pos, n - 2, "Up reads back")
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.s)
        self.assertTrue(any(w.startswith("First day.") for w in self.app.speech.said), "then the mission")
        if clock is not None:
            self.assertEqual(self.day.now, clock)

    def test_off_it_is_only_spoken(self):
        self.app.settings["crawls"] = 0
        story_life(self.life)
        self.life.story["flags"] = []
        story.start(self.s, story.BY_ID["first_day"])
        self.assertIs(self.app.stack[-1], self.s)
        self.assertTrue(any("Your name is Jayden" in w for w in self.app.speech.said))

    def test_an_act_opens_with_one(self):
        from delinquent_game import crawl

        self.on("tactile")
        self.assertIsInstance(self.app.stack[-1], crawl.Crawl)
        press(self.app, "escape")
        self.assertEqual(self.mission(), "tactile")

    def test_no_geek_bar_box_without_a_geek_bar(self):
        from delinquent_game import closet

        story_life(self.life)
        self.life.story["flags"] = []
        self.day.left.pop("geekbar", None)
        labels = [i.label for i in closet.reading_machine(self.s).items]
        self.assertFalse(any("Geek Bar" in l for l in labels))
        self.day.get("geekbar")
        labels = [i.label for i in closet.reading_machine(self.s).items]
        self.assertTrue(any("Geek Bar" in l for l in labels))


class BrailleClubTest(StoryCase):
    """Braille club explained before you walk in on it (the user, 2026-12-29)."""

    def test_she_explains_then_you_see_it(self):
        self.on("braille_club")
        self.ev("asked_club")
        self.run_for(2)
        self.assertTrue(any("most popular club" in h for h in self.heard()), self.heard())
        self.ev("room", room="club")
        self.ev("club_shut")
        self.assertIn("braille_club", self.life.story["done"])
        self.assertEqual(tuple(story.BY_ID["old_business"].after), ("braille_club",))
