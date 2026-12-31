"""FaceTime through G.722, and Henley as a number you don't know (the user, 2026-12-29)."""

import unittest

import test_story as tst
from test_school import SchoolCase

from delinquent_game import phone, story
from delinquent_game.scene import on_the_phone


class G722Test(SchoolCase):
    def setUp(self):
        super().setUp()
        self.through = []
        self.app.g722 = lambda sound, *line: self.through.append((sound, *line)) or sound

    def test_a_call_goes_through_it(self):
        made = on_the_phone(self.app, lambda *a: ("voice", a))
        self.assertEqual(made("hi", 3), ("voice", ("hi", 3)))
        self.assertEqual(self.through, [(("voice", ("hi", 3)),)])

    def test_with_a_rough_line_it_goes_through_that_too(self):
        on_the_phone(self.app, lambda *a: "voice", 0.7)("hi")
        sound, rough, seed = self.through[0]
        self.assertEqual((sound, rough), ("voice", 0.7))

    def test_every_call_has_its_own_line_and_the_train_is_worse(self):
        import random

        rng = random.Random(1)
        lines = {phone.connection(rng) for _ in range(200)}
        self.assertEqual(lines, {r for r, _ in phone.SIGNAL})
        self.assertGreater(min(phone.connection(rng, "train") for _ in range(50)), 0.35)

    def test_a_bad_line_says_so(self):
        call = phone.Call(self.app.phone, self.s, next(c for c in self.app.phone.contacts() if c.cid == "mom"))
        call.rough = 0.9
        self.app.push(call)
        call.pick_up()
        self.assertIn("The connection's bad.", self.app.speech.said)

    def test_without_the_engine_its_just_the_voice(self):
        self.app.g722 = None
        make = lambda *a: a  # noqa: E731
        self.assertIs(on_the_phone(self.app, make), make)

    def test_facetime_is_a_call_and_face_to_face_isnt(self):
        self.assertTrue(phone.Call.on_the_phone)
        self.assertFalse(phone.FaceToFace.on_the_phone)

    def test_talk_on_the_phone_uses_it(self):
        self.s.talk(4, "yo", self.s.x, 0.0, phone=True)
        self.run_for(1)
        self.assertEqual(len(self.through), 1)
        self.s.talk(4, "yo again", self.s.x, 0.0)
        self.run_for(1)
        self.assertEqual(len(self.through), 1, "out loud in the room, it's just their voice")


class HenleyNumberTest(tst.StoryCase):
    def names(self):
        return [c.name for c in self.app.phone.contacts()]

    def test_a_number_you_dont_know_till_you_meet_him(self):
        tst.story_life(self.life, "henley")
        self.life.story["offered"] = ["henley"]
        self.assertIn("Unknown number", self.names())
        self.assertNotIn("Henley", self.names())
        self.assertEqual(story.contact_for("Henley", self.life).name, "Unknown number")
        story.henley_hits(self.s)  # "I'm Henley"
        self.assertIn("Henley", self.names())
        self.assertNotIn("Unknown number", self.names())

    def test_not_there_at_all_before_he_texts(self):
        tst.story_life(self.life, "henley")
        self.assertNotIn("Unknown number", self.names())
        self.assertNotIn("Henley", self.names())

    def test_once_its_done_hes_henley(self):
        tst.story_life(self.life, "restock")
        self.assertIn("Henley", self.names())


if __name__ == "__main__":
    unittest.main()


class OfficePhoneTest(SchoolCase):
    """The user, 2026-12-31: the phone in the TVI's office rang forever and ever."""

    def setUp(self):
        super().setUp()
        self.no_principal()

    def test_nobody_picks_up_and_they_hang_up(self):
        from delinquent_game import closet

        self.put(3.0, 0.0, "office")
        self.assertTrue(self.run_for(60, lambda: self.s.rings >= closet.RINGS), "it rang")
        self.assertTrue(self.run_for(10, lambda: self.s.caller is None), "they hung up")
        self.assertGreaterEqual(self.s.ringing, closet.CALL_BACK[0] - 1)
        self.s.use_phone()
        self.assertIn("Nobody's calling", self.app.speech.last)


class AlreadyThereTest(tst.StoryCase):
    """The user, 2026-12-31: the TVI mission wanted you out the door and back in when you were in her office."""

    def test_standing_in_her_office_counts(self):
        self.put(3.0, 0.0, "office")
        self.on("reveal")
        self.assertTrue(self.run_for(5, lambda: self.step() == 1), "it moved on without the door")

    def test_somewhere_else_it_still_waits(self):
        self.put(30.0, 0.0, "school")
        self.on("reveal")
        self.run_for(5)
        self.assertEqual(self.step(), 0)
