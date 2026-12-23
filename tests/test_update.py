import unittest

from delinquent_game import update


class Versions(unittest.TestCase):
    def test_newer(self):
        self.assertTrue(update.newer("0.7", "0.6"))
        self.assertTrue(update.newer("0.6.1", "0.6"))
        self.assertTrue(update.newer("v1.0", "0.6"))
        self.assertTrue(update.newer("0.10", "0.9"))

    def test_not_newer(self):
        self.assertFalse(update.newer("0.6", "0.6"))
        self.assertFalse(update.newer("0.6.0", "0.6"))
        self.assertFalse(update.newer("0.5", "0.6"))
        self.assertFalse(update.newer("rubbish", "0.6"))

    def test_source_copies_never_update(self):
        self.assertFalse(update.update(None))


if __name__ == "__main__":
    unittest.main()
