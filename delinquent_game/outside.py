"""Outside at night. Nobody tells you what to do: take a car, get something from the store, find
out what's in the dumpster, or go and talk to the crackhead.

Do something stupid and the police come. Lose them, hide, or get home. What you're carrying is
only yours once you're through your own front door.
"""

from . import buffers, story, talk, tracking
from .drive import Drive
from .play import snap
from .science import pick
from .street import TRUST, Stranger, Street

SPOTS = [14.0, 40.0, 66.0, 82.0, 100.0]  # where people hang about
CORNER = 46.0  # where the crackhead is
END = 109.0
ROUNDS, ROUNDS_COST = 6, 200  # points
GEEK_BAR, SNACK = 300, 30  # points
STRIDE, STEP = 0.44, 1.0  # seconds and metres of a policeman's step, two points of the grid: slower than you can run
LOST = 22.0  # metres at which they can't see you
GIVE_UP = 5.0  # seconds of that before they stop
AIM = 9.0  # metres

KEYS = [
    "Left and Right walk. Hold Shift to run. Home is all the way left",
    "At a road you stop at the curb. Listen for a car to go by, then cross in the gap",
    "Enter talks to somebody, or uses what you're at: a parked car, the store, the dumpster",
    "The bus stop, before the first road, goes to the strip, for your friends and Chick-fil-A, and to Guitar Center",
    "The crackhead by the road will talk to you. Be good to them. They hear things",
    "A siren means the police are coming. Run until they lose you, hide in the dumpster, or get home",
    "If you ever find a gun, G fires it the way you're facing. Everybody hears it. In a fight, W puts it in your hand and Control fires it. It never goes to school",
    "Hold Backspace to pull, let go to breathe out. V changes vape. Nobody out here cares",
    "What you're carrying isn't yours until you're home",
    "P is your phone",
    "L says what's around you. O says what you're carrying. R repeats what was last said to you",
    "Y tells the day, the date and the time",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    tracking.HELP,
    "Escape pauses",
]


class Cop:
    def __init__(self, x):
        self.x = x
        self.wait = 0.5


class Chased:
    """The police, for any street they might turn up on. `arrested` is what happens then."""

    far_end = END  # as far as they'll look

    def not_hunted(self):
        self.wanted = 0
        self.called = None  # seconds until the police get here
        self.cop = None
        self.lost = 0.0  # seconds since they last saw you
        self.siren = 0.0
        self.hidden = False

    def crime(self, how_bad, seconds=5.0):
        """Somebody saw that."""
        self.wanted = min(3, self.wanted + how_bad)
        self.lost = 0.0
        if self.cop is None and self.called is None:
            self.called = seconds
            story.event(self, "police")

    def forget(self):
        """The police aren't after you on foot any more."""
        self.wanted, self.cop, self.called, self.lost = 0, None, None, 0.0

    def police(self, dt):
        if not self.wanted:
            return
        self.siren -= dt
        if self.siren <= 0:
            self.siren = 4.5
            self.engine.fx("siren", **self.heard(self.cop.x if self.cop else self.x + 45.0, 0.0, 0.3 if self.cop else 0.5))
        if self.cop is None:
            self.called -= dt
            if self.called <= 0:
                self.arrive()
            return
        c = self.cop
        c.wait -= dt
        if c.wait <= 0:
            c.wait = STRIDE - 0.01 * self.wanted
            way = 1 if self.x > c.x else -1
            if self.hidden:
                way = 1 if c.x < self.far_end - 1.0 else 0  # looking further up the street
            c.x = snap(c.x + way * STEP)
            self.engine.step("concrete", "boots", 0.9, **self.heard(c.x, 0.0, 0.8))
        away = abs(c.x - self.x)
        if away < 1.2 and not self.hidden:
            self.arrested()
            return
        self.lost = self.lost + dt if self.hidden or away > LOST else 0.0
        if self.lost >= GIVE_UP:
            self.give_up()

    def give_up(self):
        self.forget()
        self.day.score += 75
        self.app.say("The police give up on you. 75 points.", interrupt=False)

    def arrive(self):
        """From the right if there's room, so there's a way home."""
        self.called = None
        self.cop = Cop(self.x + 16.0 if self.x + 16.0 < self.far_end else self.x - 16.0)
        self.talk("cop", pick(self.rng, talk.STOP), self.cop.x, 0.0, 0.9)
        self.app.say(f"Police, on your {'right' if self.cop.x > self.x else 'left'}. Run.", interrupt=False)

class Outside(Chased, Street):
    keys = KEYS
    level_name = "town"
    road_spans = [(70.0, 78.0), (20.0, 28.0)]
    dog_at = 12.0

    def __init__(self, house, rng, reader):
        super().__init__(house.life, house.day, "", rng, reader)
        self.house = house
        self.facing = 1
        self.her = None  # she's gone home
        self.not_hunted()
        self.taken = set()  # where the cars you've taken were
        kinds = ["robber", "wise", "seller", "robber"]
        spots = rng.sample(SPOTS, 2 + min(2, self.day.n // 3))
        self.people = [Stranger(kind, x, rng) for kind, x in zip(kinds, spots)]
        self.people.append(Stranger("cart", CORNER, rng))

    @property
    def outdoors_tone(self):
        return "street" if self.life.weekend else "night"

    def enter(self, app):
        self.begin(app)
        self.settle()
        gun = " The gun's in your jacket. G fires it." if self.life.gun else ""
        app.say(f"Outside, {f'on a {self.life.weekday}' if self.life.weekend else 'at night'}. {self.day.score} points on you. M says what you have in all.{gun} Your door is on the left. F1 for the keys.")
        story.begin_day(self)

    def status(self):
        parts = [super().status()]
        if self.life.gun:
            parts.append(f"The gun has {self.life.rounds} left in it.")
        if self.wanted:
            parts.append("The police are after you." if self.cop else "The police are on their way.")
        return " ".join(parts)

    # ----------------------------------------------------------------- coming home

    def go_in(self, news=""):
        self.engine.door(**self.heard(1.0, 0.0, 0.9))
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        got = f"You're home. {self.day.score} points, safe."
        self.house.bank()
        self.life.save()
        self.house.x, self.house.near = 1.0, None
        self.day.back = True
        self.house.news = f"{news} {got}".strip()
        self.app.pop(sound=False)

    def quit_level(self, app):
        """Stopping here is the same as going home first."""
        self.clear_menus()
        app.sober_up()
        self.done = True
        self.house.bank()
        self.house.put_away()
        self.life.save()
        app.stack.pop()
        self.leave(app)
        app.pop()  # and the house

    # ----------------------------------------------------------------- getting caught

    def world(self, dt):
        super().world(dt)
        self.dinner_time(dt)
        if not self.fighting and not self.done:
            self.police(dt)
            story.update(self, dt)

    def arrested(self):
        life, day = self.life, self.day
        lost, day.score = day.score, 0  # what's on you, not what's at home
        day.left["blunt"] = 0.0
        day.lose(100)
        gun = " They keep the gun." if life.gun else ""
        if life.gun:
            life.gun, life.rounds, life.trust = False, 0, TRUST - 2
        self.go_in(f"{talk.BUSTED} You lose the {lost} points on you.{gun} Your mom drives you home and doesn't say one word.")

    # ----------------------------------------------------------------- the gun

    def key(self, app, key):
        if key.name == "g":
            if not key.repeat and not self.done:
                self.fire()
        else:
            super().key(app, key)

    def fire(self):
        life = self.life
        if not life.gun:
            self.app.say("You don't have a gun.")
            return
        if life.rounds <= 0:
            self.app.sounds.play("dat/stpempty", **self.heard(self.x, 0.0, 0.8))  # sounds.dat's pistol
            self.app.say("Empty.")
            return
        life.rounds -= 1
        self.engine.fx("shot", **self.heard(self.x + self.facing * 0.5, 0.0, 1.0))  # the made pistol (engine gun.rs): stp isn't one
        self.dog = 0.4
        said = f"{life.rounds} left."
        ahead = [p for p in self.people if p.kind == "robber" and not p.met and 0 <= (p.x - self.x) * self.facing <= AIM]
        if self.cop and 0 <= (self.cop.x - self.x) * self.facing <= 2 * AIM:
            self.cop.x = max(1.0, min(END, self.cop.x + self.facing * 12.0))
            said += " The police take cover, and call for more police."
        elif ahead:
            said += " " + self.scare(min(ahead, key=lambda p: abs(p.x - self.x)))
        for p in self.people:
            if p.kind != "cart" and abs(p.x - self.x) < 25:
                p.met = True  # everybody else goes inside
        self.hidden = False
        self.crime(1, 7.0)
        self.app.say(said)

    def scare(self, p):
        """They thought you were the easy one."""
        p.met = True
        cash = 10 * self.rng.randrange(10, 31) + 100
        self.day.score += cash
        self.day.score += 100
        self.talk("robber", "Okay! Okay! I'm leaving! How were you even going to aim that?", p.x, 0.0, 0.8)
        return f"They drop what they had and run. {cash} points."

    def meet_robber(self, p):
        if not self.life.gun:
            super().meet_robber(p)
            return
        self.choose(
            "They grab your jacket. Run your pockets.",
            ("Show them the gun", lambda: self.scare(p)),
            ("Swing on them", self.fight),
            (f"Give them half, {(self.day.score + 1) // 2} points", lambda: self.robbed(0.5)),
        )

    # ----------------------------------------------------------------- people

    def meet(self, p):
        super().meet(p)
        if p.kind == "cart":
            p.met = False  # they're always here

    def cart_extras(self, p):
        if not self.life.gun:
            if self.life.trust < TRUST:
                return []
            return [("Ask about the coffee can", lambda: self.talk("cart", talk.TIP, p.x, 0.0))]

        def rounds():
            if self.day.cash < ROUNDS_COST:
                return f"It's {ROUNDS_COST} points, and you have {self.day.cash}."
            self.day.cash -= ROUNDS_COST
            self.life.rounds += ROUNDS
            self.talk("cart", "I found these in the cart. I don't know whose cart it was. Be careful, captain.", p.x, 0.0)
            return f"{self.life.rounds} rounds."

        return [(f"Buy {ROUNDS} rounds, {ROUNDS_COST} points", rounds)]

    # ----------------------------------------------------------------- places

    def step(self, way):
        if self.hidden:
            self.hidden = False
            self.app.say("You climb out.")
        super().step(way)

    def use_dumpster(self):
        life = self.life
        self.engine.tap("locker", 0.7, **self.heard(self.x, 0.0, 0.7))
        if self.wanted:
            if self.cop and abs(self.cop.x - self.x) < 5:
                self.app.say("They'd see you get in.")
            else:
                self.hidden = True
                self.app.say("You get in and pull the lid down. Stay still.")
        elif life.trust >= TRUST and not life.gun:
            life.gun, life.rounds = True, ROUNDS
            self.day.score += 200
            self.app.say(f"A coffee can. There's a gun in it, with {ROUNDS} rounds. G fires it. 200 points.")
        elif not self.house.searched:
            self.house.searched = True
            found = 10 * self.rng.randrange(1, 9)
            self.day.score += found
            self.app.say(f"A lamp, half a sandwich, and {found} points. You leave the sandwich.")
        else:
            self.app.say("A lamp, and half a sandwich.")

    def use_bus(self):
        """It goes to two places. That's the whole town."""
        from .guitar import GuitarCenter
        from .strip import Strip

        if self.wanted:
            self.app.say("The driver sees the police behind you, and keeps driving.")
            return
        self.held.clear()
        self.engine.vape_release()

        def ride(place):
            def go():
                self.app.stack.pop()  # the menu
                self.engine.door(**self.heard(self.x, 0.0, 0.7))
                self.app.push(place(self, self.rng, self.make_reader), sound=False)

            return go

        self.choose(
            "The bus. Where to?",
            ("The strip, for your friends and Chick-fil-A", ride(Strip)),
            ("Guitar Center", ride(GuitarCenter)),
            ("Nowhere", lambda: "The driver sighs, and the door shuts."),
        )

    def use_car(self):
        at = self.level.place_at(self.x, 0.0).x
        if at in self.taken:
            self.app.say("There's an empty space where a car was.")
            return
        self.held.clear()
        self.engine.vape_release()

        def get_in():
            self.taken.add(at)
            self.app.stack.pop()  # the menu
            self.engine.door(**self.heard(self.x, 0.0, 0.7))
            followed = bool(self.wanted)
            self.forget()
            self.app.push(Drive(self, followed), sound=False)

        self.choose(
            "The keys are on the seat. You can't see. It's a bad idea.",
            ("Get in and drive", get_in),
            ("Leave it alone", lambda: "You leave it alone."),
        )

    def use_store(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day

        def snack():
            if day.cash < SNACK:
                return "You can't afford a honey bun."
            day.cash -= SNACK
            points = 60 if self.app.high > 0.3 else 15
            day.score += points
            self.app.sober_up(0.4)
            self.engine.munch(**self.heard(self.x, 0.0, 0.6))
            return f"You eat a honey bun in the doorway. {points} points."

        def geek_bar():
            if day.cash < GEEK_BAR:
                return f"It's {GEEK_BAR} points, and you have {day.cash}."
            day.cash -= GEEK_BAR
            day.fresh("geekbar")
            return "They don't look up from their phone. A full Geek Bar."

        def steal():
            day.fresh("geekbar")
            if self.rng.random() < 0.6:
                self.crime(1)
                return "You walk out with a Geek Bar, and the alarm goes off."
            day.score += 80
            return "You walk out with a Geek Bar. Nobody stops you. 80 points."

        self.choose(
            f"The corner store. {day.cash} points.",
            (f"A honey bun, {SNACK} points", snack),
            (f"A Geek Bar, {GEEK_BAR} points", geek_bar),
            ("Walk out with a Geek Bar", steal),
            ("Leave", lambda: "You leave with nothing, like a citizen."),
        )
