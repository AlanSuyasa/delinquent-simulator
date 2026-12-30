"""What people say to you on the screen, stopping the world to read it again, and the bathroom not
repeating itself. No sound card."""

import collections
import unittest

from test_places import Band
from test_school import SchoolCase

from delinquent_game import music_room, talk
from delinquent_game.subtitles import KEPT, Captions, Log, Subtitles
from fakes import press, release
from medbox_engine.menu import Action, Menu, TextEntry


class CaptionsTest(SchoolCase):
    def setUp(self):
        self.begin(3)
        self.no_principal()
        self.s.friend = self.s.bully = self.s.fiend = None
        self.s.crowd.scatter()
        self.s.crowd.until_chat = 1e9
        self.app.said_lately.clear()

    def test_what_is_said_to_you_is_shown_and_goes_away(self):
        self.s.talk("principal", "You there.", self.s.x, 0.0)
        self.assertEqual(self.app.captions.rows(), [], "not until it's heard")
        self.tick()
        self.assertEqual(self.app.captions.rows(), ["The principal: You there."])
        self.assertEqual(list(self.app.said_lately), ["The principal: You there."])
        for _ in range(100):
            self.app.captions.update(0.05)
        self.assertEqual(self.app.captions.rows(), [])

    def test_what_you_overhear_is_only_kept(self):
        self.put(8.0, room="bathroom")
        self.s.check_in, self.s.stalls.kids = 1e9, []
        self.s.crowd.until_chat = 0.0
        self.run_for(10)
        self.assertEqual(self.app.captions.rows(), [])
        self.assertTrue(any(t.startswith("A kid: ") for t in self.app.said_lately))

    def test_a_long_one_turns_pages_and_only_three_talk_at_once(self):
        c = Captions(Subtitles())
        c.add("Mom", "word " * 60, 10.0)
        first = c.rows()
        self.assertEqual(len(first), c.ROWS)
        c.update(9.0)
        self.assertNotEqual((c.rows(), c.saying), ([], []))
        for k in range(5):
            c.add("A kid", f"line {k}", 1.0)
        self.assertEqual(c.rows(), [f"A kid: line {k}" for k in (2, 3, 4)])


class StopTest(SchoolCase):
    setUp = CaptionsTest.setUp

    def test_everything_stops_and_then_carries_on(self):
        for k in range(KEPT + 10):
            self.app.remember(f"A kid: line {k}")
        done = []
        self.app.after(0.0, lambda: done.append(1))
        press(self.app, "right")
        x, now, clock = self.s.x, self.day.remaining, self.app.clock
        stack = list(self.app.stack)
        press(self.app, "u")
        self.assertIsInstance(self.app.stack[-1], Log)
        self.assertTrue(self.engine.frozen)
        self.assertIn("line 59", self.app.speech.last)
        self.assertEqual(len(self.app.stack[-1].items), KEPT)
        press(self.app, "up")
        self.assertIn("line 58", self.app.speech.last)
        press(self.app, "home")
        self.assertIn("line 10", self.app.speech.last)
        self.run_for(5)
        self.assertEqual((self.s.x, self.day.remaining, self.app.clock, done), (x, now, clock, []))
        release(self.app, "right")
        press(self.app, "delete")
        self.assertIsInstance(self.app.stack[-1], Log, "nothing opens over it")
        press(self.app, "u")
        self.assertEqual(self.app.stack, stack)
        self.assertFalse(self.engine.frozen)
        self.assertNotIn("right", self.s.held, "you let go while it was stopped")
        self.assertEqual(self.app.said_lately[-1], "A kid: line 59", "reading it adds nothing to it")
        self.run_for(1)
        self.assertEqual(done, [1])
        self.assertLess(self.day.remaining, now)

    def test_escape_carries_on_and_it_opens_with_nothing_to_read(self):
        press(self.app, "u")
        self.assertIn("Nobody has said anything", self.app.speech.last)
        press(self.app, "down")
        press(self.app, "escape")
        self.assertIs(self.app.stack[-1], self.s)

    def test_it_is_still_a_note_on_the_piano(self):
        self.app.combo = Band
        self.app.push(music_room.Piano(self.s))
        press(self.app, "u", "u")
        self.assertIsNone(self.app.stopped)
        press(self.app, "u", ctrl=True)
        self.assertIsNotNone(self.app.stopped)
        press(self.app, "u", ctrl=True)
        self.assertIsInstance(self.app.stack[-1], music_room.Piano)

    def test_it_is_still_a_letter_when_you_type_and_in_a_menu(self):
        entry = TextEntry("Say what?", lambda app, text: None)
        self.app.push(entry)
        press(self.app, "u", "u")
        self.assertEqual(entry.text, "u")
        self.app.push(Menu("Sure?", [Action("No", None), Action("Up", None)]))
        press(self.app, "u", "u")
        self.assertEqual(self.app.stack[-1].pos, 1)
        self.app.push(Menu("Else", [Action("No", None)]))
        press(self.app, "u", "u")
        self.assertIsNotNone(self.app.stopped)

    def test_being_caught_is_kept_and_walking_past_doors_is_not(self):
        self.app.say("Math class.")
        self.assertEqual(list(self.app.said_lately), [])
        self.app.tell("Caught.")
        self.app.say("25")
        self.app.say("The band stops.", interrupt=False)
        self.app.say("25", interrupt=False)
        self.assertEqual(list(self.app.said_lately), ["Caught.", "The band stops."])


class RepeatsTest(SchoolCase):
    def test_the_bathroom_does_not_repeat_itself(self):
        self.no_principal()
        self.put(8.0, room="bathroom")
        self.s.check_in = 1e9
        self.s.fiend = [6.0, 1.0]
        self.engine.made.clear()
        self.run_for(240)
        lines = talk.FIENDS + talk.STALL_TALK + [c[0] for c in talk.GEEK]
        said = collections.Counter(t for t in self.heard() if t in lines)
        self.assertGreater(sum(said.values()), 40)
        self.assertEqual([t for t, n in said.items() if n > 1], [])

    def test_everybody_gets_a_turn_before_anybody_goes_again(self):
        lines = [f"{k}" for k in range(8)]
        for _ in range(3):
            got = []
            for _ in range(8):
                self.app.clock += 31.0
                got.append(self.app.rested(lines, lambda t: [t])[0])
                self.app.spoke(got[-1])
            self.assertEqual(sorted(got), lines)


if __name__ == "__main__":
    unittest.main()
