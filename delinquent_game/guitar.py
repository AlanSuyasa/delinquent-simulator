"""Guitar Center, on a Sunday, while your mom and your sister are at Mass.

Nine people are playing nine things. Somebody has been playing half of a riff since they opened.
And if you ask for something that doesn't exist, they check in the back.
"""

from . import career, story, talk
from .music_room import Piano
from .science import pick
from .street import Street

RIFF, WALL, DRUMS, LESSONS, KEYS_AT, COUNTER, BACK = 7.0, 10.0, 13.0, 16.0, 19.0, 25.0, 29.0
RIFF_KID, DRUM_KID = 6, 3
HELPER = "salesman"  # a grown-up on commission (he was kid voice 2, Jayden's own)
SELL = 40.0  # seconds between offers of help
CABLE = 50  # points
KEYS = [
    "Left and Right walk. Hold Shift to run. The front doors are all the way left",
    "Enter uses what you're at, or whoever is making that noise",
    "Someone will ask if you need help. You don't have to answer. You'll still get a cable",
    "The keyboards are really switched on. Play well enough and people stop to listen",
    "Buy gear at the counter. Try a guitar off the wall, or pay for a lesson in the lesson rooms. On the home row, A to semicolon, play back what you hear",
    "They check in the back if you ask at the counter for something that doesn't exist",
    "On a Sunday they're waiting at home for you to cook the steaks. Your sister will text you about it",
    "P is your phone. L says what's around you. O says how you're doing. Escape pauses",
]


class Demo(Piano):
    """The keyboard on the stand. Everybody can hear you."""

    def enter(self, app):
        self.app = app
        self.octave = 0
        self.last, self.notes = [], 0
        app.say("A keyboard, switched on and turned up. The home row is the white keys, and the row above is the black ones. Left and Right change octave. Escape steps away.")

    def play(self, midi):
        s = self.scene
        self.engine.fx(f"key{midi}", **s.heard(KEYS_AT + (midi - 60) / 40.0, 0.0, 0.8))
        self.notes += midi not in self.last  # not the same few over and over
        self.last = [*self.last[-2:], midi]
        if self.notes == 12:
            s.quiet = max(s.quiet, 4.0)
            self.app.say("The drums stop.", interrupt=False)
        elif self.notes == 30:
            s.quiet = 25.0
            if s.showed_off:
                return
            s.showed_off = True
            s.day.score += 150
            s.say_kid(s.fresh(talk.SILENCED), RIFF_KID, RIFF, 0.8)
            self.app.say("The whole store has stopped. 150 points.", interrupt=False)


class GuitarCenter(Street):
    keys = KEYS
    level_name = "guitar"
    road_spans = []
    dog_at = -1000.0
    risk_here = 1.0

    def __init__(self, parent, rng, reader):
        super().__init__(parent.life, parent.day, "", rng, reader)
        self.parent = parent
        self.room = "guitar"
        self.her, self.people, self.facing = None, [], 1
        self.quiet = 0.0  # seconds everybody goes on listening to you
        self.next = {"riff0": 0.5, "pads": 2.0, "strum": 3.5}  # seconds until each of them plays
        self.offer = 12.0  # seconds until somebody asks if you need help
        self.praised = self.finished = self.showed_off = self.invited = False
        self.in_back = False
        self.reeds = rng.random() < 0.5  # whether he comes in for them today

    def enter(self, app):
        self.begin(app)
        self.settle()
        app.say(f"Guitar Center. {self.day.cash} points. {self.level.goal} F1 for the keys.")

    @property
    def tone(self):
        return None if self.in_back else "guitar"

    def status(self):
        return f"{self.day.wallet()} You own {self.life.cables} cables."

    def resume(self, app):
        self.in_back = False
        super().resume(app)

    # ----------------------------------------------------------------- time

    def world(self, dt):
        super().world(dt)
        if self.done:
            return
        self.dinner_time(dt)
        self.racket(dt)
        self.offer -= dt
        if self.offer <= 0 and self.app.stack[-1] is self:
            self.offer = SELL
            self.talk(HELPER, self.fresh(talk.CAN_I_HELP), self.x - 1.5, 0.0, 0.8)

    def racket(self, dt):
        """Everybody at once, unless they're listening or you're in the back."""
        if self.quiet > 0:
            self.quiet -= dt
            return
        if self.in_back:
            return
        for name, x, again in (("riff0", RIFF, (3.0, 4.5)), ("pads", DRUMS, (2.0, 3.2)), ("strum", self.rng.uniform(10.0, 27.0), (2.5, 6.0))):
            self.next[name] -= dt
            if self.next[name] <= 0:
                self.next[name] = self.rng.uniform(*again)
                self.engine.fx(name, **self.heard(x, 0.0, 0.45))

    def step(self, way):
        super().step(way)
        if not self.praised and self.x > 10:
            self.praised = True
            self.talk(HELPER, "Oh my god, you're so good, for a blind guy!", self.x + 1.5, 0.0, 0.8)

    # ----------------------------------------------------------------- places

    def use_leave(self):
        self.engine.door(**self.at(self.x, self.height))
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        self.life.cables += 1
        self.parent.news = f"You're holding a cable. You don't remember buying it. That's {self.life.cables}."
        self.app.pop(sound=False)

    def quit_level(self, app):
        self.clear_menus()
        self.done = True
        app.stack.pop()
        self.leave(app)
        self.parent.quit_level(app)

    def use_riff(self):
        self.engine.fx("riff1", **self.heard(RIFF, 0.0, 0.8))
        self.quiet = 9.0
        if self.finished:
            return
        self.finished = True
        self.day.score += 100
        self.app.say("You pick up the one next to his, and you play the rest of it. 100 points.")
        self.soon(6.5, lambda: self.say_kid("There's more?", RIFF_KID, RIFF, 0.8))

    def use_drums(self):
        self.say_kid(self.fresh(talk.DRUM_KID), DRUM_KID, DRUMS, 0.8, excited=1)

    def use_keys(self):
        self.held.clear()
        self.engine.vape_release()
        self.app.push(Demo(self), sound=False)

    def use_counter(self):
        self.held.clear()
        self.engine.vape_release()

        def sticks():
            self.invited = True
            self.talk(HELPER, "Left handed drumsticks. Huh. Let me check in the back.", COUNTER, 0.0, 0.8)
            return "They look at you for a second, and then they unlock the door on your right."

        def cable():
            if self.day.cash < CABLE:
                return "You can't afford a cable. They give you one."
            self.day.cash -= CABLE
            self.life.cables += 1
            return f"You buy a cable on purpose. That's {self.life.cables}."

        def price():
            self.talk(HELPER, self.fresh(talk.ON_SALE), COUNTER, 0.0, 0.8)
            return "You've learned nothing."

        def gear():
            self.close_menus()
            items = career.counter_items(self)
            if not items:
                self.app.say("You've bought one of everything. They've put your picture up by the register.")
                return None
            self.choose(f"Gear. {self.day.cash} points.", *items, ("Step away", lambda: "They put the catalog away, slowly."))
            return None

        self.choose(
            "The counter",
            ("Buy gear", gear),
            ("Ask for left handed drumsticks", sticks),
            (f"Ask for a cable, {CABLE} points", cable),
            ("Ask what a guitar costs", price),
            ("Step away", lambda: "You step away. They write your name down anyway."),
        )

    def use_wall(self):
        """Try one off the wall. They let you. They hope you'll buy it."""
        self.held.clear()
        self.app.push(career.pick_instrument(self, "The wall. Which do you try?", career.INSTRUMENTS,
                                             lambda i: career.play(self, i, "try", WALL), WALL), sound=False)

    def use_lessons(self):
        if self.day.cash < career.LESSON:
            self.app.say(f"A lesson is {career.LESSON} points. You have {self.day.cash}.")
            return
        self.held.clear()

        def lesson(i):
            self.day.cash -= career.LESSON
            career.play(self, i, "lesson", LESSONS)
            story.event(self, "lesson")

        self.app.push(career.pick_instrument(self, f"A lesson, {career.LESSON} points. On what?", career.INSTRUMENTS, lesson, LESSONS), sound=False)

    def use_back(self):
        """The acoustic room. The air is perfect in there, and it isn't for the guitars."""
        if not self.invited:
            self.app.say("Employees only. You'd have to ask for something that they'd need to go in the back for.")
            return
        self.held.clear()
        self.engine.vape_release()
        self.engine.door(**self.heard(self.x, 0.0, 0.8))
        self.in_back = True
        day, life = self.day, self.life
        self.talk("dealer", pick(self.rng, talk.HUMIDITY), BACK, 0.0, 0.6)
        if self.reeds:
            self.reeds = False
            day.score += 60
            self.soon(5.0, lambda: self.engine.door(**self.heard(self.x - 2.0, 0.0, 0.8)))
            self.soon(6.2, lambda: self.talk("mcmillan", talk.REEDS, self.x - 1.5, 0.0, 0.8))
            self.soon(6.2, lambda: self.app.say("It's Dr. McMillan. Everybody freezes. 60 points.", interrupt=False))

        def buy(price, fn):
            def go():
                if day.cash < price:
                    self.app.say(f"It's {price} points, and you have {day.cash}.")
                    return None
                day.cash -= price
                return fn()

            return go

        def warm():
            life.stash.append([100, 0.95])
            life.save()
            return "One, rolled by somebody who used to build violins. It's going straight in your shoebox."

        def bright():
            day.fresh("yart")
            return "A full yart. They wipe it down with a guitar cloth first."

        def warranty():
            day.score += 15
            return "You now have an extended warranty. It covers nothing, for two years. 15 points."

        self.choose(
            f"It's completely silent back here, and exactly forty five percent humidity. {day.cash} points.",
            ("The warm one. Real nice low end, long sustain. 120 points", buy(120, warm)),
            ("The bright one. Lots of top, very fast attack. 180 points", buy(180, bright)),
            ("The extended warranty, 20 points", buy(20, warranty)),
            ("Go back out there", lambda: "The door opens, and it all hits you at once."),
        )
