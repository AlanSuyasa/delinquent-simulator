"""Fight club, in the gym's locker room (the user, 2026-12-28: "X start a fight with anyone... we
should add fight club to the gym locker room. That's the only time when it starts a fight").

X in here and the next one on the ladder steps into the circle. Beat them and you're up a rung;
the ladder only goes up, like rep. Nobody breaks it up: Coach is asleep in his office. Losing costs
nothing but your pride and the tile's cold.
"""

from . import rep, story
from .fight import Bully
from .science import pick

RING = 12.0  # where the circle is
REF_AT = 16.0  # the kid with the clipboard
LOCKERS = (4.0, 8.0, 18.0, 22.0)
CHANT = "Locker room! Locker room!"
WIN, EACH_RUNG = 200, 100  # points for a win, and more for every rung up
CASH = 100  # points a rung, from the pot
REP, REP_RUNG = 15, 5

# (name, who they are, how tough, what they say while it's on, when they go down)
LADDER = [
    ("Caleb", "a sophomore who learned to fight from videos", 10,
     ["I watched a tutorial on this!", "Okay that one wasn't in the video.", "Hold on I'm buffering."],
     ["Okay! Okay! I need to watch part two!"]),
    ("Mason", "from the wrestling team", 12,
     ["This isn't wrestling! Why are you hitting me?", "Let me grab you! Let me just grab you!", "Ow! That's illegal in wrestling!"],
     ["I tap! I tap! That means I give up!"]),
    ("Hunter", "who's been a senior for three years", 14,
     ["I've been here since the building was new!", "You know how many fights I've seen in here?", "Ow! I'm too old for this!"],
     ["Okay. Okay. I'm gonna graduate. I'm gonna graduate right now."]),
    ("Logan", "the varsity linebacker", 17,
     ["I hit people for a living!", "Coach says I hit like a truck!", "Bruh you hit like a cane!"],
     ["Bruh I'ma tell Coach I fell. Down some stairs. Several stairs."]),
    ("Rico", "who fights barefoot", 20,
     ["Feel that? That's the tile. I'm one with the tile.", "No shoes. No mercy.", "Ow! My toe! You stepped on my toe!"],
     ["I need shoes. I need shoes right now."]),
    ("Big Marcus's cousin", "who isn't even a student here", 24,
     ["I don't go here! I just come for this!", "My cousin said you was tough! My cousin lie!", "Bruh how you so accurate!"],
     ["I'm going back to my school. I don't even go to no school."]),
]
CROWD = ["Hit him with the stick!", "Get him!", "Somebody record this!", "Oh! Oh!", "That's the blind kid! Let's go!", "He can't even see you bruh!", "Bet bet bet!"]
WAITING = [
    "Who next? Who next?",
    "First rule of the locker room. No canes to the face. Second rule. Okay canes to the face.",
    "Somebody mop the tile. It's slippery from the last one bruh.",
    "I got five on the blind kid.",
    "Coach asleep in his office. We got all period.",
]
REF = 6  # the kid with the clipboard
FANS = (4, 7)  # who's watching


def voice(scene, rung):
    """A boy's voice for this rung: the strangers when Cerence has them, else ReLoq C's boys."""
    from .classmates import STRANGER_BOYS

    boys = [*STRANGER_BOYS, 4, 6, 7] if STRANGER_BOYS else [4, 6, 7]  # never 0 (Devin), 1 or 2
    return boys[rung % len(boys)]


class Fighter(Bully):
    """The one in the circle."""

    chant = CHANT
    busted = None  # nobody comes

    def __init__(self, scene, rung):
        self.rung = min(rung, len(LADDER) - 1)
        name, self.about, self.tough, talk, lost = LADDER[self.rung]
        self.name = name
        super().__init__(scene, voice(scene, self.rung), talk, lost)

    def gone(self):
        pass

    def struck(self):
        self.scene.say_kid(pick(self.rng, CROWD), pick(self.rng, FANS), RING + self.rng.uniform(-2.5, 2.5), 0.5)

    def won(self):
        s, life = self.scene, self.scene.life
        day = s.day
        points = WIN + EACH_RUNG * self.rung
        cash = CASH * (self.rung + 1)
        day.score += points + cash
        day.fights += 1
        rep.gain(s, REP + REP_RUNG * self.rung)
        story.event(s, "rung", rung=self.rung + 1)
        if life.fight_club <= self.rung:
            life.fight_club = self.rung + 1
            if life.fight_club == len(LADDER):
                return f"You beat {self.name}. You run the locker room now. {points} points and {cash} points from the pot."
            nxt = LADDER[life.fight_club]
            return f"You beat {self.name}. {points} points and {cash} points from the pot. Next on the ladder is {nxt[0]}, {nxt[1]}."
        return f"You beat {self.name} again. {points} points and {cash} points."

    def lost(self):
        return f"You're on the tile. {self.name} helps you up. Everybody claps anyway. Try again."


def next_rung(life, rng):
    """Who's up: the next on the ladder, or once you've beaten them all, any of the top three."""
    if life.fight_club < len(LADDER):
        return life.fight_club
    return rng.randrange(len(LADDER) - 3, len(LADDER))


def start(s):
    """X in the locker room."""
    rung = next_rung(s.life, s.rng)
    foe = Fighter(s, rung)
    s.say_kid(f"In the circle. {foe.name}. {foe.about}.", REF, REF_AT, 0.7, name="The kid with the clipboard")
    s.rehearse(CHANT)
    s.fight(foe)


def ref(s):
    """Enter on the kid with the clipboard: where you are on the ladder."""
    done = s.life.fight_club
    if done >= len(LADDER):
        return "The kid with the clipboard says you run the locker room. Anybody can still step in. Press X."
    name, about, *_ = LADDER[done]
    beaten = f"You've beaten {done} of {len(LADDER)}. " if done else "You're not on the ladder yet. "
    return f"{beaten}Next is {name}, {about}. Press X to step in the circle."


def update(s, dt):
    """The room: lockers, and everybody waiting for the next one."""
    s.locker_noise = getattr(s, "locker_noise", 2.0) - dt
    if s.locker_noise <= 0:
        s.locker_noise = s.rng.uniform(3.0, 7.0)
        x = pick(s.rng, LOCKERS)
        s.engine.tap("locker", s.rng.uniform(0.6, 1.0), **s.heard(x, 0.0, 0.6))
    s.crowd_talk = getattr(s, "crowd_talk", 4.0) - dt
    if s.crowd_talk <= 0:
        s.crowd_talk = s.rng.uniform(7.0, 12.0)
        s.say_kid(s.fresh(WAITING), pick(s.rng, FANS), RING + s.rng.uniform(-2.0, 2.0), 0.5)
