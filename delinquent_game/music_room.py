"""Dr. McMillan's room. You don't have music. He's a really good jazz player, he likes you, and as
long as you're in here you're helping with the band.

There's an upright piano, played on the computer keyboard like the keys of a real one: the home
row is the white keys, and the row above is the black ones.
"""

from medbox_engine.menu import Action

from . import talk
from .closet import Gadget
from .phone import Contact
from .scene import Live
from .science import pick

HIM, PIANO = "mcmillan", 6.0
HIS_SPOT = 9.5
BAND, UNDER = 0.4, 0.13  # how loud the band is, and while he's showing you something
KEYS = {"a": 0, "w": 1, "s": 2, "e": 3, "d": 4, "f": 5, "t": 6, "g": 7, "y": 8, "h": 9, "u": 10, "j": 11, "k": 12, "o": 13, "l": 14, "p": 15, ";": 16}
MIDDLE_C = 60
BLUES = {5, 8, 9, 10, 11, 0, 3}  # what sounds right over this one, from C
LICK = [65, 68, 70, 71, 72, 75]  # the F blues, all within reach of the home row
SWING = (0.29, 0.17)  # seconds of a long note, and a short one
CHORUS, JAM_POINTS, CHORUSES = 24, 40, 3  # good notes before he says something, and what that's worth

CONTACT = Contact(
    HIM, "Dr. McMillan", HIM,
    ["There you are. Come on in, we're just getting started.", "Hey, my friend. Pull up a chair. Not that one. That one's a drum."],
    [],
    [
        ("Can I hide out in here?", [
            "Hide? No. You're helping with the band. I already wrote it down.",
            "As long as you're listening, you're in the right place.",
        ]),
        ("What are we listening to?", [
            "That's a blues in F. Twelve bars. Everything I know, I learned in those twelve bars.",
            "Listen to the bass. He's not playing the chord. He's walking you to the next one.",
        ]),
        ("How do I get good?", [
            "Listen more than you play. You've got a head start on everybody in this building.",
            "Slow. Play it so slow you can't get it wrong. Then don't tell anybody how long it took.",
            "Steal. Steal from everybody. If you steal from one person it's copying. Steal from ten, it's a style.",
        ]),
        ("I played a wrong note", [
            "Play it again, like you meant it. Now it's a choice.",
            "You're never more than one note away from a right one. Just lean.",
        ]),
        ("How's the kid with the tuba?", [
            "Loud. I love that kid. The tuba's coming along too.",
            "They made it through a whole song on Tuesday. We all stood up.",
        ]),
        ("I'm having a day", [
            "Then sit down and don't say anything for eight bars. That's what rests are for.",
            "I know. Go play something ugly on that piano. It won't tell anyone.",
        ]),
    ],
)


class Piano(Gadget):
    """Play whatever you like. With the band going, he listens."""

    types = True  # Y is a note

    def enter(self, app):
        self.app = app
        self.octave = 0
        self.last = []
        self.good = self.outside = 0
        app.say(
            "The piano. The home row, A to semicolon, is the white keys, from C. W E, T Y U, and O P are the black ones. "
            "Left and Right change octave. The band's in F: try F, Y, U, J, K and P. Escape gets up."
        )

    def key(self, app, key):
        n = key.name
        if key.repeat:
            return
        if n == "escape":
            app.pop()
        elif n in ("left", "right"):
            to = self.octave + (1 if n == "right" else -1)
            if abs(to) > 2:
                app.ui("edge")
            else:
                self.octave = to
                app.say("Middle." if not to else f"{abs(to)} {'up' if to > 0 else 'down'}.")
        else:
            name = n if n in KEYS else (key.char or "").lower()
            if name in KEYS:
                self.play(MIDDLE_C + 12 * self.octave + KEYS[name])

    def play(self, midi):
        s = self.scene
        self.engine.fx(f"key{midi}", **s.heard(PIANO + (midi - 60) / 40.0, s.height, 0.7))
        if hasattr(s, "flutes"):
            s.flutes.hears()
        self.listen(midi)

    def listen(self, midi):
        """What he thinks of it. The same note over and over isn't playing."""
        s = self.scene
        if s.combo_id is None:
            return
        if midi % 12 in BLUES:
            self.outside = 0
            self.good += len(set(self.last[-3:])) != 1 or midi not in self.last[-3:]
        else:
            self.outside += 1
            if self.outside == 4:
                s.talk(HIM, pick(s.rng, talk.WAY_OUT), HIS_SPOT, 0.0, 0.7)
        self.last = [*self.last[-3:], midi]
        if self.good >= CHORUS:
            self.good = 0
            s.talk(HIM, pick(s.rng, talk.DIG), HIS_SPOT, 0.0, 0.8)
            if s.choruses_played < CHORUSES:
                s.choruses_played += 1
                s.day.score += JAM_POINTS
                self.app.say(f"{JAM_POINTS} points.", interrupt=False)


class Trade(Piano):
    """He plays something short, and you play it back. Each one is a note longer."""

    def enter(self, app):
        self.app = app
        self.octave = 0
        self.length, self.misses = 3, 0
        self.mine = []  # what you've played of it
        app.say("He plays one, you play it back. Every one starts on F, which is the F key. The rest are Y, U, J, K and P. Space hears it again.")
        self.engine.sound_gain(self.scene.combo_id, UNDER) if self.scene.combo_id is not None else None
        self.new_lick(5.0)

    def leave(self, app):
        if self.scene.combo_id is not None:
            self.engine.sound_gain(self.scene.combo_id, BAND)

    def new_lick(self, late):
        r, at = self.scene.rng, 0
        self.lick = [LICK[0]]
        while len(self.lick) < self.length:
            at = max(0, min(len(LICK) - 1, at + r.choice([-2, -1, 1, 1, 2])))
            if LICK[at] != self.lick[-1]:
                self.lick.append(LICK[at])
        self.show(late)

    def show(self, late=0.4):
        self.mine = []
        self.showing = []
        t = late
        for k, midi in enumerate(self.lick):
            self.showing.append([t, midi])
            t += SWING[k % 2]

    def work(self, dt):
        for note in self.showing:
            note[0] -= dt
        while self.showing and self.showing[0][0] <= 0:
            _, midi = self.showing.pop(0)
            self.engine.fx(f"key{midi}", **self.scene.heard(PIANO + 1.0, self.scene.height, 0.6))

    def key(self, app, key):
        if key.name in ("left", "right"):
            return
        if key.name == "space":
            if not key.repeat:
                self.show()
            return
        super().key(app, key)

    def listen(self, midi):
        self.showing = []  # you've started, so he stops
        s = self.scene
        self.mine.append(midi)
        if self.mine != self.lick[: len(self.mine)]:
            self.misses += 1
            self.mine = []
            if self.misses >= 3:
                s.talk(HIM, pick(s.rng, talk.LICK_OVER), HIS_SPOT, 0.0, 0.8)
                self.app.pop(sound=False)
                self.app.say(f"You got up to {self.length - 1} notes." if self.length > 3 else "You'll get the next one.")
                return
            self.app.say("Not quite. Listen again.")
            self.show(1.4)
        elif len(self.mine) == len(self.lick):
            points = 15 * self.length if self.length > s.best_lick else 0
            s.best_lick = max(s.best_lick, self.length)
            s.day.score += points
            s.talk(HIM, pick(s.rng, talk.LICK_GOT), HIS_SPOT, 0.0, 0.8)
            self.length = min(8, self.length + 1)
            self.app.say(f"{points} points." if points else "Got it.")
            self.new_lick(2.8)


def piano_menu(school):
    def sit(make):
        return lambda app: app.push(make(school), sound=False)

    return Live(
        school,
        "The upright piano",
        [
            Action("Play with the band", sit(Piano), sound=None),
            Action("Trade licks with Dr. McMillan", sit(Trade), sound=None),
            Action("Get up", lambda app: app.pop(), sound=None),
        ],
    )
