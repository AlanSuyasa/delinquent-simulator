"""Every name the game uses is defined: a missing import only crashes when that one menu item is picked."""

import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

try:
    from pyflakes import api, messages, reporter
except ImportError:  # pragma: no cover
    api = None


class Quiet(reporter.Reporter if api else object):
    def __init__(self):
        self.found = []

    def flake(self, message):
        if isinstance(message, messages.UndefinedName):
            self.found.append(str(message))

    def unexpectedError(self, filename, msg):
        self.found.append(f"{filename}: {msg}")

    def syntaxError(self, filename, msg, lineno, offset, text):
        self.found.append(f"{filename}:{lineno}: {msg}")


@unittest.skipIf(api is None, "pyflakes isn't installed")
class NamesTest(unittest.TestCase):
    def test_no_undefined_names(self):
        out = Quiet()
        paths = [os.path.join(ROOT, p) for p in ("delinquent_game", "medbox_engine", "main.py")]
        api.checkRecursive(paths, out)
        self.assertEqual(out.found, [])


if __name__ == "__main__":
    unittest.main()
