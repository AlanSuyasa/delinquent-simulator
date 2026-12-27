import array
import tempfile
import unittest
import wave
from pathlib import Path

import fakes  # noqa: F401  (sets up the paths)
from delinquent_game import synths


class FakeSynths:
    def __init__(self):
        self.asked = []

    def say(self, voice, text, settings=None):
        self.asked.append((voice, text))
        return b"\x00\x10" * 50, 10000


class SynthsTest(unittest.TestCase):
    def test_the_machine_is_the_ssi_263_and_the_tvi_keeps_her_voice(self):
        real, synths.ENGINE = synths.ENGINE, FakeSynths()
        real_available, synths.available = synths.available, lambda voice: True
        on = [1]

        class App:
            def setting(self, key):
                return on[0]

        try:
            make = synths.grownup(lambda text, who, seed: ("klattara", who), lambda pcm, rate, peak: ("nvda", rate), App())
            self.assertEqual(make("Ready. Insert document.", "machine", 1), ("nvda", 10000))
            self.assertEqual(synths.ENGINE.asked, [("ssi263", "Ready. Insert document.")])
            self.assertEqual(make("Hi.", "tvi", 1), ("klattara", "tvi"))
            on[0] = 0
            self.assertEqual(make("Ready.", "machine", 1), ("klattara", "machine"))
        finally:
            synths.ENGINE, synths.available = real, real_available

    def test_ssi_263_is_the_braille_lite_2000_in_english(self):
        addon, driver, settings = synths.resolve("ssi263")
        self.assertEqual((addon, driver, settings["firmwareType"], settings["voice"]), ("ssi263_speech", "ssi263", "braillelite2000", "en"))
        self.assertEqual(synths.resolve("glottis/glottis"), ("glottis", "glottis", {}))

    def test_any_driver_but_the_forbidden_ones(self):
        with tempfile.TemporaryDirectory() as d:
            for addon, driver in (("ssi263_speech", "ssi263"), ("macintalk", "macintalk"), ("pctalker", "pctalker"), ("Eloquence", "eloquence"), ("glottis", "glottis")):
                folder = Path(d) / addon / "synthDrivers"
                folder.mkdir(parents=True)
                (folder / f"{driver}.py").write_text("")
            real, synths.ADDONS = synths.ADDONS, Path(d)
            try:
                self.assertEqual(synths.drivers(), [("glottis", "glottis"), ("ssi263_speech", "ssi263")])
            finally:
                synths.ADDONS = real

    def test_any_wav_becomes_mono_16_bit(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "x.wav"
            with wave.open(str(path), "wb") as w:
                w.setnchannels(2)
                w.setsampwidth(2)
                w.setframerate(11025)
                w.writeframes(array.array("h", [100, 300, -200, -400]).tobytes())
            pcm, rate = synths.pcm16(path)
            self.assertEqual((list(array.array("h", pcm)), rate), ([200, -300], 11025))
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(1)
                w.setframerate(8000)
                w.writeframes(bytes([128, 255]))
            pcm, _ = synths.pcm16(path)
            self.assertEqual(list(array.array("h", pcm)), [0, 127 << 8])


if __name__ == "__main__":
    unittest.main()
