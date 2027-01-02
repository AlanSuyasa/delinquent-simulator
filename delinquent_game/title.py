"""The main menu."""

from medbox_engine.menu import Action, Choice, Menu, Number, Submenu, Toggle

from . import achievements, addons, downloads, school, science
from . import life as lives
from .life import Life, new_story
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
        if life.paused:  # saved in the middle of a school day
            from .day import schedule

            periods = schedule()
            now = min(int(life.paused.get("day", {}).get("now", 0)), len(periods) - 1)
            return f"Back to school where you saved, day {life.day}, {life.weekday}, {periods[now].name.lower()}"
        if life.home:
            return f"Go home, day {life.day}, {life.weekday}"
        if life.weekend:
            return f"Wake up, day {life.day}. It's {life.weekday}"
        return f"Go to school, day {life.day}, {life.weekday}"


def start_over(app):
    life = Life.load()
    if life.in_story:
        life.expelled(story=new_story())
        return "The story starts over. Your first day at a new school, and nobody knows you. It's Monday, and you have science first."
    life.expelled()
    return "A new school, and nobody knows you. It's Monday, and you have science first."


# ----------------------------------------------------------------- save slots (the user, 2026-12-28)


def free_slot():
    return next((n for n in range(1, lives.SLOTS + 1) if not lives.slot_path(n).exists()), None)


def use_slot(app, n):
    lives.slot[0] = n
    app.set_setting("slot", n)


def slots(app):
    def switch(n):
        def fn(app):
            use_slot(app, n)
            app.replace(main_menu(app))
            app.say(f"Slot {n}. {Continue().text()}.")

        return fn

    def new(n):
        def fn(app):
            use_slot(app, n)
            life = Life.load()  # nobody's lived here: the story, from the start
            life.save()
            app.replace(main_menu(app))
            school.start(app)

        return fn

    def clear(n):
        def fn(app):
            try:
                lives.slot_path(n).unlink()
            except OSError:
                pass
            if lives.slot[0] == n:
                use_slot(app, next((k for k in range(1, lives.SLOTS + 1) if lives.slot_path(k).exists()), 1))
            app.replace(main_menu(app))
            app.say(f"Slot {n} is empty now.")

        return fn

    items = []
    for n in range(1, lives.SLOTS + 1):
        path = lives.slot_path(n)
        playing = ", playing" if lives.slot[0] == n else ""
        if path.exists():
            items.append(Action(f"Slot {n}{playing}: {Life.load(path).describe()}", switch(n), sound=None))
        else:
            items.append(Action(f"Slot {n}{playing}: empty. Start the story here", new(n), sound=None))
    kept = [n for n in range(1, lives.SLOTS + 1) if lives.slot_path(n).exists()]
    if kept:
        items.append(Submenu("Empty a slot", lambda: Menu("Empty which slot?", [
            Action(f"Slot {n}", clear(n), confirm=f"Lose everything in slot {n}?", sound=None) for n in kept])))
    return Menu("Save slots", items)


def ask_about_the_story(app):
    """The first time the new version starts with an old life in the slot (the user)."""

    def yes(app):
        app.set_setting("asked_story", 1)
        n = free_slot()
        if n is None:
            app.replace(main_menu(app))
            app.say("Every slot has a life in it. Empty one in Save slots, and start the story there.")
            return
        use_slot(app, n)
        Life.load().save()
        app.replace(main_menu(app))
        app.say(f"Your old life is kept. The story's in slot {n}.")
        school.start(app)

    def no(app):
        app.set_setting("asked_story", 1)
        app.replace(main_menu(app))
        app.say("Your old life it is. The story's in Save slots whenever you want it.")

    return Menu(
        "New: mission mode is available. Would you like to try it? You can keep your old save slot.",
        [Action("Yes, start the story in a new slot", yes, sound=None), Action("No, keep playing my old life", no, sound=None)],
        hotkeys={"y": yes, "n": no},
        on_escape=no,
    )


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
            Toggle("Story scrolls, the story's text a line at a time between acts", lambda: app.setting("crawls"), lambda on: app.set_setting("crawls", int(on))),
            Toggle("Skip the quiet weeks, to the week before a birthday or a holiday", lambda: app.setting("skip_weeks"), lambda on: app.set_setting("skip_weeks", int(on))),
            Toggle("Stick figures on the screen", lambda: app.setting("graphics"), lambda on: app.set_setting("graphics", int(on))),
            Toggle("Text mode, what the screen reader says and what people say to you, as subtitles", lambda: app.setting("text_mode"), lambda on: app.set_setting("text_mode", int(on))),
            Toggle("Speech", lambda: app.setting("screen_reader"), app.set_speech),
        ],
    )


def main_menu(app):
    if not app.settings.get("asked_story"):
        if lives.current_path().exists() and not Life.load().in_story:
            return ask_about_the_story(app)
        app.settings["asked_story"] = 1  # a new player's first life is the story already
    return Menu(
        "High school delinquent simulator",
        [
            Continue(),
            Submenu("Save slots", lambda: slots(app)),
            Submenu("Achievements", lambda: achievements.menu(app)),
            Submenu("Practice", practice),
            Submenu("Sound bench", lambda: bench_menu(app)),
            Submenu("Options", lambda: options(app)),
            Action("Start your whole life over", start_over, confirm="Lose your days, money and paprika?", sound=None),
            Action("Quit", lambda app: app.quit(), sound=None),
        ],
        on_escape=lambda app: app.quit(),
    )
