"""The band hall, next door to Dr. McMillan. There's a bass drum, a tuba, and a podium, and whoever
is standing on the podium is in charge."""

from . import talk
from .closet import Gadget

DRUM, PODIUM, TUBA = 4.5, 8.0, 12.0
PLAYERS = (2, 3, 4, 6)  # which of the kids are in band
MARCH = 16  # beats
WAITING = 3.0  # seconds they'll hold a note before somebody complains
THROUGH = 12.0  # percent of a vape that goes through a tuba
STYLES = {
    "steady": ("That was a march. It really was. People are looking at each other.", 80),
    "wild": ("It started as a funeral, and it ended as a car chase.", 80),
    "slow": ("That took so long that somebody graduated.", 60),
    "fast": ("Nobody has ever played it that fast. The tuba is lying down.", 60),
    "loose": ("Everybody finished. Not together, but everybody finished.", 30),
}


def style(gaps):
    """What kind of conductor plays a march with these seconds between its beats."""
    mean = sum(gaps) / len(gaps)
    if max(gaps) > 3.0 * min(gaps):
        return "wild"
    if mean < 0.24:
        return "fast"
    if mean > 1.3:
        return "slow"
    return "steady" if max(gaps) < 1.3 * min(gaps) else "loose"


class Conduct(Gadget):
    """Every time your hand comes down they play the next beat, however long you make them wait."""

    def enter(self, app):
        self.app = app
        self.beat = 0
        self.since = 0.0
        self.gaps = []
        self.held = False
        app.say("You're on the podium, and you raise your cane. It goes very quiet. Every press of Space is a beat, as fast or as slow as you like. Escape steps down.")

    def work(self, dt):
        self.since += dt
        if self.beat and not self.held and self.since > WAITING:
            self.held = True
            s = self.scene
            s.speak(s.rng.choice(PLAYERS), s.fresh(talk.BAND_WAITING), TUBA, 0.6)

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "escape":
            app.pop()
        elif key.name in ("space", "return", "enter"):
            self.bring_down()

    def bring_down(self):
        s = self.scene
        self.engine.fx(f"band{self.beat}", **s.heard(PODIUM + 1.5, s.height, 0.9))
        if self.beat:
            self.gaps.append(max(0.01, self.since))
        self.since, self.held = 0.0, False
        self.beat += 1
        if self.beat == MARCH:
            how = style(self.gaps)
            text, points = STYLES[how]
            if how in s.band_styles:
                points = 0
            s.band_styles.add(how)
            s.day.score += points
            self.beat, self.gaps = 0, []
            s.soon(1.3, lambda: s.outcry(talk.BAND_DONE, [(k, TUBA - 1.5 * i, 0.0) for i, k in enumerate(PLAYERS)], 2, 0.6))
            self.app.say(f"{text} {f'{points} points.' if points else 'You have done that one today.'}", interrupt=False)


def hit_drum(s):
    s.engine.fx("boom", **s.heard(DRUM, 0.0, 1.0))
    s.check_in = max(3.0, s.check_in - 5.0) if s.check_in > 3.0 else s.check_in  # that carries
    s.drummed += 1
    if s.drummed == 1:
        s.day.score += 30
        s.app.say("You hit the bass drum with your cane. 30 points.", interrupt=False)
    if s.drummed % 3 == 1:
        s.speak(s.rng.choice(PLAYERS), s.fresh(talk.DRUMMED), DRUM + 3.0, 0.7)


def tuba_menu(s):
    vape = s.current()
    names = {**dict(s.engine.vapes()), "blunt": "blunt", "kretek": "kretek"}

    def play():
        s.engine.fx("tuba", **s.heard(TUBA, 0.0, 0.9))
        s.soon(1.3, lambda: s.speak(2, s.fresh(talk.TUBA_PLAYED), TUBA + 1.0, 0.7))
        return "It's cold, and it's bigger than you."

    def through():
        if s.inside > 0:
            return "Not with the principal standing there."
        if not s.day.works(vape):
            return "Nothing comes out. It's dead."
        s.day.left[vape] = max(0.0, s.day.left[vape] - THROUGH)
        s.engine.fx("wet tuba", **s.heard(TUBA, 0.0, 0.7))
        s.app.cloud(TUBA, 0.0, 3.5, 0.5)
        s.check_in = max(4.0, s.check_in - 6.0) if s.check_in > 4.0 else s.check_in
        s.soon(1.6, lambda: s.outcry(talk.TUBA_CLOUD, s.witnesses(), 5, 0.6, 0.0, (0.12, 0.45), 0.85))
        if s.fogged:
            return "A cloud comes out of the top, slower this time. It knows the way."
        s.fogged = True
        s.day.score += 150
        s.day.hits += 1
        return "It goes through eighteen feet of brass, and comes out of the top as a cloud the size of a car. 150 points."

    found = [("Play it", play)]
    if vape:
        found.append((f"Hit the {names[vape]} through it", through))
    s.choose("The tuba. The kid who owns it steps back, respectfully.", *found, ("Leave it alone", lambda: "You leave it alone. It looks relieved."))
