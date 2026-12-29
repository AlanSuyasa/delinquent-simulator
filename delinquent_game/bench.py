"""The sound bench: hear and judge every synthesized sound before the game is built on it.

Backspace, held, pulls on the vape anywhere in the bench. Letting go breathes out.
"""

import random

from medbox_engine.menu import Action, Choice, Info, Menu, Number, Submenu, Toggle

from . import bible, classmates, talk, vapes

# name, then the engine's room settings
COUGH = 0.45  # how loud you cough. Any louder and it overloads with the volume all the way up
ROOMS = [
    ("None, completely dry", dict(wet=0.0)),
    ("Hallway", dict(size=1.7, decay=1.5, damp=0.25, wet=0.4, predelay_ms=14)),
    ("Classroom", dict(size=0.8, decay=0.6, damp=0.5, wet=0.25, predelay_ms=8)),
    ("Bathroom", dict(size=0.35, decay=0.3, damp=0.45, wet=0.14, predelay_ms=2)),
    ("Gym", dict(size=2.2, decay=3.0, damp=0.35, wet=0.45, predelay_ms=32)),
    ("Cafeteria", dict(size=1.8, decay=1.2, damp=0.3, wet=0.38, predelay_ms=18)),
    ("Outside", dict(size=2.4, decay=0.5, damp=0.7, wet=0.06, predelay_ms=40)),
    ("House", dict(size=0.6, decay=0.4, damp=0.6, wet=0.18, predelay_ms=5)),
    ("Stairwell", dict(size=1.1, decay=2.4, damp=0.12, wet=0.5, predelay_ms=9)),
    ("Under the bleachers", dict(size=1.3, decay=0.9, damp=0.6, wet=0.25, predelay_ms=6)),
]


def set_room(app, i):
    app.set_setting("room", int(i))
    app.engine.room(**ROOMS[int(i)][1])


class Sequence:
    """Sounds one after another. Starting another sequence or leaving the menu ends it."""

    def __init__(self, app):
        self.app = app
        self.menu = app.stack[-1]
        app.sequence = self

    def at(self, seconds, fn):
        self.app.after(seconds, lambda: fn() if self.app.sequence is self and self.app.stack[-1:] == [self.menu] else None)


# --------------------------------------------------------------------------- the vape


def vape_id(app):
    kinds = app.engine.vapes()
    return kinds[min(int(app.setting("vape")), len(kinds) - 1)][0]


def cough_chance(vape, seconds):
    """How likely a pull this long makes you cough, 0 to 1. The yart is much harsher."""
    if vapes.harsh(vape):
        return max(0.0, min(0.95, (seconds - 1.0) / 4.0))
    return max(0.0, min(0.6, (seconds - 3.0) / 7.0))


def press(app):
    app.pull_vape = vape_id(app)
    app.pull_number = getattr(app, "pull_number", 0) + 1
    app.engine.vape_press(app.pull_vape)


def release(app, rng=random):
    seconds = app.engine.vape_release()
    if seconds > 0:
        app.toke(getattr(app, "pull_vape", vape_id(app)), seconds)
    if seconds <= 0 or not int(app.setting("coughs")):
        return
    vape = getattr(app, "pull_vape", vape_id(app))
    # Nobody takes a blinker without coughing.
    if seconds >= app.engine.blinker_seconds() or rng.random() < cough_chance(vape, seconds):
        strength = min(1.0, seconds / (5.0 if vapes.harsh(vape) else 9.0))
        number = app.pull_number

        def cough():
            # Not over the top of the next pull.
            if app.pull_number == number:
                app.engine.cough(strength)

        app.after(app.engine.breath_seconds(seconds) * 0.8, cough)


def vape_menu(app):
    names = [n for _, n in app.engine.vapes()]
    return Menu(
        "Vapes",
        [
            Info("Hold Backspace to pull, let go to breathe out"),
            Choice("Vape", lambda: app.setting("vape"), lambda i: app.set_setting("vape", int(i)), names),
            Toggle("Long pulls make you cough", lambda: bool(app.setting("coughs")), lambda on: app.set_setting("coughs", int(on))),
        ],
    )


# --------------------------------------------------------------------------- the cane


def play(fn):
    """A menu action that only makes a sound, with nothing spoken over it."""
    return lambda app: (fn(), None)[1]


def strength_item(app):
    return Number(
        "How hard you tap", lambda: app.setting("strength") * 100, lambda v: app.set_setting("strength", v / 100),
        5, 100, 5, 20, "percent",
    )


def material_menu(app, mid, name):
    e = app.engine
    return Menu(
        name,
        [
            Action("Tap", play(lambda: e.tap(mid, app.setting("strength"))), sound=None),
            Action("Sweep across it", play(lambda: e.sweep(mid, 0.7)), sound=None),
            Action("Hook on to it", play(lambda: e.hook(mid)), sound=None),
            strength_item(app),
        ],
    )


def compare(app):
    """Say each material and tap it twice."""
    seq = Sequence(app)
    at = 0.0
    for mid, name, _ in app.engine.materials():
        seq.at(at, lambda name=name: app.say(name))
        for extra in (1.2, 1.7):
            seq.at(at + extra, lambda mid=mid: app.engine.tap(mid, app.setting("strength")))
        at += 2.6


def cross(app):
    """The whole platforming move: open air, then the other side, then across to it."""
    seq, e = Sequence(app), app.engine
    t = e.swish()
    seq.at(t + 0.35, lambda: e.hook("tile"))
    seq.at(t + 1.2, lambda: e.pull_across(3.0))
    land = t + 1.2 + 0.65
    seq.at(land, lambda: e.step("tile", "sneakers", 0.9))
    seq.at(land + 0.22, lambda: e.step("tile", "sneakers", 0.5))


class Quiz(Menu):
    """Name the material from the tap alone."""

    def __init__(self, app, rng=random):
        items = [Action("Hear it again", play(self.tap), sound=None)]
        items += [Action(name, lambda app, mid=mid: self.guess(mid), sound=None) for mid, name, _ in app.engine.materials()]
        super().__init__("What is the cane touching?", items, intro="Up and Down for the answers, Enter to choose.")
        self.app = app
        self.rng = rng
        self.right = self.asked = 0
        self.answer = None

    def enter(self, app):
        super().enter(app)
        self.pick()
        self.tap_soon(4.0)

    def tap_soon(self, seconds):
        """Once the screen reader has had time to finish."""
        Sequence(self.app).at(seconds, self.play_it)

    def pick(self):
        self.answer = self.rng.choice(self.app.engine.materials())

    def tap(self):
        Sequence(self.app)  # so the one that was coming doesn't play as well
        self.play_it()

    def play_it(self):
        self.app.engine.tap(self.answer[0], self.app.setting("strength"))

    def guess(self, mid):
        self.asked += 1
        name = self.answer[1]
        if mid == self.answer[0]:
            self.right += 1
            said = f"Right, {name}."
        else:
            said = f"No, that was {name}."
        self.pick()
        self.tap_soon(2.5)
        return f"{said} {self.right} of {self.asked}. Next."


def cane_menu(app):
    items = [
        Submenu(name, lambda mid=mid, name=name: material_menu(app, mid, name), hint=None)
        for mid, name, _ in app.engine.materials()
    ]
    items += [
        Action("Open air", play(app.engine.swish), sound=None),
        Action("Fold it", play(lambda: app.engine.fold(True)), sound=None),
        Action("Unfold it", play(lambda: app.engine.fold(False)), sound=None),
        Action("Hook across a gap", cross, sound=None),
        Action("Compare every material", compare, sound=None),
        Submenu("Quiz: guess the material", lambda: Quiz(app), hint=None),
        strength_item(app),
    ]
    return Menu("Cane", items)


# --------------------------------------------------------------------------- footsteps and coughs


def walk(app, mid, shoe, steps=8):
    seq, e = Sequence(app), app.engine
    effort = app.setting("effort")
    for i in range(steps):
        seq.at(i * e.pace(effort), lambda: e.step(mid, shoe, effort))


def effort_name(v):
    return "sneaking" if v < 0.3 else "walking" if v < 0.75 else "running"


def set_effort(app, percent):
    app.set_setting("effort", percent / 100)
    return f"{round(percent)} percent, {effort_name(percent / 100)}"


def steps_menu(app):
    def shoe_menu(shoe, name):
        items = [
            Action(floor, lambda app, mid=mid: walk(app, mid, shoe), sound=None)
            for mid, floor, walkable in app.engine.materials()
            if walkable
        ]
        return Menu(name, items, intro="Enter walks eight steps.")

    items = [
        Submenu(name, lambda shoe=shoe, name=name: shoe_menu(shoe, name), hint=None) for shoe, name in app.engine.shoes()
    ]
    items.append(
        Number(
            "Speed, from sneaking to running", lambda: app.setting("effort") * 100, lambda v: set_effort(app, v),
            10, 100, 5, 20, "percent",
        )
    )
    return Menu("Footsteps", items)


def cough_menu(app):
    e = app.engine
    items = [
        Action("Small cough", play(lambda: e.cough(0.1)), sound=None),
        Action("Cough", play(lambda: e.cough(0.5)), sound=None),
        Action("Coughing fit", play(lambda: e.cough(1.0)), sound=None),
        Action("Trying to hold it in", play(lambda: e.cough(0.7, held_in=True)), sound=None),
        Action("Someone else, higher voice", play(lambda: e.cough(0.6, pitch=215.0, size=1.18)), sound=None),
    ]
    return Menu("Coughs", items)


# --------------------------------------------------------------------------- the top


def preacher_menu(app):
    last = []

    def read(a, b):
        def fn(app):
            if last:
                app.engine.stop(last.pop())
            _, words = bible.passage()[0]
            sound = app.preach(words, a, b, random.randrange(1 << 32))
            last.append(app.engine.play_made(sound, 0.9))

        return fn

    return Menu(
        "The science teacher",
        [
            Action("A random verse, read quietly", read(0.05, 0.1), sound=None),
            Action("A random verse, building up", read(0.1, 1.0), sound=None),
            Action("A random verse, shouted", read(0.9, 1.0), sound=None),
            Action("Turn a page", play(lambda: app.engine.page()), sound=None),
            Action("The bell", play(lambda: app.engine.bell(2.2)), sound=None),
        ],
        intro="Enter reads another one.",
    )


def class_menu(app):
    """The class's voices, from where you sit, and how breathy their whispers are."""
    if not app.classmate:
        return Menu("Classmates", [Info("Their voices aren't built in. They need ReLoq C's source: see the README")])
    e = app.engine

    def play_from(who, sound, loud):
        e.play_made(sound, **classmates.placed(who, loud, 10.0, 3.0))

    def sit(app):
        # Placed sounds are heard from your seat in science.
        e.stand(10.0, 0.0, 3.0)
        return Sequence(app)

    def whisper(kind):
        def fn(app):
            sit(app)
            _, who, sound = classmates.make_whisper(app.classmate, kind, random, int(app.setting("breath")))
            play_from(who, sound, 0.5)

        return fn

    def amen(app):
        seq = sit(app)
        for who, sound in classmates.make_amen(app.classmate, random):
            seq.at(random.uniform(0.0, 0.09), lambda who=who, sound=sound: play_from(who, sound, 0.17))

    return Menu(
        "Classmates",
        [
            Action("Everyone says amen", amen, sound=None),
            Action("He's about to look", whisper("lookout"), sound=None),
            Action("He's coming over", whisper("coming"), sound=None),
            Action("You are geeked", whisper("geeked"), sound=None),
            Action("You got caught", whisper("caught"), sound=None),
            Action("Something stupid", whisper("idle"), sound=None),
            Number(
                "Breathiness of a whisper", lambda: app.setting("breath"), lambda v: app.set_setting("breath", int(v)),
                0, 100, 5, 20, "percent",
            ),
        ],
        intro="Enter plays another one. The breathiness is used in class too.",
    )


def school_menu(app):
    """The school's other sounds, and the adults."""
    e = app.engine

    def adult(who, lines):
        return lambda app: (e.play_made(app.grownup(random.choice(lines), who, random.randrange(1 << 32))), None)[1]

    def pinging(pitch):
        def fn(app):
            sound = e.play_made(app.ping(pitch), 0.35, looping=True)
            app.after(2.0, lambda: e.stop(sound))

        return fn

    def kid(text, who, excited=0):
        return app.classmate(text, who, 0, 58, random.randrange(1 << 32), excited)

    def oh_my_god(app):
        if app.classmate:
            e.play_made(kid(random.choice(talk.OH_MY_GOD), random.randrange(8), 1), 0.9)

    def chat(app):
        if not app.classmate:
            return
        seq, at, pair = Sequence(app), 0.0, random.sample(range(8), 2)
        for k, text in enumerate(random.choice(talk.CHATS)):
            sound = kid(text, pair[k % 2])
            seq.at(at, lambda sound=sound: e.play_made(sound, 0.7))
            at += sound.seconds + 0.12

    return Menu(
        "Around the school",
        [
            Action("Your friend's ping", pinging(1.0), sound=None),
            Action("Your friend's ping, from upstairs", pinging(1.5), sound=None),
            Action("Your friend's ping, from downstairs", pinging(0.7), sound=None),
            Action("The principal", adult("principal", ["I'll take that. I've got a whole drawer of these.", "Is that mango? Hand it over."]), sound=None),
            Action("Your TVI", adult("tvi", ["Not so loud. Start the embosser first, honorable", "There you are. Did anybody follow you?"]), sound=None),
            Action("The math teacher", adult("math", ["ex back slash gee ee cue 7.", "This is not a calculator. Give it to me."]), sound=None),
            Action("Dr. McMillan", adult("mcmillan", ["There you are. Grab a seat, we're on the bridge.", "Play it wrong twice, and it's jazz."]), sound=None),
            Action("The machines in the closet", adult("machine", ["Ready. Insert document.", "Seven times eight equals fifty six."]), sound=None),
            Action("The lunch lady", adult("lunch", ["Pizza, or the other thing?", "One per customer, baby."]), sound=None),
            Action("Your mom", adult("mom", talk.MOM_SMELLS), sound=None),
            *[Action(f"On the street: {who}", adult(who, talk.STREET[who]), sound=None) for who in talk.STREET],
            Action("Somebody your cane hit", oh_my_god, sound=None),
            Action("Two kids talking", chat, sound=None),
            Action("A punch", play(lambda: e.thud(1.0)), sound=None),
            Action("A dropped tray", play(e.crash), sound=None),
            Action("Chalk", play(e.chalk), sound=None),
            Action("Perkins brailler, one cell", play(lambda **k: e.perkins(False, **k)), sound=None),
            Action("Perkins brailler, end of the line", play(lambda **k: e.perkins(True, **k)), sound=None),
            *[Action(label, play(lambda name=name: e.fx(name)), sound=None) for name, label in e.fx_names()],
            Action("Chewing", play(e.munch), sound=None),
            Action("The braille embosser", play(lambda: e.play_made(app.embosser(6.0, random.randrange(1 << 32)), 0.6)), sound=None),
            Action("A door", play(e.door), sound=None),
        ],
    )


def bench_menu(app):
    app.engine.stand(0.0, 0.0, 0.0)
    set_room(app, app.setting("room"))
    return Menu(
        "Sound bench",
        [
            Submenu("Cane", lambda: cane_menu(app)),
            Submenu("Footsteps", lambda: steps_menu(app)),
            Submenu("Vapes", lambda: vape_menu(app)),
            Submenu("Coughs", lambda: cough_menu(app)),
            Submenu("The science teacher", lambda: preacher_menu(app)),
            Submenu("Classmates", lambda: class_menu(app)),
            Submenu("Around the school", lambda: school_menu(app)),
            Choice("Room", lambda: app.setting("room"), lambda i: set_room(app, i), [r[0] for r in ROOMS]),
        ],
        holds={"backspace": (press, release)},
    )
