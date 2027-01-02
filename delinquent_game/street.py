"""The walk home. There are no teachers out here, but everything you're carrying can be taken
until you're through your own front door.

Home is all the way left. You cross two roads by listening for a gap, and you meet whoever is
out. On the first day your TVI is waiting by her car with a jar of paprika.
"""

import random

from . import buffers, rep, talk, tracking, world
from .fight import Fight, Foe
from .life import JAR
from .play import metres
from .scene import Scene
from .science import Reader, pick

ROADS = [(82.0, 89.0), (40.0, 48.0)]  # from, to: the first you come to, then the second
SPOTS = [98.0, 74.0, 64.0, 55.0, 30.0, 19.0]  # where people hang about
DOG = 34.0
HER_CAR = 108.0
HIT = 0.55  # seconds either side of a car passing that it can hit you
TRUST = 4  # how well the crackhead has to know you before you hear about the coffee can
NAMES = {
    "cart": "the crackhead with the shopping cart",
    "seller": "somebody selling something",
    "wise": "somebody leaning on a fence",
    "robber": "somebody in your way",
}

KEYS = [
    "Home is all the way left. Left and Right walk. Hold Shift to run",
    "At a road you stop at the curb. Listen for a car to go by, then cross in the gap. Running is quicker",
    "What you're carrying isn't yours until you're home",
    "Enter talks to somebody. You never have to",
    "Somebody in your way might want what's in your pockets. Run past, pay, or fight",
    "Paprika comes in a glass jar. It clinks if you run, and a punch can break it",
    "Hold Backspace to pull, let go to breathe out. V changes vape. Nobody out here cares",
    "P is your phone",
    "L says what's around you. O says what you're carrying. R repeats what was last said to you",
    "Y tells the day, the date and the time",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    tracking.HELP,
    "Escape pauses",
]


class Stranger:
    def __init__(self, kind, x, rng):
        self.kind, self.x = kind, x
        self.met = False
        self.noise = rng.uniform(0.5, 1.5)
        self.speak = rng.uniform(0.5, 2.0)


class Road:
    def __init__(self, left, right, rng, day):
        self.left, self.right = left, right
        self.middle = (left + right) / 2
        self.gap = max(5.5, 8.5 - 0.3 * day)
        self.next = rng.uniform(0.5, 3.0)  # seconds until the next car can be heard
        self.passing = []  # seconds until each car is in front of you
        self.stopped = False  # whether you've been told about the curb


class Robber(Foe):
    def say(self, words, x):
        self.scene.talk("robber", self.rng.choice(words), x, self.scene.height, 0.8)

    def struck(self):
        if self.rng.random() < 0.3:
            self.scene.break_jar()

    def won(self):
        day = self.scene.day
        cash = 10 * self.rng.randrange(10, 31) + 200
        day.score += cash
        day.fights += 1
        rep.gain(self.scene, rep.FIGHT)
        return f"They run for it, and drop everything. {cash} points."

    def lost(self):
        return self.scene.robbed(1.0)


class Street(Scene):
    keys = KEYS
    risk_here = 0.5
    outdoors_tone = "street"
    level_name = "street"
    road_spans = ROADS
    dog_at = DOG

    def __init__(self, life, day, first="", rng=random, reader=Reader):
        super().__init__(world.load(self.level_name), day, rng, reader)
        self.day.out_of_school()  # the clock runs by itself from the last bell
        self.life = life
        self.room = "street"
        self.first = first
        self.facing = -1
        self.roads = [Road(*r, rng, day.n) for r in self.road_spans]
        self.side = 1  # which curb you stepped off: +1 is the right one
        self.dog = 1.0
        self.kindness = set()  # what you've done for the crackhead today
        self.her = 1.5 if not life.met_jar else None  # seconds until she calls you again
        kinds = ["cart", "seller", "wise"] + ["robber"] * min(3, day.n)
        count = min(len(SPOTS), 2 + min(2, day.n // 2))
        spots = sorted(rng.sample(SPOTS, count), reverse=True)
        self.people = []
        for x in spots:
            kind = pick(rng, kinds)
            kinds = [k for k in kinds if k != kind] or ["wise"]
            self.people.append(Stranger(kind, x, rng))

    def enter(self, app):
        self.begin(app)
        self.settle()
        app.say(f"{self.first} The walk home. {self.status()} F1 for the keys.".strip())

    def clear_menus(self):
        """Whatever is open over this, shut properly."""
        while self.app.stack[-1] is not self:
            top = self.app.stack.pop()
            leave = getattr(top, "leave", None)
            if leave:
                leave(self.app)
        self.fighting = False

    def status(self):
        carrying = f"{self.day.score} points" + (" and a jar of paprika" if self.day.jar else "")
        return f"You're carrying {carrying}. Home is {metres(self.x - 1.0)} left."

    def pause(self):
        self.pause_menu()

    @property
    def tone(self):
        return self.outdoors_tone if self.room == "street" else self.room

    # ----------------------------------------------------------------- time

    def world(self, dt):
        self.tick(dt)
        self.sing()
        self.traffic(dt)
        if self.fighting or self.done:
            return
        self.dogs(dt)
        self.waiting(dt)
        for p in self.people:
            self.stranger(p, dt)

    def traffic(self, dt):
        for r in self.roads:
            r.next -= dt
            if r.next <= 0:
                lead = self.engine.car_pass()
                r.passing.append(lead)
                r.next = r.gap * self.rng.uniform(0.75, 1.35)
                if abs(self.x - r.middle) < 45:
                    self.engine.fx("car", **self.heard(r.middle, 0.0, 0.9))
            before, r.passing = r.passing, [t - dt for t in r.passing if t - dt > -HIT]
            inside = r.left < self.x < r.right
            if inside and any(t > 1.3 >= t - dt for t in before):
                self.engine.fx("horn", **self.heard(r.middle, 0.0, 0.9))
            if inside and any(abs(t) <= HIT for t in r.passing):
                self.clipped(r)

    def clipped(self, r):
        r.passing = [t for t in r.passing if t > HIT]
        self.engine.fx("horn", **self.heard(r.middle, 0.0, 1.0))
        self.engine.thud(0.8, **self.heard(self.x, 0.0, 1.0))
        self.held -= {"left", "right"}
        self.x = r.right + 0.6 if self.side != -1 else r.left - 0.6
        self.stand()
        self.day.lose(50)
        broke = self.break_jar() if self.rng.random() < 0.4 else ""
        self.app.tell(f"A car throws you back to the curb. You lose 50 points. {broke}".strip())

    def dogs(self, dt):
        self.dog -= dt
        away = abs(self.x - self.dog_at)
        if self.dog <= 0 and away < 9:
            loud = self.effort() == 1.0 and bool(self.held & {"left", "right"})
            self.dog = self.rng.uniform(0.6, 1.4) if loud or away < 3 else self.rng.uniform(1.8, 4.0)
            self.engine.fx("bark", **self.heard(self.dog_at, 0.0, 0.8))
            if away < 4:
                self.engine.fx("fence", **self.heard(self.dog_at, 0.0, 0.6))

    def waiting(self, dt):
        """Your TVI, by her car, with something for you."""
        if self.her is None:
            return
        self.her -= dt
        if self.her <= 0:
            self.her = self.rng.uniform(6.0, 8.0)
            self.engine.fx("horn", **self.heard(HER_CAR, 0.0, 0.35))
            self.talk("tvi", pick(self.rng, talk.OVER_HERE), HER_CAR, 0.0, 0.8)

    # ----------------------------------------------------------------- people

    def stranger(self, p, dt):
        away = abs(p.x - self.x)
        if away > 15:
            return
        p.noise -= dt
        if p.noise <= 0:
            if p.kind == "cart":
                p.noise = self.rng.uniform(1.2, 2.6)
                self.engine.fx("cart", **self.heard(p.x + self.rng.uniform(-0.8, 0.8), 0.0, 0.6))
            else:
                p.noise = self.rng.uniform(0.7, 2.2)
                self.engine.step("concrete", "boots", 0.3, **self.heard(p.x + self.rng.uniform(-0.5, 0.5), 0.0, 0.7))
        p.speak -= dt
        if p.speak <= 0 and not p.met and self.app.stack[-1] is self:
            p.speak = self.rng.uniform(6.0, 10.0)
            self.talk(p.kind, pick(self.rng, talk.STREET[p.kind]), p.x, 0.0, 0.8)
        if p.kind == "robber" and not p.met and away < 1.4 and self.app.stack[-1] is self:
            if self.effort() == 1.0 and self.held & {"left", "right"} and self.rng.random() < 0.6:
                p.met = True
                self.app.say("You're past them before they get a hand on you.")
            else:
                self.meet(p)

    def person(self):
        if self.her is not None and abs(self.x - HER_CAR) <= 1.5:
            return "her"
        return next((p for p in self.people if not p.met and abs(p.x - self.x) <= 1.5), None)

    def others(self):
        return [(NAMES[p.kind], p.x) for p in self.people if not p.met and abs(p.x - self.x) < 15] + self.landmarks()

    def landmarks(self):
        """Not people: T tracks them, J doesn't (the user, 2026-12-29: J tracked the road). The roads
        count from school, the way you walk home."""
        found = [("your TVI's car", HER_CAR)] if self.her is not None else []
        roads = sorted(self.roads, key=lambda r: -r.right)
        for n, r in enumerate(roads):
            name = "the road" if len(roads) == 1 else f"the {('first', 'second', 'third')[min(n, 2)]} road"
            found.append((name, r.right if self.x >= r.right else r.left))
        return found

    def meet(self, p):
        self.held.clear()
        self.engine.vape_release()
        p.met = True
        getattr(self, "meet_" + p.kind)(p)

    def meet_robber(self, p):
        half = (self.day.score + 1) // 2

        def run():
            if self.rng.random() < 0.55:
                return "You take off, and they give up after half a block."
            self.fight()
            return None

        def fight():
            self.fight()

        self.choose(
            "They grab your backpack. Run your pockets.",
            ("Swing on them", fight),
            (f"Give them half, {half} points", lambda: self.robbed(0.5)),
            ("Run for it", run),
        )

    def fight(self):
        self.app.stack.pop()  # the menu
        self.app.push(Fight(self, Robber(self)), sound=False)

    def robbed(self, share):
        """They take this much of the points on you, never what's at home. The hidden pocket keeps half of that."""
        if self.life.has("pocket"):
            share /= 2
        lost = round(self.day.score * share)
        self.day.score -= lost
        from . import story

        story.event(self, "robbed")
        return f"They get {lost} points, and they're gone." if lost else "They look in your pockets and find nothing. They look a little sad for you."

    def meet_seller(self, p):
        def buy():
            if self.day.cash < 50:
                return "You don't have 50 points. They let you keep it, as a favor."
            self.day.cash -= 50
            self.day.score += 60
            from . import story

            story.event(self, "cane")
            self.talk("seller", "Pleasure doing business. No refunds.", p.x, 0.0)
            return "You buy your own cane, for 50 points. 60 points back, for the story."

        def mine():
            self.day.score += 30
            self.talk("seller", "Huh. It does have your name on it. My bad.", p.x, 0.0)
            return "They hand you back your cane. 30 points."

        self.talk("seller", "I got a cane here. Barely used. Fifty points.", p.x, 0.0)
        self.choose("They're selling you a cane. It's yours.", ("That's my cane", mine), ("Buy it, 50 points", buy))

    def meet_wise(self, p):
        self.day.score += 25
        road = next((r for r in self.roads if r.right < self.x), None)
        ways = f"The road is {metres(self.x - road.right)} from here." if road else "No more roads. You're good."
        self.talk("wise", f"Your door is {metres(self.x - 1.0)}, straight ahead. {ways} {pick(self.rng, talk.WISDOM)}", p.x, 0.0)
        self.app.say("25 points, for listening.", interrupt=False)

    def meet_cart(self, p):
        def share():
            vape = next((v for v in ("geekbar", "yart") if self.day.works(v)), None)
            if not vape:
                return "You've got nothing left to share. They pat you on the shoulder."
            self.day.left[vape] = max(0.0, self.day.left[vape] - 15.0)
            self.befriend("shared")
            if self.rng.random() < 0.8:
                cash = 10 * self.rng.randrange(8, 26)
                self.day.score += cash
                self.talk("cart", "You're a good kid. Take this. I found it in a couch.", p.x, 0.0)
                return f"They give you {cash} points out of the cart."
            self.talk("cart", "That is mango. I have been to the moon. Thank you.", p.x, 0.0)
            return "They give you a single roller skate. You leave it."

        def give():
            if self.day.cash < 50:
                return "You don't have 50 points. They offer you some of theirs."
            self.day.cash -= 50
            self.day.score += 20
            self.talk("cart", pick(self.rng, talk.THANKS), p.x, 0.0)
            self.befriend("gave")
            return "You give them 50 points. 20 back, for being nice."

        def chat():
            from .phone import FaceToFace

            self.app.push(FaceToFace(self, p.x, lambda: self.befriend("talked")), sound=False)

        self.choose(
            "It's the crackhead. They want a hit of whatever you've got.",
            ("Talk", chat),
            ("Share a hit", share),
            ("Give them 50 points", give),
            *self.cart_extras(p),
            ("Keep walking", lambda: "You keep walking."),
        )

    def cart_extras(self, p):
        """Anything else the crackhead has for you."""
        return []

    def befriend(self, how):
        """Each kind of being decent counts once a trip."""
        if how in self.kindness:
            return
        self.kindness.add(how)
        self.life.trust += 1
        if self.life.trust == TRUST:
            self.soon(4.0, lambda: self.talk("cart", talk.TIP, self.x, 0.0, 0.8))

    def meet_her(self):
        self.her = None
        self.held.clear()
        self.day.jar = JAR
        self.life.met_jar = True
        self.engine.tap("glass", 0.5, **self.heard(HER_CAR, 0.0, 0.8))
        self.talk("tvi", "This paprika. It say so in braille so it's paprika. Tactile learning materials. Get it home in one piece baby.", HER_CAR, 0.0, 0.8)
        self.app.say(f"She passes you a glass jar labeled paprika. It isn't paprika. It's enough for {JAR} at home.")

    def break_jar(self):
        if not self.day.jar or self.life.has("case"):
            return ""
        self.day.jar = 0
        self.engine.crash(**self.heard(self.x, self.height, 0.7))
        self.app.say("The jar breaks. There goes the paprika.", interrupt=False)
        return "The jar is gone."

    # ----------------------------------------------------------------- walking

    def step(self, way):
        before = self.x
        super().step(way)
        for r in self.roads:
            inside = r.left < self.x < r.right
            if inside and not r.left < before < r.right:
                curb = r.right if way < 0 else r.left
                if not r.stopped:
                    # The first time, you stop at the curb whatever you were doing.
                    r.stopped = True
                    self.x = curb - way * 0.4
                    self.stand()
                    self.held -= {"left", "right"}
                    self.app.say("Curb. Listen for a car to go by, then cross.")
                    return
                self.side = -way
            elif not inside and r.left < before < r.right:
                r.stopped = False
                self.app.say("Across." if way == -self.side else "Back on the curb.")
        if self.x != before and self.day.jar and self.effort() == 1.0:
            self.engine.tap("glass", 0.15, **self.heard(self.x, 0.0, 0.3))
        self.notice()

    def notice(self):
        who = self.person()
        at = who or self.level.place_at(self.x, self.height)
        if at and at is not self.near:
            name = "your TVI" if who == "her" else NAMES[who.kind] if who else at.name
            self.app.say(f"{name[0].upper()}{name[1:]}.")
        self.near = at

    def use(self):
        who = self.person()
        place = self.level.place_at(self.x, self.height)
        if who == "her":
            self.meet_her()
        elif who:
            self.meet(who)
        elif place:
            getattr(self, "use_" + place.to)()
        else:
            self.app.say("Nothing here.")

    def use_home(self):
        self.go_in()

    def go_in(self):
        from .house import House

        self.engine.door(**self.at(self.x, self.height))
        self.done = True
        self.let_go_of_keys()
        first = self.life.bring_home(self.day)
        self.app.replace(House(self.life, self.day, first, self.rng, self.make_reader))
