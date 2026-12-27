"""A level: floors, walls, ladders and the way out, read from a text file. No sound here.

Everything is on one line seen from the side: x in metres to the right, and height.
"""

from dataclasses import dataclass, field
from pathlib import Path

LEVELS = Path(__file__).resolve().parent.parent / "levels"

REACH = 6.0  # how far the cane shoots out
STEP_UP = 1.0  # a platform this much higher or lower can still be hooked
FOOT = 0.3  # how close to an edge or a wall you stand
AT = 0.6  # how close counts as being at a ladder or a door


@dataclass
class Floor:
    left: float
    right: float
    height: float
    material: str


@dataclass
class Thing:
    kind: str  # "wall" or "exit"
    x: float
    height: float
    material: str
    name: str


@dataclass
class Place:
    """Something in the wall behind you or beside your path: you can walk past it, or stop
    and press Enter. `to` is the room a door opens on, or what a spot is."""

    kind: str  # "door" or "spot"
    x: float
    height: float
    material: str
    name: str
    to: str


@dataclass
class Ladder:
    x: float
    bottom: float
    top: float
    material: str = "ladder"  # or "stairs"


@dataclass
class Touch:
    """Something the cane meets: "floor", "air", "hook", "ladder", "wall", "exit",
    "door" or "spot"."""

    kind: str
    x: float
    height: float
    material: str = ""


@dataclass
class Level:
    name: str = ""
    room: str = "Hallway"
    goal: str = ""
    start: tuple = (0.0, 0.0)
    floors: list = field(default_factory=list)
    things: list = field(default_factory=list)
    ladders: list = field(default_factory=list)
    places: list = field(default_factory=list)

    def floor_at(self, x, height, tolerance=0.01):
        """The floor under x nearest this height, within the tolerance."""
        found = [f for f in self.floors if f.left <= x <= f.right and abs(f.height - height) <= tolerance]
        return min(found, key=lambda f: abs(f.height - height)) if found else None

    def thing_at(self, x, height):
        return next((t for t in self.things if t.height == height and abs(t.x - x) <= AT), None)

    def place_at(self, x, height):
        found = [p for p in self.places if p.height == height and abs(p.x - x) <= AT]
        return min(found, key=lambda p: abs(p.x - x)) if found else None

    def ladder_at(self, x, height):
        found = [d for d in self.ladders if abs(d.x - x) <= AT and d.bottom <= height <= d.top]
        return min(found, key=lambda d: abs(d.x - x)) if found else None

    def span(self, x, height):
        """The ends of the floor you're on, and of every floor that carries straight on from it."""
        floor = self.floor_at(x, height)
        left, right = floor.left, floor.right
        for f in sorted((f for f in self.floors if f.height == floor.height), key=lambda f: f.left):
            if f.left <= right + 0.01 and f.right > right:
                right = f.right
        for f in sorted((f for f in self.floors if f.height == floor.height), key=lambda f: -f.right):
            if f.right >= left - 0.01 and f.left < left:
                left = f.left
        return left, right

    def limit(self, x, height, direction):
        """How far you can walk this way, and what stops you: "edge" or a Thing."""
        left, right = self.span(x, height)
        end, why = (right, "edge") if direction > 0 else (left, "edge")
        for t in self.things:
            if t.height == height and (t.x - x) * direction >= 0 and (t.x - end) * direction <= 0:
                end, why = t.x, t
        return end - direction * FOOT, why

    def sweep(self, x, height, direction, reach=REACH):
        """What the cane touches going outwards, nearest first. It taps the floor every
        metre, and stops at a wall or at the first platform past a gap."""
        out = []
        in_air = False
        solid = sorted((t for t in self.things if t.height == height), key=lambda t: abs(t.x - x))
        for i in range(1, int(round(reach * 10)) + 1):
            at = round(x + direction * i / 10, 3)
            last = round(x + direction * (i - 1) / 10, 3)
            for t in solid:
                if (t.x - last) * direction >= 0 and (at - t.x) * direction >= 0:
                    return out + [Touch(t.kind, t.x, height, t.material)]
            floor = self.floor_at(at, height, STEP_UP if in_air else 0.01)
            if floor is None:
                if not in_air:
                    in_air = True
                    out.append(Touch("air", at, height))
                continue
            if in_air:
                edge = floor.left if direction > 0 else floor.right
                return out + [Touch("hook", edge, floor.height, floor.material)]
            for d in self.ladders:
                if last * direction < d.x * direction <= at * direction and d.bottom <= height <= d.top:
                    out.append(Touch("ladder", d.x, height, d.material))
            for p in self.places:
                if p.height == height and last * direction < p.x * direction <= at * direction:
                    out.append(Touch(p.kind, p.x, height, p.material))
            if i % 10 == 0:
                out.append(Touch("floor", at, height, floor.material))
        return out

    def above(self, x, height):
        """What is overhead within reach: a ladder first, then the underside of a floor."""
        d = self.ladder_at(x, height)
        if d and d.top > height:
            return Touch("ladder", d.x, height + 1.0, d.material)
        over = [f for f in self.floors if f.left <= x <= f.right and 0 < f.height - height <= REACH]
        if over:
            f = min(over, key=lambda f: f.height)
            return Touch("floor", x, f.height, f.material)
        return Touch("air", x, height + 2.0)

    def below(self, x, height):
        d = self.ladder_at(x, height)
        if d and d.bottom < height:
            return Touch("ladder", d.x, height - 1.0, d.material)
        return Touch("floor", x, height, self.floor_at(x, height).material)


FIELDS = {"floor": 4, "wall": 4, "ladder": 3, "exit": 4, "start": 2, "door": 5, "spot": 5}


def parse(text):
    """Read a level. Raises ValueError naming the line that is wrong."""
    level = Level()
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, colon, rest = line.partition(":")
        key, rest = key.strip().lower(), rest.strip()
        try:
            if not colon:
                raise ValueError("there is no colon")
            if key in ("name", "room", "goal"):
                setattr(level, key, rest)
                continue
            if key not in FIELDS:
                raise ValueError(f"{key!r} is not something a level has")
            parts = [p.strip() for p in rest.split(",")]
            if key == "ladder" and len(parts) == 4:
                pass  # a ladder can say what it's made of: stairs
            elif len(parts) != FIELDS[key]:
                raise ValueError(f"{key} takes {FIELDS[key]} values, not {len(parts)}")
            if key == "floor":
                floor = Floor(*map(float, parts[:3]), parts[3])
                if floor.right <= floor.left:
                    raise ValueError("a floor goes from left to right")
                level.floors.append(floor)
            elif key == "ladder":
                level.ladders.append(Ladder(*map(float, parts[:3]), *parts[3:]))
            elif key in ("door", "spot"):
                level.places.append(Place(key, float(parts[0]), float(parts[1]), *parts[2:]))
            elif key == "start":
                level.start = tuple(map(float, parts))
            else:
                level.things.append(Thing(key, float(parts[0]), float(parts[1]), parts[2], parts[3]))
        except ValueError as e:
            raise ValueError(f"line {number}: {e}") from None
    if level.floor_at(*level.start) is None:
        raise ValueError("the start is not on a floor")
    for p in level.places:
        if level.floor_at(p.x, p.height) is None:
            raise ValueError(f"the {p.name} at {p.x:g} is not on a floor")
    for d in level.ladders:
        if not (level.floor_at(d.x, d.bottom) and level.floor_at(d.x, d.top)):
            raise ValueError(f"the ladder at {d.x:g} needs a floor at its top and bottom")
    return level


def load(name):
    return parse((LEVELS / f"{name}.txt").read_text(encoding="utf-8"))
