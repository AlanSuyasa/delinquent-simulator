"""A school day: the bell schedule, and everything you carry from one room to the next.

The clock runs wherever you are: in the hallway, in class, and while you're making a deal.
Only the pause menu stops it.
"""

import random

from . import vapes as catalog

LATE = 50  # points lost for being late
SKIPPED = 100  # and for not turning up at all
STRIKES = 3  # caught this many times and you're expelled
DRAIN = {**catalog.DRAINS, "blunt": 6.0, "kretek": 5.0}  # percent a second of pulling
WORTH = {**catalog.WORTHS, "blunt": 25, "kretek": 40}  # points a second


class Period:
    def __init__(self, name, seconds, room=None, lunch=False):
        self.lunch = lunch
        self.name = name
        self.seconds = seconds
        self.room = room  # the class it is, or None between classes


def schedule():
    return [
        Period("Before school", 120),
        Period("First period, science", 180, "science"),
        Period("Passing period", 110),
        Period("Second period, vision services", 120, "office"),
        Period("Lunch", 240, lunch=True),
        Period("Third period, math", 180, "math"),
        Period("Passing period", 80),
        Period("Last period, braille club", 160, "club"),
        Period("After the last bell", 90),
    ]


WHERE = {"science": "upstairs", "math": "upstairs, right of science", "club": "upstairs, left of science", "office": "at the far right end, past the hole in the floor"}
WARNING = 20.0  # seconds before the late bell

# The clock (the user, 2026-12-29: "The y key tell time"). At school it's the bells: each period
# starts at its time and the minutes go by evenly till the next one. Out of school it runs on
# its own, a minute every MINUTE seconds.
BELLS = [7 * 60 + 30, 8 * 60, 9 * 60 + 30, 9 * 60 + 40, 11 * 60 + 10, 12 * 60, 13 * 60 + 30, 13 * 60 + 40, 15 * 60 + 10, 15 * 60 + 20]
MINUTE = 1.5  # real seconds to a minute out of school
WEEKEND_MORNING = 9 * 60 + 30
HOME_AT_NIGHT = 18 * 60  # a day picked up at home, from the save


def time_of_day(minutes):
    """Like 3:47 PM."""
    m = int(minutes) % (24 * 60)
    hour, minute = divmod(m, 60)
    half = "AM" if hour < 12 else "PM"
    return f"{hour % 12 or 12}:{minute:02d} {half}"


def clock(seconds):
    s = max(0, int(seconds))
    if s < 60:
        return f"{s} seconds"
    minutes = "1 minute" if s // 60 == 1 else f"{s // 60} minutes"
    return f"{minutes} {s % 60}" if s % 60 else minutes


class Day:
    def __init__(self, rng=random, life=None):
        self.rng = rng
        self.life = life
        self.n = life.day if life else 1  # each day is a little harder
        self.periods = schedule()
        self.now = 0
        self.t = 0.0  # seconds into this period
        self.warned = False
        self.here = False  # whether you've been counted in this class
        self.hall_pass = False
        self.left = {"geekbar": rng.uniform(28.0, 65.0), "yart": rng.uniform(40.0, 90.0)}  # percent
        if life and getattr(life, "story", None):
            self.left = {}  # in the story you start with nothing (the user): what you've got is in your life
        if life:
            self.left.update({k: float(v) for k, v in life.left.items() if k in DRAIN and k not in ("blunt", "kretek")})
        self.gone = set(life.gone) if life else set()  # vapes that were taken
        # A vape is yours when it's in left (vapes.owned). The refillables' juice:
        self.juice = {k: float(v) for k, v in life.juice.items()} if life else {}  # bottle: milliliters
        self.tanks = dict(life.tanks) if life else {}  # refillable: the bottle that's in it
        self.dial = int(life.dial) if life else 0  # the Boutiq's tank (vapes.DIAL)
        self.strikes = life.strikes if life else 0
        self.caught_today = 0
        self.jobs = 0  # done for the clique
        self.jar = 0  # blunts' worth of paprika you're carrying
        self.score = self.hits = 0
        self.moved = 0  # points moved onto you from your savings today (the phone's Bank transfer)
        self.longest = 0.0
        self.holding = "blunt"  # or "kretek", or "" for a vape
        self.out = 0.0  # seconds you've been out of the house on a Sunday
        self.back = False  # whether everybody's back from Mass
        self.quality = 0.0  # how well it's rolled
        self.volume_23 = []  # what's waiting for you in the stash
        self.package = False  # whether you're carrying one
        self.delivered = self.late = self.skipped = self.fights = 0
        self.why_over = ""
        self.goose = 0.0  # seconds more that the principal spends looking where you told Tyler
        self.goose_at = ""  # where that is
        self.searched = set()  # and everywhere they've looked today
        self.event = ""  # what's different about today (events.EVENTS), or ""
        self.rep = 0  # today's rep, safe at home like the points (rep.py)
        self.given = set()  # who you've given a vape today
        self.let_go = 0  # times the principal looked the other way today
        self.tvi_hits = 0  # hits in her office that counted for rep
        self.minute = None  # minutes since midnight once you're out of school; None: the bells say

    # ----------------------------------------------------------------- saved in the middle of it
    # (the user, 2026-12-29: "a save option which actually saves you instead of restarting your day")

    KEPT = ("now", "t", "warned", "here", "hall_pass", "left", "gone", "juice", "tanks", "dial", "strikes",
            "caught_today", "jobs", "jar", "score", "hits", "moved", "longest", "holding", "quality", "volume_23",
            "package", "delivered", "late", "skipped", "fights", "goose", "goose_at", "searched", "event", "rep",
            "given", "let_go", "tvi_hits")

    def kept(self):
        """Today so far, for the save."""
        out = {}
        for k in self.KEPT:
            v = getattr(self, k)
            out[k] = sorted(v) if isinstance(v, set) else v
        return out

    def keep_on(self, kept):
        """Today, as it was saved."""
        for k in self.KEPT:
            if k in kept:
                v = kept[k]
                setattr(self, k, set(v) if isinstance(getattr(self, k), set) else v)

    # ----------------------------------------------------------------- the clock

    @property
    def period(self):
        return self.periods[self.now]

    @property
    def remaining(self):
        return self.period.seconds - self.t

    def clock(self):
        """Minutes since midnight."""
        if self.minute is not None:
            return self.minute
        now = min(self.now, len(BELLS) - 2)
        start, end = BELLS[now], BELLS[now + 1]
        if self.why_over and self.now + 1 == len(self.periods):
            return end
        return start + (end - start) * min(1.0, max(0.0, self.t / self.period.seconds))

    def out_of_school(self, at=None):
        """The clock runs by itself from here: from the bells, or from `at`."""
        if self.minute is None:
            self.minute = float(self.clock() if at is None else at)

    def pass_time(self, dt):
        if self.minute is not None:
            self.minute += dt / MINUTE

    def time(self):
        return time_of_day(self.clock())

    def next_class(self):
        """The next class after this period, or None."""
        return next((p for p in self.periods[self.now + 1 :] if p.room), None)

    def tick(self, dt):
        """Returns "warning" shortly before a late bell, "bell" when a period ends, or None."""
        if self.why_over:
            return None
        self.t += dt
        self.goose = max(0.0, self.goose - dt)
        if self.remaining <= 0:
            self.ring()
            return "bell"
        if not self.period.room and self.next_class() and not (self.event == "half_day" and self.period.lunch) and self.remaining <= WARNING and not self.warned:
            self.warned = True
            return "warning"
        return None

    def ring(self):
        """On to the next period."""
        if self.period.room and not self.here:
            self.skipped += 1
            self.lose(SKIPPED)
        self.t = 0.0
        self.warned = self.here = self.hall_pass = False
        if self.event == "half_day" and self.period.lunch:
            self.why_over = "Half day. They let everybody out after lunch."
        elif self.now + 1 == len(self.periods):
            self.why_over = "They locked the building and walked you out."
        else:
            self.now += 1

    def arrive(self):
        """You're in the right room. Returns whether you were late."""
        if self.here:
            return False
        late = self.t > 3.0 and not (self.event == "sub" and self.period.room == "math")  # he doesn't take attendance
        self.here = True
        if late:
            self.late += 1
            self.lose(LATE)
        return late

    def should_be_in_class(self):
        return bool(self.period.room) and not self.hall_pass

    # ----------------------------------------------------------------- points are the money

    @property
    def cash(self):
        """What you can spend (the user, 2026-12-28: points are the money now): the points on you,
        and then the ones saved at home."""
        return self.score + (self.life.points if self.life else 0)

    @cash.setter
    def cash(self, value):
        change = int(value) - self.cash
        if change >= 0:
            self.score += change
        else:
            self.spend(-change)

    def spend(self, n):
        """Pay: out of what's on you first, then out of your savings."""
        here = min(self.score, n)
        self.score -= here
        self.moved = max(0, self.moved - here)  # you spent the moved points first
        if self.life and n > here:
            self.life.points = max(0, self.life.points - (n - here))

    def earned(self):
        """What's on you that you got today, not what you moved over from your savings."""
        return max(0, self.score - min(self.moved, self.score))

    def transfer(self, n):
        """The phone's Bank transfer (the user, 2026-12-29): savings onto you, so you can bet them.
        They're out of the shoebox now: a robber or the police can take them."""
        n = min(int(n), self.life.points if self.life else 0)
        if n <= 0:
            return 0
        self.life.points -= n
        self.score += n
        self.moved += n
        self.life.out += n
        self.life.save()
        return n

    def wallet(self):
        """What M says."""
        saved = self.life.points if self.life else 0
        return f"{self.score} points on you, {saved} saved at home. {self.score + saved} in all."

    def lose(self, points):
        self.score = max(0, self.score - points)

    # ----------------------------------------------------------------- the vapes

    def works(self, vape):
        return vape not in self.gone and self.left.get(vape, 0) > 0

    def drain(self, vape, dt):
        """A pull going on. Returns True the moment there's nothing left."""
        had = self.left[vape]
        infinity = vape == "boutiq" and self.dial == len(catalog.DIAL) - 1  # all three tanks
        self.left[vape] = max(0.0, had - DRAIN[vape] * (3 if infinity else 1) * dt)
        return had > 0 and self.left[vape] <= 0

    def fresh(self, vape):
        self.left[vape] = 100.0
        self.gone.discard(vape)

    def owns(self, vape):
        return vape in self.left and vape not in self.gone

    def get(self, vape):
        """A new one: full, or a refillable with an empty pod."""
        self.left[vape] = 0.0 if catalog.refillable(vape) else 100.0
        self.gone.discard(vape)
        if catalog.refillable(vape):
            self.tanks.pop(vape, None)

    def hit(self, vape, seconds, risk, blinker):
        """Score a hit that nobody caught. Returns its points."""
        worth = catalog.worth(self, vape) if vape in catalog.VAPES else WORTH[vape]
        points = round(seconds * worth * risk * (1.5 if blinker else 1.0))
        self.score += points
        self.hits += 1
        self.longest = max(self.longest, seconds)
        return points

    def caught(self, vape):
        """They take that vape, and any package you had on you."""
        self.gone.add(vape)
        self.package = False
        self.strikes += 1
        self.caught_today += 1
        if self.strikes >= STRIKES:
            self.why_over = "That's the third time you've been caught. You're expelled."

    # ----------------------------------------------------------------- words

    def status(self):
        parts = [f"{self.period.name}."]
        if self.period.lunch:
            parts.append("The cafeteria is on the ground floor, towards the front doors.")
        coming = self.next_class()
        if self.period.room:
            where = "" if self.here else f" It's {WHERE[self.period.room]}."
            parts.append(f"{clock(self.remaining)} left.{where}")
            if self.hall_pass:
                parts.append("You have a hall pass.")
        elif coming:
            parts.append(f"{clock(self.remaining)} to get to {coming.name.lower()}, {WHERE[coming.room]}.")
        else:
            parts.append(f"{clock(self.remaining)} to get out of the front doors, all the way left.")
        parts.append(f"{self.score} points on you, caught {self.strikes} of {STRIKES}.")
        if self.goose > 0:
            parts.append(f"The principal is looking for vapes {self.goose_at}.")
        if self.package:
            parts.append("You're carrying a package. The one who wants it is knocking on a locker.")
        if self.volume_23:
            parts.append("There's something for you in volume 23.")
        return " ".join(parts)

    def summary(self):
        hits = "1 hit" if self.hits == 1 else f"{self.hits} hits"
        parts = [f"{self.score} points from {hits}, the longest {self.longest:.1f} seconds."]
        parts.append(f"{self.delivered} delivered, {self.fights} fights won, late {self.late}, skipped {self.skipped}, caught {self.strikes}.")
        return " ".join(parts)
