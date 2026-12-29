"""Lung for lung, in the bathroom at lunch. You and whoever is in the next stall start pulling at
the same time, and the first to let go or cough loses. Your throat tickles, and you have to
swallow in time. Everybody comes in to watch, which is loud, so somebody else may come too."""

from . import story, talk
from .bench import COUGH

TICKLES = 4.0  # seconds before your throat minds
KICKS = 3
SHOES = 2.6  # seconds between hearing the shoes and the door
STANDS = 4.5  # seconds he stands there
AGAIN = 1.8  # and how long you have to get going once he's left
LONGEST = 45.0  # more than anybody has
WATCHING = [(0, 9.0), (3, 11.0), (6, 12.2), (7, 13.8), (2, 10.0), (4, 14.4)]  # who, and where they stand


class Rung:
    def __init__(self, who, name, lungs, nerve, kicks, hello, beaten, won):
        self.who, self.name = who, name  # a kid's number or a grown-up's name
        self.lungs = lungs  # seconds
        self.nerve = nerve  # how likely they are not to cough with the principal standing there
        self.kicks = kicks  # how likely they are to kick your wall, each time they think of it
        self.hello, self.beaten, self.won = hello, beaten, won

    @property
    def title(self):
        return self.name[0].upper() + self.name[1:]


LADDER = [
    Rung(4, "Kyle", 7.5, 0.25, 0.15, "I'm Kyle. I've never lost. I've never played.", "Oh my god, I can see my own blood.", "Wait, I won? I won! Mom!"),
    Rung(7, "the one from Chick-fil-A", 11.0, 0.5, 0.35, "It's my pleasure to destroy you.", "That was not my pleasure.", "My pleasure. Again."),
    Rung(6, "the tuba player", 15.0, 0.65, 0.4, "I can hold a low F for a minute, bro.", "I've got to go lie down in the tuba.", "It's all in the diaphragm."),
    Rung("tvi", "your TVI", 19.0, 0.85, 0.6, "Oh it's you honorable. I been doing this since nineteen eighty seven.", "Well. I'm putting that in your I E P.", "That's called experience baby. Drink some water."),
]


def rung(life):
    """Who you have to beat next."""
    return LADDER[min(life.chicken, len(LADDER) - 1)]


BET = 100  # points on lung for lung


def challenge(school, kid):
    """What will you put up?"""
    foe, day = rung(school.life), school.day

    def go(kind, amount=0):
        def fn():
            school.app.stack.pop()  # the menu
            start(school, kid, kind, amount)

        return fn

    bets = []
    if day.cash >= BET:
        bets.append((f"Bet {BET} points", go("cash", BET)))
    if day.score > BET:
        bets.append((f"Bet everything on you, {day.score} points", go("cash", day.score)))
    mine = next((v for v in (school.current(), "yart", "geekbar") if v in ("yart", "geekbar") and day.works(v)), None)
    if mine:
        bets.append((f"Bet your {dict(school.engine.vapes())[mine]}, for double points", go(mine)))
    school.speak(foe.who, foe.hello, kid.x, name=foe.title)
    school.choose(f"{foe.title} wants to go lung for lung.", *bets, ("Just for pride", go("pride")), ("Never mind", lambda: "You walk away. Somebody makes a chicken noise."))


def start(school, kid, kind="pride", amount=0):
    school.busy_hands()
    school.app.push(Chicken(school, kid, kind, amount), sound=False)


class Chicken:
    def __init__(self, school, kid, kind, amount):
        self.school, self.kid, self.kind, self.amount = school, kid, kind, amount
        self.rng = school.rng
        self.foe = rung(school.life)
        self.lungs = self.foe.lungs * self.rng.uniform(0.9, 1.12)
        self.state = "ready"  # then "going", "shoes", "silent" and "again"
        self.wait = 0.0  # seconds left in this state
        self.t = 0.0  # seconds you've both been at it
        self.tickle = None  # seconds left to swallow
        self.next = TICKLES  # seconds until the next one
        self.clumsy = 0.0  # seconds before you can swallow again, if there was nothing to swallow
        self.kicks = KICKS
        self.kick_back = self.rng.uniform(3.0, 5.0)
        self.cheer = 1.0
        self.shoes_at = self.rng.uniform(5.0, 12.0) if self.rng.random() < 0.6 else None
        self.cracks = None  # seconds until they cough in front of the principal
        self.sound = self.playing = None  # their pull: the sound to come, and its id once it's going
        self.period = school.day.now
        self.over = False

    def enter(self, app):
        self.app, self.engine = app, self.school.engine
        s = self.school
        s.fighting = True
        s.vape, s.pulled = "", 0.0  # nothing in here is an ordinary hit
        self.takes = [s.reader.ahead(app.puff, "yart", LONGEST, self.rng.randrange(1 << 32)) for _ in range(2)] if app.puff else []
        app.say(
            "They pass you a brand new yart. Hold Backspace to start, and don't let go. When you hear your throat catch, tap Control to swallow. "
            "Space kicks their wall. If the shoes come, let go, and keep swallowing. Escape backs out."
        )

    def resume(self, app):
        pass

    def leave(self, app):
        self.stop_theirs()
        self.engine.vape_limits()
        self.engine.vape_release()
        self.school.fighting = False

    # ----------------------------------------------------------------- your side of it

    def key(self, app, key):
        n = key.name
        if key.repeat or self.over:
            return
        if n == "escape":
            self.lose("You back out. Everybody saw.", cough=False)
        elif n == "backspace" and self.state in ("ready", "again"):
            self.engine.vape_limits(LONGEST)
            self.engine.vape_press("yart")
            self.state = "going"
            if self.takes:
                self.sound, self.playing = self.takes.pop(0), None
        elif n in ("left ctrl", "right ctrl"):
            self.swallow()
        elif n == "space" and self.state == "going":
            self.kick()

    def key_up(self, app, key):
        if key.name != "backspace" or self.over:
            return
        if self.state == "going":
            self.lose("You let go first.", cough=False)
        elif self.state == "shoes":
            self.engine.vape_release()  # and it stays in

    def swallow(self):
        if self.clumsy > 0:
            return
        if self.tickle is None:
            self.clumsy = 0.5
            return
        self.tickle = None
        self.engine.fx("gulp", **self.school.heard(self.school.x, 0.0, 0.5))
        self.next = max(1.0, 2.7 - 0.09 * self.t) * self.rng.uniform(0.8, 1.25)

    def kick(self):
        if self.kicks <= 0:
            self.app.say("Your foot hurts.")
            return
        self.kicks -= 1
        self.bang()
        self.lungs -= self.rng.uniform(0.3, 1.3)
        if self.shoes_at is not None:
            self.shoes_at -= 1.0  # that carries

    def bang(self):
        middle = (self.school.x + self.kid.x) / 2
        self.engine.tap("locker", 1.0, **self.school.heard(middle, 0.0, 0.45))
        self.engine.thud(0.5, **self.school.heard(middle, 0.0, 0.4))

    # ----------------------------------------------------------------- time

    def update(self, app, dt):
        s = self.school
        s.world(dt)
        if self.over:
            return
        if self not in app.stack:  # the day ended under you
            self.over = True
            self.leave(app)
            return
        if app.stack[-1] is not self:
            return
        if s.day.now != self.period:
            self.finish("The bell. Nobody won, and everybody keeps their own.")
            return
        if self.sound and self.playing is None and self.sound.done():
            self.playing = self.engine.play_made(self.sound.result(), **s.heard(self.kid.x, 0.0, 0.9))
        self.clumsy = max(0.0, self.clumsy - dt)
        if self.state in ("going", "shoes", "silent") and self.itch(dt):
            return
        self.wait -= dt
        getattr(self, "do_" + self.state)(dt)

    def stop_theirs(self):
        if self.playing is not None:
            self.engine.stop(self.playing)
        self.sound = self.playing = None

    def itch(self, dt):
        """Your throat. Returns True if that was the end of you."""
        if self.tickle is not None:
            self.tickle -= dt
            if self.tickle <= 0:
                self.lose("You cough first.")
                return True
            return False
        self.next -= dt
        if self.next <= 0:
            self.tickle = max(0.6, 1.1 - 0.025 * self.t)
            self.engine.cough(0.15, True, **self.school.heard(self.school.x, 0.0, 0.7))
        return False

    def do_ready(self, dt):
        pass

    def do_going(self, dt):
        s, r = self.school, self.rng
        self.t += dt
        self.lungs -= dt
        self.app.toke("yart", 0.3 * dt)
        if self.lungs <= 0:
            self.win(f"{self.foe.title} coughs first.")
            return
        self.cheer -= dt
        if self.cheer <= 0:
            self.cheer = r.uniform(2.6, 3.8)
            s.outcry(talk.CHICKEN_CROWD, self.crowd(), 2 + int(self.t / 5), min(0.36, 0.22 + 0.01 * self.t))
        self.kick_back -= dt
        if self.kick_back <= 0:
            self.kick_back = r.uniform(3.0, 5.0)
            if r.random() < self.foe.kicks and self.next > 0.5:
                self.bang()
                self.next = 0.35  # it went down the wrong way
        if self.shoes_at is not None and self.t >= self.shoes_at and s.day.goose <= 0:
            self.hear_shoes()

    def hear_shoes(self):
        s = self.school
        self.shoes_at = None
        self.state, self.wait = "shoes", SHOES
        self.stop_theirs()
        self.engine.vape_limits(LONGEST, LONGEST)
        s.voices.clear()
        s.qso.clear()
        s.coming = []  # nobody finishes what they were going to say
        self.app.say("Shoes. Let go.")
        for k in range(4):
            s.soon(0.6 * k, lambda k=k: self.engine.step("tile", "dress", 0.6, **s.heard(-3.0 + k, 0.0, 0.4 + 0.1 * k)))

    def do_shoes(self, dt):
        if self.wait > 0:
            return
        s = self.school
        self.engine.door(**s.heard(1.0, 0.0, 0.9))
        if self.engine.vape_phase() == "pulling":
            self.lose("The principal walks in on you, bubbling.", cough=False, seen=True)
            return
        self.state, self.wait = "silent", STANDS
        self.cracks = self.rng.uniform(1.0, STANDS - 0.6) if self.rng.random() > self.foe.nerve else None
        s.soon(0.8, lambda: s.talk("principal", s.fresh(talk.CHICKEN_PRINCIPAL), 2.5, 0.0))

    def do_silent(self, dt):
        s = self.school
        if self.cracks is not None:
            self.cracks -= dt
            if self.cracks <= 0:
                s.soon(1.2, lambda: s.talk("principal", s.fresh(talk.STALL_OUT), 2.5, 0.0))
                self.win(f"{self.foe.title} coughs, right in front of the principal.", quiet=True)
                return
        if self.wait <= 0:
            self.engine.door(**s.heard(1.0, 0.0, 0.8))
            self.engine.vape_limits(LONGEST)  # you can breathe out now
            self.state, self.wait, self.tickle, self.next = "again", AGAIN, None, 2.0
            self.app.say("Gone. Go! Hold Backspace!")

    def do_again(self, dt):
        if self.wait <= 0:
            self.lose("They got going again before you did.", cough=False)

    def crowd(self):
        return [(who, x, 0.0) for who, x in WATCHING if who != self.foe.who]

    # ----------------------------------------------------------------- the end

    def win(self, how, quiet=False):
        s, day, foe = self.school, self.school.day, self.foe
        s.stalls.cough(self.kid)
        level = LADDER.index(foe)
        points = 100 * (level + 1) * (2 if self.kind in ("yart", "geekbar") else 1)
        if self.kind == "cash":
            points += self.amount
        day.score += points
        prize = f"{points} points"
        first = s.life.chicken == level
        s.life.chicken = max(s.life.chicken, level + 1)
        self.kid.champ, self.kid.wait = False, 12.0
        up = ""
        if first:
            up = " You're the lung champion of the whole school." if level + 1 == len(LADDER) else f" Next lunch, it's {LADDER[level + 1].name}."
        if quiet:
            s.principal.calm = max(s.principal.calm, 10.0)
        else:
            s.outcry(talk.CHICKEN_WIN, self.crowd(), 5, 0.32, 0.6)
        s.soon(3.0, lambda: s.speak(foe.who, foe.beaten, self.kid.x, name=foe.title))
        self.finish(f"{how} You win. {prize}.{up}")
        story.event(s, "lung", won=True)

    def lose(self, how, cough=True, seen=False):
        s, day, foe = self.school, self.school.day, self.foe
        story.event(s, "lung", won=False)
        caught = (seen or cough and self.state == "silent") and not self.app.ghost
        if self.state != "ready":
            if self.kind == "cash":
                how += f" It cost you {min(self.amount, day.cash)} points."
                day.cash = max(0, day.cash - self.amount)
            elif self.kind != "pride":
                day.gone.add(self.kind)
                how += f" You hand your {dict(self.engine.vapes())[self.kind]} under the wall."
        if cough:
            self.engine.cough(1.0, False, gain=COUGH)
        if caught:
            self.finish("")
            s.stalls.loan, s.vape = self.kid, "yart"
            s.busted(2.0)
            s.app.say(how, interrupt=False)
            return
        if self.state != "ready":
            s.outcry(talk.CHICKEN_LOSE, self.crowd(), 4, 0.32, 0.8)
            s.soon(3.0, lambda: s.speak(foe.who, foe.won, self.kid.x, name=foe.title))
        self.finish(how)

    def finish(self, news):
        self.over = True
        self.school.news = news
        self.app.pop(sound=False)
