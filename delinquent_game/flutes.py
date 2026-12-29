"""Flute players who heard you on the piano. Whether or not you have a girlfriend. It's just that
you're the blind guy, and you can play. They listen for as long as you keep going, and the longer
that is, the more of them there are when you stop.

They're quicker than you walking and slower than you running, so you can outrun them, or go where
they can't: over the hole in the floor, up a ladder, into the bathroom, or behind the bleachers.
"""

from . import story, talk
from . import jayden, paige
from .phone import ALENA
from .play import snap

WHO = (8, 9, 10)  # which of the kids
NOTES = 14  # on the piano before anybody comes
ANOTHER = 6  # and more of them for each one after that
MOST = 12  # as many as the room holds
PER = 25  # points more for getting away from each one after the first, and 10 more lost if you don't
A_DAY = 3  # times they'll come
REST = 75.0  # seconds before they come again
COMING, STARING = 3.5, 6.0  # seconds until the first is in the room, and how long after your last note they hold out
FAST = 2.5  # metres a second. You run at 3.3 and walk at 1.3
TIRED = 40.0  # seconds before they're out of breath
FAR = 11.0  # metres of a lead, and seconds of keeping it, that lose them
LOSE = 2.0
STUCK = 4.0  # seconds they stand under a ladder, or at the edge of the hole
OUTSIDE = 14.0  # and by the door of the boys' bathroom
HOLDS = 3.0  # seconds that Dr. McMillan can hold them back for
HELD = 6.0  # seconds they have you for, if they get you
PRIZES = (150, 100, 50)  # for getting away, the first time today and after


class Flutes:
    def __init__(self, school):
        self.school, self.rng = school, school.rng
        self.state = ""  # "coming", "staring", "chasing", "outside" or "holding"
        self.t = 0.0  # seconds in it
        self.count = 0  # how many of them there are
        self.notes = self.today = self.away = 0
        self.rest = 0.0
        self.x = self.height = 0.0
        self.behind = 0.0  # seconds until they come through the door after you
        self.wait = self.shout = self.slow = self.lost = 0.0
        self.told = self.scolded = False  # about your girlfriend, and by the principal
        self.known = False  # whether you've been told how this works
        self.text_in = None  # seconds until Paige or Alena hears about it
        self.gossip = "heard"
        self.got = 0  # times they've caught you today

    @property
    def after_you(self):
        return self.state in ("staring", "chasing", "outside", "holding")

    def heard(self, loud):
        s = self.school
        return s.heard(self.x, self.height, loud)

    def become(self, state):
        self.state, self.t = state, 0.0

    def say(self, lines, most=1, loud=0.48, late=0.0):
        """Some of them, over each other."""
        s = self.school
        near = [(WHO[k % 3], self.x + 0.4 * k, self.height) for k in range(self.count)]
        if not s.outcry(lines, near, most + self.count // 5, loud, late, (0.15, 0.6), 0.8) and not s.app.classmate:
            s.app.say(s.fresh(lines), interrupt=False)

    def play(self, which=None, loud=0.36):
        which = self.rng.randrange(5) if which is None else which
        self.school.engine.fx(f"flute{which}", **self.heard(loud))

    # ----------------------------------------------------------------- how it starts

    def hears(self):
        """You played a note on Dr. McMillan's piano."""
        if self.state == "staring":
            self.t = 0.0  # they're listening
            self.notes += 1
            if self.notes >= ANOTHER:
                self.notes = 0
                self.another()
            return
        if self.state or self.rest > 0 or self.today >= A_DAY or self.school.room != "music":
            return
        self.notes += 1
        if self.notes >= NOTES:
            self.notes = 0
            self.become("coming")
            s = self.school
            self.x, self.height = 20.0, 0.0  # through the back wall
            self.play(2, 0.35)
            s.app.say("Next door, a flute stops in the middle of a note.", interrupt=False)

    def walk_in(self):
        """The first of them, by the hallway door, so that you're between them and the back one."""
        s = self.school
        from . import story

        s.soon(2.0, lambda: story.event(s, "flutes"))
        self.x = 3.6
        self.today += 1
        self.count, self.notes = 1, 0
        self.come_in(0.8)
        self.become("staring")
        self.say(talk.FLUTES_COME, 3, 0.55, 0.4)
        s.soon(4.0, lambda: self.state == "staring" and s.talk("mcmillan", s.fresh(talk.FLUTES_WARNING), 9.5, 0.0, 0.8))
        s.app.say("A flute player comes in, and stands very close to the piano. As long as you keep playing, they'll just listen. And tell their friends.", interrupt=False)

    def come_in(self, loud=0.5):
        s = self.school
        s.engine.door(**s.heard(1.0, 0.0, loud))
        for k in range(6):
            s.soon(0.15 * k, lambda k=k: s.engine.step("wood", "sneakers", 0.8, **s.heard(1.0 + 0.4 * k, 0.0, 0.6 * loud)))

    def another(self):
        """You're still playing, so here's one more."""
        s = self.school
        self.count += 1
        self.come_in()
        s.app.say(f"{self.count} flutes.", interrupt=False)
        if self.count >= MOST:
            s.app.say("There's no more room in here.", interrupt=False)
            self.begin()
        elif self.count == 5:
            s.talk("mcmillan", s.fresh(talk.FLUTES_MORE), 9.5, 0.0, 0.8)
        elif self.count % 2:
            self.say(talk.FLUTES_COME, 1, 0.4, 0.8)

    def names(self):
        return "flute player" if self.count == 1 else f"{self.count} flute players"

    def begin(self, gap=None):
        """They're coming. With a gap, that many metres away from you, on whichever side there's room."""
        s = self.school
        self.count = self.count or 3
        if gap is not None:
            left, right = s.level.span(s.x, s.height)
            self.x = max(left, s.x - gap) if s.x - left > right - s.x else min(right, s.x + gap)
            self.height = s.height
        self.become("chasing")
        self.behind = self.lost = self.slow = 0.0
        self.wait = HOLDS if gap is None else 0.0
        self.shout = 1.0
        self.told = self.scolded = False
        self.play(1)
        s.engine.vape_release()
        how = "" if self.known else " Run. They can't climb, and they can't cross the hole. X tells them you have a girlfriend, if you do."
        self.known = True
        s.app.say(f"{'The' if self.count == 1 else 'All'} {self.names()} {'is' if self.count == 1 else 'are'} after you.{how}", interrupt=False)
        s.quip("flutes_after", 0.7, later=1.5)

    # ----------------------------------------------------------------- how it goes

    def update(self, dt):
        s = self.school
        self.rest = max(0.0, self.rest - dt)
        if self.text_in is not None:
            self.text_in -= dt
            if self.text_in <= 0:
                self.text_in = None
                mine = paige.dating(s.life)
                lines = {"heard": talk.PAIGE_HEARD if mine else talk.ALENA_HEARD, "caught": talk.PAIGE_CAUGHT if mine else talk.ALENA_CAUGHT}[self.gossip]
                her = next((c for c in s.app.phone.friends if c.cid == "paige"), None)
                who = her if mine and her else ALENA
                s.app.phone.arrive(who, self.rng.choice(lines))
        if not self.state or s.fighting:
            return
        self.t += dt
        if self.state == "coming" and self.t >= COMING:
            self.walk_in()
        elif self.state == "staring" and self.t >= STARING:
            self.begin()
        elif self.state == "outside":
            self.loiter(dt)
        elif self.state == "holding" and self.t >= HELD + 0.4 * (self.count - 1):
            numbers = "a phone number" if self.count == 1 else f"{self.count} phone numbers"
            self.over()
            self.rest = REST
            s.app.say(f"They let you go. Your cane has {numbers} on it, in ink you can't read.", interrupt=False)
        elif self.state == "chasing":
            self.chase(dt)

    def chase(self, dt):
        s = self.school
        if self.behind > 0:
            self.behind -= dt
            if self.behind <= 0:
                s.engine.door(**self.heard(0.5))
                self.say(talk.FLUTES_CHASE, 2)
            return
        self.slow = max(0.0, self.slow - dt)
        self.shout -= dt
        if self.shout <= 0:
            self.shout = self.rng.uniform(2.0, 3.4)
            if self.rng.random() < 0.55:
                self.say(talk.FLUTES_CHASE, 1 + (self.rng.random() < 0.4))
            else:
                for k in range(1 + self.count // 4):
                    s.soon(0.17 * k, lambda: self.state == "chasing" and self.play())
        off = s.x - self.x
        level = abs(s.height - self.height) < 1.0
        if level and not s.climbing and not s.flight and abs(off) < 1.0:
            if not s.app.ghost:
                self.caught()
            return
        if self.saved():
            return
        left, right = s.levels[s.room].span(self.x, self.height)
        reachable = level and left <= s.x <= right
        self.lost = self.lost + dt if not reachable or abs(off) > FAR else 0.0
        if not reachable and self.lost >= STUCK:
            self.say(talk.FLUTES_STUCK, 2)
            self.escape("They can't climb with a flute." if not level else "They're stuck on the other side.")
        elif reachable and self.lost >= LOSE:
            self.escape("You lost them.")
        elif self.t >= TIRED:
            self.play(2)
            self.escape("They're out of breath. That was all of it. They've used up their lungs on you.")
        else:
            self.run(dt, max(left + 0.3, min(right - 0.3, s.x)))

    def run(self, dt, to):
        s = self.school
        self.wait -= dt
        p = s.principal
        if not self.scolded and p.room == s.room and p.near(self.x, self.height, 8.0):
            self.scolded, self.slow = True, 4.0
            s.talk("principal", s.fresh(talk.WALKING_FEET), p.x, p.height, 0.8)
        if self.wait > 0 or abs(to - self.x) < 0.2:
            return
        speed = FAST * (0.4 if self.slow > 0 else 1.0) * (1.08 if self.told else 1.0)
        stride = min(1.0, abs(to - self.x))
        self.wait = 1.0 / speed
        self.x = snap(self.x + stride * (1 if to > self.x else -1))  # on the grid, as everybody steps
        floor = s.level.floor_at(self.x, self.height).material
        feet = min(self.count, 7)
        for k in range(feet):
            place = s.heard(self.x - 0.4 * k, self.height, 0.3 / feet**0.35)
            s.soon(0.3 * k / feet + self.rng.uniform(0.0, 0.03), lambda place=place: s.engine.step(floor, "sneakers", 0.9, **place))

    def saved(self):
        """Paige is your girlfriend, she's right there, and so is her own section."""
        s = self.school
        her = s.paige_here() if paige.dating(s.life) else None
        if not her or her[1] != s.height or abs(her[0] - s.x) > 3.0 or abs(self.x - s.x) > 5.0:
            return False
        s.speak(paige.VOICE, s.fresh(talk.PAIGE_SAVES), her[0], 0.9, name="Paige")
        self.say(talk.FLUTES_SORRY, 3, 0.6, 2.0)
        self.escape("Paige handles it. They're her section.", 50, text=False)
        return True

    def loiter(self, dt):
        """They won't go in there, but they can wait."""
        self.shout -= dt
        if self.shout <= 0:
            self.shout = self.rng.uniform(3.0, 5.0)
            self.say(talk.FLUTES_OUTSIDE, 1, 0.35)
        if self.t >= OUTSIDE:
            self.escape("The flute players outside the door give up.")

    def caught(self):
        s = self.school
        s.held.clear()
        s.engine.vape_release()
        cost = 30 + 10 * (self.count - 1)
        self.got += 1
        story.event(s, "flutes_caught")
        s.day.lose(cost)
        self.become("holding")
        s.engine.fx("serenade", **self.heard(0.45))
        self.say(talk.FLUTES_GOT_YOU, 3, 0.55, 1.6)
        self.hear_about("caught")
        s.quip("flutes_caught", 0.7, later=3.0)
        news = f"They've got you. They're signing your cane, and there's a song. You lose {cost} points."
        if s.app.stack[-1] is not s:
            s.close_menus()
        s.app.say(news)

    def escape(self, why, more=0, text=True):
        s = self.school
        prize = PRIZES[min(self.away, len(PRIZES) - 1)] + PER * (self.count - 1) + more
        story.event(s, "flutes_escaped", n=self.count)
        self.away += 1
        self.over()
        self.rest = REST
        s.day.score += prize
        if text:
            self.hear_about("heard")
        s.quip("flutes_escaped", 0.7, later=1.5)
        s.app.say(f"{why} {prize} points.", interrupt=False)

    def hear_about(self, kind):
        """Somebody's going to text you about it: "heard" or "caught"."""
        self.gossip, self.text_in = kind, self.rng.uniform(5.0, 9.0)

    def over(self):
        """The day has moved you or them somewhere else."""
        self.state, self.notes, self.count = "", 0, 0

    # ----------------------------------------------------------------- where you go, and what you do

    def follow(self, old, room, door):
        """You went through a door, which was at `door` in the room you left. Returns any news."""
        s = self.school
        if not self.after_you:
            self.over()
            return
        away = abs(self.x - door) if self.state == "chasing" and not self.behind else 0.0
        if self.state == "staring":
            self.begin()
            away = 3.0
        came_out = self.state == "outside"
        before = self.behind
        self.x, self.height = s.x, s.height  # the door you've just come out of
        if room == "bathroom":
            self.x = -1.5
            self.become("outside")
            self.shout = 1.2
            s.soon(1.0, lambda: s.app.say("They stop at the door. It's the boys' bathroom. They'll wait.", interrupt=False))
        elif room == "bleachers":
            self.behind = 9.0
            self.say(talk.FLUTES_BLEACHERS, 3, 0.45, 0.4)
            s.soon(1.2, lambda: self.after_you and self.escape("They won't come back here. Nobody will."))
        elif room in ("office", "club"):
            self.behind = 9.0
            s.soon(1.5, lambda: self.after_you and self.escape("Your TVI shuts the door on them." if room == "office" else "The lookout shuts the door on them."))
        elif came_out:
            left, right = s.level.span(s.x, s.height)
            self.x = s.x + 3.5 if right - s.x < s.x - left else s.x - 3.5
            self.become("chasing")
            self.behind = self.lost = 0.0
            self.shout, self.slow = 2.0, 1.5  # they'd sat down
            s.app.say("They're still out here.", interrupt=False)
            self.say(talk.FLUTES_COME, 2)
        else:
            self.behind = before + min(6.0, away / FAST) + 0.8

    def bell(self):
        """They've got class, and so have you."""
        if self.after_you and self.state != "holding":
            self.escape("The bell. The flutes have class.")
        elif self.state == "coming":
            self.over()

    def cloud(self):
        """You breathed out, and they need their lungs."""
        s = self.school
        if self.state not in ("chasing", "holding") or self.behind > 0 or abs(self.x - s.x) > 6.0 or abs(self.height - s.height) > 1.0:
            return
        self.say(talk.FLUTES_CLOUD, 3, 0.55, 0.2)
        if not s.level.floor_at(s.x, s.height):
            return  # on a ladder, or in the air
        if self.state == "holding":
            self.become("chasing")
            self.x += 3.0 if self.x >= s.x and s.level.floor_at(self.x + 3.0, self.height) else -3.0
            self.x = max(s.level.span(s.x, s.height)[0], self.x)
        self.slow, self.lost = 6.0, 0.0
        s.app.say("They back up. Those lungs are going to all-state.", interrupt=False)

    def girlfriend(self):
        """X: you tell them. Returns whether there was anybody to tell."""
        s = self.school
        if self.state not in ("staring", "chasing", "holding") or self.behind > 0:
            return False
        if self.told:
            s.app.say("They know. They think it's sweet.")
            return True
        self.told = True
        if not paige.dating(s.life):  # they can tell
            s.app.say("You tell them you have a girlfriend. You don't, and they can tell. They're faster now.")
            story.event(s, "girlfriend", true=False)
            s.jay(s.fresh(jayden.SAYS["flutes_lie"]))
            self.say(talk.FLUTES_LIAR, 3, 0.55, 1.8)
            return True
        s.day.score += 25
        s.app.say("You tell them about Paige. 25 points for honesty.")
        story.event(s, "girlfriend", true=True)
        s.jay(s.fresh(jayden.SAYS["flutes_true"]))
        self.say(talk.FLUTES_KNOW, 3, 0.55, 2.4)
        return True
