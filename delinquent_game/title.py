"""The main menu."""

from medbox_engine.menu import Action, Choice, Menu, Number, Submenu, Toggle

from . import addons, downloads, school, science
from .life import Life
from .bench import bench_menu
from .math_class import Math
from .play import start


def welcome(app):
    """The very first thing, once: how you play. It's on the screen and read out, for whoever it is."""
    app.settings["text_mode"] = 1  # only kept if you say so

    def choose(speech):
        def fn(app):
            app.set_setting("text_mode", int(not speech))
            app.set_speech(speech)
            app.replace(main_menu(app))

        return fn

    yes, no = choose(True), choose(False)
    return Menu(
        "Do you use a screen reader?",
        [Action("Yes, read everything out loud", yes, sound=None), Action("No, I'll read the screen", no, sound=None)],
        intro="Press Y for yes or N for no. Or use the up and down arrows, and Enter. F5 turns speech on or off later.",
        hotkeys={"y": yes, "n": no},
        on_escape=lambda app: app.quit(),
    )


def practice():
    return Menu(
        "Practice",
        [Action("Science class on its own", science.start, sound=None),
            Action("Math class on its own", lambda app: app.push(Math(app.preach, app.classmate)), sound=None),
            Action("Test hallway", start, sound=None)],
    )


class Continue(Action):
    """Says what you'd be going back to."""

    def __init__(self):
        super().__init__("Go to school", school.start, sound=None)

    def text(self):
        life = Life.load()
        if life.home:
            return f"Go home, day {life.day}, {life.weekday}"
        if life.weekend:
            return f"Wake up, day {life.day}. It's {life.weekday}"
        return f"Go to school, day {life.day}, {life.weekday}"


def start_over(app):
    life = Life.load()
    life.expelled()
    return "A new school, and nobody knows you. It's Monday, and you have science first."


def options(app):
    """Everything you set once and leave (the user, 2026-12-28: out of the main menu)."""

    def volume(label, name):
        return Number(label, lambda: app.setting(name) * 100, lambda v: app.set_setting(name, v / 100), 0, 100, 5, 20, "percent")

    return Menu(
        "Options",
        [
            volume("Volume", "master"),
            volume("Kids' voices", "kids"),
            volume("Adults' voices", "adults"),
            volume("Room hum", "hum"),
            volume("Menu volume", "interface"),
            Choice("Real steps", lambda: app.setting("real_steps"), lambda i: app.set_setting("real_steps", int(i)),
                   ["Off", "Only after a hit of the Geek Bar or a kretek, till it's gone", "Always"]),
            Choice("Dreams", lambda: app.setting("dreams"), lambda i: app.set_setting("dreams", int(i)), ["Off", "Some nights", "Every night"]),
            Choice("Jayden talks", lambda: app.setting("jayden"), lambda i: app.set_setting("jayden", int(i)),
                   ["Never", "Only in conversations", "A lot: in conversations, about what happens, and to himself"]),
            *([Toggle("NVDA synths for old technology, like the SSI 263 in the TVI's closet", lambda: app.setting("nvda_synths"), lambda on: app.set_setting("nvda_synths", int(on)))] if app.has_synths else []),
            *([Toggle("Cerence voices for Paige, Alena, the tuba and strangers", lambda: app.setting("cerence"), lambda on: app.set_setting("cerence", int(on)))] if app.has_cerence else []),
            Submenu("Download Cerence voices", lambda: downloads.menu(app)),
            Submenu("Cerence from your add-on file", lambda: addons.menu(app)),
            Toggle("Stick figures on the screen", lambda: app.setting("graphics"), lambda on: app.set_setting("graphics", int(on))),
            Toggle("Text mode, what the screen reader says and what people say to you, as subtitles", lambda: app.setting("text_mode"), lambda on: app.set_setting("text_mode", int(on))),
            Toggle("Speech", lambda: app.setting("screen_reader"), app.set_speech),
        ],
    )


def main_menu(app):
    return Menu(
        "High school delinquent simulator",
        [
            Continue(),
            Submenu("Practice", practice),
            Submenu("Sound bench", lambda: bench_menu(app)),
            Submenu("Options", lambda: options(app)),
            Action("Start your whole life over", start_over, confirm="Lose your days, money and paprika?", sound=None),
            Action("Quit", lambda app: app.quit(), sound=None),
        ],
        on_escape=lambda app: app.quit(),
    )
