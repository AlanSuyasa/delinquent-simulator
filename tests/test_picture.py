"""The picture and the subtitles, drawn without a window."""

import os
import random
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
from test_debug import DebugCase
from test_places import Band

from delinquent_game import debug, picture
from delinquent_game.subtitles import Subtitles
from fakes import press, release


class SubtitlesTest(unittest.TestCase):
    def test_pages_and_interrupting(self):
        s = Subtitles()
        s.say("one two three four five six seven eight nine ten " * 4)
        self.assertEqual(len(s.page), 3)
        self.assertTrue(all(s.fits(line) for line in s.page))
        s.say("And this after.", interrupt=False)
        self.assertNotIn("And this after.", s.page)
        for _ in range(2000):
            s.update(0.03)
            if s.page == ["And this after."]:
                break
        self.assertEqual(s.page, ["And this after."])
        s.say("Now.")
        self.assertEqual((s.page, s.pages), (["Now."], []))
        for _ in range(200):
            s.update(0.03)
        self.assertEqual(s.page, [])

    def test_nothing_is_lost_even_from_an_equation(self):
        s = Subtitles()
        text = r"Solve \frac{1}{2}\left(\sqrt{16}\right)^{2}\cdot\begin{matrix}1\end{matrix} now"
        self.assertEqual("".join(s.wrap(text)).replace(" ", ""), text.replace(" ", ""))
        self.assertTrue(all(map(s.fits, s.wrap(text))))


class PictureTest(DebugCase):
    def setUp(self):
        super().setUp()
        pygame.display.init()
        self.screen = pygame.display.set_mode(picture.window_size(1080))
        self.app.combo = Band
        self.app.settings.update(graphics=1, text_mode=1)

    def paint(self):
        self.app.paint(pygame, self.screen, 0.04)
        self.assertFalse(self.app.broken)

    def paint_for(self, seconds):
        for _ in range(int(seconds * 25)):
            self.tick(1 / 25)
            self.paint()

    def ink(self):
        small = pygame.transform.scale(self.screen, (54, 96))
        return sum(small.get_at((x, y))[:3] != small.get_at((0, 95))[:3] for x in range(54) for y in range(96))

    def test_every_place_can_be_drawn(self):
        real = picture.Picture.draw

        def draw(p, dt):  # so that a mistake is a failure here, and not a print
            try:
                real(p, dt)
            except Exception as e:
                self.fail(f"{where}: {e!r}")

        picture.Picture.draw = draw
        self.addCleanup(setattr, picture.Picture, "draw", real)
        press(self.app, "delete")
        labels = [i.label for i in debug.teleports(debug.Here(self.app))]
        press(self.app, "delete")
        for where in labels:
            with self.subTest(where):
                self.pick("Teleport somewhere", where)
                self.paint_for(1.0)
                self.assertGreater(self.ink(), 60)
                press(self.app, "backspace")
                self.paint_for(1.5)
                release(self.app, "backspace")
                self.app.high = 0.9
                self.paint_for(1.0)
                self.app.high = 0.0

    def test_mashing_with_the_picture_on(self):
        rng = random.Random(2)
        keys = ["left", "right", "left shift", "return", "space", "backspace", "up", "down", "c", "f", "x"]
        for room in ("school", "bathroom", "gym", "band", "music", "bleachers", "cafeteria", "office"):
            s = debug.Here(self.app).at_school(2)
            if room != "school":
                s.go_through(room)
            s.flutes.count = 12
            if room not in ("bathroom", "office", "bleachers"):
                s.flutes.begin(6.0)
            for _ in range(250):
                (press if rng.random() < 0.6 else release)(self.app, rng.choice(keys))
                self.tick(0.1)
                self.paint()

    def test_a_cloud_goes_up_and_comes_apart(self):
        self.paint_for(0.2)
        p = self.app.picture
        self.app.cloud(self.s.x, 0.0, 0.5)
        self.paint_for(0.6)
        self.assertGreater(len(p.cloud), 20)
        low = min(c[1] for c in p.cloud)
        self.paint_for(1.0)
        self.assertGreater(min(c[1] for c in p.cloud), low)
        self.paint_for(4)
        self.assertEqual(p.cloud, [])

    def test_it_changes_nothing_and_can_be_turned_off(self):
        luck = self.s.rng.getstate()
        for _ in range(20):
            self.paint()
        self.assertEqual(self.s.rng.getstate(), luck)
        self.app.settings.update(graphics=0, text_mode=0)
        self.paint()
        self.assertEqual(self.ink(), 0)
        press(self.app, "f3")
        self.assertTrue(self.app.setting("text_mode"))
        self.paint()
        self.assertGreater(self.ink(), 0)
        self.assertEqual(self.app.subtitles.page, ["Text mode on."])

    def test_if_it_breaks_the_game_goes_on(self):
        self.paint()
        self.app.picture.scene = None
        self.app.paint(pygame, self.screen, 0.04)
        self.assertTrue(self.app.broken)
        self.tick()

    def test_it_is_always_nine_by_sixteen_and_fits(self):
        for tall in (768, 864, 1080, 1440):
            w, h = picture.window_size(tall)
            self.assertAlmostEqual(w / h, 9 / 16, places=2)
            self.assertLess(h, tall)


if __name__ == "__main__":
    unittest.main()
