"""Cerence from your own add-on file: the game keeps only what it needs (addons.py)."""

import os
import shutil
import tempfile
import unittest
import zipfile

import fakes
from test_school import Engine

from delinquent_game.app import DEFAULT_SETTINGS, DelinquentApp

from delinquent_game import addons, cerence

ENGINE = {
    "manifest.ini": 'name = CerenceTTS\nversion = 2025.11.10\nauthor = "Cerence"\n',
    "globalPlugins/CerenceTTS.py": "nvda",
    "synthDrivers/CerenceTTS/__init__.py": "nvda driver",
    "synthDrivers/CerenceTTS/_config.py": "nvda",
    "synthDrivers/CerenceTTS/ttsapi/__init__.py": "ttsapi",
    "synthDrivers/CerenceTTS/ttsapi/languages.py": "x",
    "synthDrivers/CerenceTTS/ttsapi/veTypes.py": "x",
    "synthDrivers/CerenceTTS/ttsapi/common/clm.dat": "data",
    "synthDrivers/CerenceTTS/ttsapi/lib/x32/ve.dll": "32",
    "synthDrivers/CerenceTTS/ttsapi/lib/x64/ve.dll": "64",
    "synthDrivers/CerenceTTS/ttsapi/lib/x64/vplatform.dll": "64",
}


def game():
    app = DelinquentApp(Engine(), fakes.FakeSpeech(), fakes.FakeSounds())
    app.save_settings = lambda: None
    app.settings = dict(DEFAULT_SETTINGS)
    return app


class AddonTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.into = os.path.join(self.dir, "cerence")
        self.driver = cerence.DRIVER

    def tearDown(self):
        cerence.DRIVER = self.driver
        shutil.rmtree(self.dir, ignore_errors=True)

    def addon(self, name, files):
        path = os.path.join(self.dir, name)
        with zipfile.ZipFile(path, "w") as z:
            for n, text in files.items():
                z.writestr(n, text)
        return path

    def test_engine_keeps_only_ttsapi_64_bit(self):
        words = addons.take(self.addon("CerenceTTS_2025.11.10_Gen.nvda-addon", ENGINE), self.into)
        self.assertIn("Got Cerence itself, version 2025.11.10", words)
        got = sorted(os.path.relpath(os.path.join(d, f), self.into).replace(os.sep, "/") for d, _, fs in os.walk(self.into) for f in fs)
        self.assertEqual(got, ["driver/ttsapi/__init__.py", "driver/ttsapi/common/clm.dat", "driver/ttsapi/languages.py",
                               "driver/ttsapi/lib/x64/ve.dll", "driver/ttsapi/lib/x64/vplatform.dll", "driver/ttsapi/veTypes.py"])

    def test_a_voice_is_unpacked_whole(self):
        name = "CerenceTTS-voice-ENU-Tom-embedded-pro"
        path = self.addon("tom.nvda-addon", {"manifest.ini": f"name = {name}\n", "voice/tom.dat": "tom"})
        self.assertIn("Got Tom, pro", addons.take(path, self.into))
        self.assertTrue(os.path.isfile(os.path.join(self.into, name, "voice", "tom.dat")))

    def test_refused(self):
        high = self.addon("high.nvda-addon", {"manifest.ini": "name = CerenceTTS-voice-ENU-Tom-embedded-high\n"})
        french = self.addon("fr.nvda-addon", {"manifest.ini": "name = CerenceTTS-voice-FRF-Thomas-embedded-pro\n"})
        mouse = self.addon("KingMouse.nvda-addon", {"manifest.ini": "name = KingMouse\n"})
        broken = os.path.join(self.dir, "broken.nvda-addon")
        with open(broken, "w") as f:
            f.write("not a zip")
        self.assertIn("high voices", addons.take(high, self.into))
        self.assertIn("only uses English", addons.take(french, self.into))
        self.assertIn("KingMouse isn't Cerence", addons.take(mouse, self.into))
        self.assertIn("isn't an NVDA add-on", addons.take(broken, self.into))
        self.assertFalse(os.path.exists(self.into) and os.listdir(self.into))

    def test_nothing_outside_its_folder(self):
        bad = dict(ENGINE)
        bad["synthDrivers/CerenceTTS/ttsapi/common/../../../../../evil.txt"] = "no"
        with self.assertRaises(ValueError):
            addons.take(self.addon("bad.nvda-addon", bad), self.into)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "evil.txt")))

    def test_found_in_downloads(self):
        os.makedirs(os.path.join(self.dir, "Downloads"))
        shutil.move(self.addon("CerenceTTS_x.nvda-addon", ENGINE), os.path.join(self.dir, "Downloads"))
        self.addon("Downloads/CerenceTTSVoiceManager.nvda-addon", {"manifest.ini": "name = CerenceTTSVoiceManager\n"})
        found = addons.found(self.dir)
        self.assertEqual(len(found), 1)
        self.assertIn("Cerence itself, CerenceTTS_x.nvda-addon, in Downloads", found[0][1])

    def test_dropped_on_the_window(self):
        app = game()
        app.dropped(os.path.join(self.dir, "notes.txt"))
        self.assertIn("only takes NVDA add-on files", app.speech.last)
        app.dropped(os.path.join(self.dir, "missing.nvda-addon"))
        self.assertIn("no file there", app.speech.last)

    def test_in_options(self):
        from delinquent_game import title

        app = game()
        menu = addons.menu(app)
        self.assertTrue(any("Type or paste" in i.text() for i in menu.items))
        self.assertTrue(any(getattr(i, "label", "") == "Cerence from your add-on file" for i in title.options(app).items))


if __name__ == "__main__":
    unittest.main()
