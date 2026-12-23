"""A fight, by ear. A shoe stamps on the left or the right: that's the side it's coming from.
Block it with the cane, then swing back while they're open."""

from . import talk

THEIR_HITS = 4  # it takes this many to win
YOUR_HITS = 4  # and this many to lose
OPEN = 1.0  # seconds they're open after a block
BUSTED = 45.0  # seconds before the noise brings the principal
SIDE = 1.6  # metres to either side of you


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
        self.state = "ready"
        self.wait = 3.2  # seconds left in this state
        self.side = 1
        self.guard = None  # which side you've blocked, once you've chosen
        self.taken = self.given = self.round = 0
        self.seconds = 0.0
        self.chant = 1.5
        self.shoes = 0.0
        self.over = False

    def enter(self, app):
        self.app = app
        self.engine = app.engine
        self.school.fighting = True
        app.say("Fight. A stamp on the left or right is a punch coming. Press that arrow to block it, then Space to swing the cane. Escape backs down.")

    def resume(self, app):
        pass

    def leave(self, app):
        self.school.fighting = False

    def key_up(self, app, key):
        pass

    def at(self, side, loud):
        return self.school.heard(self.school.x + side * SIDE, self.school.height, loud)

    # ----------------------------------------------------------------- your side of it

    def key(self, app, key):
        n = key.name
        if key.repeat or self.over:
            return
        if n == "escape":
            self.back_down()
        elif n in ("left", "right"):
            way = 1 if n == "right" else -1
            if self.state == "coming" and self.guard is None:
                self.guard = way
                self.engine.swish(**self.at(way * 0.4, 0.5))
        elif n == "space":
            self.swing()

    def back_down(self):
        self.finish("You back down and walk off. Everybody saw." if self.foe.chant else self.foe.lost())

    def swing(self):
        self.engine.swish(**self.at(self.side * 0.5, 0.9))
        if self.state != "open":
            if self.state == "ready":
                self.wait = min(self.wait, 0.25)  # swinging at nothing leaves you open
            return
        self.given += 1
        self.engine.tap("carpet", 1.0, **self.at(self.side, 0.9))
        self.engine.thud(0.7, **self.at(self.side, 0.9))
        x = self.school.x + self.side * SIDE
        if self.given >= self.needed:
            self.foe.say(talk.FIGHT_LOST, x)
            self.finish(self.foe.won())
            return
        self.foe.say(talk.FIGHT_TALK, x)
        self.rest(1.8)

    # ----------------------------------------------------------------- theirs

    def warning(self):
        """Seconds from the stamp to the punch."""
        return max(0.55, 1.05 - 0.06 * self.round)

    def rest(self, seconds):
        self.state, self.wait = "ready", seconds

    def update(self, app, dt):
        self.school.world(dt)
        if self.over or not app.stack or app.stack[-1] is not self:
            return
        self.seconds += dt
        self.noise(dt)
        if self.over:
            return
        self.wait -= dt
        if self.wait > 0:
            return
        if self.state == "ready":
            self.round += 1
            self.side = self.rng.choice([-1, 1])
            self.guard = None
            self.state, self.wait = "coming", self.warning()
            floor = self.school.level.floor_at(self.school.x, self.school.height)
            self.engine.step(floor.material, "boots", 1.0, **self.at(self.side, 1.0))
        elif self.state == "coming":
            self.engine.swish(**self.at(self.side * 0.6, 1.0))
            if self.guard == self.side:
                self.engine.tap("ladder", 0.8, **self.at(self.side * 0.4, 0.9))
                self.state, self.wait = "open", OPEN
            else:
                self.taken += 1
                self.engine.thud(1.0, **self.at(self.side * 0.2, 1.0))
                self.foe.struck()
                if self.taken >= YOUR_HITS:
                    self.finish(self.foe.lost())
                else:
                    self.rest(self.rng.uniform(1.2, 2.0))
        else:
            self.rest(self.rng.uniform(0.6, 1.4))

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
