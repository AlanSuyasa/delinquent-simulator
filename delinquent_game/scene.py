"""What school, the street and your house have in common: people talking, your vapes, and sounds
that carry. Each of them is a Scene with its own world going on.
"""

import random

from medbox_engine.menu import Action, Menu, Submenu

from . import bench, jayden, play, talk, vapes, world
from .play import BACK, SPREAD, metres
from .science import Reader, pick
from .subtitles import said_by

ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth"]

CHOIR = (1, 2, 3, 5, 7)  # the kids who say things together
TALKING = 78  # how fast a kid talks
STALE = 4.0  # seconds a line waits for its speaker before it isn't worth saying
REPEAT = 3.0  # seconds after saying something before somebody will say the very same thing again


# What the captions call people. Anybody else is just a kid.
NAMES = {
    "principal": "The principal", "tvi": "Mama Johnson", "math": "The teacher", "lunch": "The lunch lady", "mom": "Your mom", "cart": "The crackhead", "seller": "The cane salesman",
    "wise": "The wise man", "robber": "The robber", "cop": "The police", "mcmillan": "Dr. McMillan", "coach": "Coach", "state": "The state guy", "dealer": "The guy in the back", "machine": "The machine", "clerk": "The clerk", "owner": "The arcade guy", "manager": "The car wash manager",
    "bigmark": "Big Mark", "bouncer": "The bouncer", "salesman": "The salesman", "colton": "Colton",
    "conductor": "The conductor", "preacher": "The preacher", "auntie": "The auntie", "og": "The OG", "ave": "The Ave boys",
    "host": "The host", "dj": "The DJ", "budtender": "The budtender", "bartender": "The bartender", "regular": "The old man at the bar", "cook": "The cook",
    "dad": "Your father", "paige_dad": "Paige's dad", "paige_mom": "Paige's mom",
}


def words(sound):
    """What a line to come says, if it says."""
    line = getattr(sound, "line", None)
    return line[1] if line else None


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
        self.kept = []  # the same, kept when you change rooms: the story's (Scene.keep)
        self.voices = []  # [(sound to come, room, x, height, loud, and maybe who and when it was said)]
        self.speaking = {}  # who -> when the line they're saying is over: one line at a time each
        self.saying = {}  # who -> the words of it
        self.jay_voice = None  # (sound id, over at, loud): Jayden's line that's playing, which walks with him
        self.voices_playing = []  # [(sound id, over at, who)]: lines being said in this room right now
        self.qso = []  # the same, but a QSO, two people talking: each line waits till the one before is over
        self.now = 0.0  # seconds this scene has run
        self.over_at = 0.0  # when the QSO's last line is over, and the other side can talk
        self.quiet_till = 0.0  # when Jayden can say something again
        self.cq_in = jayden.MUTTER[0]  # seconds until Jayden calls CQ, talking to nobody (no dice thrown here, so the rest of the day goes as it would)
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
        if getattr(self, "life", None):
            app.phone.meet(self.life)  # classmates whose numbers you've got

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
        away = (((x - self.x) * SPREAD) ** 2 + (height - self.height) ** 2 + BACK**2) ** 0.5
        return dict(gain=loud * away**1.1 * (BACK / away) ** 0.6, pos=(x * SPREAD, 0.0, height + 1.6))

    def key(self, app, key):
        n = key.name
        if n not in ("backspace", "v", "o", "r", "p", "m", "t", "j", "w", "i"):
            super().key(app, key)
            return
        if key.repeat or self.done:
            return
        if n in ("t", "j", "w"):  # tracking, as the car wash simulator's (tracking.py)
            from . import tracking

            if n == "w":
                tracking.where(self)
            else:
                self.let_go_of_keys()
                app.push(tracking.menu(self, "thing" if n == "t" else "person"))
            return
        if n == "i":  # your stuff (the user, 2026-12-29: "what we have rn only really works for vape")
            self.let_go_of_keys()
            self.inventory()
            return
        if n == "m":  # how many points you have: they're the money (the user, 2026-12-28)
            app.say(self.day.wallet() if getattr(self, "day", None) else "No points here.")
            return
        if n == "p":
            self.let_go_of_keys()
            app.push(app.phone.menu(self))
            return
        self.held.add(n)
        if n == "backspace":
            self.pull()
        elif n == "v" and key.ctrl:
            self.let_go_of_keys()
            self.your_vapes()
        elif n == "v":
            self.change_vape(-1 if key.shift else 1)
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
        school = saving_school(self.app)
        saving = [Action("Save and stop here", school.save_and_stop, sound=None)] if school else []
        self.app.push(
            Menu(
                "Paused",
                [
                    Action("Carry on", lambda app: app.pop(), sound=None),
                    Submenu("Keys", lambda: play.keys_menu(self.keys)),
                    *more,
                    *saving,
                    Action("Stop here without saving" if school else "Stop here, to the main menu", self.quit_level, sound=None),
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
        return {"school": "hallway", "club": "classroom", "band": "music", "bleachers": "gym", "principal": "office", "locker": "bathroom"}.get(self.room, self.room)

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
        self.now += dt
        if getattr(self, "day", None) is not None:
            self.day.pass_time(dt)
        self.cq(dt)
        due = [c for c in self.coming if c[0] <= dt]
        self.coming = [(s - dt, fn) for s, fn in self.coming if s > dt]
        for _, fn in due:
            fn()
        due = [c for c in self.kept if c[0] <= dt]
        self.kept = [(s - dt, fn) for s, fn in self.kept if s > dt]
        for _, fn in due:
            fn()
        self.watch_vape(dt)
        self.hear_voices()
        self.follow_jayden()

    def soon(self, seconds, fn):
        self.coming.append((seconds, fn))

    def keep(self, seconds, fn):
        """Like soon, but going through a door doesn't drop it."""
        self.kept.append((seconds, fn))

    # ----------------------------------------------------------------- people talking

    def name(self, who):
        """What to call whoever this is."""
        return NAMES[who] if isinstance(who, str) else "A flute player" if 8 <= who <= 10 else self.KNOWN.get(who, "A kid")

    def talk(self, who, text, x, height, loud=0.6, name=None, qso=False, keep=False, phone=False):
        """Someone says something out loud: an adult by name, or a kid by number. Without
        their voices, your screen reader says it. qso: it's part of a QSO, a conversation, so it
        waits till whatever was said before it is over, Jayden's lines included. keep: it waits
        for them however long, and is never dropped as stale. phone: it comes through a call (FaceTime),
        G.722 and all."""
        self.last_said = text
        grown = isinstance(who, str)
        make = self.app.grownup if grown else self.app.classmate
        if not make:
            self.app.say(text, interrupt=False, buffer="Dialog")
            return
        if phone is not None and phone is not False:
            make = on_the_phone(self.app, make, phone)
        seed = self.rng.randrange(1 << 32)
        sound = self.reader.ahead(make, text, who, seed) if grown else self.reader.kid(make, text, who, 0, TALKING, seed)
        loud *= self.app.setting("adults" if grown else "kids")
        self.add_voice((said_by(sound, name or self.name(who), text), self.room, x, height, loud, who, float("inf") if keep or qso else self.now), qso)

    # ----------------------------------------------------------------- Jayden: you

    def jay(self, text, qso=False, loud=0.55):
        """You say this out loud, as Jayden. qso: in a QSO, where whoever you're talking to
        comes back with their QSL after you. Returns whether he said it."""
        mode = jayden.mode(self.app)
        if mode == jayden.NEVER or (mode == jayden.CONVERSATIONS and not qso):
            return False
        if not qso:
            self.quiet_till = self.now + jayden.QUIET
        self.app.spoke(text)
        if not self.app.classmate:
            if not qso:  # in a conversation the menu has said it already
                self.app.say(f"You: {text}", interrupt=False, buffer="Dialog")
            return True
        sound = said_by(self.voice(text, jayden.VOICE, breath=jayden.BREATH), "Jayden", text)
        self.add_voice((sound, self.room, self.x, self.height, loud * self.app.setting("kids"), "jayden", float("inf") if qso else self.now), qso)
        return True

    def quip(self, kind, chance=1.0, later=0.0):
        """Jayden says something about what just happened, if he hasn't just said something."""
        if jayden.mode(self.app) < jayden.A_LOT or self.now < self.quiet_till or self.rng.random() >= chance:
            return
        lines = jayden.SAYS.get(kind) or jayden.ROOMS.get(kind)
        if not lines:
            return
        text = self.fresh(lines)
        self.quiet_till = self.now + jayden.QUIET + later
        if later:
            self.soon(later, lambda: self.jay(text))
        else:
            self.jay(text)

    def cq(self, dt):
        """CQ: Jayden talking to himself, to nobody, when nothing's going on."""
        if not getattr(self, "app", None) or jayden.mode(self.app) < jayden.A_LOT:
            return
        if self.app.stack[-1:] != [self] or self.fighting or self.voices or self.qso:
            return
        self.cq_in -= dt
        if self.cq_in > 0:
            return
        self.cq_in = self.rng.uniform(*jayden.MUTTER)
        if self.now < self.quiet_till:
            return
        pool = list(jayden.MUTTERING) + jayden.MUTTERING_AT.get(self.cq_where(), [])
        if getattr(self.app, "high", 0) > 0.6:
            pool += jayden.MUTTERING_HIGH * 2
        life = getattr(self, "life", None)
        paige = life.friends.get("paige") if life else None
        if paige and paige.get("dating"):
            pool += jayden.MUTTERING_MINE
        elif paige and paige.get("talks"):
            pool += jayden.MUTTERING_PAIGE
        self.jay(self.fresh(pool))

    def cq_where(self):
        """Which of jayden.MUTTERING_AT fits here."""
        return {"house": "home", "street": "out"}.get(self.room, "")  # indoors on the strip: only what fits anywhere

    def blocked(self, why, way):
        super().blocked(why, way)
        if why != "edge":
            self.quip("wall", 0.2)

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
        self.add_voice((said_by(self.voice(text, who, excited=excited), name or self.name(who), text), self.room, x, self.height, loud * self.app.setting("kids"), who, self.now))

    def murmur(self, text, who, x, loud=0.4):
        """One of the kids says something under their breath."""
        self.last_said = text
        if not self.app.classmate:
            self.app.say(text, interrupt=False)
            return
        self.add_voice((said_by(self.voice(text, who, breath=int(self.app.setting("breath")), speed=TALKING), self.name(who), text), self.room, x, self.height, loud * self.app.setting("kids"), who, self.now))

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
        """Whatever's ready, but one line at a time for each person: a second line waits for the
        first to be over, and a line that has waited too long isn't said at all."""
        waiting, held = [], set()
        for v in self.voices:
            who = v[5] if len(v) > 5 else None
            if who is not None and (who in held or self.speaking.get(who, 0.0) > self.now):
                held.add(who)  # their next one waits behind this one
                if self.now - v[6] < STALE:
                    waiting.append(v)
                continue
            if not v[0].done():
                waiting.append(v)
                if who is not None:
                    held.add(who)
                continue
            self.say_line(v)
        self.voices = waiting
        # A QSO: one after another, each waiting for the other's over.
        while self.qso and self.qso[0][0].done() and self.now >= self.over_at:
            v = self.qso[0]
            if len(v) > 5 and self.speaking.get(v[5], 0.0) > self.now:
                break
            seconds = self.say_line(self.qso.pop(0))
            self.over_at = self.now + seconds + 0.15

    def say_line(self, v):
        if len(v) > 5 and v[5] == "jayden":  # from where he is now, not where he was when he thought of it
            v = (v[0], self.room, self.x, self.height, *v[4:])
        self.voice_id = None
        seconds = self.play_voice(*v[:5])
        if len(v) > 5 and v[5] == "jayden" and self.voice_id is not None:
            self.jay_voice = (self.voice_id, self.now + seconds, v[4])
        if len(v) > 5 and v[5] is not None:
            self.speaking[v[5]] = self.now + seconds + 0.1
            self.saying[v[5]] = words(v[0])
        return seconds

    def add_voice(self, v, qso=False):
        """One line at a time for each person (the user, 2026-12-26: press Enter on the TVI's
        computer sixty times and she said it sixty times, over herself). The same words they're
        already saying, or about to, aren't said again. And they only have one line waiting: a
        newer one takes its place, unless the waiting one is an answer in a conversation."""
        who, text = v[5], words(v[0])
        if who is None:
            (self.qso if qso else self.voices).append(v)
            return
        if self.speaking.get(who, 0.0) + REPEAT > self.now and self.saying.get(who) == text:
            return  # they've only just said it
        queue = self.qso if qso else self.voices
        for w in [*self.voices, *self.qso]:
            if len(w) > 5 and w[5] == who and words(w[0]) == text:
                return
        if not qso:
            for w in list(self.voices):
                if len(w) > 5 and w[5] == who and w[6] != float("inf") and v[6] != float("inf"):
                    self.voices.remove(w)  # the newer one takes its place
        queue.append(v)

    def left_the_room(self):
        """Through a door, what they were saying in there stays in there (the user, 2026-12-29: the
        hallway's talk followed you into the TVI's office). Jayden's own line comes with him."""
        for sound, over, who in self.voices_playing:
            if over > self.now and who != "you" and (not self.jay_voice or sound != self.jay_voice[0]):
                self.engine.stop(sound)
        self.voices_playing = []
        self.voices = [v for v in self.voices if len(v) > 5 and v[5] == "jayden"]

    def follow_jayden(self):
        """His voice goes where he goes (the user, 2026-12-29: walking, it was left behind on the left
        of the office)."""
        if not self.jay_voice:
            return
        sound, over, loud = self.jay_voice
        if self.now > over:
            self.jay_voice = None
            return
        place = self.heard(self.x, self.height, loud)
        move = getattr(self.engine, "move_sound", None)
        if move:
            move(sound, place["gain"], place["pos"])

    def busy(self, *who):
        """Whether any of them is still saying something, or has something to say."""
        if any(self.speaking.get(w, 0.0) > self.now for w in who):
            return True
        return any(len(v) > 5 and v[5] in who for v in [*self.voices, *self.qso])

    def play_voice(self, sound, room, x, height, loud):
        """Returns how long it is."""
        if room != self.room:
            return 0.0
        line, sound = getattr(sound, "line", None), sound.result()
        self.voice_id = self.engine.play_made(sound, **self.heard(x, height, loud))
        self.voices_playing = [v for v in self.voices_playing if v[1] > self.now]
        self.voices_playing.append((self.voice_id, self.now + getattr(sound, "seconds", 0.0), "you" if line and line[0] == "Jayden" else None))
        if line:
            name, text, aimed = line
            self.app.heard(name, text, sound.seconds, aimed)
        return getattr(sound, "seconds", 0.0)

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
        have = [i for i, _ in vapes.owned(self.engine, self.day)]
        return chosen if chosen in have else have[0] if have else papers[0] if papers else None

    def change_vape(self, way=1):
        """V goes on to the next one you have, Shift V back to the one before."""
        kinds = self.engine.vapes()
        mine = self.papers() + vapes.owned(self.engine, self.day)
        if len(mine) < 2:
            self.app.say(f"You only have {'' if self.papers() else 'the '}{mine[0][1]}." if mine else self.nothing_to_hit())
            return
        ids = [i for i, _ in mine]
        before = self.current()
        first = self.put_down() if before == "blunt" else ""
        now, name = mine[(ids.index(before) + way) % len(mine)]
        self.day.holding = now if now in ("blunt", "kretek") else ""
        if not self.day.holding:
            self.app.set_setting("vape", [i for i, _ in kinds].index(now))
        self.app.say(f"{first}{name[0].upper()}{name[1:]}")

    def nothing_to_hit(self):
        """No vape on you: taken, or never had one in the first place (story_lines.empty)."""
        from . import story_lines

        return story_lines.empty(getattr(self, "life", None), self.rng)

    def your_vapes(self):
        """Control V: every vape you have, what's in it, filling the refillables and the Boutiq's dial."""
        day, names = self.day, dict(self.engine.vapes())
        mine = vapes.owned(self.engine, day)
        if not mine:
            self.app.say(self.nothing_to_hit())
            return

        def one(vape):
            def fn():
                self.close_menus()
                choices = [("Read the label", lambda: vapes.describe(day, vape))]
                if vape != self.current() or day.holding:
                    choices.append(("Hold this one", lambda: self.hold_vape(vape)))
                if vapes.refillable(vape):
                    for bottle, ml in day.juice.items():
                        if ml > 0:
                            label = vapes.JUICE[bottle]["about"].split(".")[0]
                            choices.append((f"Fill it with {label}, {round(ml, 1)} milliliters left", lambda b=bottle: self.refilled(vapes.refill(day, vape, b))))
                    if not any(ml > 0 for ml in day.juice.values()):
                        choices.append(("Fill it", lambda: "You don't have any juice. The smoke shop sells it."))
                if vape == "boutiq":
                    for k, tank in enumerate(vapes.DIAL):
                        if k != day.dial:
                            choices.append((f"Turn the dial to {tank}", lambda k=k, tank=tank: self.turn_dial(k, tank)))
                choices.append(("Done", lambda: ""))
                self.choose(names[vape], *choices)

            return fn

        def left(vape):
            if vape in day.gone:
                return "taken"
            n = round(day.left.get(vape, 0))
            return f"{n} percent" if n else "empty" if vapes.refillable(vape) else "dead"

        bottles = [(f"{vapes.JUICE[b]['about']} {round(ml, 1)} milliliters left.", lambda b=b, ml=ml: f"{round(ml, 1)} milliliters of {vapes.JUICE[b]['about'].split('.')[0]}.") for b, ml in day.juice.items() if ml > 0]
        self.choose("Your vapes", *[(f"{name}, {left(i)}", one(i)) for i, name in mine], *bottles, ("Done", lambda: ""))

    # ----------------------------------------------------------------- I: everything you've got

    def inventory(self):
        """Everything on you, what's in your hand first. Enter holds it, or says what it's for."""
        from .house import how_good
        from .life import SHOP

        day, life = self.day, getattr(self, "life", None)
        names = dict(self.engine.vapes())
        now = self.current()
        rows = []
        hand = names.get(now) or dict(self.papers()).get(now) if now else None
        rows.append((f"In your hand: {hand}" if hand else "Nothing in your hand", lambda: f"{hand[0].upper()}{hand[1:]}." if hand else "Nothing."))
        if self.blunt():
            rows.append((f"The blunt you're holding, {round(day.left['blunt'])} percent, {how_good(day.quality)}. Put it in your pocket", self.pocket_blunt))
        for vape, name in vapes.owned(self.engine, day):
            if vape == now and not day.holding:
                rows.append((f"{name}, {round(day.left.get(vape, 0))} percent, in your hand", lambda v=vape: vapes.describe(day, v)))
            else:
                rows.append((f"{name}, {round(day.left.get(vape, 0))} percent. Hold it", lambda v=vape: self.hold_vape(v)))
        if life:
            for k, (left, quality) in enumerate(life.stash):
                rows.append((f"A blunt in your pocket, {left} percent, {how_good(quality)}. Hold it", lambda k=k: self.hold_blunt(k)))
            if life.kreteks or day.left.get("kretek", 0) > 0:
                n = life.kreteks + (day.left.get("kretek", 0) > 0)
                rows.append((f"Kreteks from Bali, {n}. Hold one", self.hold_kretek))
        for bottle, ml in day.juice.items():
            if ml > 0:
                about = vapes.JUICE[bottle]["about"].split(".")[0]
                rows.append((f"{about}, {round(ml, 1)} milliliters", lambda: "Control V fills a pod with it."))
        if day.jar:
            rows.append(("A jar of paprika from your TVI", lambda: "It isn't paprika. Get it home in one piece and roll it at your desk."))
        if day.package:
            rows.append(("A braille book with a delivery in it", lambda: "It goes to whoever's knocking on a locker for it."))
        if life:
            if life.jar:
                rows.append((f"The paprika jar at home, {life.jar} left to roll", lambda: "Roll them at your desk at home. They stack up in your pocket."))
            if life.gun:
                rows.append((f"The gun, {life.rounds} in it", lambda: "It's in your jacket. It only comes out at night, never at school."))
            for thing in life.owned:
                if thing in SHOP:
                    rows.append((SHOP[thing][0], lambda t=thing: f"{SHOP[t][2]}."))
            if life.cables:
                rows.append((f"Guitar cables, {life.cables}", lambda: "From Guitar Center."))
            if life.ious:
                rows.append((f"IOUs from your sister, {life.ious}", lambda: "On the back of a church bulletin."))
        from . import flowers

        bouquet = flowers.describe(life) if life is not None else None
        if bouquet:
            rows.append((bouquet, lambda: "For Paige. Take them by her house, out your own front door."))
        strip = getattr(self, "strip", None) or self
        if getattr(strip, "fake_id", False):
            rows.append(("A fake ID", lambda: "Off the hustler in the arcade. Says you're twenty two. You're not."))
        if getattr(strip, "day_pass", False):
            rows.append(("A day pass for the train", lambda: "Good for every ride today."))
        elif getattr(strip, "ticket", 0):
            rows.append((f"Train tickets, {strip.ticket}", lambda: "One for each ride."))
        rows.append((day.wallet(), lambda: day.wallet()))
        self.choose("Your stuff", *rows, ("Done", lambda: ""))

    def pocket_blunt(self):
        """The one in your hand goes in your pocket with the others."""
        first = self.put_down()
        life = getattr(self, "life", None)
        if not self.blunt() or not life:
            return f"{first}You don't have one out."
        life.stash.append([max(1, round(self.day.left["blunt"])), round(self.day.quality, 2)])
        self.day.left["blunt"] = 0.0
        self.day.holding = ""
        life.save()
        n = len(life.stash)
        return f"{first}In your pocket. {n} blunt{'s' * (n != 1)} on you."

    def hold_blunt(self, k):
        life, day = self.life, self.day
        if k >= len(life.stash):
            return ""
        first = self.put_down()
        if self.blunt():  # the one you had goes in your pocket
            life.stash.append([max(1, round(day.left["blunt"])), round(day.quality, 2)])
        left, quality = life.stash.pop(k)
        day.left["blunt"], day.quality = float(left), float(quality)
        day.holding = "blunt"
        life.save()
        return f"{first}You take one out. Backspace lights it."

    def hold_kretek(self):
        first = self.put_down() if self.current() == "blunt" else ""
        self.day.holding = "kretek"
        return f"{first}A kretek, from Bali. Backspace lights it."

    def refilled(self, said):
        if "file a complaint" in said or "breathing near a candle" in said:
            from . import story

            story.event(self, "wrong_juice")
        return said

    def hold_vape(self, vape):
        first = self.put_down() if self.current() == "blunt" else ""
        self.day.holding = ""
        self.app.set_setting("vape", [i for i, _ in self.engine.vapes()].index(vape))
        return f"{first}{dict(self.engine.vapes())[vape]}."

    def turn_dial(self, k, tank):
        self.day.dial = k
        return f"Click. {tank}." + (" All three tanks fire at once. Your lungs are going to hate you." if k == len(vapes.DIAL) - 1 else "")

    def put_down(self):
        """You're about to hold something else instead of the blunt. Returns what to say first."""
        return ""

    def pull(self):
        vape = self.current()
        if vape is None:
            self.app.say(self.nothing_to_hit())
        elif self.phase or self.coughing > 0:
            return
        elif vape == "kretek" and self.day.left.get("kretek", 0) <= 0:
            self.life.kreteks -= 1
            self.day.left["kretek"] = 100.0
            self.engine.fx("lighter", **self.heard(self.x, self.height, 0.7))
            self.app.say("Lit. The whole place smells like Christmas. Hold Backspace to smoke it.")
        elif not self.day.works(vape):
            self.app.say("Nothing comes out. The pod's dry. Control V to fill it." if vapes.refillable(vape) else "Nothing comes out. It's dead.")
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
                self.app.spent(self.vape)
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
            strength = min(1.0, self.pulled / (5.0 if vapes.harsh(self.vape) else 9.0))
            self.coughing = self.engine.cough(strength, self.held_in, gain=bench.COUGH)
        if blinker:  # once he can breathe again
            self.quip("big_hit", 0.6, later=float(self.coughing or 0.0) + 0.8)
        from . import story

        story.event(self, "hit", room=getattr(self, "room", ""), seconds=self.pulled)

    # ----------------------------------------------------------------- words

    def status(self):
        return self.day.status()

    # ----------------------------------------------------------------- tracking (tracking.py)

    def track_levels(self):
        return getattr(self, "levels", None) or {self.room: self.level}

    def room_name(self, room):
        level = self.track_levels().get(room)
        name = level.name if level else room
        return name[0].lower() + name[1:] if name.split(" ")[0] in ("The", "Your") else name

    def door_to(self, room):
        """The door in this room that gets you towards that one: straight there, or out."""
        doors = [p for p in self.level.places if p.kind == "door"]
        return next((p for p in doors if p.to == room), None) or next((p for p in doors if p.to in self.track_levels()), None)

    def place_name(self, p):
        """What you hear when you step on it."""
        return p.name

    def landmarks(self):
        """[(name, x)] of things in others() that aren't people: T tracks them, J doesn't."""
        return []

    def track_things(self):
        """Only what's in this room, named as you hear it when you step on it, like a teleport menu
        that doesn't teleport (the user, 2026-12-29: no locker room from the hallway), and the
        stairwells and ladders, first and second from the left."""
        found = [(p.x, (self.room, i), self.place_name(p)) for i, p in enumerate(self.level.places)]
        for stairs, word in ((True, "stairwell"), (False, "ladder")):
            ds = sorted((d.x, j) for j, d in enumerate(self.level.ladders) if (d.material == "stairs") == stairs)
            for n, (x, j) in enumerate(ds):
                found.append((x, (self.room, "ladder", j), word if len(ds) == 1 else f"{ORDINALS[min(n, len(ORDINALS) - 1)]} {word}"))
        found += [(x, ("landmark", name), name) for name, x in self.landmarks()]
        return [(key, name) for _, key, name in sorted(found, key=lambda t: t[0])]

    def track_people(self):
        things = {name for name, _ in self.landmarks()}
        return [(name, name[0].upper() + name[1:]) for name, _ in self.others() if name not in things]

    def track_where(self, kind, key):
        if kind == "thing":
            if key[0] == "landmark":
                return next(((self.room, x, self.height) for name, x in self.landmarks() if name == key[1]), None)
            level = self.track_levels().get(key[0])
            if not level:
                return None
            if len(key) == 3:  # a stairwell or a ladder: on your floor if it goes there
                if key[2] >= len(level.ladders):
                    return None
                d = level.ladders[key[2]]
                return key[0], d.x, min(max(self.height, d.bottom), d.top) if key[0] == self.room else d.bottom
            if key[1] >= len(level.places):
                return None
            p = level.places[key[1]]
            return key[0], p.x, p.height
        for name, x in self.others():
            if name == key:
                return self.room, x, self.height
        return None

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


def saving_school(app):
    """The school day you're in the middle of, if it can be saved there (the user, 2026-12-29: "a save
    option which actually saves you instead of restarting your day"). Out the window, it's the school
    you climbed out of, and you're back in by the window."""
    school = next((s for s in getattr(app, "stack", []) if type(s).__name__ == "School"), None)
    if school is None or school.done or school.day.why_over:
        return None
    return school


def on_the_phone(app, make, rough=True):
    """A voice the way a call carries it (the user, 2026-12-29: FaceTime "like g.722"): made as ever,
    then through the engine's G.722 and back. rough, 0 to 1: the line's lag, lost packets and
    stutter too ("can we add some FaceTime artifacts like lag and stuff?"); True for the codec alone."""
    codec = getattr(app, "g722", None)
    if not codec:
        return make
    if rough is True or rough is None:
        return lambda *args: codec(make(*args))
    return lambda *args: codec(make(*args), float(rough), random.randrange(1 << 32))
