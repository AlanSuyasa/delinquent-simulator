"""The gym: Coach, a free throw line, and the bleachers. Nobody knows what goes on behind them.
It's something different every day, and it's never what they think."""

from . import talk
from .closet import Gadget
from .phone import Contact

COACH, LINE, RIM = 6.0, 14.0, 18.0
SEES = 9.0  # metres Coach sees a cloud from
HEARS = 4.0  # and hears you walking past, if you aren't sneaking
CLEAN, IN = 0.075, 0.15  # seconds off the beat for nothing but net, and for in at all
MISSES = 3
SHOOTER = 4  # which kid taps the rim for you

CONTACT = Contact(
    "coach", "Coach", "coach",
    ["Hey! There he is! Are you on my team?", "Walk it off! Whatever it is!"],
    [],
    [
        ("Am I in this class?", ["Everybody's in this class. That's what life is.", "I've got a list. I lost it in March."]),
        ("What's behind the bleachers?", [
            "I went back there once. Nineteen ninety eight. I don't talk about it.",
            "Nobody knows. I've got a whistle and a master key, and I don't know.",
        ]),
        ("Can I play dodgeball?", ["Can you? Son, you'd be the only one not flinching.", "Last time you played, you won. Nobody wanted to be the one who hit you."]),
        ("I have a note", ["Is it from a doctor? Is it from you? Good enough. Sit down.", "This is blank. Oh, it's got bumps on it. Okay. I believe you."]),
        ("Any advice, Coach?", ["Hydrate. Stretch. Never trust a man with clean shoes.", "You miss a hundred percent of the buses you don't run for."]),
    ],
)


class FreeThrows(Gadget):
    """Somebody taps the rim three times with a broom, evenly, and you shoot on the fourth."""

    def enter(self, app):
        self.app = app
        self.streak = self.top = self.missed = 0
        self.t, self.taps, self.beat = 0.0, [], None
        app.say("The free throw line. Somebody taps the rim for you, three times, evenly. Press Space where the fourth tap would be. Escape walks away.")
        self.next_ball(4.5)

    def next_ball(self, late):
        """The taps are quicker or slower every time."""
        gap = self.scene.rng.uniform(0.36, 0.78)
        start = self.t + late
        self.taps = [start + gap * k for k in range(3)]
        self.first, self.beat = start, start + 3 * gap

    def work(self, dt):
        s = self.scene
        self.t += dt
        while self.taps and self.t >= self.taps[0]:
            self.taps.pop(0)
            self.engine.tap("ladder", 0.7, **s.heard(RIM, 1.5, 0.8))
        if self.beat is not None and self.t > self.beat + 0.5:
            self.miss("You're still holding the ball.")

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "escape":
            app.pop()
        elif key.name == "space":
            self.shoot()

    def shoot(self):
        s = self.scene
        if self.beat is None or self.t < self.first:
            self.engine.fx("dribble", **s.heard(LINE + 0.5, -1.4, 0.7))
            return
        off = self.t - self.beat
        self.beat, self.taps = None, []
        how = "net" if abs(off) <= CLEAN else "rattle" if abs(off) <= IN else "rim"
        s.soon(0.75, lambda: self.engine.fx(how, **s.heard(RIM, 1.5, 0.9)))
        s.soon(1.5, lambda: self.engine.fx("dribble", **s.heard(RIM, -1.4, 0.6)))
        s.soon(1.0, lambda: self.app.stack[-1] is self and self.lands(how, off))

    def lands(self, how, off):
        s = self.scene
        if how == "rim":
            self.miss("Early." if off < 0 else "Late.")
            return
        self.streak += 1
        points = 0
        if self.streak > s.best_shots:  # only what beats your best today
            s.best_shots = self.streak
            points = 10 * self.streak
            s.day.score += points
        self.top = max(self.top, self.streak)
        said = "Nothing but net." if how == "net" else "It rattles in."
        self.app.say(f"{said} {self.streak} in a row.{f' {points} points.' if points else ''}")
        if self.streak % 3 == 0:
            s.outcry(talk.HOOP_WILD, s.witnesses(), 3, 0.8)
        elif self.streak == 5:
            s.talk("coach", s.fresh(talk.COACH_IMPRESSED), COACH, 0.0, 0.8)
        self.next_ball(1.9)

    def miss(self, why):
        s = self.scene
        self.streak = 0
        self.missed += 1
        self.beat = None
        if self.missed < MISSES:
            self.app.say(f"{why} {MISSES - self.missed} left.")
            self.next_ball(2.0)
            return
        self.app.pop(sound=False)
        self.app.say(f"{why} They need the ball back. Your best was {self.top} in a row." if self.top else f"{why} They need the ball back. You've never looked at a basketball in your life, and it shows.")
        s.speak(SHOOTER, s.fresh(talk.HOOP_OVER), LINE + 2.0, 0.7)


# What goes on back there. Each is what you're told it is, who says something and what, and then what
# you can do about it: (what you do, who answers, their answer, how it went, points, dollars in the story (ten points each), what else).
SECRETS = [
    (
        "It's a barber shop. There's a chair, and a line.", 6, "Next. Oh, it's you. You've got a cancellation at three.",
        [
            ("Get a haircut", 6, "Don't move. I'm self taught. I was taught this morning.", "You get a haircut. It feels expensive.", 80, -5, ""),
            ("Ask who cuts the barber's hair", 6, "Get out. No. Sit down. That's a good question.", "The whole line goes quiet to think about it.", 60, 0, ""),
        ],
    ),
    (
        "It's a poker game. They're playing for snack packs.", 3, "Deal him in. He's got the best poker face in this school.",
        [
            ("Bluff", 3, "I can't read him! He's not looking at anything!", "You win eleven snack packs and nine dollars with a pair of nothing.", 90, 9, "food"),
            ("Read the cards with your fingers", 0, "Hey! Are those bumps? Who put bumps on the cards?", "It's your TVI's deck. You know everybody's hand.", 120, 12, ""),
        ],
    ),
    (
        "It's Thanksgiving. The whole dinner, with a tablecloth.", 2, "Shut the bleacher! You're letting the warm out! Grab a plate.",
        [
            ("Sit down and eat", 2, "My grandma made the rolls. She's in the second row.", "You have two plates. It's a Tuesday in spring, probably.", 70, 0, "food"),
            ("Say what you're thankful for", 7, "That was beautiful. Was that about a vape?", "Somebody is crying into the gravy.", 100, 0, "food"),
        ],
    ),
    (
        "It's a man doing everybody's taxes. He's in eleventh grade.", 0, "Have a seat. Did you have any income this year that you'd call tactile?",
        [
            ("Tell him everything", 0, "I'm going to stop you there. Legally, I didn't hear that.", "You're owed fourteen dollars, and he pays it out of his own sock.", 70, 14, ""),
            ("Claim your cane as a dependent", 0, "Does it live with you? Do you feed it? Then yes.", "It has a social security number now.", 110, 0, ""),
        ],
    ),
    (
        "It's a repair shop for dead geeks. There's a soldering iron, and a very serious person.", 4, "Don't touch anything. What are its symptoms?",
        [
            ("Hand yours over", 4, "I've seen worse. I've seen so much worse.", "It comes back full, and slightly warm.", 40, 0, "geek"),
            ("Ask if he's qualified", 4, "I fixed a microwave once. It fixed me back.", "He shows you the scar. You feel it. It's shaped like Ohio.", 80, 0, ""),
        ],
    ),
    (
        "It's a wedding. Two hall monitors are getting married, with ring pops.", 7, "Shh! Sit on the bride's side. The groom's side is full.",
        [
            ("Object", 7, "Oh my god. He objected. On what grounds?", "You say, no running. They respect that. The wedding goes on.", 120, 0, ""),
            ("Give a speech", 6, "I've never heard anybody rhyme anything with hall pass.", "They ask you to be the godfather of a hamster.", 90, 0, ""),
        ],
    ),
    (
        "It's a goose. Everybody's just sitting quietly around a goose.", 3, "Don't make eye contact. Oh. You're good. You go first.",
        [
            ("Pet the goose", 3, "It's letting him! It's never let anybody!", "The goose puts its whole neck on your shoulder. You are its favorite.", 150, 0, ""),
            ("Ask why there's a goose", 2, "It was here when we got here. We think it's a substitute.", "It teaches second period health.", 70, 0, ""),
        ],
    ),
    (
        "It's a support group for people who've been helped across the street.", 0, "Welcome. Nobody here is going to touch your arm.",
        [
            ("Share your story", 0, "Eleven times? The same street? You weren't even crossing?", "They clap. Quietly. You get a sticker you can feel.", 100, 0, ""),
            ("Just listen", 4, "She put me on a bus. I was waiting for my mom.", "You've never felt so understood by a folding chair.", 70, 0, ""),
        ],
    ),
]


def secret_menu(s):
    """Today's. It's only on once."""
    if s.saw:
        s.app.say("It's all packed up. There's nothing here, and there never was.")
        return
    s.busy_hands()
    what, who, hello, does = SECRETS[s.secret % len(SECRETS)]
    s.speak(who, hello, s.x + 1.0, 0.8)

    def act(who, answer, news, points, cash, extra):
        def fn():
            s.saw = True
            s.day.score += points + 10 * cash  # the dollars in the story, as points
            if extra == "food":
                s.engine.munch(**s.heard(s.x, 0.0, 0.6))
                s.app.sober_up(0.6)
            elif extra == "geek":
                s.day.fresh("geekbar")
            s.speak(who, answer, s.x + 1.0, 0.8)
            return f"{news} {points} points. You were never here."

        return fn

    s.choose(what, *[(label, act(*rest)) for label, *rest in does], ("Back away slowly", lambda: "You back away. It keeps going without you."))
