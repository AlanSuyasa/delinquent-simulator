"""The decks (the user, 2027-01-01): eight bars of scratching, on our own beat and our own ahh."""

import unittest

import test_defacto as td
from fakes import press

from delinquent_game import defacto, dj, rep


class GridTest(unittest.TestCase):
    def test_the_sixteenths_swing(self):
        self.assertAlmostEqual(dj.on_grid(0.0), 0.0)
        self.assertAlmostEqual(dj.on_grid(dj.STEP + dj.SWING), 0.0)
        self.assertAlmostEqual(dj.on_grid(2 * dj.STEP), 0.0)
        self.assertGreater(dj.on_grid(0.5 * dj.STEP), dj.ON_GRID)

    def test_score(self):
        self.assertEqual(dj.score(0, 0, 0), 0)
        self.assertEqual(dj.score(10, 12, 3), 10 * dj.POINTS_A_CUT + 3 * dj.POINTS_A_KIND)
        self.assertEqual(dj.score(1000, 1000, 7), dj.MOST)
        self.assertIn("barely", dj.verdict(1, 2))
        self.assertIn("Clean", dj.verdict(10, 10))

    def test_every_move_has_its_own_key(self):
        keys = [(m[0], m[1]) for m in dj.MOVES]
        self.assertEqual(len(keys), len(set(keys)))


class DecksTest(td.StripCase):
    def setUp(self):
        super().setUp()
        self.inside()

    def test_big_mark_wants_rep_first(self):
        self.at(defacto.DECKS_AT)
        self.assertNotIsInstance(self.app.stack[-1], dj.DjSet)

    def test_a_set_once_a_night(self):
        self.life.rep = rep.LEVELS[defacto.DECKS_LEVEL][0]
        self.at(defacto.DECKS_AT)
        g = self.app.stack[-1]
        self.assertIsInstance(g, dj.DjSet)
        self.assertTrue(dj.playing(self.app))
        self.assertEqual(self.s.club_loudness("defacto")["gain"], 0.0, "the club's music is off while you cut")
        self.run_for(dj.LEAD_IN + 0.1)
        for move in dj.MOVES:  # on the beat, every kind
            g.start = self.s.now
            press(self.app, move[0], shift=move[1])
        g.start = self.s.now - 0.5 * dj.STEP  # and one off it
        press(self.app, "right")
        self.assertEqual((g.good, g.cuts, len(g.kinds)), (len(dj.MOVES), len(dj.MOVES) + 1, len(dj.MOVES)))
        score = self.s.day.score
        g.start = self.s.now
        self.run_for(dj.BARS * dj.BAR + 0.5)
        self.assertNotIsInstance(self.app.stack[-1], dj.DjSet)
        self.assertEqual(self.s.day.score - score, dj.score(len(dj.MOVES), len(dj.MOVES) + 1, len(dj.MOVES)))
        self.assertEqual(self.s.club_loudness("defacto")["gain"], defacto.MUSIC)
        self.at(defacto.DECKS_AT)
        self.assertNotIsInstance(self.app.stack[-1], dj.DjSet, "once a night")

    def test_escape_steps_off(self):
        self.life.rep = rep.LEVELS[defacto.DECKS_LEVEL][0]
        self.at(defacto.DECKS_AT)
        press(self.app, "escape")
        self.assertNotIsInstance(self.app.stack[-1], dj.DjSet)


if __name__ == "__main__":
    unittest.main()
