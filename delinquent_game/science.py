"""Science class: a preacher at the front, you in the back row, and a vape.

He reads the Bible, building up to a shout, then stops dead and looks round the room. You
play it by ear: his voice covers you, and his silence doesn't. Two things raise his
suspicion: seeing you at it while he's looking, and hearing you over his own voice.
"""

import random
from concurrent.futures import ThreadPoolExecutor

from medbox_engine.menu import Action, Info, Menu, Submenu

from . import bench, bible, buffers, vapes
from . import classmates
from .classmates import SEATS, Classmates
from .day import STRIKES, WORTH
from .subtitles import said_by

LENGTH = 180.0  # seconds of class
FRONT = 2.0  # where he reads from, in metres
SEAT = 10.0  # where you sit, at the back
BACK = 3.0  # how far the listener stands back
GRACE = 0.6  # after he stops, before he has looked up
WARY = 0.35  # suspicion at which he says something
BLUR = 10.0  # how many times faster class goes by when you're asleep
SNORED = 0.05  # how likely you are to be noticed, each second of that
RESTED = 40  # points for sleeping right through to the bell
TOLD = 25  # points lost for being told off
# Walking round the room (the user, 2026-12-26), while the teacher isn't teaching: grading papers.
FREE = ("grading",)  # when the teacher's sat down, and may have said you can get up
FREE_CHANCE = 0.5  # how often it's "walk around", not "do your work"
FREE_COVER = 0.45  # in free time whispering and walking are fine: only a cough or a big hit is heard
FREE_LONG = (60.0, 90.0)  # seconds of free time
SKIP = 60.0  # seconds of class that go by while you do your work
AISLE = (3.0, 13.0)  # how far you can walk, along the room
DESK = 0.65  # how near a desk you have to be to talk to whoever's in it
STRIDE, STRIDE_SECONDS = 1.0, 0.4
CIDS = {11: "marcus", 12: "aaliyah", 13: "ethan", 14: "jordan", 15: "nate", 8: "brianna", 16: "paige"}  # voices you can get to know

KEYS = [
    "Hold Backspace to pull, let go to breathe out. V changes vape",
    "He reads louder and louder, then stops dead and looks at the class. Be done by then",
    "While he shouts, nothing you do can be heard. While he's silent, everything can",
    "Turning pages, his eyes are down. Heads bowed, nobody can see you, but everybody can hear",
    "Hold Control to hold a cough in",
    "Riskier hits score more: double during a prayer, triple while he's looking. So does a blinker",
    "If he catches you, he takes that vape. Lose them both and you're done",
    "The kid on your right warns you when he's about to look up. That's always true",
    "Sometimes he sits down to grade papers, and says do your work, and time goes by, or you may walk around. Then Left and Right get you up, and Enter talks to whoever's desk you're at. Who's in class is different every time. Don't be too loud",
    "T whispers to whoever's beside you. P gets your phone out under the desk. Z puts your head down and sleeps",
    "Talking can be heard, a phone can be seen, and FaceTime in class is exactly as bad an idea as it sounds",
    "To get out of class, text Tyler where the vapes are. The principal runs off to look. Then press Escape, and walk out",
    "S says your score, the time left and how suspicious he is",
    "R says what he last said. W says what was last whispered to you",
    "Y tells the day, the date and the time",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    "Escape pauses",
]

OPENING = ["Open your science books. No. The other science book.", "Good morning, class. Today's lab is in the scriptures."]
WARNINGS = [
    "I hear something back there. Is that the Spirit, or is that you?",
    "Something in the back row is not of the Lord.",
    "I smell mango. There is no mango in this chapter.",
    "Somebody back there is breathing like the serpent.",
]
CAUGHT = ["Hand it over. That is a graven image.", "I rebuke that device. Give it here.", "The Lord sees you. And so do I. Give it."]
ANSWER = 0.35  # how often a fiery verse gets an amen
PRAYER = ["Let us bow our heads.", "Every head bowed. Every eye closed."]


def pick(rng, items):
    return items[rng.randrange(len(items))]


SLOW = ThreadPoolExecutor(1)  # for long things, like a whole band, that nobody should have to wait behind


class Reader:
    """Makes his lines ahead of time on other threads, so the game never waits for one. The kids
    have a thread of their own: their voices can only be made one at a time."""

    def __init__(self, make, rng):
        self.make = make  # fn(text, from fire, to fire, seed) -> a sound with `seconds`
        self.rng = rng
        self.pool = ThreadPoolExecutor(2)
        self.kids = ThreadPoolExecutor(1)

    def ahead(self, fn, *args):
        """Start making something. Returns a future."""
        return self.pool.submit(fn, *args)

    def kid(self, fn, *args):
        """The same, for one of the kids' lines."""
        return self.kids.submit(fn, *args)

    def slow(self, fn, *args):
        """The same, for something that takes a while."""
        return SLOW.submit(fn, *args)

    def line(self, text, a, b):
        return self.ahead(self.make, text, a, b, self.rng.randrange(1 << 32))

    def passage(self):
        """[(reference, words, from, to, the sound to come)]"""
        found = bible.passage(self.rng)
        return [
            (reference, words, a, b, self.line(words, a, b))
            for (reference, words), (a, b) in zip(found, bible.fires(len(found), self.rng))
        ]

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.kids.shutdown(wait=False, cancel_futures=True)


def looking(lesson):
    """The truth about the teacher."""
    if lesson.sees():
        return ["Yes. Shut up. Shut up.", "Bro, they're looking right at us."]
    if lesson.state == "prayer":
        return ["Everybody's eyes are shut, bro. Go."]
    return ["Nah. You're good.", "Not right now. Hurry up."]


def percent(lesson):
    if "geekbar" in lesson.gone or not lesson.day or "geekbar" not in lesson.day.left:
        return ["Percent of what? You don't have shit, bro."]
    return [f"Let me see. {round(lesson.day.left['geekbar'])} percent."]


# What you can whisper to whoever's beside you, and what they say back.
IN_CLASS = [
    ("Is the teacher looking?", looking),
    ("What percent am I on?", percent),
    ("Let me hit yours", ["Hell no. You left it wet last time.", "It's dead, bro. I've been hitting air since Tuesday.", "Bro, right now? Damn. No."]),
    ("What are we doing?", ["No fucking clue.", "I've been drawing the squirrel for twenty minutes.", "Surviving, bro."]),
    ("I'm geeked", ["Bro, I can tell. You're smiling at the wall.", "Be cool. Be so cool right now.", "Oh shit. Drink some water."]),
    ("How's the squirrel?", ["Outside the window. Right now. Don't turn your head.", "He took my granola bar. That's war, bro."]),
    ("Want to fight after school?", ["Fight who? Me? Bro, I bruise.", "I got your back. From far away."]),
]


class ClassMenu(Menu):
    """A menu that class carries on around."""

    def __init__(self, lesson, title, items):
        super().__init__(title, items)
        self.lesson = lesson

    def update(self, app, dt):
        self.lesson.world(dt)


class Science:
    tone = "classroom"
    in_class = True  # what kids you don't know can be asked (whispers.py)
    height = 0.0
    TOLD_OFF = ["The book of Proverbs has a word for you, and the word is sluggard.", "Eyes up here. The Lord isn't in your lap.", "Would you like to share that with the congregation?"]
    TITLE = "Science class"
    KEYS = KEYS
    OPENING, WARNINGS, CAUGHT = OPENING, WARNINGS, CAUGHT
    OPENED = "He told you to open your books."
    PASS = "They have all your vapes. He writes you a pass to go and see your TVI about your choices."
    HE, TAKES = "He's", "He takes the"
    RISKY = ("staring", "walking", "warning")  # when he can see you
    CHATTY = ("reading", "page", "grading")  # when anybody dares to whisper
    LOOKING = "lookout"  # what the kid beside you whispers when he's about to look up
    # When he sits down to grade (the user, 2026-12-26): either do your work, and time goes by, or walk about.
    DO_WORK = ["Do your work. Quietly. The Lord is grading you too.", "Read the next chapter to yourselves. In silence."]
    FREE_TIME = ["You may walk around. Don't be too loud.", "Stretch your legs. Fellowship. Quietly."]
    SIT_DOWN = ["Back to your seats, everybody.", "All right. Sit down. Eyes up here."]

    def __init__(self, make, kid=None, rng=random, reader=Reader, day=None, first="", late=False):
        self.had = False  # whether you came in with a vape
        self.day = day  # the school day this class is part of, or None to practise
        self.first = first  # said as you come in
        self.why = "You walk out of class."  # how it ended
        self.rang = False  # whether the bell ended it
        self.rng = rng
        self.reader = reader(make, rng)
        self.make = make
        self.kid = kid  # makes the classmates' voices, or None
        # On a real day, who's in class is different every time; to practise, it's the usual lot.
        self.kids = Classmates(kid, rng, self.reader, SEAT, BACK, classmates.roster(rng) if day else None)
        self.kids.namer = self.seat_name
        self.x = SEAT  # where you are along the room: at your desk, or up and walking
        self.walking = 0  # which way, while the arrow is down
        self.stride = 0.0
        self.by = None  # the desk you're beside
        self.talked_to = {}  # seat -> how many things you've said to them
        self.free = False  # whether the teacher said you can walk around
        self.after = ""  # what the teacher's announcement leads to: "work" or "free"
        self.clock = 0.0  # seconds of class so far
        self.until = {}  # who -> when what they're saying is over: one line at a time each
        self.choir = 0.0  # seconds of amen still to come, which covers you
        self.answer = False  # whether the class will say amen to this verse
        self.lookout = False  # whether you'll be told that he's about to look
        self.state = "waiting"
        self.t = 0.0  # seconds in this state
        self.long = 3.0  # how long this state lasts
        self.left = LENGTH
        self.coming = []  # [(seconds from now, fn)]
        self.lines = []  # the rest of this passage
        self.next = None  # the passage after it, being made
        self.speaking = None  # (sound id, from, to, seconds, so far)
        self.last_said = "Nothing yet."
        self.at_x = FRONT  # where he is standing
        self.passages = 0
        self.suspicion = 0.3 if late else 0.0  # he watched you come in
        self.warned = False
        self.phase = ""  # what the vape is doing
        self.pulled = 0.0
        self.risk = 1
        self.vape = ""
        self.coughing = 0.0  # seconds of cough still to come
        self.held_in = False
        self.held = set()
        self.gone = day.gone if day else set()  # vapes that were taken
        self.score = self.hits = 0
        self.longest = 0.0
        self.over = False
        self.life = None  # yours, if this is a real day
        self.desk = ""  # what you've got open under the desk: "phone" or "talk"
        self.phone_gone = False
        self.asides = []  # [(sound to come, which kid or None, how loud)]
        self.murmuring = self.murmur_loud = 0.0  # seconds of noise you're making, and how much
        self.asleep = False
        self.snore = self.noticed = 0.0

    # ----------------------------------------------------------------- the scene

    def enter(self, app):
        self.app = app
        self.engine = app.engine
        self.engine.room(**dict(bench.ROOMS)["Classroom"])
        self.engine.stand(SEAT, 0.0, BACK)
        self.had = bool(self.vapes())
        self.prepare()
        self.openers = [self.voice(pick(self.rng, self.OPENING), 0.2, 0.35)]
        self.kids.enter(app, self.soon)
        if self.day:
            self.left = self.day.remaining
        empty = "" if self.had else f" {self.nothing_on_you()}"
        app.say(f"{self.first}{self.TITLE}. You're in the back row.{empty} F1 for the keys.")

    def nothing_on_you(self):
        from . import story_lines

        return story_lines.NO_VAPES

    def prepare(self):
        """Whatever the first lesson needs, made ahead."""
        self.next = self.reader.passage()

    def voice(self, words, a, b):
        """The teacher saying something, going from one level of fire to another."""
        return self.reader.line(words, a, b)

    def resume(self, app):
        self.held.clear()
        if self.over:
            return
        if self.desk:  # class never stopped
            self.desk = ""
            return
        # He was cut off by the pause: he finds his place again.
        self.at_x = FRONT
        self.go("page", 1.5)
        app.say("Back to class.")

    def leave(self, app):
        self.quiet()
        self.kids.quiet()
        self.engine.vape_release()
        self.reader.close()
        self.engine.stand(0.0, 0.0, 0.0)
        bench.set_room(app, app.setting("room"))

    def key(self, app, key):
        n = key.name
        if key.repeat or self.over:
            return
        if self.asleep:
            self.wake()
            return
        self.held.add(n)
        if n in ("left", "right"):
            self.get_up(1 if n == "right" else -1)
        elif n in ("return", "enter") and self.x != SEAT:
            self.talk_to_desk()
        elif n == "escape":
            self.pause()
        elif n == "f1":
            self.stop_for_menu()
            app.push(Menu("Keys", [Info(k) for k in self.KEYS]))
        elif n == "backspace":
            self.pull()
        elif n == "v":
            self.change_vape(-1 if key.shift else 1)
        elif n == "t":
            self.talk_to_neighbor()
        elif n == "p":
            self.get_phone()
        elif n == "z":
            self.sleep()
        elif n == "s":
            app.say(self.status())
        elif n == "r":
            app.say(self.last_said)
        elif n == "w":
            app.say(self.kids.last)

    def key_up(self, app, key):
        if key.name == "backspace" and "backspace" in self.held:
            self.engine.vape_release()
        if key.name in ("left", "right") and self.walking == (1 if key.name == "right" else -1):
            self.walking = 0
        self.held.discard(key.name)

    # ----------------------------------------------------------------- walking round the room

    def seat_name(self, seat):
        """What to call whoever sits there: by name, if you know them."""
        voice = self.kids.voices[seat]
        if voice == classmates.DEVIN:
            from . import friends

            return "Devin" if friends.knows_devin(self.life) else "A kid"
        cid = CIDS.get(voice)
        if cid and self.life:
            from . import friends

            if friends.known(self.life, cid):
                return classmates.NAMED[voice]
        return "A girl with a flute" if voice == 16 else "A kid"

    def get_up(self, way):
        if self.x == SEAT and not (self.free and self.state in FREE):
            self.app.say(f"Not now. Sometimes when {self.HE.lower()[:-2]} sits down to grade, {self.HE.lower()[:-2]} lets you walk around.")
            return
        if self.desk:
            return
        self.walking = way
        self.step_round(way)

    def step_round(self, way):
        self.stride = STRIDE_SECONDS
        to = max(AISLE[0], min(AISLE[1], self.x + way * STRIDE))
        if to == self.x:
            self.engine.tap("wood", 0.3, **self.heard(self.x + way * 0.5, 0.0, 0.4))
            self.app.say("The wall." if way > 0 else "The front desks.")
            return
        if self.x == SEAT:
            self.app.say("You get up.", interrupt=False)
        self.x = to
        self.kids.seat = to
        self.engine.stand(self.x, 0.0, BACK)
        self.engine.step("tile", "sneakers", 0.5)
        if abs(self.x - SEAT) < 1e-6:
            self.x, self.walking, self.by = SEAT, 0, None
            self.app.say("You sit back down.")
            return
        near = min(range(len(SEATS)), key=lambda k: abs(SEATS[k][1] - self.x))
        if abs(SEATS[near][1] - self.x) <= DESK:
            if near != self.by:
                self.by = near
                self.app.say(f"{self.seat_name(near)}'s desk.", interrupt=False)
        else:
            self.by = None

    def sit_back_down(self):
        self.x, self.walking, self.by = SEAT, 0, None
        self.kids.seat = SEAT
        self.engine.stand(SEAT, 0.0, BACK)

    def walk_round(self, dt):
        if self.walking:
            self.stride -= dt
            if self.stride <= 0:
                self.step_round(self.walking)
        if self.state not in FREE and self.free:
            self.free = False  # free time is over: back to your seat, and that's all
            if self.x != SEAT:
                self.put_down()
                self.sit_back_down()
                if self.state not in ("warning", "caught"):
                    self.interrupt(pick(self.rng, self.SIT_DOWN), "warning", (0.3, 0.4))
                self.app.say("Free time's over. You go back and sit down.", interrupt=False)

    # ----------------------------------------------------------------- the teacher sits down

    def sit_down(self, free=None):
        """The teacher sits down to grade, and says either do your work, or walk around (free: force one)."""
        if free is None:
            free = self.rng.random() < FREE_CHANCE
        words = pick(self.rng, self.FREE_TIME if free else self.DO_WORK)
        self.after = "free" if free else "work"
        self.remark = (words, 0.3, 0.4, self.voice(words, 0.3, 0.4))
        self.go("announcing")

    def do_announcing(self):
        if self.remark:
            words, a, b, sound = self.remark
            if sound.done():
                self.speak(sound.result(), words, a, b, True)
                self.remark = None
            return
        if self.speaking:
            return
        if self.after == "work":
            self.skip()
        else:
            self.free = True
            self.app.say("Left and Right get you up. Enter talks to whoever's desk you're at. Not too loud.", interrupt=False)
            self.grading(self.rng.uniform(*FREE_LONG))

    def skip(self):
        """You do your work, and time goes by."""
        if self.day:
            gone = max(0.0, min(SKIP, self.day.remaining - 8.0))
            self.day.t += gone
            self.left = self.day.remaining
        else:
            gone = max(0.0, min(SKIP, self.left - 8.0))
            self.left -= gone
        self.app.tell(f"You do your work. {int(gone)} seconds go by.")
        self.after_work()

    def after_work(self):
        self.go("page", 1.5)
        self.turn_pages()

    def grading(self, long):
        self.shuffle = 0.0
        self.lookout = self.rng.random() < 0.5
        self.go("grading", long)
        self.soon(self.rng.uniform(2.0, 5.0), lambda: self.chat("idle"))

    def talk_to_desk(self):
        if self.by is None:
            self.app.say("Nobody's desk here.")
            return
        self.converse(self.by, self.desk_topics(self.by), CIDS.get(self.kids.voices[self.by]))

    def desk_topics(self, seat):
        """What you can whisper to them: a classmate you can get to know has their own things."""
        from . import friends, paige, whispers

        voice = self.kids.voices[seat]
        cid = CIDS.get(voice)
        day = self.life.day if self.life else 0
        if voice == classmates.DEVIN:
            if friends.knows_devin(self.life):
                return IN_CLASS
            return IN_CLASS[:2] + whispers.topics(whispers.kind_of("devin", day), friends.meet_devin)
        if not cid or not self.life:  # somebody you don't know, their own way today
            return IN_CLASS[:2] + whispers.topics(whispers.kind_of(f"{voice}:{seat}", day))
        from .phone import prune

        contact = paige.talking(self) if cid == "paige" else friends.talking(self, friends.BY_ID[cid])
        return prune(contact.topics, lambda t: t[0] != "Can I get your number?" or cid == "paige") + IN_CLASS[:2]

    def converse(self, seat, topics, cid=None):
        """Whispering with whoever's in that seat: one line from them at a time."""
        name = self.seat_name(seat)

        def say(topic):
            def fn(app):
                if any(a[1] == seat for a in self.asides):
                    app.say("Let them finish.")
                    return
                self.murmuring, self.murmur_loud = 1.4, 0.22
                replies = topic[1](self) if callable(topic[1]) else topic[1]
                reply = pick(self.rng, [r for r in replies if r != self.kids.last] or replies)
                sound = self.kids.answer(reply, seat)
                if sound:
                    self.asides.append((said_by(sound, self.seat_name(seat), reply), seat, 0.5))
                else:
                    app.say(reply)
                self.talked_to[seat] = self.talked_to.get(seat, 0) + 1
                if cid and self.life and self.talked_to[seat] == 2:
                    from . import friends, paige

                    paige.talked(self.life) if cid == "paige" else friends.talked(self.life, cid)

            return fn

        from .phone import items

        said = items(topics, lambda t: Action(t[0], say(t), sound=None), lambda title, i: ClassMenu(self, title, i))
        self.under_the_desk("talk", ClassMenu(self, f"Whisper to {name}", said))

    def stop_for_menu(self):
        self.held.clear()
        self.engine.vape_release()
        self.quiet()
        self.kids.quiet()
        self.choir = 0.0
        self.lines = []
        self.coming = []

    def pause(self):
        self.stop_for_menu()
        from .scene import saving_school

        school = saving_school(self.app) if self.day else None

        def leave(app):
            app.stack.pop()
            app.pop()

        self.app.push(
            Menu(
                "Paused",
                [
                    Action("Carry on", lambda app: app.pop(), sound=None),
                    Submenu("Keys", lambda: Menu("Keys", [Info(k) for k in self.KEYS])),
                    Action("Walk out of class" if self.day else "Leave class", leave, sound=None),
                    *([Action("Save and stop here", school.save_and_stop, sound=None)] if school else []),
                ],
            )
        )

    def status(self):
        left = int(max(0.0, self.left))
        s = self.suspicion
        how = "not suspicious" if s < 0.1 else "a little suspicious" if s < WARY else "suspicious" if s < 0.7 else "about to come down on you"
        caught = f" Caught {self.day.strikes} of {STRIKES}." if self.day else ""
        return f"{self.score} points, {self.hits} hits. {left // 60}:{left % 60:02} left. {self.HE} {how}.{caught}"

    # ----------------------------------------------------------------- time

    def update(self, app, dt):
        if self.over:
            return
        if self.asleep:
            self.doze(dt)
            return
        self.murmuring = max(0.0, self.murmuring - dt)
        self.clock += dt
        self.hear_asides()
        self.t += dt
        self.left -= dt
        if self.day:
            self.rang = self.day.tick(dt) == "bell"
            self.left = 0.0 if self.rang else self.day.remaining
        self.choir = max(0.0, self.choir - dt)
        due = [c for c in self.coming if c[0] <= dt]
        self.coming = [(s - dt, fn) for s, fn in self.coming if s > dt]
        for _, fn in due:
            fn()
        if self.speaking:
            sound, a, b, seconds, so_far = self.speaking
            self.speaking = (sound, a, b, seconds, so_far + dt) if so_far + dt < seconds else None
        self.watch_vape(dt)
        self.judge(dt)
        self.walk_round(dt)
        if self.over:
            return
        if self.left <= 0:
            self.bell()
        else:
            getattr(self, "do_" + self.state)()

    def go(self, state, long=0.0):
        self.state, self.t, self.long = state, 0.0, long

    def soon(self, seconds, fn):
        self.coming.append((seconds, fn))

    # ----------------------------------------------------------------- the preacher

    def from_him(self, loud):
        """Where he is, and the gain that makes him this loud at your seat. He carries: a
        voice from the front of the room is only a bit quieter than one beside you."""
        away = ((self.at_x - self.x) ** 2 + BACK**2) ** 0.5
        return dict(gain=loud * away**1.1 * (BACK / away) ** 0.3, pos=(self.at_x, 0.0, 1.7))

    def speak(self, sound, words, a, b, aimed=False):
        self.quiet()
        self.last_said = words
        self.app.heard("The teacher", words, sound.seconds, aimed)
        self.speaking = (self.engine.play_made(sound, **self.from_him(0.95 * self.app.setting("adults"))), a, b, sound.seconds, 0.0)

    def quiet(self):
        if self.speaking:
            self.engine.stop(self.speaking[0])
            self.speaking = None

    def fire(self):
        """How worked up he is right now, or None if he isn't speaking."""
        if not self.speaking:
            return None
        _, a, b, seconds, so_far = self.speaking
        return a + (b - a) * min(1.0, so_far / seconds) ** 1.4

    def chat(self, kind):
        """Something stupid from a classmate, if this is a moment they'd dare."""
        if self.state in self.CHATTY:
            self.kids.whisper(kind)

    def amen(self):
        """The whole class, in unison."""
        self.choir = self.kids.amen()

    def do_waiting(self):
        if self.openers and self.openers[0].done():
            self.speak(self.openers.pop().result(), self.OPENED, 0.2, 0.35, True)
        elif not self.openers and not self.speaking:
            self.begin()

    def begin(self):
        self.go("page", 2.0)
        self.turn_pages()

    def turn_pages(self):
        self.at_x = FRONT
        for k in range(self.rng.randrange(1, 4)):
            self.soon(0.3 + 0.55 * k, lambda: self.engine.page(**self.from_him(1.0)))

    def ended(self):
        """Whether there's no point in going on."""
        if self.day and self.day.why_over:
            self.finish(self.day.why_over)
            return True
        if self.had and not self.vapes():  # taken just now, not before you came in
            if self.day:
                self.day.hall_pass = True
                self.finish(self.PASS)
            else:
                self.finish("All your vapes are gone.")
            return True
        return False

    def do_page(self):
        if self.ended():
            return
        if self.t < self.long or not all(line[4].done() for line in self.next):
            return
        self.lines, self.next = self.next, self.reader.passage()
        self.passages += 1
        self.answer = False
        self.lookout = self.rng.random() < 0.4
        if self.rng.random() < 0.35:
            self.soon(self.rng.uniform(1.5, 5.0), lambda: self.chat("idle"))
        self.go("reading")

    def do_reading(self):
        if self.speaking:
            self.t = 0.0
            self.watch_out()
        elif self.lines:
            if self.answer:
                if self.t >= 0.15:
                    self.answer = False
                    self.amen()
            elif self.t >= 0.35 and self.choir <= 0:  # a breath between verses
                reference, words, a, b, sound = self.lines.pop(0)
                self.speak(sound.result(), f"{reference}. {words}", a, b)
                self.answer = bool(self.lines) and b >= 0.4 and self.rng.random() < ANSWER
                self.t = 0.0
        else:
            # His fist comes down, and then there's nothing.
            self.engine.tap("wood", 1.0, **self.from_him(1.0))
            self.go("staring", self.rng.uniform(2.5, 5.0))

    def up_to_something(self):
        """Whether there's anything to put away (the user, 2026-12-29: they said put it away when you
        weren't even hitting it): a vape at your mouth, smoke coming out, a cough, the phone out."""
        return self.phase in ("pulling", "exhaling") or self.coughing > 0 or self.desk == "phone"

    def watch_out(self):
        """He is on his last line. The kid beside you sees it coming, and always says so if
        you're in the middle of a pull."""
        _, _, _, seconds, so_far = self.speaking
        if self.lines or not 1.0 < seconds - so_far < 2.8 or self.lookout is None:
            return
        if (self.phase == "pulling" or self.lookout and self.up_to_something()) and self.kids.whisper("lookout", 0.5):
            self.lookout = None

    def do_staring(self):
        if self.t < self.long:
            return
        if self.suspicion >= 0.5 and self.at_x == FRONT:
            self.walk()
        elif self.passages > 1 and self.rng.random() < 0.3:
            self.prayer = self.reader.line(pick(self.rng, PRAYER), 0.25, 0.15)
            self.go("calling")
        elif self.passages > 1 and self.rng.random() < 0.35:
            self.grade_papers()
        else:
            self.go("page", self.rng.uniform(1.5, 3.0))
            self.turn_pages()

    def grade_papers(self):
        """He sits down with a pile of papers (the user, 2026-12-26)."""
        self.at_x = FRONT
        self.app.say(f"{self.HE[:-2]} sits down to grade papers.", interrupt=False)
        self.sit_down()

    def do_grading(self):
        if self.t >= self.shuffle:
            self.shuffle = self.t + self.rng.uniform(1.2, 3.0)
            self.engine.page(**self.from_him(0.8))
        if self.lookout is not None and self.long - self.t < 1.8 and (self.phase == "pulling" or self.lookout and self.up_to_something()):
            if self.kids.whisper(self.LOOKING, 0.6):
                self.lookout = None
        if self.t >= self.long:
            self.engine.tap("wood", 0.4, **self.from_him(0.8))  # the pen goes down
            self.go("staring", self.rng.uniform(2.5, 4.5))

    def walk(self):
        """Down the aisle in his hard shoes, a look at you, and back again."""
        steps, gap = 5, 0.6
        self.kids.whisper("coming", 0.4)

        def stride(x):
            self.at_x = x
            self.engine.step("tile", "dress", 0.45, **self.from_him(0.8))

        for k in range(steps):
            near = FRONT + (k + 1) * 1.2
            self.soon(gap * (k + 1), lambda x=near: stride(x))
            self.soon(gap * (2 * steps + 3 - k), lambda x=near - 1.2: stride(x))
        self.go("walking", gap * (2 * steps + 4))

    def do_walking(self):
        if self.t >= self.long:
            self.at_x = FRONT
            self.go("page", 1.5)
            self.turn_pages()

    def do_calling(self):
        if self.prayer:
            if self.prayer.done():
                self.speak(self.prayer.result(), "He asked you all to bow your heads.", 0.25, 0.15)
                self.his_amen = self.reader.line("Amen.", 0.4, 0.4)
                self.prayer = None
        elif not self.speaking:
            self.go("prayer", self.rng.uniform(7.0, 11.0))

    def do_prayer(self):
        if self.t >= self.long and self.his_amen.done():
            sound = self.his_amen.result()
            self.speak(sound, "Amen.", 0.4, 0.4)
            self.go("page", sound.seconds + 2.5)
            self.soon(sound.seconds + 0.15, self.amen)
            self.soon(sound.seconds + 1.2, self.turn_pages)

    def interrupt(self, words, state, fire=(0.4, 0.55)):
        """He breaks off to say something to the back row."""
        self.quiet()
        self.lines = []
        self.coming = []
        self.remark = (words, *fire, self.voice(words, *fire))
        self.go(state)

    def do_warning(self):
        if self.remark:
            words, a, b, sound = self.remark
            if sound.done():
                self.speak(sound.result(), words, a, b, True)
                self.remark = None
        elif not self.speaking:
            self.go("staring", self.rng.uniform(2.0, 3.5))

    def do_caught(self):
        if self.remark:
            self.do_warning()
        elif not self.speaking:
            self.go("page", 0.0 if not self.vapes() else 2.5)
            self.turn_pages()
            self.soon(1.2, lambda: self.chat("caught"))

    # ----------------------------------------------------------------- you

    def vapes(self):
        owned = self.day.left if self.day else vapes.START  # the ones you have (vapes.owned)
        return [(i, name) for i, name in self.engine.vapes() if i in owned and i not in self.gone]

    def current(self):
        """The vape in your hand: your choice, unless he has taken it."""
        chosen = bench.vape_id(self.app)
        have = [i for i, _ in self.vapes()]
        return chosen if chosen in have else have[0] if have else None

    def change_vape(self, way=1):
        have = self.vapes()
        owned = self.day.left if self.day else vapes.START
        taken = any(i in owned for i in self.gone)  # not if you never had any (the user, 2026-12-29)
        if len(have) < 2:
            if not have:
                self.app.say("They took them all." if taken else self.nothing_on_you())
            else:
                self.app.say(f"You only have the {have[0][1]} left." if taken else f"You only have the {have[0][1]}.")
            return
        mine = [i for i, _ in have]
        now = mine[(mine.index(self.current()) + way) % len(mine)]
        self.app.set_setting("vape", [i for i, _ in self.engine.vapes()].index(now))
        self.app.say(dict(have)[now])

    def pull(self):
        vape = self.current()
        if vape is None:
            self.app.say(self.nothing_on_you())
            return
        if self.phase or self.state == "caught" or self.coughing > 0:
            return
        if self.day and not self.day.works(vape):
            self.app.say("Nothing comes out. It's dead.")
            return
        self.vape = vape
        self.pulled = 0.0
        self.risk = 1
        self.engine.vape_press(vape)

    def watch_vape(self, dt):
        phase = self.engine.vape_phase()
        if phase == "pulling":
            self.pulled += dt
            if self.day and self.day.drain(self.vape, dt):
                self.engine.vape_release()
                self.app.say("It died.")
                self.app.spent(self.vape)
            self.app.toke(self.vape, dt)
        if phase and self.state in self.RISKY:
            self.risk = 3
        elif phase and self.state == "prayer":
            self.risk = max(self.risk, 2)
        if self.phase and not phase:
            self.breathed_out()
        self.phase = phase
        self.coughing = max(0.0, self.coughing - dt)

    def breathed_out(self):
        """The hit is over. It counts, unless he caught you at it."""
        if self.state == "caught" or self.pulled < 0.3:
            return
        blinker = self.pulled >= self.engine.blinker_seconds()
        if self.day:
            points = self.day.hit(self.vape, self.pulled, self.risk * self.app.focus(), blinker)
        else:
            points = round(self.pulled * (vapes.worth(self.day, self.vape) if self.day and self.vape in vapes.VAPES else WORTH[self.vape]) * self.risk * self.app.focus() * (1.5 if blinker else 1.0))
        self.score += points
        self.hits += 1
        self.longest = max(self.longest, self.pulled)
        self.app.say(f"{points}", interrupt=False)
        if blinker or self.rng.random() < bench.cough_chance(self.vape, self.pulled):
            self.held_in = bool(self.held & {"left ctrl", "right ctrl"})
            strength = min(1.0, self.pulled / (5.0 if self.vape == "yart" else 9.0))
            self.coughing = self.engine.cough(strength, self.held_in, gain=bench.COUGH)
        if blinker or self.pulled > 2.5:
            self.soon(self.coughing + 0.5, lambda: self.chat("geeked"))

    # ----------------------------------------------------------------- not paying attention

    def busy(self):
        """Whether you've got your hands or your mouth full."""
        return bool(self.phase) or self.coughing > 0 or self.state in ("caught", "warning", "asking")

    def world(self, dt):
        """Class goes on around whatever you're doing under the desk."""
        self.update(self.app, dt)

    def put_down(self):
        """Shut whatever is open over the class, without reading anything."""
        while self.desk and self.app.stack[-1] is not self:
            self.app.stack.pop()
        self.desk = ""

    def under_the_desk(self, kind, menu):
        self.held.clear()
        self.desk = kind
        self.app.push(menu, sound=False)

    def get_phone(self):
        if self.busy():
            self.app.say("Not right now.")
        elif self.phone_gone:
            self.app.say("They have your phone. You get it back at the bell.")
        elif not self.app.phone or not self.day:
            self.app.say("Your phone's in your bag.")
        else:
            self.under_the_desk("phone", self.app.phone.menu(self))

    def talk_to_neighbor(self):
        """Whoever's beside you today. Not always Devin."""
        if self.busy():
            self.app.say("Not right now.")
            return
        self.converse(0, self.desk_topics(0), CIDS.get(self.kids.voices[0]))

    def buzzed(self):
        """Your phone went off."""
        self.murmuring, self.murmur_loud = 0.8, 0.25

    def heard(self, x, height, loud):
        return dict(gain=loud * BACK**1.1, pos=(x, 0.0, 1.2))

    def talk(self, who, text, x, height, loud=0.6, name="Your phone", phone=True):
        """Somebody on FaceTime. In class. Out loud."""
        self.last_said = text
        grown = isinstance(who, str)
        make = self.app.grownup if grown else self.app.classmate
        self.murmuring, self.murmur_loud = 2.5, 0.75
        if not make:
            self.app.say(text, interrupt=False)
            return
        from .scene import on_the_phone

        if phone is not None and phone is not False:
            make = on_the_phone(self.app, make, phone)  # a call: G.722, and the line
        seed = self.rng.randrange(1 << 32)
        sound = self.reader.ahead(make, text, who, seed) if grown else self.reader.kid(make, text, who, 0, 70, seed)
        self.asides.append((said_by(sound, name, text), None, loud))

    def hear_asides(self):
        """Whatever's ready, but one line at a time from each of them."""
        for aside in [a for a in self.asides if a[0].done()]:
            if self.until.get(aside[1], -1.0) > self.clock:
                continue
            self.until[aside[1]] = self.clock + aside[0].result().seconds + 0.1
            self.asides.remove(aside)
            sound, who, loud = aside
            name, text, aimed = sound.line
            self.app.heard(name, text, sound.result().seconds, aimed)
            if who is None:
                self.engine.play_made(sound.result(), **self.heard(self.x, 0.0, loud * self.app.setting("adults")))
            else:
                self.kids.play(who, sound.result(), loud)

    # ----------------------------------------------------------------- sleeping

    def sleep(self):
        if self.busy():
            self.app.say("Not right now.")
            return
        self.stop_for_menu()
        self.asides = []
        self.asleep, self.snore, self.noticed = True, 1.0, 1.0
        from . import story

        story.event(self, "asleep")
        self.app.say("You put your head down. Any key wakes you up.")

    def doze(self, dt):
        """Class goes by in a blur, unless somebody hears you."""
        blur = dt * BLUR
        if self.day:
            self.rang = self.day.tick(blur) == "bell"
            self.left = 0.0 if self.rang else self.day.remaining
        else:
            self.left -= blur
        self.app.sober_up(min(1.0, blur / 120.0))
        if self.day and self.day.why_over:
            self.finish(self.day.why_over)
            return
        if self.left <= 0:
            self.earn(RESTED)
            self.engine.bell(2.2)
            self.finish(f"The bell wakes you up. You feel great. {RESTED} points.")
            return
        self.snore -= dt
        if self.snore <= 0:
            self.snore = self.rng.uniform(2.2, 2.9)
            self.engine.fx("snore", **self.heard(SEAT, 0.0, 0.5))
        self.noticed -= dt
        if self.noticed <= 0:
            self.noticed = 1.0
            if self.rng.random() < SNORED:
                self.asleep = False
                self.told_off("sleep")

    def wake(self):
        self.asleep = False
        self.at_x = FRONT
        self.go("page", 1.5)
        self.app.say("You wake up.")

    def earn(self, points):
        self.score += points
        if self.day:
            self.day.score += points

    def told_off(self, over):
        """Caught, but not with a vape."""
        self.put_down()
        self.suspicion, self.warned = 0.2, False
        self.at_x = FRONT
        self.interrupt(pick(self.rng, self.TOLD_OFF), "caught", (0.5, 0.7))
        if self.day:
            self.day.lose(TOLD)
        self.score = max(0, self.score - TOLD)
        what = {"phone": "Your phone's gone until the bell.", "sleep": "You were snoring."}.get(over, "The whole class turns round.")
        self.phone_gone = self.phone_gone or over == "phone"
        self.app.tell(f"Caught. {what} You lose {TOLD} points.")

    # ----------------------------------------------------------------- getting caught

    def noise(self):
        """How loud you are, 0 to 1."""
        loud = 0.0
        yart = self.vape == "yart"
        if self.phase == "pulling":
            loud = (0.2 if yart else 0.12) + 0.05 * self.pulled
            if self.pulled >= self.engine.blinker_seconds():
                loud += 0.3
        elif self.phase == "exhaling":
            loud = 0.28 if yart else 0.18
        if self.coughing > 0:
            loud = max(loud, 0.4 if self.held_in else 0.95)
        if self.murmuring > 0:
            loud = max(loud, self.murmur_loud)
        return loud

    def cover(self):
        """How loud a noise the room hides, 0 to 1."""
        fire = self.fire()
        if fire is not None:
            hides = 0.25 + 0.8 * fire
        else:
            hides = {"prayer": 0.0, "staring": 0.05, "walking": 0.05}.get(self.state, 0.15)
        if self.free and self.state in FREE:
            hides = max(hides, FREE_COVER)
        return max(hides, 0.5) if self.choir > 0 else hides

    def sees(self):
        """Whether he is looking at the class."""
        return self.state in ("warning", "walking") or (self.state == "staring" and self.t > GRACE)

    def judge(self, dt):
        if self.state in ("waiting", "caught"):
            return
        rate = 1.1 * max(0.0, self.noise() - self.cover())
        if self.sees():
            # Breath on its way out is easier to miss than a vape at your lips.
            rate += {"pulling": 0.7, "exhaling": 0.3}.get(self.phase, 0.0)
            if self.desk == "phone":
                rate += 0.45
        self.suspicion += (rate if rate > 0 else -0.03) * dt
        self.suspicion = max(0.0, self.suspicion)
        if self.suspicion >= 1.0:
            self.catch()
        elif self.suspicion >= WARY and not self.warned:
            self.warned = True
            self.interrupt(pick(self.rng, self.TOLD_OFF if self.desk and not self.phase else self.WARNINGS), "warning")
        elif self.suspicion < 0.15:
            self.warned = False

    def catch(self):
        if self.app.ghost:
            self.suspicion = 0.0
            return
        vape = self.vape if self.vape and self.vape not in self.gone else self.current()
        if vape is None or (not self.phase and self.coughing <= 0 and (self.desk or self.murmuring > 0)):
            self.told_off(self.desk)
            return
        self.put_down()
        if self.day:
            self.day.caught(vape)
        else:
            self.gone.add(vape)
        self.pulled = 0.0  # this one doesn't count
        self.engine.vape_release()
        self.suspicion = 0.2
        self.warned = False
        self.at_x = FRONT
        self.interrupt(pick(self.rng, self.CAUGHT), "caught", (0.6, 0.9))
        name = dict(self.engine.vapes())[vape]
        self.app.tell(f"Caught. {self.TAKES} {name}.")

    # ----------------------------------------------------------------- the end

    def threw_up(self):
        if self.over:
            return
        if self.day:
            self.day.hall_pass = True
            self.day.score += 40
        self.finish("You throw up in the back row. Nobody has ever been sent out of a class so fast. 40 points, and a pass to the nurse, who isn't in.")

    def bell(self):
        self.engine.bell(2.2)
        self.finish("The bell.")

    def finish(self, why):
        self.over = True
        self.put_down()
        self.quiet()
        self.kids.quiet()
        self.engine.vape_release()
        if self.day:
            self.why = why
            self.app.pop(sound=False)
            return
        best = int(self.app.setting("best_science"))
        record = self.score > best
        if record:
            self.app.set_setting("best_science", self.score)
        hits = "1 hit" if self.hits == 1 else f"{self.hits} hits"
        text = f"{why} {self.score} points from {hits}, the longest {self.longest:.1f} seconds. "
        text += "A new best." if record else f"Your best is {best}."

        def again(app):
            app.stack.pop()
            app.replace(Science(self.make, self.kid))

        def leave(app):
            app.stack.pop()
            app.pop()

        self.app.push(Menu(text, [Action("Take the class again", again), Action("Main menu", leave, sound=None)], on_escape=leave))


def start(app):
    app.push(Science(app.preach, app.classmate))
