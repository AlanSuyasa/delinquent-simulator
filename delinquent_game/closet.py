"""The other things in the TVI's office: her computer, which needs help, a race on the braille
typewriter, and a closet of assistive technology from a thousand years ago that still works.

None of it needs the embosser running. None of it is illegal.
"""

from medbox_engine.menu import Action

from . import talk
from .scene import NAMES, Live
from .science import pick
from .sounder import LiveEntry

HER = 5.4  # where she sits
COMPUTER, CLOSET, TYPEWRITER, PHONE = 11.0, 14.0, 17.5, 19.6
RINGS = 6  # her desk phone rings this many times, then they hang up
CALL_BACK = (90.0, 180.0)  # seconds till they try again
FIXED, PAY, BLAME = 50, 100, 30  # points for fixing something, her pay in points, and what each wrong try costs

# What she says is wrong, then (what you try, what happens). The first one is what fixes it.
TICKETS = [
    ("It stopped talking to me. I've been clicking on it for an hour.", [
        ("Plug the speakers back in", "It says, speakers. It says everything it's been saying for an hour, all at once."),
        ("Restart the computer", "It installs forty one updates, and then it doesn't talk."),
        ("Turn the monitor off and on", "Neither of you can tell what that did."),
    ]),
    ("My screen reader says blank, blank, blank. Is it broken?", [
        ("Open a document that has something in it", "It reads her the document. She hadn't typed anything yet."),
        ("Turn the speech rate up", "Now it says blank much faster."),
        ("Agree with it", "Blank, you say. It says blank. You could do this all day."),
    ]),
    ("The internet is gone. It was here this morning.", [
        ("Tell her the window is only minimized", "There it is. She says it must have come back on its own."),
        ("Call the internet", "It rings for a while. Nobody picks up."),
        ("Unplug the box with the lights", "The whole school groans at once, from every direction."),
    ]),
    ("The printer printed forty copies of one letter A.", [
        ("Take her brailler off the keyboard", "It was leaning on the A. It has been leaning on it since Thursday."),
        ("Print a letter B", "Now there are forty copies of a letter B as well."),
        ("Tell her it's a reading assignment", "She believes it, and files them. The printer keeps going."),
    ]),
    ("I need a password with a capital, a number, a symbol and a feeling.", [
        ("Write one down in braille", "Nobody in the building can read it but the two of you. Best security in the district."),
        ("Use password one", "It says that's taken. By the principal."),
        ("Use the name of your dealer", "That's her own name. She looks at you for a while."),
    ]),
    ("Somebody from Microsoft is on the phone. He's very worried about me.", [
        ("Hang up on him", "He calls back. He's more worried. She hangs up on him herself, and enjoys it."),
        ("Read him the I E P", "Forty minutes later he's crying, and he still has her on the line."),
        ("Ask him for a hall pass", "He says he can do that, for two hundred dollars in gift cards."),
    ]),
    ("I put the paprika spreadsheet on the shared drive. The shared one.", [
        ("Rename it fractions", "Nobody will ever open it again."),
        ("Delete the shared drive", "Attendance is gone. So is the lunch menu. The spreadsheet had a backup."),
        ("Ask everybody not to look", "Three people hadn't known about it. Now they do."),
    ]),
    ("It says my caps lock is on. I don't feel any different.", [
        ("Press caps lock", "CAPS LOCK OFF, it says. She thanks it."),
        ("Tell her to type quieter", "She types quieter. IT DOESN'T HELP."),
        ("Shout back at it", "It can't hear you. The principal might."),
    ]),
]

# What you can put on the glass, and what the reading machine thinks it says.
PAGES = [
    ("The lunch menu", "Begin page. Toady's lunch. Pizza, or the otter thing. Milk. Milk. Milk. End page."),
    ("Your IEP", "Begin page. The student will read braille with ninety percent curiosity. The student will not be found in the bathtub. End page."),
    ("The box your Geek Bar came in", "Begin page. Warming. This product contains nicotine. Warming. Nicotine is an adhesive chemical. End page."),
    ("A page of Leviticus", "Begin page. And the goat shall bear upon him all their inquiries, unto a land not inhabited. And he shall let go the goat. End page."),
    ("Your hand", "Begin page. Five sausages. End page."),
    ("Nothing", "Begin page. End page. Thank you."),
    ("Another reading machine's manual", "Begin page. Do not place this manual in the machine. Do not place this manual in the machine. Do not. End page."),
]

# Five rows, top first, of letters whose shapes are nothing like each other.
SHAPES = {
    "L": ["1....", "1....", "1....", "1....", "11111"],
    "T": ["11111", "..1..", "..1..", "..1..", "..1.."],
    "V": ["1...1", "1...1", ".1.1.", ".1.1.", "..1.."],
    "X": ["1...1", ".1.1.", "..1..", ".1.1.", "1...1"],
    "H": ["1...1", "1...1", "11111", "1...1", "1...1"],
    "N": ["1...1", "11..1", "1.1.1", "1..11", "1...1"],
    "E": ["11111", "1....", "11111", "1....", "11111"],
    "I": ["1....", "1....", "1....", "1....", "1...."],
}
COLUMN = 0.17  # seconds
FELT_ALL, FELT_POINTS = 5, 75

KEY_DOTS = {"f": 1, "d": 2, "s": 3, "j": 4, "k": 5, "l": 6}
FIRST_TEN = {"a": "1", "b": "12", "c": "14", "d": "145", "e": "15", "f": "124", "g": "1245", "h": "125", "i": "24", "j": "245"}
CELLS = {
    **FIRST_TEN,
    **{chr(ord(c) + 10): d + "3" for c, d in FIRST_TEN.items()},
    **{c: FIRST_TEN[like] + "36" for c, like in zip("uvxyz", "abcde")},
    "w": "2456",
}
DOTS = {c: frozenset(map(int, d)) for c, d in CELLS.items()}
LETTERS = {d: c for c, d in DOTS.items()}
WORDS = ["yart", "cane", "mango", "jazz", "paprika", "goat", "fraction", "squirrel", "bell", "volume", "locker", "vape", "cough", "blunt", "quiz", "box"]
RACE = 4  # words


def dots(letter):
    return "dot 1" if letter == "a" else "dots " + " ".join(str(d) for d in sorted(DOTS[letter]))


# ----------------------------------------------------------------- her computer


def ticket(school):
    """The next thing that's wrong with it, as a menu."""
    says, tries = school.tickets[0]
    wrong = []
    school.talk("tvi", says, HER, 0.0)

    def attempt(k, happens):
        def fn(app):
            if k:
                wrong.append(k)
                app.ui("error")
                app.say(f"{happens} It still doesn't work.")
                return
            school.tickets.pop(0)
            pay = max(0, PAY - BLAME * len(wrong))
            school.day.score += FIXED + pay
            more = "She has another one." if school.tickets else "That's everything, for today."
            school.news = f"{happens} {FIXED + pay} points. {more}"
            app.pop(sound=False)

        return fn

    items = [Action(label, attempt(k, happens), sound=None) for k, (label, happens) in enumerate(tries)]
    school.rng.shuffle(items)
    # She says it out loud, so the screen reader doesn't have to say it over her.
    return Live(school, "Her computer" if school.app.grownup else f"Her computer. {says}", [*items, Action("Let her live with it", lambda app: app.pop(), sound=None)])


# ----------------------------------------------------------------- the closet


class Voice:
    """Something old, talking. It only says one thing at a time, and drops it for the next."""

    def __init__(self, scene, x=CLOSET):
        self.scene, self.x = scene, x
        self.coming = self.playing = None
        self.kept = {}

    def say(self, text):
        s = self.scene
        s.last_said = text
        if not s.app.grownup:
            s.app.say(text)
            return
        if text not in self.kept:
            self.kept[text] = s.reader.ahead(s.app.grownup, text, "machine", s.rng.randrange(1 << 32))
        self.coming = self.kept[text]

    def update(self):
        if self.coming and self.coming.done():
            self.stop()
            s = self.scene
            sound = self.coming.result()
            self.playing = s.engine.play_made(sound, **s.heard(self.x, 0.0, 0.75 * s.app.setting("adults")))
            s.app.captions.add(NAMES["machine"], s.last_said, sound.seconds)  # not worth keeping: it's mostly digits
            self.coming = None

    def stop(self):
        if self.playing is not None:
            self.scene.engine.stop(self.playing)
            self.playing = None


class Gadget:
    """Something you've got your hands on, while the day carries on around you."""

    def __init__(self, scene):
        self.scene = scene
        self.engine = scene.engine

    def resume(self, app):
        pass

    def key_up(self, app, key):
        pass

    def update(self, app, dt):
        self.scene.world(dt)
        if app.stack and app.stack[-1] is self:
            self.work(dt)

    def work(self, dt):
        pass


class Calculator(Gadget):
    """The first one that ever talked. It works things out in the order you type them."""

    SIGNS = {"+": "plus", "-": "minus", "*": "times", "x": "times", "/": "divided by"}
    MATURE = {69, 420, 8008, 80085, 5318008}

    def enter(self, app):
        self.app = app
        self.voice = Voice(self.scene)
        self.total, self.sign, self.typed = None, None, ""
        self.voice.say("Ready.")
        app.say("The talking calculator, 1975. It weighs as much as a brick. Type numbers, plus, minus, star and slash, and Enter for equals. C clears. Escape puts it back.")

    def leave(self, app):
        self.voice.stop()

    def work(self, dt):
        self.voice.update()

    def key(self, app, key):
        c = key.char or ""
        if key.name == "escape":
            app.pop()
        elif key.repeat:
            return
        elif key.name in ("return", "enter") or c == "=":
            self.equals()
        elif c.lower() == "c":
            self.total, self.sign, self.typed = None, None, ""
            self.voice.say("Clear.")
        elif c and (c in "0123456789" or c == "." and "." not in self.typed):
            if len(self.typed) >= 8:
                self.voice.say("Full.")
                return
            self.typed += c
            self.voice.say("Point." if c == "." else f"{c}.")
        elif c and c.lower() in self.SIGNS:
            if self.work_out():
                self.sign = c.lower()
                self.voice.say(self.SIGNS[self.sign] + ".")

    def work_out(self):
        """Do what's waiting. Returns whether it could."""
        if self.typed.strip("."):
            new = float(self.typed)
            if self.total is None or self.sign is None:
                self.total = new
            elif self.sign == "+":
                self.total += new
            elif self.sign == "-":
                self.total -= new
            elif self.sign in "*x":
                self.total *= new
            elif new == 0:
                self.total, self.sign, self.typed = None, None, ""
                self.voice.say("Error. Error. Error. Error.")
                self.scene.talk("tvi", "What the hell you ask it? That's from nineteen seventy five baby. It can't do all that.", HER, 0.0)
                return False
            else:
                self.total /= new
        self.sign, self.typed = None, ""
        if self.total is not None and abs(self.total) >= 1e8:
            self.total = None
            self.voice.say("Overflow.")
            return False
        return True

    def equals(self):
        if not self.work_out():
            return
        n = self.total or 0.0
        said = f"{abs(n):.4f}".rstrip("0").rstrip(".")
        self.voice.say(f"Equals {'minus ' if n < 0 and said != '0' else ''}{said}.")
        if n in self.MATURE:
            self.scene.talk("tvi", pick(self.scene.rng, talk.MATURE), HER, 0.0)


class Feeler(Gadget):
    types = True
    """It turned print into pins that buzzed against your fingertip. Here each row of pins has a
    pitch, so you can hear the shape go by."""

    def enter(self, app):
        self.app = app
        self.right = 0
        self.next()
        app.say(
            "The print feeler. You run a camera along a line of print, and pins buzz the shape into your finger. "
            f"High is the top of the letter, low is the bottom, and it goes by left to right. It's one of {', '.join(SHAPES)}. "
            "Type the letter. Space feels it again. Escape puts it back."
        )

    def next(self):
        self.letter = pick(self.scene.rng, [c for c in SHAPES if c != getattr(self, "letter", None)])
        self.feel(self.letter, 0.0 if self.right else 1.0)

    def feel(self, letter, late=0.0):
        self.columns = [[4 - r for r in range(5) if SHAPES[letter][r][c] == "1"] for c in range(5)]
        self.wait = late

    def work(self, dt):
        self.wait -= dt
        if not self.columns or self.wait > 0:
            return
        self.wait = COLUMN
        s = self.scene
        for row in self.columns.pop(0):
            self.engine.fx(f"pin{row}", **s.heard(s.x + 0.5 * (2 - len(self.columns)), s.height, 0.45))

    def key(self, app, key):
        c = (key.char or "").upper()
        if key.name == "escape":
            app.pop()
        elif key.repeat:
            return
        elif key.name == "space":
            self.feel(self.letter)
        elif c not in SHAPES:
            return
        elif c != self.letter:
            app.say(f"That's not {c}. Here it is again.")
            self.feel(self.letter, 1.3)
        else:
            self.right += 1
            said = f"{c}. {self.right} right."
            if self.right == FELT_ALL and not self.scene.felt:
                self.scene.felt = True
                self.scene.day.score += FELT_POINTS
                said += f" You can read print. Don't tell anybody. {FELT_POINTS} points."
            app.say(said)
            self.next()
            self.wait = 1.2


BEGIN_PAIGE = "Begin Paige? Already did. We been together. Why the machine all in my business."
BEGIN_PAIGE_AFTER = 1.2  # seconds after the machine's done


def begin_paige(school, text):
    """The first time it says "Begin page" after you start dating Paige (the user, 2027-01-01)."""
    from . import paige

    life = school.life
    moments = getattr(life, "moments", None)
    if not isinstance(moments, dict) or moments.get("begin_paige") or not paige.dating(life):
        return
    moments["begin_paige"] = True
    wait = 2.3 + 0.075 * len(text) + BEGIN_PAIGE_AFTER  # about as long as the machine takes to read it

    def say():
        if not school.jay(BEGIN_PAIGE):
            school.app.say("Begin page, it says. Begin Paige. You already did.", interrupt=False)

    school.soon(wait, say)


def reading_machine(school):
    def feed(text):
        def fn(app):
            school.engine.fx("scan", **school.heard(CLOSET, 0.0, 0.7))
            school.soon(2.3, lambda: school.talk("machine", text, CLOSET, 0.0, 0.8))
            begin_paige(school, text)

        return fn

    from . import story

    day = getattr(school, "day", None)
    box = story.flag(school.life, "vapes") or bool(day and day.owns("geekbar"))  # you've had one, so you've got its box
    pages = [(label, text) for label, text in PAGES if box or "Geek Bar" not in label]
    return Live(school, "The reading machine. It's the size of a washing machine, and it cost as much as a house. Put something on the glass.", [Action(label, feed(text), sound=None) for label, text in pages])


def talking_box(school):
    """Type anything at all, and it says it."""
    voice = Voice(school)
    voice.say("I am the talking box.")

    def done(app, text):
        voice.say(text[:200])

    class Box(LiveEntry):
        def update(self, app, dt):
            super().update(app, dt)
            voice.update()

        def leave(self, app):
            voice.stop()

    return Box(school, "The talking box. It plugs into a computer that isn't here any more. Type anything, and Enter makes it say it. Escape puts it back.", done, keep_open=True)


def closet(school):
    def take(make):
        return lambda app: app.push(make(school), sound=False)

    return Live(
        school,
        "The closet. It smells like warm dust.",
        [
            Action("The reading machine, the size of a washing machine", take(reading_machine), sound=None),
            Action("The talking box, that says whatever you type", take(talking_box), sound=None),
            Action("The talking calculator", take(Calculator), sound=None),
            Action("The print feeler", take(Feeler), sound=None),
            Action("A cane made of wood", lambda app: school.wooden_cane(), sound=None),
            Action("Shut the closet", lambda app: app.pop(), sound=None),
        ],
    )


# ----------------------------------------------------------------- the braille typewriter


class Race(Gadget):
    """Four words against the clock, on a real six-key braille typewriter: F D S and J K L."""

    def enter(self, app):
        self.app = app
        self.words = self.scene.rng.sample(WORDS, RACE)
        self.at = 0
        self.held, self.chord = set(), set()
        self.seconds = 0.0
        self.going = False
        self.missed = 0
        app.say(
            "The braille typewriter. F D S are dots 1 2 3, and J K L are 4 5 6. Press the dots of a letter together. "
            f"{RACE} words, and the clock starts when you do. Tab tells you the next letter. The first word is {self.words[0]}."
        )

    def work(self, dt):
        if self.going:
            self.seconds += dt

    def key(self, app, key):
        n = key.name
        if n == "escape":
            app.pop()
        elif key.repeat:
            return
        elif n == "tab":
            want = self.words[0][self.at]
            app.say(f"{self.words[0]}. {want}, {dots(want)}.")
        elif n in KEY_DOTS:
            self.held.add(n)
            self.chord.add(KEY_DOTS[n])

    def key_up(self, app, key):
        self.held.discard(key.name)
        if self.chord and not self.held:
            cell, self.chord = frozenset(self.chord), set()
            self.write(cell)

    def write(self, cell):
        s, word = self.scene, self.words[0]
        self.going = True
        want = word[self.at]
        last = cell == DOTS[want] and self.at + 1 == len(word)
        self.engine.perkins(last, **s.heard(s.x, s.height, 0.7))
        if cell != DOTS[want]:
            self.missed += 1
            self.app.say(f"{LETTERS.get(cell, 'Nothing')}. You want {want}.")
            return
        self.at += 1
        if not last:
            self.app.say(want)
            return
        self.words.pop(0)
        self.at = 0
        if self.words:
            self.app.say(f"{word}. Now {self.words[0]}.")
        else:
            self.finish()

    def finish(self):
        s, life = self.scene, self.scene.life
        said = f"{self.seconds:.1f} seconds, {self.missed} mistakes."
        if not life.braille or self.seconds < life.braille:
            said += " That's your best."
            life.braille = round(self.seconds, 1)
        else:
            said += f" Your best is {life.braille:g}."
        if s.raced:
            said += " Only the first one a day is worth anything."
        else:
            s.raced = True
            points = max(30, round(260 - 4 * self.seconds - 5 * self.missed))
            s.day.score += points
            said += f" {points} points."
        s.talk("tvi", pick(s.rng, talk.TYPED), HER, 0.0)
        s.news = said
        self.app.pop(sound=False)


# ----------------------------------------------------------------- her phone

# Everybody but the state: who it is, whose voice, what they say, and [(what you say, what happens, points)].
CALLS = [
    ("A mother", "lunch", "Hello, this is a parent. My son says he's only blind on Tuesdays. Is that covered?", [
        ("It's Wednesday. He's cured", "She cries a little. She says she knew that school was good.", 60),
        ("We'll need to see him on a Tuesday", "She writes that down. He's got a real problem now.", 50),
        ("Pretend to be the fax machine", "You do the whole thing, with the screech. She faxes you a casserole recipe.", 80),
    ]),
    ("A salesman", "seller", "Good news! I can put you in ten thousand sheets of braille paper, today, for the price of nine thousand!", [
        ("Is it flavored?", "There's a long pause. He says he'll have to check, and he sounds excited.", 70),
        ("We've gone digital", "He asks what that means. You don't know either.", 40),
        ("Send it to the principal", "Forty boxes arrive at the front office by lunch. You can hear him counting.", 90),
    ]),
    ("The district", "cop", "This is the district office. We're showing four hundred and twelve dollars of paprika.", [
        ("It's a sensory program", "He says that's beautiful, and approves it for next year.", 90),
        ("That's a typo. It's four thousand", "He fixes it. You've just quadrupled her budget.", 100),
        ("Who is this? How did you get this number?", "He apologizes, hangs up, and never calls again.", 50),
    ]),
]


def who_is_calling(school):
    if school.app.beat and (not school.life.state or school.rng.random() < 0.6):
        return "state"
    return pick(school.rng, CALLS)


def answer(school):
    if school.caller == "state":
        state_calls(school)
        return
    who, voice, says, tries = school.caller
    school.talk(voice, says, PHONE, 0.0, 0.5)

    def reply(happens, points):
        def fn():
            school.day.score += points
            return f"{happens} {points} points."

        return fn

    school.choose(f"You pick it up, in her voice. {who}.", *[(label, reply(happens, points)) for label, happens, points in tries])


def state_calls(school):
    """He only wants to know that a student is having a great time."""
    life = school.life
    k = min(life.state, len(talk.STATE_HELLO) - 1)
    school.talk("state", talk.STATE_HELLO[k], PHONE, 0.0, 0.5)

    def play(coast):
        def fn():
            fresh = life.coast != coast
            points = 100 + 50 * bool(life.coast and fresh)
            life.state += 1
            life.coast = coast
            life.save()
            school.day.score += points
            sound = school.reader.slow(school.app.beat, coast, school.rng.randrange(1 << 32))
            school.voices.append((sound, school.room, PHONE, 0.0, 0.6))
            words = talk.STATE_BALANCED if points > 100 else talk.STATE_COOL
            school.soon(12.0, lambda: school.talk("state", pick(school.rng, words), PHONE, 0.0, 0.6))
            return f"You hold the phone up to the speaker. {points} points."

        return fn

    def student():
        school.app.stack.pop()  # this menu
        school.talk("state", "Hello there. And how are you finding your braille?", PHONE, 0.0, 0.5)
        school.choose(
            "You put the student on. The student is you. What does he play them?",
            ("Something from the West Coast", play("west")),
            ("Something from the East Coast", play("east")),
        )

    def meeting():
        school.day.score += 20
        return "You say she's in an I E P meeting. He says he understands, and that he's sorry. 20 points."

    school.choose(
        "You pick it up, in her voice. It's the state.",
        ("Let me let you speak to a student", student),
        ("She's in an I E P meeting", meeting),
    )


# ----------------------------------------------------------------- your IEP

# What it says, and what that gets you, for today.
IEP = {
    "unseen": ("The student cannot be perceived.", "The principal has to be nearly on top of you to see you"),
    "leave": ("The student may leave any conversation.", "Helpers give up on you, and nobody begs in the bathroom"),
    "extended": ("The student requires extended time, for everything.", "Every break is 40 seconds longer"),
    "cough": ("The student's cough is a form of communication.", "Nobody may react to it"),
    "snacks": ("The student requires snacks.", "One at every bell, with points"),
}


def iep(school):
    def add(thing):
        def fn(app):
            school.iep = thing
            if thing == "extended":
                for p in school.day.periods:
                    if not p.room:
                        p.seconds += 40
            elif thing == "unseen":
                school.principal.sight *= 0.35
            elif thing == "leave":
                school.fiend = None
            school.engine.page(**school.heard(school.x, 0.0, 0.8))
            school.talk("tvi", pick(school.rng, talk.SIGNED), HER, 0.0)
            school.news = f"You add it, and she signs it without reading it. {IEP[thing][0]}"
            app.pop(sound=False)

        return fn

    return Live(
        school,
        "Your IEP, 60 pages. There's room for one more thing today.",
        [Action(f"{words} {what}", add(thing), sound=None) for thing, (words, what) in IEP.items()] + [Action("Leave it alone", lambda app: app.pop(), sound=None)],
    )
