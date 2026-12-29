"""Driving, by ear. You hold the cane out of the window. The curb rattles on whichever side you're
drifting to, so steer away from it. A horn on one side is somebody coming: get to the other.
"""

from . import play

LANE = 1.0  # how far from the middle the curb is
RATTLE = 0.4  # how far out before you hear it
FASTEST = 28.0  # metres a second
GEARS = 6
ENGINE = 0.45  # seconds between pieces of the engine, which overlap
WARNING = 2.4  # seconds from a horn to the car
WRECKS = 3
GARAGE = 1200.0  # metres to somebody who'll buy it
PAYS = 600  # points
POLICE_AFTER = 20.0  # seconds before they notice
SAFE = 90.0  # metres ahead of them at which you're losing them

KEYS = [
    "Up is the gas. Down is the brake",
    "Left and Right steer. The curb rattles on the side you're drifting to, faster the closer it is. Steer away from it",
    "A horn on one side is a car coming on that side. Be on the other side when it gets to you",
    "Hit things three times and the car is done",
    "When you hear sirens, go faster than they do until they fall back",
    f"A garage {round(GARAGE)} metres away buys cars, no questions. Bring it in one piece",
    "O says how fast you're going, how far there is to go, and who's behind you",
    "Escape stops and gets out",
]


class Drive:
    def __init__(self, scene, followed=False):
        self.scene = scene
        self.rng = scene.rng
        self.held = set()
        self.speed = 0.0
        self.y = 0.0  # across the road: the left curb is -LANE, the right is LANE
        self.bend = 0.0
        self.turn = 3.0  # seconds until the road bends another way
        self.gone = 0.0
        self.paid = 0  # points so far
        self.rattle = self.engine_wait = 0.0
        self.horn = 8.0  # seconds until somebody is coming
        self.oncoming = None  # [side, seconds away]
        self.wrecks = 0
        self.seconds = POLICE_AFTER - 4.0 if followed else 0.0
        self.gap = None  # metres to the police, once they're behind you
        self.siren = 0.0
        self.safe = 0.0
        self.over = False

    def enter(self, app):
        self.app, self.engine = app, app.engine
        self.scene.fighting = True  # nobody bothers you in here
        app.say("You're in. Cane out of the window. Up is the gas, and steer away from the rattle. F1 for the keys.")

    def resume(self, app):
        self.held.clear()

    def leave(self, app):
        self.scene.fighting = False

    def ear(self, side, loud):
        s = self.scene
        return s.heard(s.x + side * 2.5, s.height, loud)

    # ----------------------------------------------------------------- time

    def update(self, app, dt):
        if self.over:
            return
        self.scene.tick(dt)
        self.seconds += dt
        self.drive(dt)
        if not self.over:
            self.sounds(dt)
            self.traffic(dt)
        if not self.over:
            self.police(dt)
        if not self.over and self.gone >= GARAGE:
            self.sold()

    def drive(self, dt):
        change = 7.0 if "up" in self.held else -14.0 if "down" in self.held else -2.5
        self.speed = max(0.0, min(FASTEST, self.speed + change * dt))
        self.gone += self.speed * dt
        points = int(self.gone / 5.0)
        self.scene.day.score += points - self.paid
        self.paid = points
        self.turn -= dt
        if self.turn <= 0:
            self.turn = self.rng.uniform(2.5, 5.0)
            self.bend = self.rng.uniform(0.25, 1.0) * self.rng.choice((-1, 1))
        moving = min(1.0, self.speed / 10.0)
        steer = ("right" in self.held) - ("left" in self.held)
        woozy = 1.0 + self.app.high  # it's a much worse idea like this
        self.y += (1.1 * steer * moving + 0.35 * self.bend * woozy * self.speed / FASTEST) * dt
        if abs(self.y) > LANE:
            self.wreck("You hit the curb, and something on it.")

    def sounds(self, dt):
        self.engine_wait -= dt
        if self.engine_wait <= 0:
            self.engine_wait += ENGINE
            gear = min(GEARS - 1, int(self.speed / FASTEST * GEARS))
            self.engine.fx(f"gear{gear}", **self.ear(0, 0.45))
        self.rattle -= dt
        out = (abs(self.y) - RATTLE) / (LANE - RATTLE)
        if out > 0 and self.speed > 1 and self.rattle <= 0:
            self.rattle = 0.2 - 0.14 * min(1.0, out)
            self.engine.tap("concrete", 0.4 + 0.5 * min(1.0, out), **self.ear(1 if self.y > 0 else -1, 0.8))

    def traffic(self, dt):
        if self.oncoming:
            self.oncoming[1] -= dt
            if self.oncoming[1] <= 0:
                side, _ = self.oncoming
                self.oncoming = None
                if self.y * side > -0.1:
                    self.wreck("You hit the other car.")
                else:
                    self.scene.day.score += 25
                    self.engine.swish(**self.ear(side, 0.9))
            return
        if self.speed > 8:
            self.horn -= dt
        if self.horn <= 0:
            self.horn = self.rng.uniform(5.0, 9.0)
            side = self.rng.choice((-1, 1))
            self.oncoming = [side, WARNING]
            for late in (0.0, 0.8):
                self.scene.soon(late, lambda: self.engine.fx("horn", **self.ear(side * 1.6, 0.9)))

    def wreck(self, what):
        self.wrecks += 1
        self.engine.crash(**self.ear(1 if self.y > 0 else -1, 0.9))
        self.engine.thud(1.0, **self.ear(0, 0.9))
        self.y, self.speed, self.bend = 0.0, self.speed * 0.3, 0.0
        self.turn = 2.0
        left = WRECKS - self.wrecks
        if left <= 0:
            self.finish(f"{what} The car's done. You climb out and walk back like nothing happened.")
        else:
            self.app.say(f"{what} It'll take {left} more." if left > 1 else f"{what} One more and it's done.")

    def police(self, dt):
        if self.gap is None:
            if self.seconds >= POLICE_AFTER:
                self.gap = 50.0
                self.app.say("Police, behind you.", interrupt=False)
            return
        theirs = 17.0 + min(4.0, 0.5 * self.scene.day.n)
        self.gap = min(SAFE + 20.0, self.gap + (self.speed - theirs) * dt)
        self.siren -= dt
        if self.siren <= 0:
            self.siren = 3.0
            near = max(0.0, 1.0 - self.gap / (SAFE + 20.0))
            self.engine.fx("siren", **self.ear(0, 0.12 + 0.6 * near))
        if self.gap <= 0:
            self.over = True
            self.scene.arrested()
            return
        self.safe = self.safe + dt if self.gap >= SAFE else 0.0
        if self.safe >= 5.0:
            self.gap, self.safe, self.seconds = None, 0.0, -25.0
            self.scene.day.score += 150
            self.app.say("You lost them. 150 points.", interrupt=False)

    # ----------------------------------------------------------------- the end

    def sold(self):
        cash = max(0, PAYS - 200 * self.wrecks) + 100
        self.scene.day.score += cash
        self.gap = None
        self.finish(f"The garage. They look at the car, and at the cane, and give you {cash} points. You get a ride back.")
        from . import story

        self.scene.soon(1.0, lambda: story.event(self.scene, "drove"))

    def finish(self, news):
        """Out of the car. Whoever is still chasing you still is."""
        self.over = True
        if self.gap is not None:
            self.scene.crime(1, 3.0)
        self.scene.news = news
        self.app.pop(sound=False)

    # ----------------------------------------------------------------- you

    def key(self, app, key):
        n = key.name
        if key.repeat or self.over:
            return
        if n == "escape":
            self.finish("You leave the car around the corner and walk back.")
        elif n == "f1":
            self.held.clear()
            app.push(play.keys_menu(KEYS))
        elif n == "o":
            behind = f"The police are {round(self.gap)} metres behind." if self.gap is not None else "Nobody's behind you."
            app.say(f"{round(self.speed * 2.24)} miles an hour. {round(GARAGE - self.gone)} metres to the garage. {behind} Hit {self.wrecks} of {WRECKS}.")
        else:
            self.held.add(n)

    def key_up(self, app, key):
        self.held.discard(key.name)
