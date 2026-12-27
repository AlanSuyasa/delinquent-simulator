"""A fight, beat-up style, by ear (the user, 2026-12-26). You and whoever it is both move: they
walk up to you, and a stomp means they're winding up a punch. Step out of reach, hold Space to
guard, or get yours in first. Control hits with what's in your hand: the cane, which reaches
further, or your fists, which are quicker. At night, with the gun, it fires instead, and they run.
W changes what's in your hand. Hits in a row make a combo.

The hits, swings and the gun are recordings from sounds.dat.
"""

from . import talk
from .play import UNIT

THEIR_HITS = 4  # it takes this many to win
YOUR_HITS = 4  # and this many to lose
OPEN = 1.0  # seconds they're open after you guard their punch
BUSTED = 45.0  # seconds before the noise brings the principal
START = 2.0  # how far off they start
THEIR_REACH = 1.0  # how close they have to be to land one
REACH = {"cane": 1.5, "fists": 0.9}  # how far yours lands
RECOVER = {"cane": 0.55, "fists": 0.3, "gun": 0.6}  # seconds before you can go again
NAMES = {"cane": "the cane", "fists": "your fists", "gun": "the gun"}
STEP = 0.4  # seconds between their steps
YOUR_STEP = 0.3
COMBO, COMBO_GAP = 3, 1.3  # this many hits, none of them further apart than this
COMBO_POINTS = 30

class Foe:
    """Who you're fighting, and what it's for."""

    chant = None  # what everybody watching shouts
    busted = None  # seconds before someone breaks it up

    def __init__(self, scene):
        self.scene = scene
        self.rng = scene.rng

    def say(self, words, x):
        """They say one of these."""

    def struck(self):
        """They've just landed one on you."""

    def gone(self):
        """It's over, however it went."""

    def won(self):
        return "You win."

    def lost(self):
        return "You're on the floor."


class Bully(Foe):
    """Somebody at lunch, or anybody else at school you've had enough of."""

    chant = talk.CHANT
    busted = BUSTED

    def __init__(self, scene, who=talk.BULLY, words=None, lost=None):
        super().__init__(scene)
        self.who, self.words, self.beaten = who, words, lost  # what they say instead of the usual

    def say(self, words, x):
        if self.words:
            words = self.beaten if words is talk.FIGHT_LOST else self.words
        self.scene.say_kid(self.scene.fresh(words), self.who, x, name="Whoever you're fighting")

    def gone(self):
        if self.who == talk.BULLY:
            self.scene.bully = None

    def won(self):
        day = self.scene.day
        cash = self.rng.randrange(5, 16)
        day.score += 150
        day.cash += cash
        day.fights += 1
        self.scene.chorus("Ohhh!")
        return f"You win. 150 points, and {cash} dollars fell out of somebody's pocket."

    def lost(self):
        day = self.scene.day
        cash = min(day.cash, 10)
        day.cash -= cash
        return f"You're on the floor. It cost you {cash} dollars." if cash else "You're on the floor, and you didn't even have any money."


class Fight:
    def __init__(self, scene, foe=None):
        self.school = scene  # wherever it is
        self.foe = foe or Bully(scene)
        self.rng = scene.rng
        self.needed = THEIR_HITS - scene.life.has("cane")
        self.state = "closing"  # theirs: closing, winding (the stomp), resting, open (you guarded it)
        self.wait = 1.0  # seconds left in it
        side = getattr(scene, "facing", 1) or 1
        left, right = scene.level.span(scene.x, scene.height)
        self.x = max(left, min(right, scene.x + side * START))
        if abs(self.x - scene.x) < UNIT:  # against a wall: they're on the other side
            self.x = max(left, min(right, scene.x - side * START))
        self.facing = 1 if self.x >= scene.x else -1  # you face them
        self.weapon = "cane"
        self.ready = 0.0  # seconds before you can hit again
        self.guarding = False
        self.moving = 0  # which way you're walking, while the arrow is down
        self.move_wait = 0.0
        self.hits = []  # when your last hits landed, for combos
        self.taken = self.given = self.round = 0
        self.seconds = 0.0
        self.chant = 1.5
        self.shoes = 0.0
        self.over = False

    def enter(self, app):
        self.app = app
        self.engine = app.engine
        self.school.fighting = True
        guns = " W changes it, and at night that's the gun." if "gun" in self.weapons() else " W changes it."
        app.say(f"Fight. They're {self.where()}. Left and Right move. Control hits with {NAMES[self.weapon]}.{guns} "
                "Hold Space to guard. A stomp means a punch is coming: get out of reach, guard it, or hit them first. Tab says where they are. Escape backs down.")

    def resume(self, app):
        pass

    def leave(self, app):
        self.school.fighting = False

    # ----------------------------------------------------------------- where everybody is

    def away(self):
        return abs(self.x - self.school.x)

    def toward(self):
        return 1 if self.x >= self.school.x else -1

    def where(self):
        steps = max(1, round(self.away() / UNIT))
        return f"{steps} step{'s' * (steps > 1)} to your {'right' if self.toward() > 0 else 'left'}"

    def at(self, x, loud):
        return self.school.heard(x, self.school.height, loud)

    def dat(self, name, x, loud):
        """A recording from sounds.dat, from there."""
        self.app.sounds.play(f"dat/{name}", **self.at(x, loud))

    def weapons(self):
        guns = getattr(self.school, "fire", None) and self.school.life.gun  # never at school: only outside at night
        return ["cane", "fists"] + ["gun"] * bool(guns)

    # ----------------------------------------------------------------- your side of it

    def key(self, app, key):
        n = key.name
        if self.over:
            return
        if n in ("left", "right"):
            if key.repeat:
                return
            self.moving = 1 if n == "right" else -1
            self.walk()
            return
        if key.repeat:
            return
        if n == "escape":
            self.back_down()
        elif n in ("left ctrl", "right ctrl"):
            self.attack()
        elif n == "space":
            self.guarding = True
            self.engine.swish(**self.at(self.school.x + self.toward() * 0.3, 0.4))
        elif n == "w":
            have = self.weapons()
            self.weapon = have[(have.index(self.weapon) + 1) % len(have)] if self.weapon in have else have[0]
            if self.weapon == "gun":
                self.dat("stpdraw", self.school.x, 0.4)
            app.say(f"{NAMES[self.weapon].capitalize()}.")
        elif n == "tab":
            app.say(f"They're {self.where()}. You can take {YOUR_HITS - self.taken} more. They can take {max(0, self.needed - self.given)} more.")

    def key_up(self, app, key):
        n = key.name
        if n in ("left", "right") and self.moving == (1 if n == "right" else -1):
            self.moving = 0
        elif n == "space":
            self.guarding = False

    def walk(self):
        """One step, if there's room, and they're not in the way."""
        s, way = self.school, self.moving
        self.move_wait = YOUR_STEP
        self.facing = way
        end, why = s.level.limit(s.x, s.height, way)
        to = s.x + way * UNIT
        if (end - s.x) * way < UNIT - 1e-6:
            self.engine.tap(why.material if why != "edge" else "carpet", 0.3, **self.at(s.x + way * 0.5, 0.5))
            return
        if (self.x - s.x) * way > 0 and abs(self.x - to) < UNIT - 1e-6:
            self.app.say("They're right there.", interrupt=False)
            return
        s.x = to
        s.stand()
        floor = s.level.floor_at(s.x, s.height)
        self.engine.step(floor.material if floor else "tile", "sneakers", 0.6)

    def attack(self):
        if self.ready > 0:
            return
        self.ready = RECOVER[self.weapon]
        s = self.school
        if self.weapon == "gun":
            self.shoot()
            return
        self.dat(f"playerswing{self.rng.randint(1, 7)}", s.x + self.facing * 0.5, 0.45)
        if self.facing != self.toward() or self.away() > REACH[self.weapon] + 1e-6:
            self.ready += 0.2  # swinging at nothing leaves you open
            return
        self.land()

    def land(self):
        s = self.school
        if self.weapon == "fists":
            self.dat(f"fistshit{self.rng.randint(1, 34)}", self.x, 0.6)
        else:
            self.engine.tap("ladder", 1.0, **self.at(self.x, 0.8))  # aluminum on somebody
            self.dat(f"body{self.rng.randint(1, 6)}", self.x, 0.55)
        self.engine.thud(0.6, **self.at(self.x, 0.8))
        self.given += 1
        if self.state == "winding":
            self.state, self.wait = "resting", 0.8  # you got yours in first
        self.shove(0.5 if self.weapon == "cane" else UNIT)
        now = self.seconds
        self.hits = [t for t in self.hits if now - t <= COMBO_GAP * (COMBO - 1)] + [now]
        combo = len(self.hits) >= COMBO and all(b - a <= COMBO_GAP for a, b in zip(self.hits, self.hits[1:]))
        if self.given >= self.needed:
            self.foe.say(talk.FIGHT_LOST, self.x)
            self.finish(self.foe.won())
            self.jayden("fight_won")
            return
        if combo:
            self.hits = []
            s.day.score += COMBO_POINTS
            self.shove(1.5)
            self.state, self.wait = "resting", 1.2
            self.app.say(f"Combo. {COMBO_POINTS} points.", interrupt=False)
        self.foe.say(talk.FIGHT_TALK, self.x)

    def shove(self, far):
        """They go back a bit, as far as the room lets them."""
        s, way = self.school, self.toward()
        end, _ = s.level.limit(self.x, s.height, way)
        self.x = self.x + way * min(far, max(0.0, (end - self.x) * way))

    def shoot(self):
        """At night, with the gun: it goes off, and they're gone."""
        s, life = self.school, self.school.life
        if life.rounds <= 0:
            self.dat("stpempty", s.x, 0.6)
            self.app.say("Empty.")
            return
        s.fire()
        self.finish(f"They run. {self.foe.won()}")

    def jayden(self, kind):
        """What you say about how it went, once it's over."""
        quip = getattr(self.school, "quip", None)
        if quip:
            quip(kind, 0.8, later=2.0)

    def back_down(self):
        self.finish("You back down and walk off. Everybody saw." if self.foe.chant else self.foe.lost())

    # ----------------------------------------------------------------- theirs

    def warning(self):
        """Seconds from the stomp to the punch."""
        return max(0.55, 1.05 - 0.06 * self.round)

    def update(self, app, dt):
        self.school.world(dt)
        if self.over or not app.stack or app.stack[-1] is not self:
            return
        self.seconds += dt
        self.noise(dt)
        if self.over:
            return
        self.ready = max(0.0, self.ready - dt)
        if self.moving:
            self.move_wait -= dt
            if self.move_wait <= 0:
                self.walk()
        self.wait -= dt
        if self.wait > 0:
            return
        s = self.school
        if self.state in ("resting", "open"):
            self.state, self.wait = "closing", 0.0
        if self.state == "closing":
            if self.away() > THEIR_REACH + 1e-6:
                self.x -= self.toward() * UNIT  # a step towards you
                self.wait = STEP
                floor = s.level.floor_at(self.x, s.height)
                self.engine.step(floor.material if floor else "tile", "boots", 0.7, **self.at(self.x, 0.6))
            else:
                self.round += 1
                self.state, self.wait = "winding", self.warning()
                floor = s.level.floor_at(self.x, s.height)
                self.engine.step(floor.material if floor else "tile", "boots", 1.0, **self.at(self.x, 1.0))  # the stomp
        elif self.state == "winding":
            self.punch()

    def punch(self):
        s = self.school
        self.dat(f"playerswing{self.rng.randint(1, 7)}", self.x, 0.6)
        if self.away() > THEIR_REACH + UNIT + 1e-6:
            self.state, self.wait = "resting", self.rng.uniform(0.6, 1.2)  # you got out of the way
            return
        if self.guarding and self.facing == self.toward():
            self.engine.tap("ladder", 0.8, **self.at(s.x + self.toward() * 0.3, 0.9))
            self.state, self.wait = "open", OPEN
            return
        self.taken += 1
        self.dat(f"hit{self.rng.randint(1, 7)}", s.x + self.toward() * 0.2, 0.6)
        self.engine.thud(1.0, **self.at(s.x + self.toward() * 0.2, 1.0))
        self.foe.struck()
        if self.taken >= YOUR_HITS:
            self.finish(self.foe.lost())
            self.jayden("fight_lost")
            return
        if self.taken == YOUR_HITS - 1:
            self.app.say("One more and you're down.", interrupt=False)
        self.state, self.wait = "resting", self.rng.uniform(1.2, 2.0)

    def noise(self, dt):
        """Everybody is chanting, and somebody is going to hear it."""
        if self.foe.chant:
            self.chant -= dt
            if self.chant <= 0:
                self.chant = 4.0
                self.school.chorus(self.foe.chant)
        if not self.foe.busted:
            return
        if getattr(self.school.day, "goose", 0) > 0:  # nobody to break it up
            self.seconds = min(self.seconds, self.foe.busted - 10.0)
        left = self.foe.busted - self.seconds
        if left <= 0:
            self.school.day.lose(100)
            self.finish("The principal breaks it up and writes you both up. You lose 100 points.")
        elif left <= 6:
            self.shoes -= dt
            if self.shoes <= 0:
                self.shoes = 0.45
                away = 1.5 + 2.0 * left
                self.engine.step("tile", "dress", 0.8, **self.school.heard(self.school.x - away, self.school.height, 0.9))

    def finish(self, news):
        self.over = True
        self.foe.gone()
        self.school.news = news
        self.app.pop(sound=False)
