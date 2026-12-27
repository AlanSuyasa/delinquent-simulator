"""The other kids in science class: they whisper at you, and say amen together.

The whispers are worth listening to. "He's gonna see you" is always true: he is about to
stop reading and look up.
"""

from collections import deque

SPEED = 72  # of a whisper, where 50 is ordinary
AMEN = dict(breath=25, speeds=(34, 38, 42, 46, 50, 55, 60, 66))  # murmured, not whispered, and nobody at the same speed

# who, then where they sit in metres: along the room, and behind the row nearest you
SEATS = [(0, 11.3, 0.2), (1, 4.3, 1.4), (2, 5.6, 0.3), (3, 8.6, 0.4), (4, 12.4, 1.2), (5, 6.7, 1.6), (6, 7.6, 0.9), (7, 13.2, 0.3)]

# what they whisper, and who sits near enough for you to hear it
WHISPERS = {
    "lookout": ([0], [
        "Bro, he's gonna see you.",
        "Stop, stop. He's about to look.",
        "Put it away, put it away.",
        "Bro, he's gonna look up.",
    ]),
    "coming": ([0], ["He's coming. He's coming. Act normal.", "Oh no. Bro, he's coming over here."]),
    "geeked": ([0, 3, 4], [
        "Bro, you are geeked, bro.",
        "Bro is so cooked.",
        "Dude, your eyes are so red.",
        "Bro, you sound like a broken vacuum.",
        "You good, bro? You don't look good.",
        "Bro just left the planet.",
        "Holy shit, bro. Breathe.",
        "Bro, your eyes look like shit.",
        "Are you alive? Blink twice, damn.",
    ]),
    "caught": ([0, 3], ["Bro, you are so cooked.", "Damn, bro. Rest in peace.", "Oh shit. That's an L, bro.", "I told you, bro. I told you."]),
    "looking": ([0], ["Bro, she's gonna look up.", "Shit, put it away. She's looking up.", "Stop, stop. She's about to look."]),
    "turning": ([0], ["Bro, she's turning around.", "Stop. She's about to turn around.", "Put it away. She's done writing."]),
    "ask": ([0, 3], ["Bro, what does that mean?", "Yo, what is she saying?", "Translate, bro.", "What language is this?"]),
    "math": ([0, 3, 4], [
        "Bro, what is a back slash?",
        "Is that on the calculator?",
        "I thought math was numbers.",
        "Yo, let me hit that.",
        "Bro, I just write seven every time.",
        "What the hell is a frac?",
        "Nobody told me there'd be letters in this shit.",
    ]),
    "idle": ([0, 3, 4], [
        "Yo, let me hit that.",
        "Is this gonna be on the test?",
        "Bro, what does this have to do with science?",
        "Did we have homework?",
        "Why does it smell like mango?",
        "Bro, I thought this was chemistry.",
        "Is it lunch yet?",
        "How is this shit legal?",
        "Damn, he's really going at it today.",
        "My ass is asleep.",
        "Who the hell is Nehemiah?",
    ]),
}


def make_whisper(make, kind, rng, breath, fresh=None, voices=None):
    """(what is said, which seat says it, the sound). `fresh` is fn(lines) -> the ones nobody has said
    lately. voices: whose voice is in each seat today, or the seat's own number."""
    who, lines = WHISPERS[kind]
    lines = fresh(lines) if fresh else lines
    text, k = lines[rng.randrange(len(lines))], who[rng.randrange(len(who))]
    return text, k, make(text, voices[k] if voices else k, breath, SPEED, rng.randrange(1 << 32))


def make_amen(make, rng, text="Amen.", voices=None):
    """[(seat, their sound)], one for everybody"""
    speeds = rng.sample(AMEN["speeds"], len(SEATS))
    return [(who, make(text, voices[who] if voices else who, AMEN["breath"], speed, rng.randrange(1 << 32))) for (who, _, _), speed in zip(SEATS, speeds)]


# Who can be in a class with you (the user, 2026-12-26: not Devin beside you every single time).
DEVIN = 0
NAMED = {0: "Devin", 11: "Marcus", 12: "Aaliyah", 13: "Ethan", 14: "Jordan", 15: "Nate", 8: "Brianna", 16: "Paige"}
ANYBODY = [3, 4, 5, 6, 7]  # kids you don't know. Not 1, your sister, nor 2, which is you
BOYS = [0, 4, 6, 7]  # the ReLoq C kids who sound like boys: for the boys' bathroom (2 is you, 1 your sister, 3 and 5 sound like girls)
STRANGER_BOYS = []  # the strangers with men's voices
STRANGERS = []  # more kids you don't know, with Cerence voices, when it's here (main.py, cerence.strangers)
BESIDE_DEVIN = 0.3  # how often Devin's the one beside you


def roster(rng):
    """Whose voice is in each seat this class: seat 0 is beside you."""
    named = [v for v in NAMED if v != DEVIN]
    beside = DEVIN if rng.random() < BESIDE_DEVIN else rng.choice(named)
    rest = [v for v in [DEVIN, *named, *ANYBODY, *STRANGERS] if v != beside]
    return [beside, *rng.sample(rest, len(SEATS) - 1)]


def placed(who, loud, seat, back):
    """How to play a kid so they are this loud from where the listener stands."""
    _, x, y = SEATS[who]
    away = ((x - seat) ** 2 + (y + back) ** 2) ** 0.5
    return dict(gain=loud * away**1.1, pos=(x, y, 1.3))


class Classmates:
    """Everyone but you. `make` is fn(text, who, breath, speed, seed) -> a sound, or None if
    their voices weren't built in: then nobody says anything."""

    def __init__(self, make, rng, reader, seat, back, voices=None):
        self.make = (lambda *a: reader.kid(make, *a)) if make else None
        self.voices = voices or [who for who, _, _ in SEATS]  # whose voice is in each seat
        self.rng = rng
        self.seat, self.back = seat, back
        self.stock = {}  # a whisper of each kind, made ahead
        self.unison = {}  # what they say together -> [(who, their sound)]
        self.playing = deque(maxlen=24)
        self.last = "Nobody has whispered anything."

    def enter(self, app, soon):
        self.app = app
        self.soon = soon  # fn(seconds, fn)
        if self.make:
            for text in ("Amen.", "Ohhh.", "Bro."):
                self.unison[text] = make_amen(self.make, self.rng, text, self.voices)
            for kind in WHISPERS:
                self.restock(kind)

    def restock(self, kind):
        self.stock[kind] = make_whisper(self.make, kind, self.rng, int(self.app.setting("breath")), self.app.fresh_or_oldest, self.voices)

    def play(self, who, sound, loud):
        self.playing.append(self.app.engine.play_made(sound, **placed(who, loud * self.app.setting("kids"), self.seat, self.back)))

    def whisper(self, kind, loud=0.42):
        """Say one of these, if it's ready. They would sooner say nothing than be late."""
        if not self.make or not self.stock[kind][2].done():
            return False
        text, who, sound = self.stock[kind]
        if kind in ("idle", "math") and not self.app.fresh([[text]]):
            self.restock(kind)  # somebody else got there first
            return False
        sound = sound.result()
        self.play(who, sound, loud)
        self.app.heard(self.name(who), text, sound.seconds, kind not in ("idle", "math"))
        self.last = text
        self.app.spoke(text)
        self.restock(kind)
        return True

    def name(self, seat):
        """What to call whoever sits there."""
        return self.names[seat] if hasattr(self, "names") else "Devin" if seat == 0 else "A kid"

    def answer(self, text, seat=0):
        """The kid beside you, or in that seat, whispering back. Returns the sound to come, or None."""
        self.last = text
        return self.make(text, self.voices[seat], int(self.app.setting("breath")), SPEED, self.rng.randrange(1 << 32)) if self.make else None

    def amen(self):
        return self.together("Amen.")

    def together(self, text):
        """All together, or as near as a class ever gets, which isn't very. Returns how long it lasts."""
        if not self.make or not all(s.done() for _, s in self.unison[text]):
            return 0.0
        long = late = 0.0
        for who, sound in self.rng.sample(self.unison[text], len(SEATS)):
            sound, loud = sound.result(), self.rng.uniform(0.15, 0.28)
            self.soon(late, lambda who=who, sound=sound, loud=loud: self.play(who, sound, loud))
            long = max(long, late + sound.seconds)
            late += self.rng.uniform(0.06, 0.2)
        self.unison[text] = make_amen(self.make, self.rng, text, self.voices)
        self.app.heard("Everybody", text, long, text != "Amen.")
        return long

    def quiet(self):
        while self.playing:
            self.app.engine.stop(self.playing.pop())
