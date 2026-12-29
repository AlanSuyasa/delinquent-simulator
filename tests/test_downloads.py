"""The Cerence voice downloader (the user, 2026-12-28), with a pretend AccessMind: no network."""

import hashlib
import io
import json
import os
import tempfile
import unittest
import zipfile

import fakes  # noqa: F401  (the path to the game)
from delinquent_game import cerence, downloads
from medbox_engine.menu import Action, Info


def package(name):
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w") as f:
        f.writestr(f"enu/speech/components/enu_{name.lower()}_embedded-pro.dat", b"voice")
        f.writestr(f"enu/speech/ve/ve_pipeline_enu_{name.lower()}.hdr", b"header")
    return z.getvalue()


def entry(name, kind="embedded-pro", lang="ENU", data=b"", url=None):
    return {"voice_name": name, "language": "American English", "lang_code": lang, "gender": "Male", "voice_type": kind,
            "package_hash": hashlib.sha1(data).hexdigest(), "size_in_bytes": len(data),
            "download_url": url or f"{downloads.HOST}ve-voices/{name}.zip"}


class FakeApp:
    def __init__(self):
        self.said, self.stack, self.timers = [], [], []

    def say(self, text, interrupt=True):
        self.said.append(text)

    def after(self, seconds, fn):
        self.timers.append(fn)

    def run(self):
        while self.timers:
            self.timers.pop(0)()


class DownloadsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.was = cerence.DOWNLOADS, cerence.ADDONS, downloads.fetch, downloads.Downloads.thread
        cerence.DOWNLOADS = cerence.ADDONS = self.tmp.name
        self.bob = package("Bob")
        self.files = {downloads.LIST: json.dumps([
            entry("Bob", data=self.bob),
            entry("Bob", kind="embedded-high"),
            entry("Linh", lang="VIV"),
            entry("Sneaky", url="https://example.com/x.zip"),
        ]).encode(), f"{downloads.HOST}ve-voices/Bob.zip": self.bob}
        downloads.fetch = lambda url, timeout=30: self.files[url]
        downloads.Downloads.thread = lambda self, fn: fn()  # at once, for the test

    def tearDown(self):
        cerence.DOWNLOADS, cerence.ADDONS, downloads.fetch, downloads.Downloads.thread = self.was
        self.tmp.cleanup()

    def test_only_english_and_never_high(self):
        voices = downloads.english(json.loads(self.files[downloads.LIST]))
        self.assertEqual([(v["voice_name"], v["voice_type"]) for v in voices], [("Bob", "embedded-pro")])

    def test_pick_one_and_its_there(self):
        app = FakeApp()
        d = downloads.Downloads(app)
        menu = d.open()
        app.stack.append(menu)
        app.run()
        bob = next(it for it in menu.items if isinstance(it, Action) and it.label.startswith("Bob"))
        self.assertEqual(bob.confirm, "Do you want to download this?")
        bob.fn(app)
        app.run()
        self.assertIn("Bob is ready", " ".join(app.said))
        self.assertIn("embedded-pro", cerence.installed()["Bob"])
        self.assertTrue(os.path.isfile(os.path.join(self.tmp.name, "CerenceTTS-voice-ENU-Bob-embedded-pro", "manifest.ini")))
        self.assertTrue(any(isinstance(it, Info) and it.label.startswith("Bob") and "installed" in it.label for it in menu.items))

    def test_a_bad_file_is_never_kept(self):
        self.files[f"{downloads.HOST}ve-voices/Bob.zip"] = b"not the voice"
        app = FakeApp()
        d = downloads.Downloads(app)
        d.voices = downloads.english(json.loads(self.files[downloads.LIST]))
        d.menu = d.open()
        d.start([d.voices[0]])
        app.run()
        self.assertIn("doesn't match", " ".join(app.said))
        self.assertNotIn("Bob", cerence.installed())

    def test_nothing_from_anywhere_else(self):
        downloads.fetch = self.was[2]
        with self.assertRaises(ValueError):
            downloads.fetch("https://example.com/voices.json")


if __name__ == "__main__":
    unittest.main()
