"""Everybody else at school: kids walking by, kids standing around talking, the babble of all
of them at once, and whoever your cane just hit in the ankle."""

from . import play, talk

SPOTS = [(9.0, 0.0), (17.0, 0.0), (26.0, 0.0), (34.0, 0.0), (43.0, 0.0), (53.0, 0.0), (61.0, 0.0), (73.0, 0.0),
         (26.0, 3.5), (36.0, 3.5), (45.0, 3.5), (56.0, 3.5)]
TABLES = [(8.0, 0.0), (13.0, 0.0), (20.0, 0.0)]
STRETCHES = [(2.0, 45.0, 0.0), (50.0, 80.0, 0.0), (23.0, 61.0, 3.5)]
KIDS = 8
WALKING = [0, 3, 4, 5, 6, 7]  # the voices of the kids walking past: not your sister's or yours
# How loud the babble is: (room, whether it's lunch)
BABBLE_LEVEL = {("school", False): 0.32, ("school", True): 0.14, ("cafeteria", True): 0.75}
# What there is to talk about in some rooms
ABOUT = {"bathroom": talk.GEEK, "gym": talk.GYM, "band": talk.BAND, "bleachers": talk.BEHIND}
NEARBY = 16.0  # how far off you can follow what someone is saying
HELP_TIME = 16.0  # seconds somebody helps you for


def anybody():
    """The kids standing about talking: ReLoq C's, but not 1 (your sister) or 2 (you, Jayden), and
    the Cerence strangers if they're here."""
    from .classmates import STRANGERS

    return [k for k in range(KIDS) if k not in (1, 2)] + STRANGERS


def boys():
    """Who can be in the boys' bathroom."""
    from .classmates import BOYS, STRANGER_BOYS

    return [*BOYS, *STRANGER_BOYS]


class Walker:
    def __init__(self, rng, room, stretch):
        left, right, self.height = stretch
        self.room = room
        self.x = play.snap(rng.uniform(left, right))
        self.way = rng.choice([-1, 1])
        self.effort = rng.uniform(0.35, 0.85)
        self.wait = rng.random() * 0.5


class Crowd:
    def __init__(self, school):
        self.school = school
        self.rng = school.rng
        self.lunch = False
        self.walkers = []
        self.groups = []  # [(room, x, height, who, who)]
        self.slam = 2.0
        self.until_chat = 1.0
        self.chat = []  # [(sound to come, words, room, x, height)], one after another
        self.chat_playing = None  # (sound id, over at, x): the line of the chat that's being said
        self.chat_clock = 0.0
        self.babble_id = None
        self.level = 0.0
        self.told = False  # whether you know that you can fight them
        self.clumsy = 6.0  # seconds before your cane can hit anyone again
        self.helper = None  # [who, seconds left, seconds until they say something]

    def gather(self, lunch):
        """The bell has let everybody out."""
        r, self.lunch = self.rng, lunch
        self.walkers = [Walker(r, "school", STRETCHES[k % 3]) for k in range(3 if lunch else 8)]
        spots = r.sample(SPOTS[1:], 3 if lunch else 6) + SPOTS[:1]  # always somebody by the front doors
        self.groups = [("school", *s, *r.sample(anybody(), 2)) for s in spots]
        if lunch:
            self.walkers += [Walker(r, "cafeteria", (2.0, 23.0, 0.0)) for _ in range(4)]
            self.groups += [("cafeteria", *t, *r.sample(anybody(), 2)) for t in TABLES]
        self.groups += self.regulars()

    def scatter(self):
        """Into class. The hallway goes quiet."""
        self.walkers, self.groups, self.chat = [], self.regulars(), []

    def regulars(self):
        """There's always somebody in the bathroom. They're not there to go to the bathroom."""
        kids = self.rng.sample(boys(), 4)  # it's the boys' bathroom
        found = [("bathroom", 5.0, 0.0, *kids[:2]), ("bathroom", 11.5, 0.0, *kids[2:])]
        # And in the gym and the band hall. And behind the bleachers, though nobody will say so.
        for room, x in (("gym", 19.0), ("gym", 31.0), ("band", 6.5), ("band", 13.5), ("bleachers", 6.0)):
            found.append((room, x, 0.0, *self.rng.sample(anybody(), 2)))
        return found

    def hush(self):
        if self.babble_id is not None:
            self.school.engine.stop(self.babble_id)
            self.babble_id = None

    # ----------------------------------------------------------------- time

    def update(self, dt):
        self.clumsy -= dt
        self.roar(dt)
        if self.walkers:
            self.walk(dt)
        if not self.school.fighting:
            self.talk(dt)
        if self.helper:
            self.help(dt)

    def roar(self, dt):
        """The sound of everybody talking at once."""
        s = self.school
        want = 0.0
        if any(g[0] in ("school", "cafeteria") for g in self.groups):  # not only the regulars
            want = BABBLE_LEVEL.get((s.room, self.lunch), 0.05) * s.app.setting("kids")
        before = self.level
        step = 0.35 * dt
        self.level += max(-step, min(step, want - self.level))
        if not s.app.babble_sound:
            if not s.app.babble_coming or not s.app.babble_coming.done():
                return
            s.app.babble_sound = s.app.babble_coming.result()
        if self.level <= 0:
            self.hush()
        elif self.babble_id is None:
            self.babble_id = s.engine.play_made(s.app.babble_sound, self.level, None, looping=True)
        elif self.level != before:
            s.engine.sound_gain(self.babble_id, self.level)

    def walk(self, dt):
        s = self.school
        for w in self.walkers:
            w.wait -= dt
            if w.wait > 0:
                continue
            w.wait += play.pace(w.effort)
            w.x = play.snap(w.x + w.way * play.UNIT)
            if not s.levels[w.room].floor_at(w.x + 1.5 * w.way, w.height):
                w.way = -w.way
            if w.room == s.room and w.height == s.height and abs(w.x - s.x) < 22:
                s.engine.step("tile", "sneakers", w.effort, **s.heard(w.x, w.height, 0.45))
        self.slam -= dt
        if self.slam <= 0:
            self.slam = self.rng.uniform(2.0, 6.0)
            if s.room == "school":
                s.engine.tap("locker", 0.9, **s.heard(s.x + self.rng.uniform(-14, 14), s.height, 0.3))

    # ----------------------------------------------------------------- talking

    def talk(self, dt):
        """The group nearest you, saying nothing of any use."""
        s = self.school
        if not s.app.classmate:
            return
        self.chat_clock += dt
        self.until_chat -= dt
        if self.until_chat > 0:
            return
        if self.helper:
            return  # they're busy helping
        if self.chat:
            sound, text, room, x, height = self.chat[0]
            if sound.done():
                self.chat.pop(0)
                sound = sound.result()
                if room == s.room:
                    s.app.spoke(text)
                    played = s.engine.play_made(sound, **s.heard(x, height, 0.45 * s.app.setting("kids")))
                    self.chat_playing = (played, self.chat_clock + sound.seconds, x)
                    s.app.heard("A kid", text, aimed=False)
                self.until_chat = sound.seconds + (0.12 if self.chat else self.rng.uniform(*((0.5, 1.6) if s.room == "bathroom" else (0.6, 2.2))))
            return
        near = [g for g in self.groups if g[0] == s.room and g[2] == s.height and abs(g[1] - s.x) < NEARBY]
        if not near:
            return
        room, x, height, a, b = min(near, key=lambda g: abs(g[1] - s.x) + self.rng.uniform(0, 6))
        about = talk.LUNCH if room == "cafeteria" and self.rng.random() < 0.6 else ABOUT.get(room, talk.CHATS)
        from . import story

        rumors = story.gossip(s)
        if rumors and self.rng.random() < 0.55:
            about = rumors  # what's going round
        else:
            from . import moments

            season = moments.chats(getattr(s, "life", None))
            if season and self.rng.random() < 0.4:
                about = season  # Halloween, birthdays and the rest
        chats = s.app.fresh(about)
        if not chats:
            self.until_chat = 2.0  # they've run out of things to say
            return
        chat = self.rng.choice(s.app.rested(chats))
        for text in chat:
            s.app.spoke(text)
        self.chat = [(s.voice(text, (a, b)[k % 2]), text, room, x + 0.6 * (k % 2), height) for k, text in enumerate(chat)]

    # ----------------------------------------------------------------- your cane, their ankle

    def stepped(self, way):
        """You took a step that way, with the cane out in front."""
        s = self.school
        if self.clumsy > 0 or self.helper or s.fighting:
            return
        cane = s.x + way * 1.0
        near = [(g[1], g[2], g[3]) for g in self.groups if g[0] == s.room] + [(w.x, w.height, WALKING[k % len(WALKING)]) for k, w in enumerate(self.walkers) if w.room == s.room]
        hit = next((n for n in near if n[1] == s.height and abs(n[0] - cane) < 0.8), None)
        if not hit:
            return
        x, height, who = hit
        if s.folded or self.rng.random() > 0.3:
            self.clumsy = 5.0
            lines = s.app.fresh(talk.WATCH_IT, lambda t: [t])
            if s.effort() == 1.0 and lines:
                s.say_kid(self.rng.choice(lines), who, x)
            return
        self.clumsy = 35.0
        self.cut_off()
        s.engine.tap("carpet", 0.8, **s.heard(x, height, 0.9))
        s.engine.thud(0.15, **s.heard(x, height, 0.7))
        s.say_kid(s.fresh(talk.OH_MY_GOD), who, x, 1.0, excited=1)
        s.principal.hear(s.room, x, height)
        self.helper = [who, HELP_TIME, 6.0]
        if not self.told:
            self.told = True
            s.app.say("X fights them, if you've had enough.", interrupt=False)

    def cut_off(self):
        """Whatever the kids were chatting about stops, mid word: they've got somebody to help now
        (the user, 2026-12-29)."""
        if self.chat_playing and self.chat_clock < self.chat_playing[1]:
            self.school.engine.stop(self.chat_playing[0])
        self.chat_playing, self.chat = None, []
        self.until_chat = 1.0

    def help(self, dt):
        """They're walking with you now. Nobody asks where you're going, though."""
        s, h = self.school, self.helper
        h[1] -= dt * (3.0 if s.effort() == 1.0 and s.held & {"left", "right"} else 1.0)  # you can outrun them
        h[2] -= dt
        if s.iep == "leave":
            h[1] = min(h[1], 1.5)  # you're allowed to leave any conversation
        if h[1] <= 0:
            self.helper = None
            s.say_kid(s.fresh(talk.BYE), h[0], s.x - s.facing * 1.2, 0.8, excited=1)
        elif h[2] <= 0 and h[1] > 4:
            h[2] = self.rng.uniform(4.5, 6.0)
            s.say_kid(s.fresh(talk.HELPING), h[0], s.x - s.facing * 0.9, 0.8, excited=1)

    def follow(self):
        if self.helper:
            s = self.school
            s.engine.step("tile", "sneakers", 0.6, **s.heard(s.x - s.facing * 0.9, s.height, 0.6))
