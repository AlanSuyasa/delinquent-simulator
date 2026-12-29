import unittest

import fakes  # noqa: F401  (sets up the paths)
from delinquent_game import cerence


class FakeEngine:
    def __init__(self):
        self.asked = []
        self.voices = {"Samantha": {"embedded-compact": "", "embedded-pro": ""}, "Tessa": {"embedded-compact": ""}, "Daniel": {"embedded-pro": "", "embedded-compact": ""}}

    def say(self, text, voice, variant, pitch, rate):
        self.asked.append((text, voice, variant, pitch, rate))
        return b"\x00\x10" * 100


class CastTest(unittest.TestCase):
    def setUp(self):
        self.real, cerence.ENGINE = cerence.ENGINE, FakeEngine()
        self.on = 1
        test = self

        class App:
            def setting(self, key):
                return test.on

        self.made = []
        self.make = cerence.classmate(lambda *a: ("reloq", a[1]), lambda pcm, rate, peak: ("cerence", rate, peak), App())

    def tearDown(self):
        cerence.ENGINE = self.real

    def test_paige_and_alena_speak_with_cerence_at_34(self):
        self.assertEqual(self.make("Hey Jayden.", 16, 0, 78, 1), ("cerence", 22050, 0.9))
        self.make("Hi.", 17, 0, 78, 1)
        (_, voice, variant, pitch, _), (_, alena, kind, _, _) = cerence.ENGINE.asked
        self.assertEqual((voice, variant, pitch, alena, kind), ("Samantha", "embedded-compact", 34, "Tessa", "embedded-compact"), "Alena is Tessa now, so Kiara can be Samantha pro")

    def test_the_story_people(self):
        self.make("Bro.", 19, 0, 78, 1)
        self.make("Hey.", 20, 0, 78, 1)
        (_, henley, kind, pitch, _), (_, kiara, pro, her_pitch, rate) = cerence.ENGINE.asked
        self.assertEqual((henley, kind, pitch), ("Daniel", "embedded-pro", 34))
        self.assertEqual((kiara, pro, her_pitch), ("Samantha", "embedded-pro", 37), "her anime voice")
        self.assertEqual(self.make("Hm.", 18, 0, 78, 1), ("reloq", 18), "Jackson is ReLoq C")

    def test_nobody_random_sounds_like_alena_or_henley(self):
        self.assertNotIn("Tessa", cerence.strangers().values().__str__())
        self.assertNotIn("Daniel", cerence.strangers().values().__str__())

    def test_everybody_else_keeps_reloq_c(self):
        self.assertEqual(self.make("Bro.", 5, 0, 78, 1), ("reloq", 5))

    def test_whispers_are_quieter_and_the_setting_turns_it_off(self):
        self.assertEqual(self.make("Psst.", 16, 80, 78, 1)[2], 0.45)
        self.on = 0
        self.assertEqual(self.make("Hey.", 16, 0, 78, 1), ("reloq", 16))

    def test_strangers_have_their_own_voices_and_turn_back_into_reloq_kids(self):
        voices = {"Samantha": {"embedded-compact": ""}, "Tom": {"embedded-compact": ""}, "Kate": {"embedded-pro": ""}, "Zoe": {"embedded-compact": ""}}
        cerence.ENGINE.voices = voices
        self.assertEqual(cerence.strangers(), {100: ("Tom", "embedded-compact"), 101: ("Zoe", "embedded-compact")}, "compact only, and not Samantha")
        make = cerence.classmate(lambda *a: ("reloq", a[1]), lambda pcm, rate, peak: ("cerence",), type("App", (), {"setting": lambda self, k: self.on, "on": 1})())
        self.assertEqual(make("Bro.", 101, 0, 78, 1), ("cerence",))
        self.assertEqual(cerence.ENGINE.asked[-1][1], "Zoe")
        self.assertEqual(sorted(make.strangers), [100, 101])

    def test_a_stranger_without_cerence_is_a_kid_you_dont_know(self):
        cerence.ENGINE.voices = {"Tom": {"embedded-compact": ""}}
        app = type("App", (), {"setting": lambda self, k: 0})()
        make = cerence.classmate(lambda *a: ("reloq", a[1]), lambda pcm, rate, peak: ("cerence",), app)
        self.assertIn(make("Bro.", 100, 0, 78, 1)[1], cerence.UNKNOWN)

    def test_never_embedded_high_and_only_english(self):
        self.assertIsNone(cerence.FOLDER.match("CerenceTTS-voice-ENU-Samantha-embedded-high"))
        self.assertIsNone(cerence.FOLDER.match("CerenceTTS-voice-VIV-Linh-embedded-compact"))
        self.assertIsNotNone(cerence.FOLDER.match("CerenceTTS-voice-ENG-Kate-embedded-pro"))


if __name__ == "__main__":
    unittest.main()
