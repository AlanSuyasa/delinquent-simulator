"""The picture, for people who can see it: black stick figures on white, in a tall window for vertical
videos. Nobody's legs move. They slide.

It only looks at the game and never changes it. Everything is drawn small and blown up, so that it's
made of big square pixels, and then the words go on top at full size.
"""

import math
import random

from medbox_engine.menu import Menu

from . import gym
from .drive import Drive
from .fight import Fight
from .scene import Scene
from .science import Science

W, H = 270, 480  # the small picture: nine by sixteen
M = 20.0  # pixels to a metre across
UP = 28.0  # and up
FLOOR = 300  # where the floor you're on is
TALL = 52  # how tall everybody is
PAPER, INK = (255, 255, 255), (0, 0, 0)
RED, BLUE, GREY, SMOKE = (220, 0, 0), (0, 60, 220), (170, 170, 170), (150, 150, 150)
MANY = 700  # pixels of cloud at once
SLIDE = 9.0  # how fast people catch up with where they are
ROWS = 11  # how many lines of a menu there are, unless what you're on is longer than that
WAVY = 0.35  # how high you are when the picture starts to move

# Places that are really somebody: how they look.
PEOPLE = {"teacher": "", "coach": "cap", "mom": "hair", "sister": "hair", "riff": "", "drums": "", "lookout": "", "count": ""}
LOW = ("table", "couch", "bed", "shoebox", "meeting", "desk", "counter", "line", "brownies", "podium", "bench")
STRANGERS = {"cart": "crackhead", "seller": "cane salesman", "wise": "wise man", "robber": "robber"}


def window_size(desktop_height):
    """As big as fits, and always nine by sixteen."""
    f = 2.0 if desktop_height >= 1020 else 1.5 if desktop_height >= 780 else 1.0
    return int(W * f), int(H * f)


class Picture:
    def __init__(self, app, pygame, screen):
        self.app, self.pg, self.screen = app, pygame, screen
        pygame.font.init()
        self.small = pygame.Surface((W, H))
        self.f = screen.get_width() / W
        self.label_font = pygame.font.Font(None, int(13 * self.f))
        self.title_font = pygame.font.Font(None, int(22 * self.f))
        self.sub_font = pygame.font.Font(None, int(21 * self.f))
        app.subtitles.fits = lambda text: self.sub_font.size(text)[0] <= W * self.f * 0.9
        self.rng = random.Random(1)  # its own, so the game's luck is the same with it or without it
        self.where = None  # the level being drawn
        self.shown = {}  # who -> [x, height] where they've slid to
        self.cam = [0.0, 0.0]
        self.cloud = []  # [x, y up, how fast it rises, seconds left], in pixels
        self.puffs = []  # [seconds from now, x, height, seconds it goes on for]
        self.words = []  # (text, x, y) for on top
        self.t = self.dt = 0.0
        self.blank = False
        self.menu_was, self.menu_rows = None, []

    # ----------------------------------------------------------------- a frame

    def draw(self, dt):
        pictures, words = bool(self.app.setting("graphics")), bool(self.app.setting("text_mode"))
        if not pictures and not words:
            if not self.blank:
                self.screen.fill(INK)
                self.pg.display.flip()
            self.blank = True
            return
        self.blank = False
        self.dt = min(0.1, dt)
        self.t += self.dt
        self.words = []
        if pictures:
            self.scene()
            self.pg.transform.scale(self.small, self.screen.get_size(), self.screen)
            self.labels()
        else:
            self.screen.fill(INK)
        if words:
            self.menu()
            self.subtitles()
            self.captions()
        self.pg.display.flip()

    def scene(self):
        stack = self.app.stack
        s = next((s for s in reversed(stack) if isinstance(s, (Drive, Science, Scene))), None)
        self.paper, self.ink = PAPER, INK
        if s is not None and getattr(s, "tone", "") == "night":
            self.paper, self.ink = INK, PAPER
        self.small.fill(self.paper)
        if s is None:
            self.title()
        elif isinstance(s, Drive):
            self.road(s)
        else:
            self.move_camera(s)
            if isinstance(s, Science):
                self.classroom(s)
            else:
                self.place(s, next((f for f in stack if isinstance(f, Fight)), None))
            self.smoke(s)
            day = getattr(s, "day", None)
            score = day.score if day else getattr(s, "score", 0)
            self.word(s.TITLE if isinstance(s, Science) else s.level.name, W / 2, 26, True)
            self.word(f"{score} points", W / 2, 46)
            if self.app.high > WAVY:
                self.wave(min(1.0, self.app.high))
            if self.strobing(s):  # every strobe in the building, once a second, all together
                self.small.fill((255, 255, 255), special_flags=self.pg.BLEND_RGB_MAX)

    # The school's horn and strobe units, high on the hallway walls, downstairs and up.
    ALARMS = [(8.0, 0.0), (26.0, 0.0), (44.0, 0.0), (58.0, 0.0), (72.0, 0.0), (28.0, 3.5), (46.0, 3.5), (60.0, 3.5)]

    def strobing(self, s):
        alarm = getattr(s, "alarm", None)
        if not alarm or getattr(s, "room", "") != "school" or not alarm[0] <= self.app.clock <= alarm[1]:
            return False
        return (self.app.clock - alarm[0]) % 1.0 < 0.09

    def alarms(self, s):
        if getattr(s, "room", "") != "school" or getattr(s, "alarm", False) is False:
            return
        flash = self.strobing(s)
        for x, height in self.ALARMS:
            px, py = self.px(x), self.py(height) - 74
            if abs(px - W / 2) > W:
                continue
            self.box(px - 7, py - 6, 14, 12)  # the horn's grille
            self.box(px - 4, py + 7, 8, 5)  # the strobe's lens, underneath
            if flash:
                for dx, dy in ((-14, 4), (14, 4), (-10, 16), (10, 16), (0, 20)):
                    self.line(px, py + 10, px + dx, py + 10 + dy)

    def move_camera(self, s):
        level = getattr(s, "level", s)
        x = 6.5 if isinstance(s, Science) else s.x
        if self.where is not level or abs(x - self.cam[0]) > 6.0:
            self.where, self.shown = level, {}
            self.cloud, self.puffs = [], []
            self.cam = [x, s.height]
        k = min(1.0, 6.0 * self.dt)
        self.cam[0] += (x - self.cam[0]) * k
        self.cam[1] += (s.height - self.cam[1]) * k

    def slide(self, who, x, height):
        """Where to draw somebody: always on their way to where they are."""
        at = self.shown.setdefault(who, [x, height])
        if abs(at[0] - x) > 5.0:
            at[:] = x, height
        k = min(1.0, SLIDE * self.dt)
        at[0] += (x - at[0]) * k
        at[1] += (height - at[1]) * k
        return at

    def px(self, x):
        return W / 2 + (x - self.cam[0]) * M

    def py(self, height):
        return FLOOR - (height - self.cam[1]) * UP

    # ----------------------------------------------------------------- drawing things

    def line(self, x0, y0, x1, y1, colour=None, wide=2):
        self.pg.draw.line(self.small, colour or self.ink, (round(x0), round(y0)), (round(x1), round(y1)), wide)

    def box(self, x, y, w, h, colour=None, wide=2):
        self.pg.draw.rect(self.small, colour or self.ink, (round(x), round(y), round(w), round(h)), wide)

    def ball(self, x, y, r, colour=None, wide=2):
        self.pg.draw.circle(self.small, colour or self.ink, (round(x), round(y)), r, wide)

    def word(self, text, x, y, big=False):
        self.words.append((text, x, y, big))

    def man(self, x, y, look="", name="", facing=1, arm=None):
        """Somebody with their feet at y. Returns where their mouth is."""
        head = y - TALL + 8
        self.ball(x, head, 8)
        self.line(x, head + 8, x, y - 18)
        self.line(x, y - 18, x - 8, y)
        self.line(x, y - 18, x + 8, y)
        self.line(x, y - 32, x - 10, y - 23)
        if arm:
            self.line(x, y - 32, *arm)
        else:
            self.line(x, y - 32, x + 10, y - 23)
        if look == "hair":
            for side in (-1, 1):
                self.line(x + 8 * side, head - 2, x + 10 * side, head + 14)
        elif look == "tie":
            self.line(x, head + 10, x, y - 24, RED, 3)
        elif look in ("cap", "cop"):
            colour = RED if look == "cap" else BLUE
            self.small.fill(colour, (round(x) - 8, round(head) - 10, 17, 5))
            self.small.fill(colour, (round(x) + (4 if facing > 0 else -13), round(head) - 6, 10, 2))
        elif look == "flute":
            self.line(x + 2 * facing, head + 4, x + 18 * facing, head + 4, GREY, 3)
        elif look == "you":
            self.small.fill(self.ink, (round(x) - 8, round(head) - 4, 17, 4))  # sunglasses
        if name:
            self.word(name, x, y - TALL - 9)
        return x + 9 * facing, head + 4

    # ----------------------------------------------------------------- anywhere you can walk

    def place(self, s, fight):
        level = s.level
        for f in level.floors:
            y = self.py(f.height)
            x0, x1 = self.px(f.left), self.px(f.right)
            if f.material == "asphalt":
                self.small.fill(GREY, (round(x0), round(y), round(x1 - x0), 12))
            self.line(x0, y, x1, y, wide=3)
        for t in level.things:
            self.line(self.px(t.x), self.py(t.height), self.px(t.x), self.py(t.height) - 90, wide=4)
        for d in level.ladders:
            x, low, high = self.px(d.x), self.py(d.bottom), self.py(d.top)
            for side in (-6, 6):
                self.line(x + side, low, x + side, high)
            for k in range(int((low - high) / 9)):
                self.line(x - 6, low - 9 * k - 5, x + 6, low - 9 * k - 5)
        for p in level.places:
            if abs(self.px(p.x) - W / 2) < W:
                self.thing(s, p)
        for r in getattr(s, "roads", []):
            for t in r.passing:
                if t < 3.0:  # coming straight at you
                    self.car(self.px(r.middle), self.py(0.0), 62.0 / (1.0 + 1.6 * max(0.0, t)))
        self.alarms(s)
        self.everybody(s)
        self.you(s, fight)

    def thing(self, s, p):
        x, y, name = self.px(p.x), self.py(p.height), p.name
        if p.to in PEOPLE:
            if p.to in ("mom", "sister") and (getattr(s, "alone", False) or p.to == "mom" and s.mom is not None):
                return
            self.man(x, y, PEOPLE[p.to], name)
            return
        if p.kind == "door":
            self.box(x - 14, y - 64, 28, 64)
            self.small.fill(self.ink, (round(x) + 7, round(y) - 32, 3, 3))
            top = 64
        elif p.to == "stall":
            for foot in (-5, 3) if s.stalls.at(p.x) or s.stalls.mine == p.x else ():
                self.line(x + foot, y - 9, x + foot, y)
            self.box(x - 15, y - 62, 30, 52)
            top = 62
        elif p.to == "window":
            self.box(x - 14, y - 62, 28, 30)
            self.line(x, y - 62, x, y - 32)
            self.line(x - 14, y - 47, x + 14, y - 47)
            top = 62
        elif p.to == "car":
            self.car(x, y, 40)
            top = 40
        elif p.to == "hoop":
            rim = self.px(gym.RIM)
            self.line(rim + 14, y, rim + 14, y - 104)
            self.box(rim + 11, y - 112, 4, 30)
            self.line(rim - 8, y - 88, rim + 11, y - 88, RED, 3)
            top = 12
        elif p.to == "piano":
            self.box(x - 20, y - 38, 40, 38)
            for k in range(6):
                self.line(x - 15 + 6 * k, y - 22, x - 15 + 6 * k, y - 16)
            self.line(x - 20, y - 24, x + 20, y - 24)
            top = 38
        elif p.to in ("tuba", "drum"):
            self.ball(x, y - 18, 17)
            self.ball(x, y - 18, 7 if p.to == "tuba" else 2)
            top = 38
        elif p.to in LOW:
            self.box(x - 20, y - 18, 40, 5)
            self.line(x - 16, y - 13, x - 16, y)
            self.line(x + 15, y - 13, x + 15, y)
            if p.to == "bench":
                for who in getattr(s, "friends", []):
                    self.man(x - 24 + 9 * who, y)
                name = "your friends"
            top = 20 if p.to != "bench" else TALL
        else:
            self.box(x - 12, y - 28, 24, 28)
            top = 28
        self.word(name, x, y - max(top, TALL) - 9)  # over everybody's heads

    def car(self, x, y, size):
        self.box(x - size / 2, y - size * 0.5, size, size * 0.38)
        self.box(x - size * 0.32, y - size * 0.8, size * 0.64, size * 0.3)
        for side in (-0.35, 0.35):
            self.ball(x + side * size, y - size * 0.08, max(2, round(size * 0.1)), wide=0)

    def everybody(self, s):
        def add(who, x, height, look="", name="", facing=1):
            x, height = self.slide(who, x, height)
            if abs(self.px(x) - W / 2) < W * 0.6:
                self.man(self.px(x), self.py(height), look, name, facing)

        crowd = getattr(s, "crowd", None)
        if crowd:
            for k, w in enumerate(crowd.walkers):
                if w.room == s.room:
                    add(("walker", k), w.x, w.height)
            for k, (room, x, height, *kids) in enumerate(crowd.groups):
                if room == s.room:
                    for i in range(len(kids)):
                        add(("group", k, i, x), x + 1.1 * i, height)
            if crowd.helper:
                add("helper", s.x - 1.1 * s.facing, s.height, "", "trying to help")
            if s.friend and s.friend[0] == s.room and not s.asked:
                add("friend", *s.friend[1:], "", "your friend")
            if s.customer and s.room == "school" and s.day.package:
                add("customer", *s.customer, "", "waiting for a package")
            if s.bully and s.bully[0] == s.room and not s.fighting:
                add("bully", *s.bully[1:], "", "wants to fight")
            if s.fiend and s.room == "bathroom":
                add("fiend", s.fiend[0], 0.0, "", "wants the yart")
            if s.alena and s.alena[0] == s.room:
                add("girl", *s.alena[1:], "hair", "Alena")
            if s.room == "office":
                add("tvi", 4.4, 0.0, "hair", "your TVI")
            elif s.room == "club":
                add("tvi", 8.4, 0.0, "hair", "your TVI")
            elif s.room == "cafeteria":
                add("lunch", 5.0, 0.0, "hair", "lunch lady")
            p = s.principal
            if s.inside > 0 or s.club.inside > 0:
                add("principal", 2.0, 0.0, "tie", "THE PRINCIPAL")
            elif p and p.room == s.room:
                add("principal", p.x, p.height, "tie", "THE PRINCIPAL", p.way)
            f = s.flutes
            if f.after_you and f.behind <= 0 and f.state != "outside":
                way = 1 if s.x >= f.x else -1
                for k in range(f.count):
                    add(("flute", k), f.x - 0.55 * k * way, f.height + (0.12 if k % 2 else 0.0), "flute", "" if k else f"{f.count} flutes" if f.count > 1 else "a flute", way)
        for p in getattr(s, "people", []):
            if p.kind != "robber" or not p.met:
                add(("stranger", id(p)), p.x, 0.0, "", STRANGERS.get(p.kind, ""))
        if getattr(s, "cop", None):
            add("cop", s.cop.x, 0.0, "cop", "POLICE", 1 if s.x > s.cop.x else -1)
        if getattr(s, "level_name", "") == "street" and getattr(s, "her", None) is not None:
            self.car(self.px(108.0), self.py(0.0), 44)
            self.word("your TVI", self.px(108.0), self.py(0.0) - 46)
        if getattr(s, "mom", None) is not None:
            add("mom", s.mom, 0.0, "hair", "YOUR MOM", 1 if s.x > s.mom else -1)

    def you(self, s, fight):
        if getattr(s, "stalls", None) and s.stalls.mine is not None:
            return  # only your feet
        jump = 5.0 * self.dt if s.flight else 0.0  # the cane is quicker than you are
        x, height = self.slide("you", s.x, s.height)
        self.shown["you"][0] += (s.x - x) * min(1.0, jump)
        x, y = self.px(x), self.py(height)
        way = s.facing
        if fight and not fight.over:
            way = fight.toward()
            foe = self.px(fight.x)
            coming = fight.state == "winding"
            self.man(foe, y, "", "", -way, (foe - 20 * way, y - 38) if coming else None)
            if coming:
                self.word("!", foe, y - TALL - 14, True)
            elif fight.state == "open":
                self.word("oh no", foe, y - TALL - 10)
        hand = (x + 10 * way, y - 26)
        mouth = self.man(x, y, "you", "", way, hand)
        if s.flight:
            tip = self.px(s.flight[1][0]), self.py(s.flight[1][1])
        elif fight and fight.state == "open":
            tip = hand[0] + 24 * way, hand[1] - 12
        elif s.folded or s.climbing:
            tip = hand[0], hand[1] + 9
        else:
            tip = hand[0] + 17 * way, y - 1
        self.line(*hand, *tip)
        self.line(tip[0] - 3 * way, tip[1] - 3, *tip, RED, 3)
        self.vape(s, mouth, way)

    def vape(self, s, mouth, way):
        if getattr(s, "phase", "") == "pulling":
            x, y = mouth
            self.box(min(x, x + 8 * way), y - 2, 9, 4, wide=0)
            self.small.fill(RED, (round(x + 8 * way), round(y) - 2, 3, 4))
            if getattr(s, "pulled", 0.0) > 6.0 and self.t % 0.2 < 0.1:
                self.word("BLINKER", x, y - 30, True)

    # ----------------------------------------------------------------- class

    def classroom(self, s):
        y = FLOOR
        self.line(0, y, W, y, wide=3)
        self.box(self.px(0.8), y - 108, 74, 42)  # the board
        for k in range(3):
            self.line(self.px(0.8) + 8, y - 98 + 11 * k, self.px(0.8) + 62 - 13 * k, y - 98 + 11 * k, GREY)
        x, _ = self.slide("teacher", s.at_x, 0.0)
        looking = s.state in s.RISKY
        self.man(self.px(x), y, "tie", "" if looking else "the teacher", 1)
        if looking:
            self.word("!", self.px(x), y - TALL - 14, True)
        for k in range(5):
            self.desk(4.6 + 1.35 * k, y)
            mouth = self.man(self.px(4.6 + 1.35 * k), y, "you" if k == 4 else "", "you" if k == 4 else "")
        if s.asleep:
            self.word("z z z", mouth[0], mouth[1] - 26, True)
        self.vape(s, mouth, 1)

    def desk(self, x, y):
        self.box(self.px(x) + 3, y - 22, 14, 4)
        self.line(self.px(x) + 10, y - 18, self.px(x) + 10, y)

    # ----------------------------------------------------------------- clouds

    def puff(self, x, height, seconds, late):
        self.puffs.append([late, x, height, seconds])

    def smoke(self, s):
        """Square pixels, going up and coming apart."""
        dt, r = self.dt, self.rng
        if getattr(s, "phase", "") == "exhaling" and getattr(s, "pulled", 0.0) > 0.2:
            x, height = (10.0, 0.0) if isinstance(s, Science) else self.shown.get("you", (s.x, s.height))
            way = getattr(s, "facing", 1)
            self.spawn(x + 0.5 * way, height, min(9, 2 + int(1.5 * s.pulled)), way)
        for p in self.puffs:
            p[0] -= dt
            if p[0] <= 0:
                p[3] -= dt
                self.spawn(p[1], p[2], 4, 0)
        self.puffs = [p for p in self.puffs if p[3] > 0]
        for c in self.cloud:
            c[0] += r.uniform(-26.0, 26.0) * dt
            c[1] += c[2] * dt
            c[3] -= dt
        self.cloud = [c for c in self.cloud if c[3] > 0][-MANY:]
        left, up = W / 2 - self.cam[0] * M, FLOOR + self.cam[1] * UP
        for x, y, _, life in self.cloud:
            size = 4 if life > 0.6 else 2
            self.small.fill(SMOKE, (int((left + x) / 2) * 2, int((up - y) / 2) * 2, size, size))

    def spawn(self, x, height, n, way):
        r = self.rng
        for _ in range(n):
            self.cloud.append([x * M + r.uniform(-5, 5) + way * r.uniform(0, 14), height * UP + TALL - 12 + r.uniform(-4, 6), r.uniform(14.0, 48.0), r.uniform(0.7, 3.2)])

    # ----------------------------------------------------------------- everything else

    def road(self, d):
        """The back of your car, and what's coming."""
        far, near = 130, 360
        self.line(0, far, W, far)
        self.line(W / 2 - 12, far, -50, near + 60, wide=3)
        self.line(W / 2 + 12, far, W + 50, near + 60, wide=3)
        for k in range(5):
            u = ((k + (d.gone / 9.0) % 1.0) / 5.0) ** 2
            y = far + (near + 60 - far) * u
            self.line(W / 2, y, W / 2, y + 3 + 22 * u, wide=max(2, round(6 * u)))
        if d.oncoming:
            side, seconds = d.oncoming
            u = max(0.0, 1.0 - seconds / 2.4) ** 2
            self.car(W / 2 + side * (6 + 66 * u), far + 14 + (near - far) * u, 10 + 74 * u)
        self.car(W / 2 + 74 * d.y, near, 84)
        self.line(W / 2 + 74 * d.y - 27, near - 50, W / 2 + 74 * d.y - 58, near - 6)  # the cane, out of the window
        self.word(f"{round(d.speed * 2.24)} miles an hour", W / 2, 46)
        self.word("He can't see", W / 2, 26, True)
        if d.gap is not None:
            on = self.t % 0.4 < 0.2
            self.small.fill(RED if on else BLUE, (0, 372, W // 2, 8))
            self.small.fill(BLUE if on else RED, (W // 2, 372, W // 2, 8))
            self.word("POLICE", W / 2, 90, True)

    def title(self):
        x = 60 + (self.t * 22.0) % (W + 60) - 60
        self.line(0, FLOOR, W, FLOOR, wide=3)
        hand = (x + 10, FLOOR - 26)
        self.man(x, FLOOR, "you", "", 1, hand)
        self.line(*hand, hand[0] + 17, FLOOR - 1)
        self.line(hand[0] + 14, FLOOR - 4, hand[0] + 17, FLOOR - 1, RED, 3)
        self.word("High school", W / 2, 110, True)
        self.word("delinquent simulator", W / 2, 132, True)

    def wave(self, much):
        was = self.small.copy()
        self.small.fill(self.paper)
        for y in range(0, H, 4):
            self.small.blit(was, (round(7 * much * math.sin(y / 21.0 + 2.2 * self.t)), y), (0, y, W, 4))

    # ----------------------------------------------------------------- words

    def labels(self):
        """Every name, moved up until it isn't on top of another one."""
        taken, f = [], self.f
        for text, x, y, big in sorted(self.words, key=lambda w: (not w[3], -w[2])):
            x *= f
            font = self.title_font if big else self.label_font
            w, h = font.size(text)
            if x + w / 2 < 0 or x - w / 2 > W * f:
                continue
            r = self.pg.Rect(round(min(max(x - w / 2, 2), W * f - w - 2)), round(y * f - h / 2), w, h)
            while any(r.colliderect(t) for t in taken) and r.top > 60 * f:
                r.top -= h
            taken.append(r)
            self.screen.blit(font.render(text, False, self.ink), r)

    def menu(self):
        """Whatever menu is open, or what you're typing, for as long as it's open."""
        top = self.app.stack[-1] if self.app.stack else None
        if isinstance(top, Menu) and top.items:
            now = (id(top), top.pos, int(self.t * 4))
        elif hasattr(top, "text") and hasattr(top, "key"):
            now = (id(top), top.text)
        else:
            return
        if now != self.menu_was:
            self.menu_was = now
            self.menu_rows = self.list_of(top) if isinstance(top, Menu) else self.typing(top)
        h, width = self.sub_font.get_linesize(), self.screen.get_width()
        pad = round(5 * self.f)
        box = self.pg.Rect(pad, round(60 * self.f), width - 2 * pad, h * len(self.menu_rows) + 2 * pad)
        self.screen.fill(PAPER, box)
        self.pg.draw.rect(self.screen, INK, box, 2)
        y = box.top + pad
        for text, chosen in self.menu_rows:
            if chosen:
                self.screen.fill(INK, (box.left + 3, y, box.width - 6, h))
            self.screen.blit(self.sub_font.render(text, True, PAPER if chosen else INK), (box.left + pad, y))
            y += h

    def list_of(self, menu):
        """[(a line, whether it's what you're on)]"""
        wrap, items, pos = self.app.subtitles.wrap, menu.items, menu.pos
        title = [(row, False) for row in wrap(f"{menu.title.rstrip('.')}{'' if menu.title[-1:] in '?!' else ':'}")]
        rows = [(row, True) for row in wrap(items[pos].text())]
        room = ROWS - len(title) - len(rows)
        above, below = pos - 1, pos + 1
        while room > 0 and (above >= 0 or below < len(items)):
            if below < len(items):
                rows.append((self.short(items[below].text()), False))
                below += 1
                room -= 1
            if room > 0 and above >= 0:
                rows.insert(0, (self.short(items[above].text()), False))
                above -= 1
                room -= 1
        if above >= 0 or below < len(items):
            title.append((f"{pos + 1} of {len(items)}", False))
        intro = [(row, False) for row in wrap(menu.intro)] if menu.intro else []
        return title + rows + intro

    def typing(self, entry):
        prompt = getattr(entry, "prompt", None) or entry.item.label
        wrap = self.app.subtitles.wrap
        return [(row, False) for row in wrap(prompt)] + [(row, True) for row in wrap(f"{entry.text}_")]

    def short(self, text):
        fits = self.app.subtitles.fits
        if fits(text):
            return text
        while text and not fits(text + "..."):
            text = text[:-1]
        return text.rstrip() + "..."

    def captions(self):
        """What people are saying to you, black on white, over where the subtitles go."""
        rows = self.app.captions.rows()
        h = self.sub_font.get_linesize()
        y = round((H - 22) * self.f) - h * (self.app.subtitles.LINES + len(rows))
        for text in rows:
            words = self.sub_font.render(text, True, INK)
            x = (self.screen.get_width() - words.get_width()) // 2
            pad = round(4 * self.f)
            self.screen.fill(PAPER, (x - pad, y, words.get_width() + 2 * pad, h))
            self.screen.blit(words, (x, y + (h - words.get_height()) // 2))
            y += h

    def subtitles(self):
        lines = self.app.subtitles.page
        if not lines:
            return
        h = self.sub_font.get_linesize()
        y = round((H - 16) * self.f) - h * len(lines)
        for text in lines:
            words = self.sub_font.render(text, True, PAPER)
            x = (self.screen.get_width() - words.get_width()) // 2
            pad = round(4 * self.f)
            self.screen.fill(INK, (x - pad, y, words.get_width() + 2 * pad, h))
            self.screen.blit(words, (x, y + (h - words.get_height()) // 2))
            y += h
