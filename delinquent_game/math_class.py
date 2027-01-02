"""Math class. She reads the board out exactly as it was typed: "x back slash g e q 7."
Nobody knows what that means but you, so you tell them.

She writes with her back to you, and the chalk covers a quick hit. Then she reads it, turns
round, and looks at the one person who can answer.
"""

from . import buffers
from .science import FREE, FREE_COVER, FRONT, GRACE, Science, pick

LETTERS = dict(zip("abcdefghijklmnopqrstuvwxyz", "ay bee see dee ee eff gee aitch eye jay kay ell em en oh pea cue are ess tee you vee double-you ex why zee".split()))
RIGHT = 25
TRUE_OR_FALSE = 10
PATIENCE = 14.0  # seconds she waits for you
PROBLEMS = 5  # and then she leaves you all alone

# How each command looks on the board, and what it says in English.
COMPARE = {
    "geq": ("x \\geq {a}", "x is greater than or equal to {a}", lambda x, a: x >= a),
    "leq": ("x \\leq {a}", "x is less than or equal to {a}", lambda x, a: x <= a),
    "neq": ("x \\neq {a}", "x is not equal to {a}", lambda x, a: x != a),
}
OTHERS = {
    "frac": ("\\frac{{{a}}}{{{b}}}", "{a} over {b}"),
    "times": ("{a} \\times {b}", "{a} times {b}"),
    "sqrt": ("\\sqrt{{{a}}}", "the square root of {a}"),
    "pm": ("{a} \\pm {b}", "{a} plus or minus {b}"),
    "approx": ("{a} \\approx {b}", "{a} is about equal to {b}"),
    "infty": ("{a} < \\infty", "{a} is less than infinity"),
}

KEYS = [
    "She writes on the board with her back to you. The chalk covers a quick hit",
    "Then she reads out what she wrote, one character at a time, and turns round",
    "Up and Down go through what it could mean. Enter tells the class. 1, 2 and 3 pick one straight away",
    "There are only five. After that she sits down to grade, and looks up now and then",
    "You can't answer with a mouthful, so breathe out first",
    "A right answer scores. A wrong one makes her watch you",
    "Hold Backspace to pull, let go to breathe out. V changes vape. Hold Control to hold a cough in",
    "T whispers to whoever's beside you. P gets your phone out under the desk. Z puts your head down and sleeps",
    "Talking can be heard, a phone can be seen, and FaceTime in class is exactly as bad an idea as it sounds",
    "To get out of class, text Tyler where the vapes are. The principal runs off to look. Then press Escape, and walk out",
    "When she sits down to grade, she says do your work, and time goes by, or you may walk around. Then Left and Right get you up, and Enter talks to whoever's desk you're at. Who's in class is different every time. Don't be too loud",
    "S says your score, the time left and how suspicious she is",
    "R repeats what's on the board. W says what was last whispered to you",
    "Y tells the day, the date and the time",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    "Escape pauses",
]


def pieces(raw):
    """Each thing she reads out, as the player's screen reader should say it."""
    out, i = [], 0
    while i < len(raw):
        c = raw[i]
        i += 1
        if c == "\\":
            j = i
            while j < len(raw) and raw[j].isalpha():
                j += 1
            out.append("backslash " + " ".join(raw[i:j]))
            i = j
        elif c.isdigit():
            while i < len(raw) and raw[i].isdigit():
                c += raw[i]
                i += 1
            out.append(c)
        elif c != " ":
            out.append({"{": "open brace", "}": "close brace", "<": "less than"}.get(c, c))
    return out


def spoken(raw):
    """The same for her voice, with every letter by name, all in one breath."""
    words = []
    for p in pieces(raw):
        if p.startswith("backslash "):
            words += ["back", "slash"] + [LETTERS[c] for c in p.split()[1:]]
        else:
            words.append(LETTERS.get(p, p))
    return " ".join(words) + "."


class Problem:
    def __init__(self, rng):
        a, b = rng.sample(range(2, 10), 2)
        self.check = None  # (question, whether it's true)
        if rng.random() < 0.55:
            kinds = list(COMPARE)
            kind = pick(rng, kinds)
            raw, plain, test = COMPARE[kind]
            wrong = [COMPARE[k][1] for k in kinds if k != kind]
            x = a + rng.choice([-1, 0, 1])
            self.check = (f"x equals {x}. True or false?", test(x, a))
        else:
            kind = pick(rng, list(OTHERS))
            raw, plain = OTHERS[kind]
            wrong = rng.sample([OTHERS[k][1] for k in OTHERS if k != kind], 2)
        self.raw = raw.format(a=a, b=b)
        self.answer = plain.format(a=a, b=b)
        self.options = [self.answer] + [w.format(a=a, b=b) for w in wrong]
        rng.shuffle(self.options)
        self.read = ", ".join(pieces(self.raw))


class Math(Science):
    TITLE = "Math class"
    KEYS = KEYS
    OPENING = ["Good morning. The worksheet is not accessible. I will read it out loud.", "Sit down. Page forty. It's all in lay tech."]
    OPENED = "She told you the worksheet isn't accessible."
    WARNINGS = ["Something back there is not on the worksheet.", "I can smell mango. Mango is not a variable.", "Whoever is humming back there, show your work."]
    CAUGHT = ["Give me that. This is not a calculator.", "Subtract that from your pocket. Now."]
    TOLD_OFF = ["Is that on the worksheet? Then why are you doing it?", "Excuse me. Eyes on the board. I know. Ears on the board.", "I can wait. I am paid either way."]
    PASS = "They have both your vapes. She writes you a pass to your TVI, in lay tech."
    HE, TAKES = "She's", "She takes the"
    RISKY = ("staring", "asking", "warning")
    LOOKING = "looking"
    DO_WORK = ["Do the odd numbers on page forty. I'll know.", "Work on your worksheet. Quietly. It's still not accessible."]
    FREE_TIME = ["You may walk around. Don't be too loud.", "Go ahead and stretch. Don't be too loud. I am grading."]
    SIT_DOWN = ["Okay. Back to your seats.", "Sit down please. Eyes on the board. Ears on the board."]
    CHATTY = ("grading", "writing", "settling", "spelling", "page")

    def voice(self, words, a, b):
        make = self.app.grownup
        return self.reader.ahead(make, words, "math", self.rng.randrange(1 << 32)) if make else self.reader.line(words, a, b)

    def prepare(self):
        self.problem = None
        self.stroke = 0.0
        self.options, self.choice = [], 0
        self.given = 0  # problems so far
        self.shuffle = 0.0
        self.next_problem()

    def next_problem(self):
        p = Problem(self.rng)
        self.next = (p, self.voice(spoken(p.raw), 0.4, 0.4))

    # ----------------------------------------------------------------- her

    def begin(self):
        self.write()

    def write(self):
        self.at_x = FRONT
        if self.given >= PROBLEMS:
            self.grade()
            return
        self.given += 1
        self.stroke = 0.4
        self.problem = None
        self.go("writing", self.rng.uniform(6.0, 11.0))
        if self.rng.random() < 0.4:
            self.soon(self.rng.uniform(1.0, 4.0), lambda: self.chat("math"))

    def do_page(self):
        if not self.ended():
            self.write()

    def grade(self):
        """That's all of them. She sits down with a red pen, and says what you're to do."""
        self.problem = None
        if self.given == PROBLEMS:
            self.given += 1  # she only says it once
            self.app.say("That was the last problem. She sits down to grade.", interrupt=False)
        self.sit_down()

    def after_work(self):
        self.grading(self.rng.uniform(9.0, 16.0))  # and she's still grading

    def do_grading(self):
        if self.t >= self.shuffle:
            self.shuffle = self.t + self.rng.uniform(1.2, 3.0)
            self.engine.page(**self.from_him(0.8))
        if self.lookout is not None and self.long - self.t < 1.8 and (self.phase == "pulling" or self.lookout and self.up_to_something()):
            if self.kids.whisper("looking", 0.6):
                self.lookout = None
        if self.t >= self.long:
            self.engine.tap("wood", 0.4, **self.from_him(0.8))  # the pen goes down
            self.go("staring", self.rng.uniform(2.5, 4.5))

    def do_writing(self):
        if self.t < self.long:
            if self.t >= self.stroke:
                self.engine.chalk(**self.from_him(0.9))
                # Quick strokes, and a gap now and then before the next word.
                self.stroke = self.t + (self.rng.uniform(0.5, 0.8) if self.rng.random() < 0.15 else self.rng.uniform(0.12, 0.34))
        elif self.next[1].done():
            self.problem, sound = self.next
            self.speak(sound.result(), f"On the board: {self.problem.read}", 0.4, 0.4, True)
            self.lookout = self.rng.random() < 0.4
            self.next_problem()
            self.go("spelling")

    def do_spelling(self):
        if not self.speaking:
            self.ask(self.problem.options, "What does it mean?")
            self.kids.whisper("ask", 0.5)
            return
        _, _, _, seconds, so_far = self.speaking
        if self.lookout is not None and 0.8 < seconds - so_far < 2.2 and (self.phase == "pulling" or self.lookout and self.up_to_something()):
            if self.kids.whisper("turning", 0.5):
                self.lookout = None

    def ask(self, options, question):
        self.put_down()  # she's asking you
        self.options, self.choice = list(options), 0
        self.go("asking", PATIENCE)
        self.app.tell(f"{question} {self.options[0]}.")

    def do_asking(self):
        if self.t >= self.long:
            self.suspicion += 0.1
            self.app.tell(f"She sighs. {self.told()}")
            self.go("settling", 2.5)

    def do_settling(self):
        if self.t >= self.long:
            self.write()

    def do_staring(self):
        if self.t >= self.long:
            self.write()

    def told(self):
        """The right answer, in words."""
        if self.options == ["True", "False"]:
            return f"It's {str(self.problem.check[1]).lower()}."
        return f"It was {self.problem.answer}."

    # ----------------------------------------------------------------- you

    def key(self, app, key):
        n = key.name
        if self.state != "asking" or key.repeat or self.over or n not in ("up", "down", "left", "right", "return", "enter", "1", "2", "3"):
            super().key(app, key)
            return
        if n in ("return", "enter"):
            self.answered(self.choice)
        elif n.isdigit():
            if int(n) <= len(self.options):
                self.answered(int(n) - 1)
        else:
            self.choice = (self.choice + (1 if n in ("down", "right") else -1)) % len(self.options)
            app.say(self.options[self.choice])

    def answered(self, i):
        if self.phase or self.coughing > 0:
            self.app.say("Not with a mouthful. Breathe out first.")
            return
        said, p = self.options[i], self.problem
        checking = self.options == ["True", "False"]
        right = said == (str(p.check[1]) if checking else p.answer)
        if not right:
            self.suspicion += 0.12
            self.kids.together("Bro.")
            self.app.tell(f"No. {self.told()}")
            self.go("settling", 3.0)
            return
        points = TRUE_OR_FALSE if checking else RIGHT
        self.score += points
        if self.day:
            self.day.score += points
        if checking or not p.check:
            self.kids.together("Ohhh.")
            self.app.say(f"Right. {points}.")
            self.go("settling", 2.5)
        else:
            self.ask(["True", "False"], f"Right. {points}. {p.check[0]}")

    def cover(self):
        if self.speaking:
            hides = 0.45
        else:
            hides = {"writing": 0.5, "grading": 0.3, "asking": 0.05, "staring": 0.05}.get(self.state, 0.15)
        if self.free and self.state in FREE:
            hides = max(hides, FREE_COVER)
        return max(hides, 0.5) if self.choir > 0 else hides

    def sees(self):
        return self.state in ("warning", "settling") or (self.state in ("asking", "staring") and self.t > GRACE)
