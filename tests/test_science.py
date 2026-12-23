"""Science class, without a sound card and with time run by hand."""

import random
import unittest

from test_bench import Line, Said, School  # also sets up the paths

from delinquent_game import bible, classmates, science
from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp
from fakes import FakeSounds, FakeSpeech, press, release


class Ready:
    """A line that is made at once."""

    def __init__(self, sound):
        self.sound = sound

    def done(self):
        return True

    def result(self):
        return self.sound


class Now(science.Reader):
    def __init__(self, make, rng):
        self.make, self.rng = make, rng

    def ahead(self, fn, *args):
        return Ready(fn(*args))

    kid = slow = ahead

    def close(self):
        pass


class BibleTest(unittest.TestCase):
    def test_the_whole_bible_is_there(self):
        verses = bible.verses()
        self.assertEqual(len(verses), 31102)
        self.assertEqual(verses[0], ("Genesis 1:1", "In the beginning God created the heaven and the earth."))
        self.assertTrue(verses[-1][0].startswith("Revelation 22:21"))
        self.assertEqual(len({bible.book(r) for r, _ in verses}), 66)

    def test_passages_stay_in_one_book_and_are_not_too_long(self):
        rng = random.Random(1)
        seen = set()
        for _ in range(500):
            p = bible.passage(rng)
            self.assertTrue(1 <= len(p) <= bible.MOST_VERSES)
            self.assertEqual(len({bible.book(r) for r, _ in p}), 1)
            self.assertNotRegex(" ".join(w for _, w in p), r"\b[A-Z]{2,}\b")
            seen.add(bible.book(p[0][0]))
        self.assertGreater(len(seen), 30, "from all over")

    def test_he_builds_to_a_shout(self):
        for n in range(1, 6):
            f = bible.fires(n, random.Random(n))
            self.assertEqual(len(f), n)
            self.assertLess(f[0][0], 0.3)
            self.assertAlmostEqual(f[-1][1], 1.0)
            self.assertTrue(all(b > a for a, b in f))


class ScienceTest(unittest.TestCase):
    def setUp(self):
        self.app = DelinquentApp(School(), FakeSpeech(), FakeSounds())
        self.app.save_settings = lambda: None
        self.app.settings = dict(DEFAULT_SETTINGS)
        self.engine = self.app.engine
        self.play = science.Science(Line, Said, random.Random(3), Now)
        self.app.push(self.play)

    def names(self):
        return [m[0] for m in self.engine.made]

    def run_for(self, seconds, until=None):
        for _ in range(int(seconds * 60)):
            if self.app.stack[-1] is not self.play or (until and until()):
                return
            self.play.update(self.app, 1 / 60)

    def reach(self, state):
        self.run_for(150, lambda: self.play.state == state)
        self.assertEqual(self.play.state, state)

    def hit(self, seconds, out=1.0):
        """A whole pull, with the engine's vape played by hand."""
        press(self.app, "backspace")
        self.engine.phase = "pulling"
        self.run_for(seconds)
        release(self.app, "backspace")
        self.engine.phase = "exhaling"
        self.run_for(out)
        self.engine.phase = ""
        self.run_for(0.05)

    def test_he_reads_then_bangs_then_stares_then_turns_pages(self):
        self.reach("reading")
        self.reach("staring")
        self.assertEqual(self.engine.made[-1][:2], ("tap", "wood"))
        self.assertIsNone(self.play.speaking)
        self.reach("page")
        self.run_for(1.0)
        self.assertIn("page", self.names())

    def test_a_quick_hit_under_his_shouting_is_free(self):
        self.reach("reading")
        self.run_for(60, lambda: (self.play.fire() or 0) > 0.6)
        self.hit(0.5, 0.3)
        self.assertEqual((self.play.score, self.play.hits, self.play.suspicion), (5, 1, 0.0))

    def test_hitting_it_while_he_stares_gets_a_warning_then_gets_you_caught(self):
        self.reach("staring")
        press(self.app, "backspace")
        self.engine.phase = "pulling"
        self.run_for(3, lambda: self.play.state == "warning")
        self.assertEqual(self.play.state, "warning")
        self.run_for(3, lambda: self.play.state == "caught")
        self.assertEqual(self.play.gone, {"geekbar"})
        self.assertIn("Caught. He takes the Geek Bar.", self.app.speech.said)
        self.engine.phase = ""
        self.run_for(1)
        self.assertEqual(self.play.score, 0, "a hit he caught doesn't count")
        self.assertEqual(self.play.current(), "yart")

    def test_losing_both_ends_the_class(self):
        self.reach("reading")
        self.play.catch()
        self.play.catch()
        self.run_for(10)
        self.assertTrue(self.play.over)
        self.assertIn("Both your vapes are gone", self.app.speech.last)

    def test_riskier_hits_score_more(self):
        self.reach("staring")
        self.hit(0.4, 0.2)
        self.assertEqual(self.play.score, 12)

    def test_a_cough_in_silence_is_worse_than_one_held_in_and_free_under_a_shout(self):
        def cough(held_in):
            self.play.suspicion = 0.0
            self.play.coughing, self.play.held_in = 0.3, held_in
            self.run_for(0.3)
            return self.play.suspicion

        self.reach("staring")
        loud, held_in = cough(False), cough(True)
        self.assertGreater(held_in, 0)
        self.assertGreater(loud, 2 * held_in)
        self.reach("reading")
        self.run_for(60, lambda: (self.play.fire() or 0) > 0.9)
        self.assertEqual(cough(False), 0)

    def test_control_holds_a_cough_in(self):
        self.reach("reading")
        self.play.vape, self.play.pulled = "yart", 7.0
        press(self.app, "left ctrl")
        self.play.breathed_out()
        self.assertTrue(self.play.held_in)
        self.assertEqual(self.engine.made[-1], ("cough", 1.0, True))

    def test_he_comes_to_look_when_he_is_suspicious_and_goes_back(self):
        self.reach("staring")
        self.play.warned = True
        self.play.suspicion = 0.9
        self.reach("walking")
        self.run_for(4)
        self.assertGreater(self.play.at_x, 6)
        self.reach("page")
        self.assertEqual(self.play.at_x, science.FRONT)

    def test_the_bell_ends_it_and_keeps_your_best(self):
        self.play.score = 77
        self.run_for(200)
        self.assertIn("bell", self.names())
        self.assertIn("A new best", self.app.speech.last)
        self.assertEqual(self.app.settings["best_science"], 77)
        press(self.app, "escape")
        self.assertEqual(len(self.app.stack), 0)

    def test_pausing_hushes_him_and_he_starts_again(self):
        self.reach("reading")
        self.run_for(1)
        press(self.app, "escape")
        self.assertIsNone(self.play.speaking)
        press(self.app, "escape")
        self.run_for(0.1)
        self.assertEqual(self.play.state, "page")
        self.reach("reading")

    def test_what_he_said_can_be_read_again(self):
        self.reach("reading")
        self.run_for(1)
        press(self.app, "r")
        self.assertRegex(self.app.speech.last, r"^[\w ]+ \d+:\d+\. ")

    def said(self, kind):
        lines = classmates.WHISPERS[kind][1]
        return [m[1] for m in self.engine.made if m[0] == "say" and m[1] in lines]

    def test_the_class_says_amen_after_him_and_it_covers_you(self):
        self.reach("staring")
        self.play.prayer = self.play.reader.line("Let us bow our heads.", 0.2, 0.2)
        self.play.go("calling")
        self.reach("prayer")
        self.engine.made.clear()
        self.assertEqual(self.play.cover(), 0.0)
        self.reach("page")
        self.assertEqual(self.engine.made.count(("say", "Amen.")), 1, "him first")
        self.run_for(3, lambda: self.play.choir > 0)
        self.assertGreaterEqual(self.play.cover(), 0.5)
        self.run_for(1.5)
        self.assertEqual(self.engine.made.count(("say", "Amen.")), 1 + len(classmates.SEATS))

    def test_you_are_warned_just_before_he_looks_if_you_are_pulling(self):
        self.reach("reading")
        self.run_for(60, lambda: not self.play.lines)
        self.play.lookout = False
        self.play.phase = self.engine.phase = "pulling"
        self.run_for(3, lambda: self.said("lookout"))
        self.assertEqual(len(self.said("lookout")), 1)
        press(self.app, "w")
        self.assertIn(self.app.speech.last, classmates.WHISPERS["lookout"][1])
        self.run_for(3, lambda: self.play.state == "staring")
        self.assertEqual(self.play.state, "staring")
        self.assertEqual(len(self.said("lookout")), 1, "only once")

    def test_a_blinker_gets_a_remark_and_never_while_he_stares(self):
        self.reach("page")
        self.play.vape, self.play.pulled = "geekbar", 6.5
        self.play.breathed_out()
        self.play.go("page", 5.0)
        self.run_for(1)
        self.assertEqual(len(self.said("geeked")), 1)
        self.play.go("staring", 3.0)
        self.play.chat("geeked")
        self.assertEqual(len(self.said("geeked")), 1)

    def test_nobody_says_the_same_thing_twice_running(self):
        for _ in range(50):
            self.play.kids.whisper("coming")
        said = self.said("coming")
        self.assertTrue(all(a != b for a, b in zip(said, said[1:])))

    def test_whispers_use_the_breathiness_you_chose(self):
        self.assertEqual(self.play.kids.stock["idle"][2].result().breath, 100)
        self.app.settings["breath"] = 70
        self.play.kids.restock("idle")
        self.assertEqual(self.play.kids.stock["idle"][2].result().breath, 70)

    def test_a_class_without_their_voices_still_runs(self):
        self.play = science.Science(Line, None, random.Random(3), Now)
        self.app.push(self.play)
        self.run_for(200)
        self.assertTrue(self.play.over)

    def test_many_classes_run_to_the_end(self):
        prayers = 0
        for seed in range(30):
            self.play = science.Science(Line, Said, random.Random(seed), Now)
            self.app.push(self.play)
            states = set()
            while not self.play.over:
                self.play.update(self.app, 1 / 30)
                states.add(self.play.state)
            prayers += "prayer" in states
            self.assertEqual(self.play.suspicion, 0.0, "sitting quietly is never suspicious")
        self.assertGreater(prayers, 15)


if __name__ == "__main__":
    unittest.main()
