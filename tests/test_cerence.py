import unittest

import fakes  # noqa: F401  (sets up the paths)
from delinquent_game import cerence


class FakeEngine:
    def __init__(self):
        self.asked = []
        self.voices = {"Samantha": {"embedded-compact": "", "embedded-pro": ""}}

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

    def test_paige_and_alena_speak_with_samantha_at_34(self):
        self.assertEqual(self.make("Hey Jayden.", 16, 0, 78, 1), ("cerence", 22050, 0.9))
        self.make("Hi.", 17, 0, 78, 1)
        (_, voice, variant, pitch, _), (_, _, older, _, _) = cerence.ENGINE.asked
        self.assertEqual((voice, variant, pitch, older), ("Samantha", "embedded-compact", 34, "embedded-pro"))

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
