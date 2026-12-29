"""Braille club, the jugg clique: everybody at school who moves anything, in one room, and all of
them are in on it. Nobody buys or sells in here. They decide what's going where.

It's braille club for a few seconds, and then the door shuts. After that it's a room to mess
around in, like the TVI's office. Nothing in it can go wrong.
"""

from . import cerence, rep, talk
from .science import pick
from .subtitles import said_by

LESSON = 7.0  # seconds of actual braille club, until the door shuts
ITEMS = (5, 7)  # on the agenda each day: the ones you've heard least lately (life.agenda)
ON_THE_MAP, COUNTS = 5, 5  # things on the map, and ways to make Devin lose count, each day
POINTS, JOBS = 30, 4  # for deciding something, and what it's worth to the clique
CUT = 100  # points each, for every item you settled
MOVED = 15  # points for moving something on the map
STAYS = 8.0  # seconds the principal stands there
MIST = 50  # points for a hit while he does
DOOR, LOOKOUT, HER, MAP, BROWNIES, COUNT = 1.0, 3.4, 7.8, 11.0, 14.5, 18.0  # where things are in the room
SEATS = {0: COUNT, 2: 6.0, 3: BROWNIES - 1, 4: MAP - 1, 6: LOOKOUT, 7: 8.8, "tvi": HER}  # who's in it, and where


class Club:
    """What's going on in there today. The room itself is part of the school."""

    def __init__(self, school):
        self.school = school
        self.lesson = LESSON
        self.met = False  # whether you've been in
        self.agenda = []
        self.settled = 0
        self.paid = False
        self.queue = []  # [[sound to come, x, loud]], one after another
        self.gap = 0.0  # seconds until the next of them
        self.mutter = 8.0  # seconds until they talk among themselves
        self.type = 0.0  # seconds until somebody presses a key
        self.typed = 0
        self.visit = 0.0  # seconds until the principal comes by
        self.steps = 0.0  # seconds until they get to the door
        self.inside = 0.0  # seconds before they go
        self.misted = False
        self.where = {}  # what you've moved on the map: thing -> place
        self.special = 0  # which plate of brownies is the other kind
        self.eaten = set()
        self.counted = 0  # how many times you've made Devin lose count
        self.things = []  # today's things on the map
        self.counts = []  # and today's ways to throw Devin off

    # ----------------------------------------------------------------- coming and going

    def come_in(self):
        """Returns any news, like any other room."""
        s, r = self.school, self.school.rng
        late = s.day.arrive()
        s.day.hall_pass = True
        first = "You're late. " if late else ""
        if self.met:
            return f"{first}They're still at it."
        self.met = True
        self.agenda = fresh(s.life, r)
        self.things = r.sample(talk.THINGS, ON_THE_MAP)
        self.counts = r.sample(talk.COUNTING, COUNTS)
        self.special = r.randrange(2)
        self.visit = r.uniform(35.0, 60.0)
        s.rehearse(talk.RECITE)
        s.talk("tvi", "Good afternoon and welcome to braille club! Today letter is A.", HER, 0.0)
        s.soon(4.6, lambda: s.chorus("A. Dot one."))
        return f"{first}She writes you a hall pass."

    def shut_the_door(self):
        s, life = self.school, self.school.life
        s.engine.door(**s.heard(DOOR, 0.0, 0.8))
        self.gap = 1.0
        self.line("tvi", pick(s.rng, talk.SHUT))
        last = old_business(life)
        if last:
            self.line("tvi", f"Old business. {last}")
            life.plan = []
        s.app.say("The door shuts. The meeting's at the table.", interrupt=False)
        from . import story

        story.event(s, "club_shut")

    def over(self):
        """The last bell. Everybody gets their cut. Returns what to say."""
        self.queue, self.inside, self.steps = [], 0.0, 0.0
        return f"Braille club is over. {self.pay()}".strip()

    def pay(self):
        if self.paid or not self.settled:
            return ""
        self.paid = True
        cut = CUT * self.settled
        self.school.day.score += cut
        self.school.engine.page(**self.school.heard(HER, 0.0, 0.5))
        return f"Everybody gets a worksheet with their cut folded in it. Yours is {cut} points."

    # ----------------------------------------------------------------- time

    def update(self, dt):
        s = self.school
        self.speak(dt)
        if s.day.period.room != "club":
            return
        if self.lesson > 0:
            self.lesson -= dt
            self.brailler(dt)
            if self.lesson <= 0:
                self.shut_the_door()
            return
        self.principal(dt)
        if self.steps > 0 or self.inside > 0 or s.app.stack[-1] is not s or self.queue:
            return
        self.mutter -= dt
        if self.mutter <= 0:
            self.mutter = s.rng.uniform(5.0, 10.0)
            self.chatter()

    def line(self, who, text, loud=0.6):
        """The next thing somebody says, once the last person has finished."""
        s = self.school
        grown = isinstance(who, str)
        make = s.app.grownup if grown else s.app.classmate
        s.last_said = text
        if not make:
            s.app.say(text, interrupt=False)
            return
        voice = cerence.tuba(s.app) if who == 2 else who  # 2 was Jayden's voice too
        sound = s.reader.ahead(make, text, who, s.rng.randrange(1 << 32)) if grown else s.voice(text, voice)
        self.queue.append((said_by(sound, s.name(who), text), SEATS[who], loud * s.app.setting("adults" if grown else "kids")))

    def speak(self, dt):
        self.gap = max(0.0, self.gap - dt)
        if self.gap > 0 or not self.queue or not self.queue[0][0].done():
            return
        sound, x, loud = self.queue.pop(0)
        (name, text, aimed), sound = sound.line, sound.result()
        self.school.engine.play_made(sound, **self.school.heard(x, 0.0, loud))
        self.school.app.heard(name, text, sound.seconds, aimed)
        self.gap = sound.seconds + 0.2

    def chatter(self):
        """What's going where, whether or not you're listening."""
        s = self.school
        if not s.app.classmate:
            return  # it would only talk over everything else
        chats = s.app.fresh(talk.CLUB, lambda c: [text for _, text in c])
        if not chats:
            return
        for who, text in pick(s.rng, chats):
            s.app.spoke(text)
            self.line(who, text, 0.45)

    def brailler(self, dt):
        """Everybody typing."""
        self.type -= dt
        if self.type > 0:
            return
        s = self.school
        self.typed += 1
        end = self.typed % 14 == 0
        s.engine.perkins(end, **s.heard(s.rng.uniform(5.0, 10.0), 0.0, 0.35))
        self.type = 0.9 if end else s.rng.uniform(0.12, 0.3)

    # ----------------------------------------------------------------- the principal, who suspects nothing

    def principal(self, dt):
        s = self.school
        if self.inside > 0:
            self.inside -= dt
            self.brailler(dt)
            if not self.misted and (s.phase in ("pulling", "exhaling") and s.pulled > 0.3 or s.coughing > 0):
                self.misted = True
                s.day.score += MIST
                self.line("tvi", pick(s.rng, talk.MIST))
                s.app.say(f"{MIST} points.", interrupt=False)
            if self.inside <= 0:
                s.engine.door(**s.heard(DOOR, 0.0, 0.8))
                self.visit = s.rng.uniform(50.0, 80.0)
                self.line(6, "They're gone.")
        elif self.steps > 0:
            self.steps -= dt
            self.brailler(dt)
            if self.steps <= 0:
                self.look_in()
        else:
            self.visit -= dt
            if self.visit <= 0 and not self.queue and s.day.goose <= 0:
                self.steps = 4.8
                self.line(6, "Shoes. Shoes. Do braille.")
                for k in range(7):
                    s.soon(0.6 * (k + 1), lambda k=k: s.engine.step("tile", "dress", 0.6, **s.heard(DOOR - 5.0 + 0.7 * k, 0.0, 0.25 + 0.07 * k)))

    def look_in(self):
        s = self.school
        if s.day.goose > 0:  # there was a text on the way
            self.visit = s.rng.uniform(50.0, 80.0)
            self.line(6, "Never mind. Shoes are going the other way.")
            return
        self.inside, self.misted = STAYS, False
        s.engine.door(**s.heard(DOOR, 0.0, 0.9))
        s.chorus(talk.RECITE)
        self.gap = max(self.gap, 3.2)
        self.line("tvi", pick(s.rng, talk.ALIBI))
        s.soon(1.0, lambda: s.talk("principal", pick(s.rng, talk.INSPECTION), DOOR + 0.8, 0.0))

    # ----------------------------------------------------------------- things to do

    def busy(self):
        """Whether it's braille club just now, or over. Says so."""
        s = self.school
        if s.day.period.room != "club":
            s.app.say("Everybody's packing up. There are dots all over the table.")
        elif self.lesson > 0:
            s.app.say("Everybody's doing braille. Give it a few seconds.")
        elif self.steps > 0 or self.inside > 0:
            s.app.say("Not now. Everybody's doing braille.")
        else:
            s.busy_hands()
            return False
        return True

    def meeting(self):
        """The next thing on the agenda."""
        s = self.school
        if self.busy():
            return
        if not self.agenda:
            s.app.say("That's the whole agenda. Now they're just talking.")
            return
        n = self.agenda[0]
        who, says, title, options = talk.AGENDA[n]
        self.queue, self.gap = [], 0.0
        self.line(who, says)

        def settle(k):
            def fn():
                if not self.agenda or self.agenda[0] != n:
                    return "The bell got there first."
                self.agenda.pop(0)
                self.settled += 1
                s.day.score += POINTS
                s.day.jobs += JOBS
                rep.gain(s, rep.SETTLED)
                s.life.plan = [n, k]  # she'll bring it up next time
                from . import story

                s.soon(0.5, lambda: story.event(s, "club_item"))
                self.queue, self.gap = [], 0.8
                for reply in options[k][1]:
                    self.line(*reply)
                left = len(self.agenda)
                if left:
                    return f"{POINTS} points. {left} more on the agenda."
                return f"{POINTS} points. That's the whole agenda. {self.pay()}".strip()

            return fn

        s.choose(title, *[(o[0], settle(k)) for k, o in enumerate(options)], ("Let them argue about it", lambda: "They argue about it."))

    def lookout(self):
        if not self.busy():
            self.queue = []
            self.line(6, pick(self.school.rng, talk.LOOKOUT))

    def map(self):
        """Felt, pushpins, and everything the clique has."""
        s = self.school
        if self.busy():
            return

        def put(thing, place, who, says):
            def fn():
                fresh = thing not in self.where
                self.where[thing] = place
                s.day.score += MOVED * fresh
                s.engine.tap("wood", 0.3, **s.heard(MAP, 0.0, 0.6))
                self.queue, self.gap = [], 0.8
                self.line(who, says)
                return f"You move the pin. {thing}, {place}." + (f" {MOVED} points." if fresh else "")

            return fn

        def lift(thing):
            def fn():
                s.app.stack.pop()  # this menu
                s.choose(f"{thing}. Where's it going?", *[(f"{p[0].upper()}{p[1:]}", put(thing, p, who, says)) for p, who, says in talk.PLACES], ("Put it back", lambda: "You put the pin back."))

            return fn

        s.choose(
            "A map of the school, in felt and pushpins. You can feel where everything is.",
            *[(f"{t}, {self.where.get(t, at)}", lift(t)) for t, at in self.things or talk.THINGS[:ON_THE_MAP]],
            ("Leave it alone", lambda: "You leave it alone."),
        )

    def brownies(self):
        s = self.school
        if self.busy():
            return
        if len(self.eaten) == 2:
            s.app.say("Two empty plates.")
            return

        def eat(side):
            def fn():
                self.eaten.add(side)
                s.engine.munch(**s.heard(s.x, 0.0, 0.7))
                s.day.score += 20
                if side == self.special:
                    s.app.rising = min(1.2 - s.app.high, s.app.rising + 0.45)
                    return "It tastes a lot like paprika. 20 points."
                s.app.sober_up(0.6)
                return "It's a brownie. It's only a brownie. 20 points."

            return fn

        def read():
            s.app.say("It's in braille. It says, brownies. So does the other one.")

        plates = [(f"The plate on the {name}", eat(k)) for k, name in enumerate(("left", "right")) if k not in self.eaten]
        s.choose("Two plates of brownies. One of them is just brownies.", *plates, ("Read the label", read), ("Don't", lambda: "You're strong."))

    def count(self):
        """Devin is counting everything. You can help."""
        s = self.school
        if self.busy():
            return
        counts = self.counts or talk.COUNTING[:COUNTS]
        if self.counted >= len(counts):
            s.app.say("Devin's writing down a number. It isn't a number of anything.")
            return
        you, him = counts[self.counted]
        self.counted += 1
        s.day.score += 10
        s.app.say(f"{you} 10 points.")
        self.queue, self.gap = [], 1.0
        self.line(0, him)

    def hit(self, blinker):
        """You breathed one out, among friends."""
        s = self.school
        if s.day.period.room != "club" or self.lesson > 0 or self.steps > 0 or self.inside > 0:
            return
        if blinker:
            s.chorus("Ohhh!")
        elif not self.queue:
            self.line(*pick(s.rng, talk.CLUB_HITS))


def fresh(life, rng):
    """Today's agenda: the items you've heard least lately, so it's all of them before any comes back.
    life.agenda is the order they were last brought up in, oldest first."""
    heard = [n for n in life.agenda if 0 <= n < len(talk.AGENDA)]
    never = [n for n in range(len(talk.AGENDA)) if n not in heard]
    rng.shuffle(never)
    want = rng.randint(*ITEMS)
    today = (never + heard)[:want]
    rng.shuffle(today)
    life.agenda = [n for n in heard if n not in today] + today
    return today


def old_business(life):
    """How yesterday's last decision went, or None."""
    try:
        n, k = life.plan
        return talk.AGENDA[n][3][k][2]
    except (ValueError, TypeError, IndexError):
        return None
