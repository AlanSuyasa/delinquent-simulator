"""What lasts from one day to the next: the money in your shoebox, your name in the clique, what
you've bought, and tomorrow's news sounder. Nothing counts until you get it home.
"""

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

from .places import yours

SAVE_FILE = yours() / "save.json"
LUNCH_MONEY = 20
JAR = 6  # blunts in a full jar
WEEK = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MONDAY = WEEK.index("Monday")

# Jobs done for the clique, and what that makes you.
RANKS = [(0, "the new kid"), (15, "a runner"), (45, "a regular"), (100, "a jugg"), (180, "her right hand"), (300, "the boss of braille club")]

SHOP = {  # id: (name, price, what it does)
    "case": ("A padded case for the jar", 40, "Your paprika never breaks"),
    "speakers": ("Studio speakers", 60, "Your news sounder scores half as much again"),
    "cane": ("A steel cane", 80, "You win fights one hit sooner"),
    "pocket": ("A hidden pocket", 100, "Anybody who robs you only finds half"),
}


@dataclass
class Life:
    day: int = 1
    began: int = 0  # which day of the week day 1 was: a Monday now, but a Saturday in older saves
    money: int = 0
    points: int = 0
    today: int = 0  # points brought home today
    best_points: int = 0
    jobs: int = 0
    jar: int = 0  # blunts left in the paprika
    met_jar: bool = False  # whether she has given you one
    left: dict = field(default_factory=dict)  # percent in each vape
    gone: list = field(default_factory=list)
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
    week_longest: float = 0.0  # your best hit this week, in seconds
    state: int = 0  # how many times the state has called about a student
    coast: str = ""  # what they last heard
    plan: list = field(default_factory=list)  # the last thing braille club settled: [which, how]
    chicken: int = 0  # how many you've beaten, lung for lung
    braille: float = 0.0  # your best time on the braille typewriter
    home: bool = False  # whether you've got in from school today
    friends: dict = field(default_factory=dict)  # classmate id: {"talks", "last" (day), "number", "favor" (day)}
    news: list = field(default_factory=list)  # what you did at school last time, for the morning news (events.DEEDS)
    path: Path = None  # where it's kept, or None not to

    @classmethod
    def load(cls, path=SAVE_FILE):
        known = {f.name for f in fields(cls)} - {"path"}
        life = cls(path=path, began=MONDAY)
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            life.began = 0  # unless it says
            for k, v in saved.items():
                default = getattr(life, k, None)
                if k in known and (default is None and isinstance(v, (dict, type(None))) or type(v) is type(default)):
                    setattr(life, k, v)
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
    def weekday(self):
        return WEEK[(self.day - 1 + self.began) % len(WEEK)]

    @property
    def saturday(self):
        return self.weekday == "Saturday"

    @property
    def sunday(self):
        return self.weekday == "Sunday"

    @property
    def weekend(self):
        return self.saturday or self.sunday

    @property
    def school_tomorrow(self):
        return self.weekday not in ("Friday", "Saturday")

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
        self.today = day.score
        self.points += day.score
        self.money += day.cash
        self.jobs += day.jobs
        self.jar += day.jar
        self.left, self.gone, self.strikes = dict(day.left), sorted(day.gone), day.strikes
        self.home = True
        said = f"You're home. {day.score} points and {day.cash} dollars, safe."
        if day.jar:
            said += " And one jar of paprika."
        if self.rank > before:
            said += f" You've moved up. To the clique you're {RANKS[self.rank][1]} now."
        day.score = day.cash = day.jobs = day.jar = 0
        self.best_points = max(self.best_points, self.points)
        self.save()
        return said

    def sleep(self, day):
        """On to tomorrow."""
        self.points += day.score
        self.today += day.score
        self.left = {k: v for k, v in day.left.items() if k not in ("blunt", "kretek")}
        if self.strikes and not day.caught_today:
            self.strikes -= 1
        self.best_points = max(self.best_points, self.points)
        self.day += 1
        self.home = False
        day.score = 0
        self.save()

    def expelled(self):
        """All of it, gone. Only the record stays."""
        fresh = Life(began=MONDAY, best_points=max(self.best_points, self.points), path=self.path)
        for f in fields(self):
            setattr(self, f.name, getattr(fresh, f.name))
        self.save()

    def pocket(self):
        """What you leave the house with. Your mom makes up the rest."""
        self.money -= min(self.money, LUNCH_MONEY)
        return LUNCH_MONEY
