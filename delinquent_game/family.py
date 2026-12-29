"""Your family, on a Sunday: you cook the steaks, and then the bong goes round.

Cooking is something you hear, not something you have to do.
"""

from . import bench, paige, talk
from .closet import Gadget
from .phone import ALENA, SISTER
from .science import pick

STOVE, TABLE, COUCH = 7.0, 5.0, 12.3
TOO_LATE = 240.0  # seconds out of the house on a Sunday before your mom starts on the steaks
KNOCK, OVER = 2.4, 3.4  # seconds into your turn: when to let go, and when it's too much
LAPS = 5
DOSE = 0.2  # how high a second of it gets you: enough that it builds, though a lap takes half a minute


class Montage(Gadget):
    """Things happening one after another while you listen. Enter skips to the end."""

    def __init__(self, scene, title, steps, done):
        super().__init__(scene)
        self.title, self.done = title, done
        self.steps = sorted(steps, key=lambda s: s[0])
        self.t = 0.0

    def enter(self, app):
        self.app = app
        app.say(f"{self.title} Enter skips it.")

    def work(self, dt):
        self.t += dt
        while self.steps and self.steps[0][0] <= self.t:
            self.steps.pop(0)[1]()
        if not self.steps:
            self.finish()

    def key(self, app, key):
        if key.name in ("return", "enter", "escape", "space") and not key.repeat:
            self.finish()

    def finish(self):
        self.scene.news = self.done()
        self.app.pop(sound=False)


def noises(house, x=STOVE):
    """Two short ways to put things in a montage."""

    def fx(at, name, loud=0.7, where=x):
        return at, lambda: house.engine.fx(name, **house.heard(where, 0.0, loud))

    def say(at, who, text, where=x, loud=0.7):
        return at, lambda: house.talk(who, text, where, 0.0, loud)

    return fx, say


# ----------------------------------------------------------------- Sunday


def guest(life):
    """Who's over on a Sunday: Paige if she's your girlfriend, or else your friend Alena. (voice, name)"""
    return (paige.VOICE, "Paige") if paige.dating(life) else (ALENA.voice, "Alena")


def steaks(house):
    """Four steaks, in butter, if you're home in time."""
    fx, say = noises(house)
    life, day = house.life, house.day
    her = guest(life)[0]
    late = day.out >= TOO_LATE
    if late:
        steps = [
            say(2.5, "mom", "You was late so I started it. I'm boiling it.", TABLE, 0.8), fx(5.0, "boil"),
            say(8.0, SISTER.voice, "She boiling it. I told you. I texted you.", 8.5), fx(11.0, "lid"), fx(13.0, "cutlery", 0.6, TABLE),
            say(15.5, her, "It's... warm.", TABLE + 1), (18.0, lambda: None),
        ]
    else:
        steps = [
            fx(3.0, "butter"), fx(6.5, "sear", 1.0), say(10.0, SISTER.voice, "Oh my god that sound.", 9.0), fx(11.0, "sear", 0.9),
            fx(13.5, "detector", 0.5, 9.0), say(16.2, "mom", "It's ready.", TABLE),
            say(18.0, "mom", "The good one is for her.", TABLE), say(20.0, her, "It's always for me.", TABLE + 1),
            fx(21.5, "cutlery", 0.6, TABLE),
            say(24.5, SISTER.voice, "Oh my god.", TABLE + 2), say(25.6, her, "Oh my god.", TABLE + 1), say(26.9, "mom", "Oh my god.", TABLE),
            (29.0, lambda: None),
        ]

    def done():
        life.cooked = life.day
        points = 40 if late else 200
        said = "It's grey all the way through. " if late else "Nobody says anything else until it's gone. "
        if not late:
            life.kreteks += 1
            said += talk.KRETEK_GIFT + " "
            house.soon(1.0, lambda: house.talk("mom", pick(house.rng, talk.MOM_KRETEK), TABLE, 0.0))
        day.score += points
        life.save()
        return said + f"{points} points. The bong's on the table in the living room."

    return Montage(house, "Four steaks.", steps, done)


class BongPass(Gadget):
    """Your mom, Paige or Alena, your sister, you. You follow it round by the bubbles."""

    laps = LAPS
    sunday = True

    def lap_talk(self, lap):
        """[(who, text)] around the table after this lap: 1 is your sister, "guest" Paige or Alena."""
        return talk.ROUND_THE_TABLE[lap - 1]

    def mom_lines(self):
        """What your mom says after her turn: never the same one again soon."""
        return talk.MOM_CALM

    def cheer(self):
        self.scene.chorus("Ohhh!")
        return "Cleared it. The table cheers."

    def enter(self, app):
        self.app = app
        voice, name = guest(self.scene.life)
        self.ORDER = [("mom", "Your mom", -3.0, "bong0", 5.4), (voice, name, -1.2, "bong1", 3.2), (SISTER.voice, "Your sister", 2.2, "bong2", 2.6)]
        self.lap, self.turn = 1, 0
        self.wait = 5.0
        self.mine = False
        self.pulling = None  # seconds you've been at it
        self.bubble = 0.0
        self.cleared = 0
        self.talking = []  # [(who, text, x)]
        app.say("The Sunday night pass. Your mom starts, on your left. When it gets to you, hold Space, and let go on the knock. Escape says you're good.")

    def at(self, x, loud=0.7):
        s = self.scene
        return s.heard(s.x + x, s.height, loud)

    def work(self, dt):
        s = self.scene
        if self.pulling is not None:
            before, self.pulling = self.pulling, self.pulling + dt
            self.bubble -= dt
            if self.bubble <= 0:
                self.bubble = 0.4
                self.engine.fx("bong3", **self.at(0.0, 0.8))
            if before < KNOCK <= self.pulling:
                self.engine.tap("glass", 0.5, **self.at(0.0, 0.8))
            return
        if self.mine:
            return
        self.wait -= dt
        if self.wait > 0:
            return
        if self.talking:
            who, text, x = self.talking.pop(0)
            s.talk(who, text, s.x + x, s.height, 0.7)
            self.wait = 1.2 + 0.065 * len(text)
        elif self.turn < len(self.ORDER):
            who, _, x, bubbles, long = self.ORDER[self.turn]
            self.turn += 1
            self.engine.fx("lighter", **self.at(x, 0.5))
            s.soon(0.9, lambda: self.engine.fx(bubbles, **self.at(x)))
            self.wait = long
            if who == SISTER.voice:
                s.soon(2.3, lambda: self.engine.cough(0.9, False, gain=bench.COUGH))
                self.wait += 2.0
                self.talking.append((who, pick(s.rng, talk.SISTER_COUGHS), x))
            elif who == "mom":
                self.talking.append((who, s.fresh(self.mom_lines()), x))
        else:
            self.mine = True
            self.app.say("Your turn.")

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "escape":
            self.finish("You say you're good.")
        elif key.name == "space" and self.mine and self.pulling is None:
            self.engine.fx("lighter", **self.at(0.0, 0.5))
            self.pulling, self.bubble = 0.0, 0.3

    def key_up(self, app, key):
        if key.name != "space" or self.pulling is None:
            return
        s, long, self.pulling = self.scene, self.pulling, None
        app.rising = min(1.2 - app.high, app.rising + DOSE * min(long, OVER))
        if long < 0.5:
            app.say("That was only a kiss. Hold Space.")
            return
        self.mine = False
        if long < KNOCK:
            points, said = 10, "There's some left in it. Your sister finishes it, and says so."
        elif long <= OVER:
            self.cleared += 1
            points, said = 30 + 10 * self.lap, self.cheer()
        else:
            points, said = 10, "Too much."
            self.engine.cough(1.0, False, gain=bench.COUGH)
        s.day.score += points
        s.life.week_longest = max(s.life.week_longest, round(long, 1))
        if self.lap >= self.laps:
            self.finish(f"{said} {points} points. That's {'five' if self.laps == 5 else self.laps} times round, and it's cashed.")
            return
        app.say(f"{said} {points} points.")
        places = {who: x for who, _, x, _, _ in self.ORDER}
        guest = self.ORDER[1][0] if len(self.ORDER) > 1 else "mom"
        places["guest"] = places[guest]
        self.talking = [(guest if who == "guest" else who, text, places[who]) for who, text in self.lap_talk(self.lap)]
        self.lap, self.turn, self.wait = self.lap + 1, 0, 3.5

    def finish(self, first):
        s, life = self.scene, self.scene.life
        life.passed = life.day
        from . import story

        story.event(s, "steaks" if self.sunday else "bong")
        if self.sunday:
            s.news = f"{first} {awards(life)}"
            s.soon(0.5, lambda: s.talk("mom", "And now the weekly awards baby.", s.x - 3.0, s.height, 0.7))
            life.week_longest = 0.0
        else:
            s.news = first
        life.save()
        self.app.pop(sound=False)


class AnyDay(BongPass):
    """Your mom doesn't work (the user, 2026-12-28: rich off the alimony, "what's up, let me break
    out the bong"), so it's any day she's home: her, your sister if she's home too, and you."""

    laps = 3
    sunday = False

    def enter(self, app):
        super().enter(app)
        self.sister = not getattr(self.scene, "early", False)
        self.ORDER = [("mom", "Your mom", -3.0, "bong0", 5.4)]
        if self.sister:
            self.ORDER.append((SISTER.voice, "Your sister", 2.2, "bong2", 2.6))
        app.say(f"Your mom breaks out the bong. {'Your sister comes out of her room. ' if self.sister else ''}"
                "Your mom starts, on your left. When it gets to you, hold Space, and let go on the knock. Escape says you're good.")

    def lap_talk(self, lap):
        return (talk.MOM_ROUNDS if self.sister else talk.MOM_ROUNDS_ALONE)[lap - 1]

    def mom_lines(self):
        return talk.MOM_COUCH

    def cheer(self):
        """It's the couch, not the table: just your mom, and your sister if she's home."""
        s = self.scene
        s.talk("mom", s.fresh(talk.MOM_CHEERS), s.x - 3.0, s.height, 0.7)
        return "Cleared it. Your sister claps." if self.sister else "Cleared it."


def awards(life):
    """Your mom reads them off the back of an envelope."""
    said = [f"Best hit of the week: you, {life.week_longest:g} seconds." if life.week_longest else "Best hit of the week: your mom."]
    said.append("Best excuse: your sister, for the nun thing.")
    if life.cables:
        said.append(f"Most cables: you, with {life.cables}." if life.cables > 1 else "Most cables: you, with one. It's early.")
    if life.ious:
        said.append(f"Most in debt: your sister, {life.ious} blunt{'s' * (life.ious > 1)}.")
    return " ".join(said)
