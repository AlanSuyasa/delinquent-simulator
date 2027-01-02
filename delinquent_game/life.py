"""What lasts from one day to the next: the points in your shoebox, your name in the clique, what
you've bought, and tomorrow's news sounder. Nothing counts until you get it home.
"""

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

from . import dates
from .places import yours

SAVE_FILE = yours() / "save.json"  # slot 1: the one save there was before slots
SLOTS = 5  # lives you can keep (the user, 2026-12-28: a save slot system, for the story)
slot = [1]  # the one you're playing: the app sets it from settings["slot"]


def slot_path(n):
    """Where slot n is kept. Slot 1 is the old save.json, so nobody's life moves."""
    return SAVE_FILE if n == 1 else yours() / f"save{n}.json"


def current_path():
    return slot_path(slot[0])
LUNCH_MONEY = 200  # points your mom gives you for a school day: she's rich
DOLLAR = 10  # points to a dollar, for saves from before points were the money (2026-12-28)
JAR = 6  # blunts in a full jar
WEEK = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MONDAY = WEEK.index("Monday")

# Jobs done for the clique, and what that makes you.
RANKS = [(0, "the new kid"), (15, "a runner"), (45, "a regular"), (100, "a jugg"), (180, "her right hand"), (300, "the boss of braille club")]

SHOP = {  # id: (name, price, what it does)
    "case": ("A padded case for the jar", 400, "Your paprika never breaks"),
    "speakers": ("Studio speakers", 600, "Your news sounder scores half as much again"),
    "cane": ("A steel cane", 800, "You win fights one hit sooner"),
    "pocket": ("A hidden pocket", 1000, "Anybody who robs you only finds half"),
}


@dataclass
class Life:
    day: int = 1
    began: int = 0  # which day of the week day 1 was: a Monday now, but a Saturday in older saves
    points: int = 0
    today: int = 0  # points brought home today
    out: int = 0  # savings moved onto you today (Bank transfer): back in the shoebox if the game was quit
    best_points: int = 0
    jobs: int = 0
    jar: int = 0  # blunts left in the paprika
    met_jar: bool = False  # whether she has given you one
    left: dict = field(default_factory=dict)  # percent in each vape
    gone: list = field(default_factory=list)
    juice: dict = field(default_factory=dict)  # e-juice bottle: milliliters left
    tanks: dict = field(default_factory=dict)  # refillable vape: the bottle in its pod
    dial: int = 0  # the Boutiq Switch's tank
    rep: int = 0  # what the whole school thinks of you (rep.py)
    fight_club: int = 0  # rungs of the locker room's ladder you've beaten (fightclub.py)
    gear: list = field(default_factory=list)  # what you've bought at Guitar Center (career.GEAR)
    music: dict = field(default_factory=dict)  # instrument: how good you are at it, 0 to 100
    practiced: dict = field(default_factory=dict)  # instrument: [day, how much you got better that day]
    gigged: int = 0  # the day you last played the De Facto's stage
    busked: list = field(default_factory=list)  # [day, points thrown in that day]
    vip: dict = field(default_factory=dict)  # the De Facto: "until" the wristband's last day, "day" and what you've "done" in VIP that day
    strikes: int = 0
    owned: list = field(default_factory=list)
    song: dict = None  # the sounder for tomorrow's news
    last_song: dict = None  # the last one that aired
    trust: int = 0  # how well the crackhead knows you
    gun: bool = False  # it only ever goes out at night, never to school
    rounds: int = 0
    stash: list = field(default_factory=list)  # blunts in the shoebox: [percent left, how well it's rolled]
    kreteks: int = 0  # clove cigarettes from Bali, from your mom
    cables: int = 0  # from Guitar Center
    ious: int = 0  # from your sister
    cooked: int = 0  # the last day you made dinner
    passed: int = 0  # and the last day the bong went round
    mom_money: int = 0  # the last day your mom handed you some of the alimony
    week_longest: float = 0.0  # your best hit this week, in seconds
    state: int = 0  # how many times the state has called about a student
    coast: str = ""  # what they last heard
    plan: list = field(default_factory=list)  # the last thing braille club settled: [which, how]
    agenda: list = field(default_factory=list)  # braille club's agenda items, in the order they last came up
    chicken: int = 0  # how many you've beaten, lung for lung
    braille: float = 0.0  # your best time on the braille typewriter
    home: bool = False  # whether you've got in from school today
    paused: dict = None  # a school day saved in the middle (School.save_and_stop): the day, and where you were
    friends: dict = field(default_factory=dict)  # classmate id: {"talks", "last" (day), "number", "favor" (day)}
    news: list = field(default_factory=list)  # what you did at school last time, for the morning news (events.DEEDS)
    story: dict = field(default_factory=dict)  # the story (story.py): {} is a sandbox life, from before there was one
    moments: dict = field(default_factory=dict)  # birthdays, holidays, Alena leaving, Paige's parents (moments.py): what's happened, by year
    met: dict = field(default_factory=dict)  # the story's people you know: Dre, Lil Mike, Quan, Kiara (story.FRIENDS): the day you met
    path: Path = None  # where it's kept, or None not to

    @classmethod
    def load(cls, path=None):
        """The life in that file (the slot you're playing, by default). A slot nobody has lived in
        yet is a new life with the story in it."""
        path = path or current_path()
        known = {f.name for f in fields(cls)} - {"path"}
        life = cls(path=path, began=MONDAY)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            life.story = new_story()
            return life
        try:
            saved = json.loads(text)
            life.began = 0  # unless it says
            for k, v in saved.items():
                default = getattr(life, k, None)
                if k in known and (default is None and isinstance(v, (dict, type(None))) or type(v) is type(default)):
                    setattr(life, k, v)
            if isinstance(saved.get("money"), int):  # dollars, from before points were the money
                life.points += saved["money"] * DOLLAR
            if not life.paused:  # quit with them on you, not saved: back in the shoebox
                life.points, life.out = life.points + life.out, 0
        except (OSError, ValueError, AttributeError):
            pass
        return life

    def save(self):
        if self.path:
            kept = {k: v for k, v in asdict(self).items() if k != "path"}
            try:
                self.path.write_text(json.dumps(kept, indent=2), encoding="utf-8")
            except OSError as e:
                print(f"could not save your life: {e}")

    # ----------------------------------------------------------------- where you stand

    @property
    def in_story(self):
        """Whether this life has the story in it (story.py), finished or not."""
        return bool(self.story)

    @property
    def weekday(self):
        return WEEK[(self.day - 1 + self.began) % len(WEEK)]

    @property
    def saturday(self):
        """A Saturday, or a weekday with no school (Thanksgiving, winter break: dates.py), which is the same to you."""
        return self.weekday == "Saturday" or (self.weekday != "Sunday" and dates.no_school(self))

    @property
    def sunday(self):
        return self.weekday == "Sunday"

    @property
    def weekend(self):
        return self.saturday or self.sunday

    @property
    def school_tomorrow(self):
        tomorrow = WEEK[(self.day + self.began) % len(WEEK)]
        return tomorrow not in ("Saturday", "Sunday") and not dates.no_school(self, self.day + 1)

    @property
    def date(self):
        """Today's date (dates.py): day 1 is Monday, August 25."""
        return dates.of(self)

    @property
    def rank(self):
        """0 for the new kid, and up."""
        return sum(self.jobs >= n for n, _ in RANKS) - 1

    def standing(self):
        coming = next(((n, name) for n, name in RANKS if n > self.jobs), None)
        more = f" {coming[0] - self.jobs} more jobs and you're {coming[1]}." if coming else ""
        return f"To the clique you're {RANKS[self.rank][1]}.{more}"

    def has(self, thing):
        return thing in self.owned

    # ----------------------------------------------------------------- the end of a day

    def bring_home(self, day):
        """Everything you got in with is safe now. Returns what to say about it."""
        before = self.rank
        self.week_longest = max(self.week_longest, round(day.longest, 1))
        self.today = day.earned()
        self.points += day.score
        self.jobs += day.jobs
        self.jar += day.jar
        self.left, self.gone, self.strikes = {k: v for k, v in day.left.items() if k not in ("blunt", "kretek")}, sorted(day.gone), day.strikes
        self.juice, self.tanks, self.dial = dict(day.juice), dict(day.tanks), day.dial
        self.rep += day.rep
        day.rep = 0
        self.home = True
        said = f"You're home. {day.score} points, safe. {self.points} saved."
        if day.jar:
            said += " And one jar of paprika."
        if self.rank > before:
            said += f" You've moved up. To the clique you're {RANKS[self.rank][1]} now."
        day.score = day.jobs = day.jar = day.moved = self.out = 0
        self.best_points = max(self.best_points, self.points)
        self.save()
        return said

    def sleep(self, day):
        """On to tomorrow."""
        self.points += day.score
        self.today += day.earned()
        self.out = 0
        self.left = {k: v for k, v in day.left.items() if k not in ("blunt", "kretek")}
        self.juice, self.tanks, self.dial = dict(day.juice), dict(day.tanks), day.dial
        self.rep += day.rep
        day.rep = 0
        if self.strikes and not day.caught_today:
            self.strikes -= 1
        self.best_points = max(self.best_points, self.points)
        self.day += 1
        self.home = False
        day.score = 0
        self.save()

    def expelled(self, story=None):
        """All of it, gone. Only the record stays, and how far you've got in the story: your rep
        follows you. story: start that over too, with this (new_story(), or {} for a sandbox)."""
        fresh = Life(began=MONDAY, best_points=max(self.best_points, self.points), rep=self.rep, path=self.path,
                     story=self.story if story is None else story, met=dict(self.met) if story is None else {})
        if story is not None:
            fresh.rep = 0
        for f in fields(self):
            setattr(self, f.name, getattr(fresh, f.name))
        self.save()

    def describe(self):
        """What the save slots menu says about it."""
        if not self.story:
            what = "your old life, no story"
        elif self.story.get("finished"):
            what = "the story's done"
        else:
            from . import story

            what = story.progress(self)
        return f"day {self.day}, {self.weekday}, {self.points} points, {what}"

    def pocket(self):
        """What you leave the house with on a school day: your mom's lunch money, in points.
        Everything else you buy comes out of what's on you, then your savings (Day.cash)."""
        return LUNCH_MONEY

    @property
    def money(self):
        """There's no money any more, only points (the user, 2026-12-28)."""
        return self.points

    @money.setter
    def money(self, value):
        self.points = value


def new_story():
    """The story from the start: nothing done, no vapes, and she's just your TVI."""
    return {"on": True, "now": "", "step": 0, "done": [], "flags": [], "finished": False}
