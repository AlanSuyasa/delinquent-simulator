"""Your own music in the De Facto (the user, 2026-12-29: "id rather have my own music")."""

import tempfile
import unittest
from pathlib import Path

from test_defacto import StripCase

from delinquent_game import defacto


class Song:
    text = "a song"

    def __init__(self, seconds):
        self.seconds = seconds


class SongsTest(StripCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        for name in ("one.mp3", "two.ogg", "notes.txt"):
            (Path(self.folder.name) / name).write_bytes(b"")
        self.was = defacto.SONGS
        defacto.SONGS = [Path(self.folder.name)]
        super().setUp()
        self.loaded = []
        self.app.song_file = lambda path: self.loaded.append(Path(path).name) or Song(3.0)
        self.app.muffle = lambda sound, hz: Song(sound.seconds)

    def tearDown(self):
        defacto.SONGS = self.was
        self.folder.cleanup()

    def test_only_sound_files(self):
        self.assertEqual(sorted(p.name for p in defacto.songs()), ["one.mp3", "two.ogg"])

    def test_they_play_inside_one_after_another(self):
        self.money(3000)
        self.at(defacto.DOOR_AT)
        self.assertEqual(self.s.room, defacto.DEFACTO)
        self.run_for(1.0)
        self.assertEqual(len(self.loaded), 1)
        self.assertIsNotNone(self.s.song["ids"])
        self.run_for(3.0)
        self.assertEqual(len(self.loaded), 2, "the next song")
        self.assertNotEqual(self.loaded[0], self.loaded[1])

    def test_no_kick_to_keep(self):
        self.money(3000)
        self.at(defacto.DOOR_AT)
        score = self.s.day.score
        self.at(defacto.FLOOR_AT)
        self.assertIs(self.app.stack[-1], self.s, "no dance game")
        self.assertEqual(self.s.day.score, score + defacto.DANCE_KICKS * defacto.DANCE_POINTS)

    def test_walking_away_stops_it(self):
        self.money(3000)
        self.at(defacto.DOOR_AT)
        self.run_for(1.0)
        self.at(1.0)
        self.s.x = 1.0
        self.run_for(0.5)
        self.assertIsNone(self.s.song)


if __name__ == "__main__":
    unittest.main()
