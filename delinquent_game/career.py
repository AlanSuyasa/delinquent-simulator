"""A music career (the user, 2026-12-28: "go to Guitar Center and get gear and get good").

Buy an instrument at Guitar Center's counter and some gear to go with it. Get good by ear: it
plays a phrase, and you play it back, on the home row, A to semicolon, up the A minor pentatonic.
Practise at home, try one off the wall at Guitar Center, or pay for a lesson in the back. You only
get so much better in a day. Then play for money: busk on the strip, or take the stage at the De
Facto, once a night, for Big Mark's crowd.
"""

from medbox_engine.menu import Action

from . import rep, story
from .closet import Gadget
from .scene import Live
from .science import pick

# id: (what it is, points, what the salesman says about it)
GEAR = {
    "acoustic": ("A Yamaha FG800 acoustic guitar", 2000, "Solid spruce top. It's everybody's first guitar. Literally everybody. We sold four today."),
    "electric": ("A Squier Stratocaster", 2300, "Three pickups and a whammy bar you'll bend in a week."),
    "keyboard": ("A Yamaha PSR-E373 keyboard", 1800, "Sixty one keys, touch sensitive, and a demo song you'll hate by Tuesday."),
    "amp": ("A Fender Frontman 10G amp", 700, "Ten watts. Your mom will think it's a hundred."),
    "pedal": ("A Boss DS-1 distortion pedal", 550, "It's orange. Every pedalboard on earth has one of these."),
    "looper": ("A Boss RC-1 loop station", 1000, "Play something, step on it, and it plays it back forever. Like your little brother."),
    "mic": ("A Shure SM58 microphone", 1000, "You could hammer nails with it. People have. Don't."),
}
INSTRUMENTS = ("acoustic", "electric", "keyboard")
NAMES = {"acoustic": "the acoustic", "electric": "the electric", "keyboard": "the keyboard"}
# The home row, up the A minor pentatonic from the A below middle C.
KEYS = {"a": 57, "s": 60, "d": 62, "f": 64, "g": 67, "h": 69, "j": 72, "k": 74, "l": 76, ";": 79}
ROW = sorted(KEYS.values())
GAP = 0.36  # seconds between the notes of a phrase
DAILY = 10  # how much better you can get at one instrument in a day, short of a gig
BETTER = {"practice": 2, "try": 1, "lesson": 4, "busk": 1, "gig": 0}
GIG_BETTER = 3
GIG_PHRASES, GIG_MISSES = 6, 3
LESSON = 250  # points, in the back at Guitar Center
BUSK_MOST = 300  # points a day the strip will throw at you
OPEN_MIC = 25  # under this, Big Mark puts you on as the open mic
LEVELS = [(10, "you can barely hold it"), (25, "you know where the notes are"), (45, "you can play a song"),
          (70, "you're good"), (90, "you're really good"), (101, "you could go pro")]

CHEERS = ["Ayo! Ayo!", "Okay cane kid! Okay!", "Run it back!", "He's actually good?", "De Facto! De Facto!", "Somebody record this!",
          "Bro that's hard.", "Play it again!"]
BOOS = ["Booo! I'm kidding. Kind of.", "Tune it bro!", "That was a wrong note. I don't know music but that was wrong.",
        "Get the next one!", "It's okay! It's okay!"]
BUSKERS = ["Here you go little man.", "Keep it up.", "That's actually nice.", "I don't have cash. Here's a coupon.",
           "My son plays. He's worse.", "Do you take requests? No? Good."]
WALKS_PAST = ["Someone walks past without stopping.", "A woman stops, listens, and keeps going.", "A kid on a bike slows down, then doesn't."]


def skill(life, instrument):
    return int(life.music.get(instrument, 0))


def how_good(n):
    return next(words for top, words in LEVELS if n < top)


def length(life, instrument):
    """How long a phrase is: longer as you get better."""
    return min(8, 3 + skill(life, instrument) // 20)


def owned(life):
    return [i for i in INSTRUMENTS if i in life.gear]


def better_today(life, instrument):
    day, got = life.practiced.get(instrument, [0, 0])
    return got if day == life.day else 0


def get_better(life, instrument, n, capped=True):
    """You get better, up to DAILY a day unless it's a gig. Returns how much."""
    if capped:
        n = max(0, min(n, DAILY - better_today(life, instrument)))
    if n <= 0:
        return 0
    life.music[instrument] = min(100, skill(life, instrument) + n)
    if capped:
        life.practiced[instrument] = [life.day, better_today(life, instrument) + n]
    return n


def sound(life, instrument, midi):
    if instrument == "keyboard":
        return f"key{midi}"
    if instrument == "electric":
        return f"pwr{midi - 12}" if "pedal" in life.gear else f"egtr{midi}"  # the DS-1 turns every note into a power chord
    return f"gtr{midi}"


def standing(life):
    """What you'd tell somebody about your music."""
    mine = owned(life)
    if not mine:
        return "You don't play anything yet. Guitar Center has gear."
    parts = [f"On {NAMES[i]}, {how_good(skill(life, i))}" for i in mine]
    return ". ".join(parts) + "."


class Jam(Gadget):
    """It plays a phrase, you play it back.

    mode: practice (at home), try (off the wall at Guitar Center), lesson (in the back), busk (on
    the strip, for money) or gig (the De Facto's stage, for the crowd)."""

    types = True

    def __init__(self, scene, instrument, mode, x, done=None):
        super().__init__(scene)
        self.instrument, self.mode, self.x = instrument, mode, x
        self.done = done  # fn(how many you got, out of how many) at the end of a gig
        self.life = scene.life
        self.got = self.misses = self.played = 0
        self.mine, self.showing, self.phrase = [], [], []
        self.over = False

    def enter(self, app):
        self.app = app
        n = skill(self.life, self.instrument)
        how = {
            "practice": f"You pick up {NAMES[self.instrument]}.",
            "try": f"You take {NAMES[self.instrument]} off the wall. Nobody stops you.",
            "lesson": "The lesson room. A guy with a ponytail sits across from you and says nothing for a long time.",
            "busk": f"You set up with {NAMES[self.instrument]} and leave your backpack open on the sidewalk.",
            "gig": f"You're on. The beat drops out. It's you and {NAMES[self.instrument]}.",
        }[self.mode]
        app.say(f"{how} {how_good(n).capitalize()}. It plays a phrase, you play it back on the home row, A to semicolon, low to high. "
                "Space hears it again. Escape stops.")
        self.new_phrase(2.5)

    def new_phrase(self, late):
        r = self.scene.rng
        at = r.randrange(0, 5)
        self.phrase = [ROW[at]]
        while len(self.phrase) < length(self.life, self.instrument):
            at = max(0, min(len(ROW) - 1, at + r.choice([-2, -1, -1, 1, 1, 2])))
            if ROW[at] != self.phrase[-1]:
                self.phrase.append(ROW[at])
        self.show(late)

    def show(self, late=0.4):
        self.mine = []
        self.showing = [[late + k * GAP, midi] for k, midi in enumerate(self.phrase)]

    def play(self, midi, loud=0.7):
        s = self.scene
        s.engine.fx(sound(self.life, self.instrument, midi), **s.heard(self.x, 0.0, loud))

    def work(self, dt):
        for note in self.showing:
            note[0] -= dt
        while self.showing and self.showing[0][0] <= 0:
            _, midi = self.showing.pop(0)
            self.play(midi, 0.55)

    def key(self, app, key):
        n = key.name
        if key.repeat or self.over:
            return
        if n == "escape":
            self.stop()
            return
        if n == "space":
            self.show()
            return
        name = n if n in KEYS else (key.char or "").lower()
        if name in KEYS:
            self.showing = []
            self.play(KEYS[name])
            self.listen(KEYS[name])

    def listen(self, midi):
        self.mine.append(midi)
        if self.mine != self.phrase[: len(self.mine)]:
            self.missed()
        elif len(self.mine) == len(self.phrase):
            self.right()

    # ----------------------------------------------------------------- how it went

    def crowd(self, lines):
        s = self.scene
        from .arcade_crowd import stranger_voices

        s.talk(s.rng.choice(stranger_voices()), pick(s.rng, lines), self.x + s.rng.uniform(-4.0, 4.0), 0.0, 0.7, name="Somebody")

    def missed(self):
        self.mine = []
        self.misses += 1
        if self.mode == "gig":
            self.crowd(BOOS)
            if self.misses >= GIG_MISSES:
                self.finish()
                return
            self.app.say("Wrong note. The next one.")
            self.played += 1
            self.next_or_finish()
            return
        if self.misses >= 3:
            self.misses = 0
            self.app.say("Not that. A new one.")
            self.new_phrase(1.6)
            return
        self.app.say("Not quite. Again.")
        self.show(1.4)

    def right(self):
        s, life = self.scene, self.life
        self.got += 1
        self.played += 1
        self.misses = 0 if self.mode != "gig" else self.misses
        if self.mode == "gig":
            self.crowd(CHEERS)
            self.next_or_finish()
            return
        if self.mode == "busk":
            words = self.busked()
        else:
            gained = get_better(life, self.instrument, BETTER[self.mode])
            words = "Got it." if gained else "Got it. You're not getting any better today. Your fingers are done."
        s.day.score += 10
        life.save()
        self.app.say(words)
        story.event(s, "jam", mode=self.mode)
        self.new_phrase(2.0)

    def busked(self):
        s, life = self.scene, self.life
        get_better(life, self.instrument, BETTER["busk"])
        day, got = (life.busked + [0, 0])[:2]
        if day != life.day:
            got = 0
        if got >= BUSK_MOST or s.rng.random() < 0.35:
            return pick(s.rng, WALKS_PAST)
        cash = min(BUSK_MOST - got, 10 * s.rng.randint(1, 1 + skill(life, self.instrument) // 20))
        life.busked = [life.day, got + cash]
        s.day.score += cash
        story.event(s, "busk")
        s.talk("seller", pick(s.rng, BUSKERS), self.x + 1.5, 0.0, 0.7, name="Somebody walking by")
        return f"{cash} points in the case."

    def next_or_finish(self):
        if self.played >= GIG_PHRASES:
            self.finish()
        else:
            self.new_phrase(1.8)

    def finish(self):
        self.over = True
        self.app.pop(sound=False)
        if self.done:
            self.done(self.got, GIG_PHRASES)

    def stop(self):
        if self.mode == "gig":
            self.finish()
            return
        self.over = True
        self.app.pop(sound=False)
        self.app.say(f"You put {NAMES[self.instrument]} down. {how_good(skill(self.life, self.instrument)).capitalize()}.")


def gig_pay(life, instrument, got, out_of):
    """What Big Mark pays, and what it's worth: (pay in points, points for playing, rep)."""
    n = skill(life, instrument)
    base = 100 if n < OPEN_MIC else 200 + 10 * n
    pay = round(base * got / out_of)
    if "looper" in life.gear and got:
        pay = round(pay * 1.25)
    if "mic" in life.gear and got:
        pay += 100
    return pay, 40 * got, 5 + 3 * got


def pick_instrument(scene, title, mine, then, x):
    """A menu of instruments, and then playing one."""

    def go(i):
        def fn(app):
            scene.close_menus()
            then(i)

        return fn

    return Live(scene, title, [*[Action(f"{NAMES[i].capitalize()}, {how_good(skill(scene.life, i))}", go(i), sound=None) for i in mine],
                               Action("Never mind", lambda app: app.pop(), sound=None)])


def play(scene, instrument, mode, x, done=None):
    scene.held.clear()
    scene.engine.vape_release()
    scene.app.push(Jam(scene, instrument, mode, x, done), sound=False)


def counter_items(scene):
    """The gear, for Guitar Center's counter: [(words, fn)]."""
    life, day = scene.life, scene.day

    def buy(thing):
        def fn():
            name, price, _ = GEAR[thing]
            if thing in life.gear:
                return "You already have one. They'd sell you another. They'd love to."
            if day.cash < price:
                return f"It's {price} points, and you have {day.cash}."
            day.cash -= price
            life.gear.append(thing)
            life.save()
            story.event(scene, "gear", thing=thing)
            scene.talk("salesman", GEAR[thing][2], scene.x + 1.5, 0.0, 0.8)
            return f"{name}. It's yours. {day.cash} points left."

        return fn

    return [(f"{name}, {price} points", buy(thing)) for thing, (name, price, _) in GEAR.items() if thing not in life.gear]
