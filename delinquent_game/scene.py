"""What school, the street and your house have in common: people talking, your vapes, and sounds
that carry. Each of them is a Scene with its own world going on.
"""

import random

from medbox_engine.menu import Action, Menu, Submenu

from . import bench, play, talk, world
from .play import BACK, metres
from .science import Reader, pick
from .subtitles import said_by

CHOIR = (1, 2, 3, 5, 7)  # the kids who say things together
TALKING = 78  # how fast a kid talks


# What the captions call people. Anybody else is just a kid.
NAMES = {
    "principal": "The principal", "tvi": "Your TVI", "math": "The teacher", "lunch": "The lunch lady", "mom": "Your mom", "cart": "The crackhead", "seller": "The cane salesman",
    "wise": "The wise man", "robber": "The robber", "cop": "The police", "mcmillan": "Dr. McMillan", "coach": "Coach", "state": "The state guy", "dealer": "The guy in the back", "machine": "The machine",
}


class Live(Menu):
    """A menu the world carries on around."""

    def __init__(self, scene, title, items, **kw):
        super().__init__(title, items, **kw)
        self.scene = scene

    def update(self, app, dt):
        self.scene.world(dt)


class Scene(play.Play):
    KNOWN = {}  # the kids by number that you'd know anywhere, and what to call them
    risk_here = 1.0  # what a hit is worth here when nobody's about

    def __init__(self, level, day, rng=random, reader=Reader):
        super().__init__(level)
        self.day = day
        self.rng = rng
        self.make_reader = reader
        self.room = ""
        self.coming = []  # [(seconds from now, fn)], dropped when you change rooms
        self.voices = []  # [(sound to come, room, x, height, loud)]
        self.said = {}  # (text, who, excited) -> a kid's line to come, kept
        self.choruses = []  # [sounds to come] that everyone says together
        self.takes = {}  # what they say together -> [sounds to come]
        self.last_said = "Nobody has said anything to you."
        self.news = ""  # what to say when you're back from a menu or a fight
        self.near = None  # the place or person you were last told about
        self.fighting = False
        self.phase = ""
        self.pulled = 0.0
        self.snap = 0.0  # seconds until another clove goes off
        self.vape = ""
        self.risk = 1.0
        self.coughing = 0.0
        self.held_in = False

    # ----------------------------------------------------------------- the scene

    def begin(self, app):
        self.app = app
        self.engine = app.engine
        self.reader = self.make_reader(app.preach, self.rng)
        if not app.phone:
            from .phone import Phone

            app.phone = Phone(app, self.rng)

    def settle(self):
        """The sound of the room you're in."""
        self.engine.room(**dict(bench.ROOMS)[self.level.room])
        self.stand()

    def resume(self, app):
        self.held.clear()
        if not self.done:
            self.settle()
            (app.tell if self.news else app.say)(self.news or self.around())
            self.news = ""

    def leave(self, app):
        self.reader.close()
        super().leave(app)

    def quit_level(self, app):
        app.sober_up()
        super().quit_level(app)

    def heard(self, x, height, loud):
        """How to play something so it carries: fainter far away, but never lost."""
        away = ((x - self.x) ** 2 + (height - self.height) ** 2 + BACK**2) ** 0.5
        return dict(gain=loud * away**1.1 * (BACK / away) ** 0.6, pos=(x, 0.0, height + 1.6))

    def key(self, app, key):
        n = key.name
        if n not in ("backspace", "v", "o", "r", "p"):
            super().key(app, key)
            return
        if key.repeat or self.done:
            return
        if n == "p":
            self.let_go_of_keys()
            app.push(app.phone.menu(self))
            return
        self.held.add(n)
        if n == "backspace":
            self.pull()
        elif n == "v":
            self.change_vape()
        elif n == "o":
            app.say(self.status())
        else:
            app.say(self.last_said)

    def key_up(self, app, key):
        if key.name == "backspace" and "backspace" in self.held:
            self.engine.vape_release()
        self.held.discard(key.name)

    def pause_menu(self, *more):
        self.let_go_of_keys()
        self.app.push(
            Menu(
                "Paused",
                [
                    Action("Carry on", lambda app: app.pop(), sound=None),
                    Submenu("Keys", lambda: play.keys_menu(self.keys)),
                    *more,
                    Action("Stop here, to the main menu", self.quit_level, sound=None),
                ],
            )
        )

    def close_menus(self):
        """Shut whatever menu is open over this, without reading anything."""
        del self.app.stack[self.app.stack.index(self) + 1 :]
        self.fighting = False

    def choose(self, title, *choices):
        """A menu of (words, fn), where fn gives what happens. Escape is the last of them."""

        def act(fn):
            def go(app):
                news = fn()
                if news is not None:
                    self.news = news
                    app.pop(sound=False)

            return go

        items = [Action(label, act(fn), sound=None) for label, fn in choices]
        self.app.push(Live(self, title, items, on_escape=items[-1].fn), sound=False)

    @property
    def tone(self):
        return {"school": "hallway", "club": "classroom", "band": "music", "bleachers": "gym"}.get(self.room, self.room)

    def step(self, way):
        super().step(way)
        self.wait /= self.app.quick()

    def threw_up(self):
        self.held.clear()
        self.day.lose(30)
        self.app.say("You throw up. It's mango. You lose 30 points, and you feel amazing.", interrupt=False)

    def dinner_time(self, dt):
        """Out on a Sunday, while they wait for the only person in the house who can cook."""
        if not self.life.sunday or self.life.cooked == self.life.day:
            return
        before, self.day.out = self.day.out, self.day.out + dt
        for at, text in talk.HUNGRY:
            if before < at <= self.day.out:
                from .phone import SISTER

                self.app.phone.arrive(SISTER, text)

    # ----------------------------------------------------------------- time

    def update(self, app, dt):
        super().update(app, dt)
        if not self.done:
            self.world(dt)

    def world(self, dt):
        """Everything that goes on whether or not you're in a menu."""
        self.tick(dt)

    def tick(self, dt):
        due = [c for c in self.coming if c[0] <= dt]
        self.coming = [(s - dt, fn) for s, fn in self.coming if s > dt]
        for _, fn in due:
            fn()
        self.watch_vape(dt)
        self.hear_voices()

    def soon(self, seconds, fn):
        self.coming.append((seconds, fn))

    # ----------------------------------------------------------------- people talking

    def name(self, who):
        """What to call whoever this is."""
        return NAMES[who] if isinstance(who, str) else "A flute player" if who >= 8 else self.KNOWN.get(who, "A kid")

    def talk(self, who, text, x, height, loud=0.6, name=None):
        """Someone says something out loud: an adult by name, or a kid by number. Without
        their voices, your screen reader says it."""
        self.last_said = text
        grown = isinstance(who, str)
        make = self.app.grownup if grown else self.app.classmate
        if not make:
            self.app.say(text, interrupt=False)
            return
        seed = self.rng.randrange(1 << 32)
        sound = self.reader.ahead(make, text, who, seed) if grown else self.reader.kid(make, text, who, 0, TALKING, seed)
        loud *= self.app.setting("adults" if grown else "kids")
        self.voices.append((said_by(sound, name or self.name(who), text), self.room, x, height, loud))

    def voice(self, text, who, breath=0, speed=TALKING, excited=0):
        """A kid's line, made once and kept."""
        key = (text, who, excited, breath, speed)
        if key not in self.said:
            self.said[key] = self.reader.kid(self.app.classmate, text, who, breath, speed, self.rng.randrange(1 << 32), excited)
        return self.said[key]

    def fresh(self, lines):
        """One of these that nobody has said lately. If they've all been said, the one from longest ago."""
        return pick(self.rng, self.app.fresh_or_oldest(lines))

    def say_kid(self, text, who, x, loud=0.7, excited=0, name=None):
        """One of the kids says something on your floor, in a voice that's kept for next time."""
        self.last_said = text
        self.app.spoke(text)
        if not self.app.classmate:
            self.app.say(text, interrupt=False)
            return
        self.voices.append((said_by(self.voice(text, who, excited=excited), name or self.name(who), text), self.room, x, self.height, loud * self.app.setting("kids")))

    def murmur(self, text, who, x, loud=0.4):
        """One of the kids says something under their breath."""
        self.last_said = text
        if not self.app.classmate:
            self.app.say(text, interrupt=False)
            return
        self.voices.append((said_by(self.voice(text, who, breath=int(self.app.setting("breath")), speed=TALKING), self.name(who), text), self.room, x, self.height, loud * self.app.setting("kids")))

    def rehearse(self, text):
        """Have everyone's voices ready to say this together, each at their own speed. Any closer
        to the same and they'd sound like one kid from space."""
        if text not in self.takes and self.app.classmate:
            speeds = [50, 58, 66, 74, 82]
            self.rng.shuffle(speeds)
            self.takes[text] = [said_by(self.voice(text, who, speed=speed), "Everybody", text) for who, speed in zip(CHOIR, speeds)]
        return self.takes.get(text, [])

    def chorus(self, text):
        """Everyone nearby, more or less together, as soon as their voices are ready."""
        if self.app.classmate:
            self.choruses.append(self.rehearse(text))

    def sing(self):
        for sounds in [c for c in self.choruses if all(s.done() for s in c)]:
            self.choruses.remove(sounds)
            for sound in sounds[:1]:
                name, text, aimed = sound.line
                self.app.heard(name, text, sound.result().seconds + 0.6, aimed)
            late, order = 0.0, list(enumerate(sounds))
            self.rng.shuffle(order)
            for k, sound in order:
                place = self.heard(self.x + (k - 2) * 1.7, self.height, self.rng.uniform(0.17, 0.32) * self.app.setting("kids"))
                late += self.rng.uniform(0.08, 0.26)
                self.soon(late, lambda sound=sound, place=place: self.engine.play_made(sound.result(), **place))

    def hear_voices(self):
        while self.voices and self.voices[0][0].done():
            sound, room, x, height, loud = self.voices.pop(0)
            if room == self.room:
                line, sound = getattr(sound, "line", None), sound.result()
                self.engine.play_made(sound, **self.heard(x, height, loud))
                if line:
                    name, text, aimed = line
                    self.app.heard(name, text, sound.seconds, aimed)

    # ----------------------------------------------------------------- the vapes

    def blunt(self):
        """Whether you have one rolled, and on you."""
        return self.day.left.get("blunt", 0) > 0

    def papers(self):
        """[(id, name)] of what you have that needs a lighter."""
        kretek = self.day.left.get("kretek", 0) > 0 or self.life.kreteks > 0
        return [("blunt", "the blunt")] * self.blunt() + [("kretek", "the kretek, from Bali")] * kretek

    def current(self):
        """What's in your hand: your choice, unless it was taken."""
        papers = [i for i, _ in self.papers()]
        if self.day.holding in papers:
            return self.day.holding
        chosen = bench.vape_id(self.app)
        have = [i for i, _ in self.engine.vapes() if i not in self.day.gone]
        return chosen if chosen in have else have[0] if have else papers[0] if papers else None

    def change_vape(self):
        kinds = self.engine.vapes()
        mine = self.papers() + [k for k in kinds if k[0] not in self.day.gone]
        if len(mine) < 2:
            self.app.say(f"You only have {'' if self.papers() else 'the '}{mine[0][1]}." if mine else "They took them both. Your TVI has more.")
            return
        ids = [i for i, _ in mine]
        before = self.current()
        first = self.put_down() if before == "blunt" else ""
        now, name = mine[(ids.index(before) + 1) % len(mine)]
        self.day.holding = now if now in ("blunt", "kretek") else ""
        if not self.day.holding:
            self.app.set_setting("vape", [i for i, _ in kinds].index(now))
        self.app.say(f"{first}{name[0].upper()}{name[1:]}")

    def put_down(self):
        """You're about to hold something else instead of the blunt. Returns what to say first."""
        return ""

    def pull(self):
        vape = self.current()
        if vape is None:
            self.app.say("They took them both. Your TVI has more.")
        elif self.phase or self.coughing > 0:
            return
        elif vape == "kretek" and self.day.left.get("kretek", 0) <= 0:
            self.life.kreteks -= 1
            self.day.left["kretek"] = 100.0
            self.engine.fx("lighter", **self.heard(self.x, self.height, 0.7))
            self.app.say("Lit. The whole place smells like Christmas. Hold Backspace to smoke it.")
        elif not self.day.works(vape):
            self.app.say("Nothing comes out. It's dead.")
        else:
            self.vape = vape
            self.pulled = 0.0
            self.risk = 0.5 + self.day.quality if vape == "blunt" else self.risk_here
            self.engine.vape_press("blunt" if vape == "kretek" else vape)

    def riskier(self):
        """Called while there's a hit in you, to make it worth more."""

    def watch_vape(self, dt):
        phase = self.engine.vape_phase()
        if phase == "pulling" and self.vape:
            self.pulled += dt
            if self.vape == "kretek":  # it's named after the noise
                self.snap -= dt
                if self.snap <= 0:
                    self.snap = self.rng.uniform(0.05, 0.22)
                    self.engine.fx("clove", **self.heard(self.x, self.height, 0.5))
            if self.run_down(dt):
                self.engine.vape_release()
                self.app.say("That was the last of it." if self.vape in ("blunt", "kretek") else "It died.")
            self.app.toke(self.vape, dt)
        if phase:
            self.riskier()
        if self.phase and not phase:
            self.breathed_out()
        self.phase = phase
        self.coughing = max(0.0, self.coughing - dt)

    def run_down(self, dt):
        """Use some of what you're pulling on. Returns True the moment it's empty."""
        return self.day.drain(self.vape, dt)

    def breathed_out(self):
        if self.pulled < 0.3:
            return
        blinker = self.pulled >= self.engine.blinker_seconds()
        self.app.say(f"{self.day.hit(self.vape, self.pulled, self.risk * self.app.focus(), blinker)}", interrupt=False)
        if blinker or self.rng.random() < bench.cough_chance(self.vape, self.pulled):
            self.held_in = bool(self.held & {"left ctrl", "right ctrl"})
            strength = min(1.0, self.pulled / (9.0 if self.vape == "geekbar" else 5.0))
            self.coughing = self.engine.cough(strength, self.held_in, gain=bench.COUGH)

    # ----------------------------------------------------------------- words

    def status(self):
        return self.day.status()

    def others(self):
        """[(name, x)] of people worth mentioning when you look around."""
        return []

    def around(self):
        said = super().around()
        if self.climbing or self.flight:
            return said
        left, right = self.level.span(self.x, self.height)
        there = [(p.name, p.x) for p in self.level.places if p.height == self.height and left <= p.x <= right] + self.others()
        for name, x in sorted(there, key=lambda t: abs(t[1] - self.x)):
            off = x - self.x
            where = "right here" if abs(off) <= world.AT else f"{metres(abs(off))} {'right' if off > 0 else 'left'}"
            said += f" {name[0].upper()}{name[1:]}, {where}."
        return said
