"""The debug menu, on Delete, from anywhere: teleport, skip days, make things happen, have things.

It changes your real life, so the first time you open it each time you play, it keeps a copy of
your save. The menu can put that back.
"""

import random

from medbox_engine.app import Key
from medbox_engine.menu import Action, Info, Menu, Submenu, TextEntry, Toggle

from . import chicken, closet, family, house, sounder, stalls, talk
from . import vapes as catalog
from .crowd import HELP_TIME
from .day import Day
from .drive import Drive
from .guitar import GuitarCenter
from .life import JAR, RANKS, WEEK, Life
from .outside import Chased
from .scene import Scene
from .school import AWAY, School
from .science import Reader, Science
from .street import Street
from .strip import Strip

BEFORE, SCIENCE, PASSING, OFFICE, LUNCH, MATH, _, CLUB, AFTER = range(9)  # the bell schedule


class Debug(Menu):
    """So that it can be told from the game's own menus."""


def toggle(app):
    """Delete was pressed."""
    if not app.stack:
        return
    top = app.stack[-1]
    if isinstance(top, (sounder.Tune, TextEntry)):  # Delete makes a rest there, or takes a letter out
        top.key(app, Key("delete"))
        return
    first = next((k for k, s in enumerate(app.stack) if isinstance(s, Debug)), None)
    if first is not None:
        app.pop_to(app.stack[first - 1])
        return
    if not app.settings.get("story_done"):  # the story's reward, for every save (the user)
        app.say("The debug menu opens once you finish the story, in any save.")
        return
    for s in app.stack:
        if isinstance(s, Scene):
            s.let_go_of_keys()
    app.engine.vape_release()
    here = Here(app)
    here.keep_a_copy()
    app.push(menu(here))


class Here:
    """Where you were when you opened it, and how to be somewhere else."""

    def __init__(self, app):
        self.app = app
        self.top = app.stack[-1]
        lived = [s for s in app.stack if isinstance(getattr(s, "life", None), Life)]
        self.life = lived[-1].life if lived else Life.load()
        self.day = next((s.day for s in reversed(app.stack) if isinstance(getattr(s, "day", None), Day)), None) if lived else None
        self.school = next((s for s in app.stack if isinstance(s, School)), None)
        self.scene = next((s for s in reversed(app.stack) if isinstance(s, Scene)), None)
        self.reader = self.scene.make_reader if self.scene and lived else Reader

    # ----------------------------------------------------------------- your save

    def keep_a_copy(self):
        path = self.life.path
        if path and self.app.undo is None:
            try:
                self.app.undo = path.read_text(encoding="utf-8")
            except OSError:
                self.app.undo = ""  # there wasn't one

    def put_back(self, app):
        path = self.life.path
        self.clear()
        if app.undo:
            path.write_text(app.undo, encoding="utf-8")
        else:
            path.unlink(missing_ok=True)
        app.sober_up()
        if app.stack:
            app.stack[-1].resume(app)
        app.say("Your save is how it was before you opened this. You're at the main menu.")

    # ----------------------------------------------------------------- being somewhere else

    def clear(self):
        """Shut everything but the main menu, properly."""
        app = self.app
        while app.stack and not (len(app.stack) == 1 and type(app.stack[0]) is Menu):
            s = app.stack.pop()
            leave = getattr(s, "leave", None)
            if leave:
                leave(app)
        app.sick = None

    def bank(self):
        """What you're carrying is safe, however you got home."""
        life, day = self.life, self.day
        if not day:
            return
        if life.home:
            house.House(life, day, "", random, self.reader).bank()
        else:
            life.bring_home(day)

    def go(self, there):
        """A menu item's fn, for somewhere to be."""

        def fn(app):
            self.clear()
            there()
            self.life.save()

        return fn

    def at_school(self, period):
        life, day = self.life, self.day
        if life.home:
            self.bank()
            day = None
        money = life.money
        life.home = False
        s = School(random, self.reader, life)
        if day:  # the same day carries on
            s.day, life.money = day, money
        day = s.day
        day.now, day.t, day.why_over = period, 0.0, ""
        day.here = day.hall_pass = day.warned = False
        if period:
            s.news_in = None
        self.app.push(s, sound=False)
        return s

    def lesson(self, period):
        self.at_school(period).go_to_class()

    def room(self, period, name):
        s = self.at_school(period)
        news = s.go_through(name)
        self.app.say(f"{s.level.name}. {news}".strip())
        return s

    def skipping(self):
        self.room(MATH, "bathroom").use_window()

    def last_bell(self):
        s = self.at_school(AFTER)
        self.app.say(f"By the front doors. {s.day.status()}")

    def walk_home(self):
        life = self.life
        if life.home:
            self.bank()
            self.day = None
        life.home = False
        self.app.push(Street(life, self.day or Day(random, life), "", random, self.reader), sound=False)

    def home(self, x=None):
        life = self.life
        self.bank()
        life.home = True
        h = house.House(life, self.day, "Home.", random, self.reader)
        if x is not None:
            h.x = x
        h.day.back = True  # nobody's at Mass
        self.app.push(h, sound=False)
        return h

    def outside(self):
        self.home().use_outside()
        return self.app.stack[-1]

    def drive(self):
        self.app.push(Drive(self.outside()), sound=False)

    def bus(self, place):
        o = self.outside()
        self.app.push(place(o, random, self.reader), sound=False)

    # ----------------------------------------------------------------- being some other day

    def wake_up(self, days=1):
        """Straight to that morning. What you were carrying gets home."""
        life = self.life
        self.bank()
        life.sleep(self.day or Day(random, life))
        life.day += days - 1
        self.app.sober_up()
        self.app.push(house.morning(life, random, self.reader, f"Day {life.day}. "), sound=False)

    def until(self, weekday):
        """Days from now, and never none."""
        return (WEEK.index(weekday) - WEEK.index(self.life.weekday)) % 7 or 7

    def morning_of(self, weekday):
        """The next one, or the start of today if it is one."""
        life = self.life
        if life.weekday != weekday:
            self.wake_up(self.until(weekday))
            return
        self.bank()
        life.cooked = life.passed = 0
        self.app.push(house.morning(life, random, self.reader, f"Day {life.day}. "), sound=False)

    def weekend(self, weekday, x, cooked):
        """At home that day, today if it is one, with everybody there."""
        life = self.life
        if life.weekday != weekday:
            self.bank()
            self.day = None
            life.day += self.until(weekday)
            life.today = 0
        life.passed, life.cooked = 0, life.day if cooked else 0
        return self.home(x)

    def steaks(self):
        self.weekend("Sunday", family.STOVE, False).use_stove()

    def bong(self):
        self.weekend("Sunday", family.COUCH, True).use_couch()

    # ----------------------------------------------------------------- things happening where you are

    def happen(self, event):
        """A menu item's fn: back to where you were, and then that."""

        def fn(app):
            app.pop_to(self.top)
            return event()

        return fn

    def bell(self):
        day = self.day
        day.here = True  # it costs you nothing
        day.t = max(day.t, day.period.seconds - 0.3)

    def stand_at(self, place):
        s = self.scene
        s.x, s.height, s.near = place.x, place.height, None
        s.climbing = s.flight = None
        s.stand()
        s.notice()


def menu(here):
    app, life, day = here.app, here.life, here.day
    items = []
    if places(here):
        items.append(Submenu("Teleport to something in this room", lambda: Debug("In this room", places(here))))
    items.append(Submenu("Teleport somewhere else", lambda: Debug("Teleport", teleports(here))))
    if here.school and not day.why_over:
        items.append(Action("Skip to the next bell", here.happen(here.bell), sound=None))
    items.append(Action("Skip to tomorrow", here.go(here.wake_up), sound=None))
    items.append(Submenu("Skip to another day", lambda: Debug("Skip to", [skip(here, w) for w in WEEK])))
    if events(here):
        items.append(Submenu("Make something happen", lambda: Debug("Make something happen", events(here))))
    items.append(Submenu("Give me something", lambda: Debug("Give me", gifts(here))))
    items.append(Submenu("How you feel", lambda: Debug("How you feel", feelings(app))))

    def ghost(on):
        app.ghost = on

    items.append(Toggle("Nobody at school can catch you", lambda: app.ghost, ghost))
    items.append(Info("", lambda: f"Day {life.day}, {life.weekday}. {life.points} points and {life.money} points at home. {life.standing()}"))
    if app.undo is not None and life.path:
        items.append(Action("Put my save back how it was", here.put_back, confirm="Undo everything since you first opened this menu?", sound=None))
    return Debug("Debug", items)


def skip(here, weekday):
    days = here.until(weekday)
    return Action(f"{weekday}, day {here.life.day + days}", here.go(lambda: here.wake_up(days)), sound=None)


def places(here):
    s = here.scene
    if s is None or s is not here.top or s.fighting or not hasattr(s, "notice"):
        return []
    return [Action(f"{p.name[0].upper()}{p.name[1:]}", here.happen(lambda p=p: here.stand_at(p)), sound=None) for p in s.level.places]


def teleports(here):
    return [
        Action(label, here.go(fn), sound=None)
        for label, fn in [
            ("School, before the first bell", lambda: here.at_school(BEFORE)),
            ("Science class", lambda: here.lesson(SCIENCE)),
            ("The hallway, between classes", lambda: here.at_school(PASSING)),
            ("The bathroom", lambda: here.room(PASSING, "bathroom")),
            ("Your TVI's office, second period", lambda: here.lesson(OFFICE)),
            ("The cafeteria, at lunch", lambda: here.room(LUNCH, "cafeteria")),
            ("Math class", lambda: here.lesson(MATH)),
            ("Dr. McMillan's room, skipping math", lambda: here.room(MATH, "music")),
            ("The band hall", lambda: here.room(PASSING, "band")),
            ("The gym", lambda: here.room(PASSING, "gym")),
            ("Behind the bleachers", lambda: here.room(PASSING, "bleachers")),
            ("The principal's office, while he's out", lambda: here.room(PASSING, "principal")),
            ("The strip, out of the bathroom window", here.skipping),
            ("Braille club", lambda: here.lesson(CLUB)),
            ("School, after the last bell", here.last_bell),
            ("The walk home", here.walk_home),
            ("Your house", here.home),
            ("The neighborhood", here.outside),
            ("A car that isn't yours", here.drive),
            ("The strip, by bus", lambda: here.bus(Strip)),
            ("Guitar Center", lambda: here.bus(GuitarCenter)),
            ("Saturday morning", lambda: here.morning_of("Saturday")),
            ("Sunday morning, while they're at Mass", lambda: here.morning_of("Sunday")),
            ("Sunday steaks", here.steaks),
            ("The Sunday night bong pass", here.bong),
        ]
    ]


def events(here):
    s, app = here.top, here.app
    found = []
    if isinstance(s, School) and not s.done:
        p = s.principal

        def principal():
            s.day.goose = 0.0
            p.room = p.home if p.room == AWAY else p.room
            if s.room == "principal":  # he's at his own door
                s.pa.coming = 0.01
                p.room = "coming"
            elif s.room == "club":
                s.club.lesson = s.club.lesson and 0.01
                s.club.queue, s.club.visit = [], 0.0
            elif s.room in ("bathroom", "band"):
                p.calm, s.check_in = 0.0, 0.01
            else:
                p.room, p.height, p.calm = s.room, s.height, 0.0
                p.left, p.right = s.level.span(s.x, s.height)
                p.x = min(p.right, s.x + 9.0) if p.right - s.x > s.x - p.left else max(p.left, s.x - 9.0)
                p.turn_to(s.x)

        def helper():
            s.crowd.helper = [4, HELP_TIME, 0.5]  # not 2: that's you

        def fight():
            s.fight()

        def flutes(count):
            s.flutes.count = count
            s.flutes.begin(9.0)

        found.append(("The principal comes", principal))
        found.append(("Somebody helps you", helper))
        found.append(("Somebody fights you", fight))
        if s.level.floor_at(s.x, s.height) and s.room not in ("bathroom", "office", "club", "bleachers"):
            found.append(("The flute players come after you", lambda: flutes(3)))
            found.append(("Twelve flute players come after you", lambda: flutes(12)))
        if s.room == "bleachers":

            def another():
                s.saw = s.told_on = False
                s.secret += 1

            found.append(("Something else is going on back here", another))
        if s.room == "bathroom":

            def fiend():
                s.fiend = [3.0, 0.1]

            found.append(("A fiend wants the yart", fiend))
            found.append(("Different people in the stalls", s.stalls.fill))

            def lungs(level):
                def fn():
                    s.life.chicken = level
                    s.stalls.kids = s.stalls.kids or [stalls.Kid(4, 17.0, "yart", 1e9)]
                    chicken.start(s, s.stalls.crown())

                return fn

            found += [(f"Lung for lung with {r.name}", lungs(k)) for k, r in enumerate(chicken.LADDER)]
        if s.room == "office":

            def ring(who):
                def fn():
                    s.called, s.caller, s.ringing = False, who, 0.1

                return fn

            if app.beat:
                found.append(("The state calls", ring("state")))
            found += [(f"{c[0]} calls", ring(c)) for c in closet.CALLS]
        if not s.day.period.room and app.sounder:

            def news():
                s.life.song = s.life.song if sounder.fits(s.life.song) else sounder.new_song()
                s.news_in = 0.1

            found.append(("The morning news, with your sounder", news))
    if isinstance(s, Chased):
        found.append(("The police come", lambda: s.crime(3, 2.0)))
    if isinstance(s, house.House) and not s.alone and s.mom is None:

        def mom():
            s.alert = 5.0

        found.append(("Your mom comes down the hall", mom))
    if isinstance(s, Scene) and here.day and app.phone:
        from .phone import SISTER

        found.append(("Your sister texts you", lambda: app.phone.arrive(SISTER, random.choice(talk.HUNGRY)[1])))
    if isinstance(s, Science) and not s.over and s.state not in ("waiting", "caught", "announcing"):

        def sits(free):
            def fn():
                s.stop_for_menu()
                s.sit_down(free)

            return fn

        found.append(("The teacher sits down: you may walk around", sits(True)))
        found.append(("The teacher sits down: do your work", sits(False)))
    if isinstance(s, (Scene, Science)):

        def sick():
            app.sick = 0.1

        found.append(("You throw up", sick))
    return [Action(label, here.happen(fn), sound=None) for label, fn in found]


def gifts(here):
    life, day = here.life, here.day

    def give(change):
        def fn(app):
            said = change()
            life.save()
            return said

        return fn


    def vapes():
        for left, gone in ((life.left, life.gone), *([(day.left, day.gone)] if day else [])):
            left.update({v: 100.0 for v in catalog.VAPES})
            gone.clear()
        for holder in (life, *([day] if day else [])):
            holder.juice.update({b: j["ml"] for b, j in catalog.JUICE.items()})
            holder.tanks.update({v: ("lavaflow" if v == "dragx" else "nkdsalt") for v in catalog.VAPES if catalog.refillable(v)})
        return "Every vape there is, full, and a bottle of each juice."

    def blunt():
        life.stash.append([100, 0.95])
        return f"{house.hidden(life)} in the shoebox."

    def jar():
        life.jar, life.met_jar = JAR, True
        return f"{JAR} left in it."

    def kretek():
        life.kreteks += 1
        return f"You have {life.kreteks}."

    def rank():
        life.jobs = next((n for n, _ in RANKS if n > life.jobs), life.jobs)
        return life.standing()

    def gun():
        life.gun, life.rounds = True, 6
        return "It's in your jacket, and it only goes out at night."

    def forgive():
        life.strikes = 0
        if day:
            day.strikes = 0
        return "You've never been caught in your life."

    def points():
        life.points += 1000
        return f"{life.points} points."

    return [
        Action(label, give(fn), sound=None)
        for label, fn in [
            ("Every vape, full", vapes),
            ("A blunt", blunt),
            ("A full jar of paprika", jar),
            ("A kretek", kretek),
            ("The next rank in the clique", rank),
            ("The gun, loaded", gun),
            ("1000 points", points),
            ("No strikes", forgive),
        ]
    ]


def feelings(app):
    def feel(high, said, nic=None):
        def fn(app):
            app.high, app.rising = high, 0.0
            if nic is not None:
                app.nic = nic
            return said

        return fn

    return [
        Action("Completely sober", feel(0.0, "Boring.", 0.0), sound=None),
        Action("In the sweet spot", feel(0.4, "Hits are worth half as much again."), sound=None),
        Action("Swimming", feel(1.1, "Whoa."), sound=None),
        Action("Fast, on nicotine", feel(app.high, "Your heart is a drum machine.", 0.65), sound=None),
    ]
