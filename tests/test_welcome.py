"""The question the very first time, speech on and off, and menus on the screen."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
from test_school import SchoolCase

from delinquent_game import title
from delinquent_game.picture import ROWS, Picture, window_size
from fakes import press
from medbox_engine.menu import Info, Menu, TextEntry


class WelcomeTest(SchoolCase):
    def setUp(self):
        super().setUp()
        self.app.stack.clear()
        self.app.push(title.welcome(self.app))

    def settings(self):
        return bool(self.app.setting("screen_reader")), bool(self.app.setting("text_mode"))

    def test_it_is_asked_out_loud_and_on_the_screen(self):
        self.assertIn("Do you use a screen reader?", self.app.speech.last)
        self.assertEqual(self.settings(), (True, True))

    def test_no_means_text_and_not_a_word(self):
        press(self.app, "n", "n")
        self.assertEqual(self.settings(), (False, True))
        said = len(self.app.speech.said)
        self.assertEqual([m.title for m in self.app.stack], ["High school delinquent simulator"])
        press(self.app, "down")
        self.assertEqual(len(self.app.speech.said), said)
        self.assertTrue(self.app.subtitles.page)
        press(self.app, "f5")
        self.assertEqual(self.app.speech.last, "Speech on.")

    def test_yes_means_speech(self):
        press(self.app, "y", "y")
        self.assertEqual(self.settings(), (True, False))
        self.assertIn("High school delinquent simulator", self.app.speech.last)

    def test_the_arrows_work_too(self):
        press(self.app, "down")
        press(self.app, "return")
        self.assertEqual(self.settings(), (False, True))


class MenuOnScreenTest(SchoolCase):
    def setUp(self):
        super().setUp()
        pygame.display.init()
        self.p = Picture(self.app, pygame, pygame.display.set_mode(window_size(800)))
        self.app.settings.update(text_mode=1, graphics=1)

    def test_what_you_are_on_is_always_there_in_full(self):
        words = "a very long thing to say about one key and what it does " * 3
        menu = Menu("Keys", [Info(f"{k} {words}") for k in range(20)])
        for pos in (0, 7, 19):
            menu.pos = pos
            rows = self.p.list_of(menu)
            self.assertEqual(" ".join(t for t, on in rows if on), f"{pos} {words}".strip())
            self.assertIn(f"{pos + 1} of 20", [t for t, _ in rows])
            self.assertLessEqual(len(rows), ROWS + 1)
            self.assertTrue(all(self.app.subtitles.fits(t) for t, _ in rows))

    def test_every_kind_is_drawn(self):
        for top in (title.welcome(self.app), title.main_menu(self.app), TextEntry("Say what?", None)):
            self.app.stack.append(top)
            self.p.menu_rows = []
            self.p.draw(0.04)
            self.assertTrue(self.p.menu_rows)
