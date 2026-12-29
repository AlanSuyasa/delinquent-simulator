"""Walking a level: the keys, the cane and what you hear.

The scene is heard from the side. The listener stands back from it, level with you and
always facing it, so left is always left whichever way you walk.
"""

from medbox_engine.menu import Action, Info, Menu, Submenu

from . import bench, world

BACK = 3.0  # metres the listener stands back from the scene
# Every step lands on a whole number, at the speeds the game always had (the user, 2026-12-26).
# The levels' own numbers stay in their old metres, mostly whole and halves, and everybody walks
# on a grid of SPREAD points to that metre. The world is heard and told in points, so the levels
# are twice as big. A step is one point, or two at a run, and its pace keeps the old speed.
SPREAD = 2
UNIT = 1 / SPREAD  # one step, in the levels' numbers
LEVEL = BACK**1.1  # makes up for that distance, so what is beside you is at full level
CANE_SPEED = 0.13  # seconds for the cane to go out a metre
RUNG = 0.3  # metres
RUNG_TIME = 0.34
RUNNING = 0.65  # how loud your feet are at a run. Any more and they overload by themselves in a big room

KEYS = [
    "Left and Right walk. Hold Shift to run, or Control to sneak",
    "C sweeps the cane ahead of you. Hold C and press Up or Down to check above or below",
    "Taps are floor. A swish is open air. A clank with a latch is the other side: press Space to hook over",
    "Up and Down climb a ladder when you're at one",
    "Enter opens a door you're at",
    "F folds or unfolds the cane",
    "Hold Backspace to pull on your vape. V changes vape",
    "L says what's around you. O says what you're here to do",
    "Escape pauses",
]


def snap(x):
    """The nearest point of the grid everybody steps on."""
    return round(x * SPREAD) / SPREAD


def speed(effort):
    """Metres a second through the level, as the game always had it."""
    return (0.4 + 0.6 * effort) / (0.75 - 0.45 * effort)


def points(effort):
    """How many points of the grid one step goes: two at a run."""
    return 2 if effort >= 0.9 else 1


def pace(effort):
    """Seconds between steps: walking 0.375, running 0.3, sneaking about 0.7."""
    return points(effort) * UNIT / speed(effort)


def point(x):
    """Where x is on the grid, as the whole number you step to."""
    return round(x * SPREAD)


def metres(d, across=True):
    """A distance in the level, said out loud. Heights aren't stretched, only across."""
    n = round(d * (SPREAD if across else 1.0))
    return "right here" if n == 0 else "1 metre" if n == 1 else f"{n} metres"


def keys_menu(keys=KEYS):
    return Menu("Keys", [Info(k) for k in keys])


class Play:
    keys = KEYS
    tone = "hallway"  # whose hum you can hear, or None

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, x):
        self._x = snap(x)  # wherever you're put, you stand on the grid

    def __init__(self, level):
        self.level = level
        self.x, self.height = level.start
        self.facing = 1
        self.held = set()
        self.climbing = None  # the ladder you're on
        self.folded = False
        self.catch = None  # what the cane is hooked on: a Touch
        self.flight = None  # being pulled over: [from, to, seconds, so far]
        self.wait = 0.0  # seconds until the next step or rung
        self.stopped_by = None  # so an edge or a wall is only announced once
        self.warned = None  # what the cane last caught as you walked
        self.steps = 0
        self.seconds = 0.0
        self.done = False

    # ----------------------------------------------------------------- the scene

    def enter(self, app):
        self.app = app
        self.engine = app.engine
        room = next((r for n, r in bench.ROOMS if n == self.level.room), bench.ROOMS[0][1])
        self.engine.room(**room)
        self.stand()
        app.say(f"{self.level.name}. {self.level.goal} F1 for the keys.")

    def resume(self, app):
        self.held.clear()
        app.say(self.around())

    def leave(self, app):
        self.engine.vape_release()
        self.engine.stand(0.0, 0.0, 0.0)
        bench.set_room(app, app.setting("room"))

    def stand(self):
        self.engine.stand(self.x * SPREAD, self.height, BACK)

    def at(self, x, height):
        """Where in the world a sound at this spot is, and how loud to play it there."""
        return dict(gain=LEVEL, pos=(x * SPREAD, 0.0, height + 1.6))

    def key(self, app, key):
        n = key.name
        if key.repeat or self.done:
            return
        self.held.add(n)
        if n == "escape":
            self.pause()
        elif n == "f1":
            self.let_go_of_keys()
            app.push(keys_menu(self.keys))
        elif n == "backspace":
            bench.press(app)
        elif n == "v":
            kinds = app.engine.vapes()
            i = (int(app.setting("vape")) + 1) % len(kinds)
            app.set_setting("vape", i)
            app.say(kinds[i][1])
        elif n == "l":
            app.say(self.around())
        elif n == "o":
            app.say(self.level.goal)
        elif self.flight:
            return
        elif n in ("left", "right"):
            self.wait = min(self.wait, 0.12)  # a new press answers quickly
            self.stopped_by = None
        elif n in ("up", "down"):
            if "c" in self.held:
                self.check(n)
            else:
                self.climb_on(n)
        elif n == "c":
            self.sweep()
        elif n == "f":
            self.fold()
        elif n == "space":
            self.hook_over()
        elif n in ("return", "enter"):
            self.use()

    def key_up(self, app, key):
        if key.name == "backspace" and "backspace" in self.held:
            bench.release(app)
        self.held.discard(key.name)

    def let_go_of_keys(self):
        """Another menu is about to get the keys, so their releases won't come here."""
        self.held.clear()
        self.engine.vape_release()

    def update(self, app, dt):
        if self.done:
            return
        self.seconds += dt
        self.wait = max(0.0, self.wait - dt)
        if self.flight:
            self.fly(dt)
        elif self.climbing:
            way = ("up" in self.held) - ("down" in self.held)
            if way and "c" not in self.held and self.wait <= 0:
                self.rung(way)
        else:
            way = ("right" in self.held) - ("left" in self.held)
            if way and self.wait <= 0:
                self.step(way)

    def pause(self):
        self.let_go_of_keys()
        self.app.push(
            Menu(
                "Paused",
                [
                    Action("Carry on", lambda app: app.pop(), sound=None),
                    Submenu("Keys", keys_menu),
                    Action("Start again", self.again),
                    Action("Leave", self.quit_level, sound=None),
                ],
            )
        )

    def again(self, app):
        """From a menu on top of this level: start it over."""
        app.stack.pop()
        app.replace(Play(self.level))

    def quit_level(self, app):
        app.stack.pop()
        app.pop()

    # ----------------------------------------------------------------- walking

    def effort(self):
        if self.held & {"left shift", "right shift"}:
            return 1.0
        if self.held & {"left ctrl", "right ctrl"}:
            return 0.15
        return 0.5

    def let_go(self):
        """Moving takes the cane off whatever it was touching."""
        self.catch = None
        bench.Sequence(self.app)

    def step(self, way):
        effort = self.effort()
        self.facing = way
        self.wait = pace(effort)
        end, why = self.level.limit(self.x, self.height, way)
        if (end - self.x) * way < UNIT - 1e-6:  # not room for a whole step
            if self.stopped_by != (way, end):
                self.stopped_by = (way, end)
                self.blocked(why, way)
            return
        self.let_go()
        self.stopped_by = None
        self.x += way * UNIT * min(points(effort), int(round((end - self.x) * way / UNIT, 6)))
        self.stand()
        self.steps += 1
        self.engine.step(self.level.floor_at(self.x, self.height).material, "sneakers", effort, gain=1.0 if effort < 1.0 else RUNNING)
        if not self.folded:
            self.feel_ahead(way)

    def blocked(self, why, way):
        side = "right" if way > 0 else "left"
        if why == "edge":
            self.engine.swish(**self.at(self.x + way * 0.8, self.height - 0.5))
            self.app.say(f"Edge, {side}.")
        else:
            self.engine.tap(why.material, 0.3, **self.at(why.x, self.height))
            self.app.say(f"{why.name.capitalize()}, {side}." + (" Enter to open." if why.kind == "exit" else ""))

    def feel_ahead(self, way):
        """The cane out in front as you walk catches a ladder, a wall or an edge, once."""
        near = next((t for t in self.level.sweep(self.x, self.height, way, 1.5) if t.kind != "floor"), None)
        key = near and (near.kind, way)
        if key and key != self.warned:
            self.touch(near, 0.3)
        self.warned = key

    # ----------------------------------------------------------------- the cane

    def touch(self, t, strength=0.45):
        where = self.at(t.x, t.height)
        if t.kind == "air":
            self.engine.swish(**where)
        elif t.kind == "hook":
            self.engine.hook(t.material, **where)
        elif t.kind == "ladder":
            # The cane on any ladder rings the metal one, the old ding (the user, 2026-12-29),
            # stairs too: climbing them still sounds like stairs.
            self.engine.tap("ladder", strength, **where)
        else:
            self.engine.tap(t.material, strength, **where)

    def ready(self):
        if self.folded:
            self.app.say("The cane is folded. F unfolds it.")
        elif self.climbing:
            self.app.say(f"Not while you're on the {self.climbing.material}.")
        else:
            return True
        return False

    def sweep(self):
        if not self.ready():
            return
        self.catch = None
        seq = bench.Sequence(self.app)

        def meet(t):
            self.touch(t)
            if t.kind == "hook":
                self.catch = t

        for t in self.level.sweep(self.x, self.height, self.facing):
            seq.at(abs(t.x - self.x) * CANE_SPEED, lambda t=t: meet(t))

    def check(self, way):
        if not self.ready():
            return
        self.let_go()  # instead of the sweep that pressing C began
        self.touch(self.level.above(self.x, self.height) if way == "up" else self.level.below(self.x, self.height))

    def fold(self):
        self.let_go()
        self.folded = not self.folded
        self.engine.fold(self.folded)
        self.app.say("Folded." if self.folded else "Unfolded.")

    def hook_over(self):
        t = self.catch
        if not t:
            self.app.say("The cane isn't hooked on anything.")
            return
        self.let_go()
        far = abs(t.x - self.x)
        seconds = 0.35 + 0.1 * max(0.5, min(12.0, far))  # as long as the winch runs
        self.engine.pull_across(far)
        self.flight = [(self.x, self.height), (t.x + self.facing * world.FOOT, t.height), seconds, 0.0]

    def fly(self, dt):
        (x0, h0), (x1, h1), seconds, _ = self.flight
        self.flight[3] += dt
        u = min(1.0, self.flight[3] / seconds)
        self.x, self.height = x0 + (x1 - x0) * u, h0 + (h1 - h0) * u
        if u >= 1.0:
            self.x, self.height = x1, h1
            self.flight = None
            self.wait = 0.3
            self.stopped_by = self.warned = None
            self.engine.step(self.level.floor_at(x1, h1).material, "sneakers", 0.9)
        self.stand()

    # ----------------------------------------------------------------- ladders and doors

    def climb_on(self, key):
        if self.climbing:
            return
        ladder = self.level.ladder_at(self.x, self.height)
        up = key == "up"
        if not ladder or self.height == (ladder.top if up else ladder.bottom):
            self.app.say(f"Nothing to climb {key} here.")
            return
        self.let_go()
        self.climbing = ladder
        self.x = ladder.x
        self.wait = 0.0

    def rung(self, way):
        ladder = self.climbing
        self.wait = RUNG_TIME
        self.height = round(self.height + way * RUNG, 3)
        end = ladder.top if way > 0 else ladder.bottom
        if (end - self.height) * way < 0.05:
            self.height = end
            self.climbing = None
            self.held -= {"up", "down"}
            self.stopped_by = self.warned = None
            self.engine.step(self.level.floor_at(self.x, end).material, "sneakers", 0.5)
            self.app.say("Top." if way > 0 else "Bottom.")
        else:
            self.engine.step(ladder.material, "sneakers", 0.4)
        self.stand()

    def use(self):
        thing = None if self.climbing else self.level.thing_at(self.x, self.height)
        if not thing or thing.kind != "exit":
            self.app.say("Nothing to open here.")
            return
        self.done = True
        self.let_go_of_keys()
        self.engine.tap(thing.material, 0.8, **self.at(thing.x, self.height))
        self.app.push(
            Menu(
                f"You made it out, in {round(self.seconds)} seconds and {self.steps} steps.",
                [Action("Go again", self.again), Action("Main menu", self.quit_level, sound=None)],
                on_escape=self.quit_level,
            )
        )

    # ----------------------------------------------------------------- words

    def around(self):
        if self.climbing:
            up, down = self.climbing.top - self.height, self.height - self.climbing.bottom
            return f"On {'the stairs' if self.climbing.material == 'stairs' else 'a ladder'}. Top, {metres(up, across=False)}. Bottom, {metres(down, across=False)}."
        parts = [f"Facing {'right' if self.facing > 0 else 'left'}."]
        if self.flight:
            return "Being pulled over."
        for way, side in ((-1, "Left"), (1, "Right")):
            end, why = self.level.limit(self.x, self.height, way)
            what = "edge" if why == "edge" else why.name
            parts.append(f"{side}: {what}, {metres(abs(end - self.x))}.")
        left, right = self.level.span(self.x, self.height)
        for d in self.level.ladders:
            if left <= d.x <= right and d.bottom <= self.height <= d.top:
                goes = "up" if d.top > self.height else "down"
                off = d.x - self.x
                where = "here" if abs(off) <= world.AT else f"{metres(abs(off))} {'right' if off > 0 else 'left'}"
                parts.append(f"{'Stairs' if d.material == 'stairs' else 'Ladder'} {goes}, {where}.")
        return " ".join(parts)


def start(app, name="hallway"):
    try:
        level = world.load(name)
    except (OSError, ValueError) as e:
        app.ui("error")
        return f"The level {name} has a problem: {e}"
    app.push(Play(level))
