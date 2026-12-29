"""The SSI 263 in the game itself: the Braille Lite talks with no NVDA (ssi263.py)."""

import unittest

import fakes  # noqa: F401

from delinquent_game import ssi263, synths


@unittest.skipUnless(ssi263.here(), "the SSI 263 needs 64-bit Windows")
class BrailleLiteTest(unittest.TestCase):
    def test_it_talks(self):
        pcm, rate = ssi263.UNIT.say("Ready. Insert document.")
        self.assertEqual(rate, 22050)
        seconds = len(pcm) / 2 / rate
        self.assertGreater(seconds, 0.8)
        self.assertLess(seconds, 6.0)
        loudest = max(abs(int.from_bytes(pcm[k:k + 2], "little", signed=True)) for k in range(0, len(pcm), 2))
        self.assertGreater(loudest, 2000)

    def test_again_and_odd_letters(self):
        self.assertTrue(ssi263.UNIT.say("Caf\u00e9 \u2014 one two three.")[0])
        self.assertEqual(ssi263.UNIT.say("\u2014 \u00e9")[0], b"")

    def test_synths_use_it_without_nvda(self):
        real = synths.python
        synths.python = lambda: None  # as in the release: no Python to run NVDA's drivers with
        try:
            self.assertTrue(synths.available("ssi263"))
            self.assertFalse(synths.available("dectalk"))
            self.assertTrue(synths.ENGINE.say("ssi263", "Hello.")[0])
        finally:
            synths.python = real


if __name__ == "__main__":
    unittest.main()
