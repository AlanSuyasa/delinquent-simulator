"""The stalls in the bathroom, and whoever is vaping in them. B passes yours under the wall, and
N asks for theirs. In a stall of your own the principal can't see you, unless he hears it or a
cloud comes over the top."""

from . import chicken, story, talk

KIDS = {6: (105.0, 1.25), 4: (150.0, 1.05), 7: (185.0, 1.0)}  # who (boys: it's the boys' bathroom, and 2 is you), and how each of them coughs: pitch and size
WITHIN = 2.2  # metres a hand reaches, from stall to stall
ENOUGH = 3  # hits of yours before they've had plenty
TAKES = 8.0  # percent of yours each one uses
KIND = 0.65  # how often somebody you've never given a hit to says yes
GREEDY = 4.0  # seconds of theirs before they mind
CLOUD = 3.0  # seconds of a pull that comes over the top of the door


class Kid:
    def __init__(self, who, x, vape, wait):
        self.who, self.x, self.vape = who, x, vape
        self.wait = wait  # seconds until they hit it again
        self.busy = 0.0  # seconds that you can still hear the last one
        self.had = self.owes = 0  # hits of yours, and how many they haven't paid back
        self.asked = self.mad = False
        self.champ = False  # whether they want to go lung for lung


class Stalls:
    def __init__(self, school):
        self.school, self.rng = school, school.rng
        self.kids = []
        self.mine = None  # where the stall you're in is
        self.loan = None  # the Kid whose vape you're holding
        self.hush = 0.0  # seconds they keep still for, because of the shoes
        self.told = False

    def fill(self):
        """The bell has gone, so it's different people. One stall is always free."""
        r = self.rng
        self.loan = None
        free = [p.x for p in self.school.levels["bathroom"].places if p.to == "stall" and p.x != self.mine]
        spots = r.sample(free, r.randrange(1, 3))
        self.kids = [Kid(who, x, r.choice(["geekbar", "yart"]), r.uniform(1.0, 5.0)) for who, x in zip(r.sample(sorted(KIDS), 3), spots)]
        if self.school.day.period.lunch:
            self.crown()

    def crown(self):
        """One of them is whoever you have to beat next."""
        kid, who = self.kids[0], chicken.rung(self.school.life).who
        for other in self.kids[1:]:
            if other.who == who:
                other.who = kid.who
        kid.who, kid.champ, kid.wait = who, True, 1e9  # they're saving themselves
        return kid

    def reset(self):
        """You've left the bathroom, however you did it."""
        if self.loan:
            self.loan.mad = True
        self.mine = self.loan = None
        self.hush = 0.0

    # ----------------------------------------------------------------- them

    def update(self, dt):
        self.hush = max(0.0, self.hush - dt)
        for kid in self.kids:
            kid.busy = max(0.0, kid.busy - dt)
            kid.wait -= dt
            if kid.wait <= 0 and self.hush <= 0 and self.school.inside <= 0 and kid is not self.loan:
                self.puff(kid, kid.vape, 6.8 if self.rng.random() < 0.12 else self.rng.uniform(1.4, 4.5))

    def puff(self, kid, vape, seconds, late=0.0):
        """One of them hits something, and maybe has something to say about it."""
        s, r = self.school, self.rng
        kid.busy = late + s.engine.breath_seconds(seconds) + seconds
        kid.wait = kid.busy + r.uniform(4.0, 9.0)
        s.puffing(vape, seconds, kid.x, late)
        if r.random() < 0.05 + 0.1 * seconds:
            s.soon(kid.busy, lambda: kid in self.kids and self.cough(kid, min(1.0, seconds / 6.0)))
            kid.busy += 1.0
        elif r.random() < 0.7 and not late:
            s.soon(kid.busy + 0.4, lambda: self.say(kid, talk.STALL_TALK))

    def cough(self, kid, strength=1.0):
        pitch, size = KIDS.get(kid.who, (210.0, 1.0))
        self.school.engine.cough(strength, False, pitch, size, **self.school.heard(kid.x, 0.0, 0.5))

    def say(self, kid, lines):
        if kid in self.kids and self.school.inside <= 0:
            self.school.speak(kid.who, self.school.fresh(lines), kid.x, 0.6)

    def at(self, x):
        return next((k for k in self.kids if k.x == x), None)

    def name(self, x):
        return next(p.name for p in self.school.levels["bathroom"].places if p.to == "stall" and p.x == x)

    def describe(self, place):
        kid = self.at(place.x)
        if kid and kid.champ:
            return f"{place.name}. {chicken.rung(self.school.life).title} is in it. Enter to go lung for lung"
        return f"{place.name}. Somebody's in it" if kid else place.name

    def gone(self, kid):
        self.kids.remove(kid)
        if self.loan is kid:
            self.loan = None

    # ----------------------------------------------------------------- the principal

    def visit(self):
        """He's just come in. Anybody he can hear is easier to find than you."""
        s = self.school
        loud = next((k for k in self.kids if k.busy > 0), None)
        if loud:
            s.principal.calm = 8.0
            where = self.name(loud.x)
            self.gone(loud)
            s.soon(1.0, lambda: s.talk("principal", s.fresh(talk.STALL_OUT), 2.5, 0.0))
            s.app.say(f"The principal heard somebody in {where}, and it wasn't you.", interrupt=False)
        elif self.mine is not None:
            s.soon(1.0, lambda: s.talk("principal", s.fresh(talk.STALL_SHOES), 2.5, 0.0))

    def hides(self):
        """Whether he'd have no idea that you're in there."""
        s = self.school
        if self.mine is None:
            return False
        bubbling = s.phase == "pulling" and s.pulled >= s.engine.blinker_seconds()
        return not bubbling and not (s.phase == "exhaling" and s.pulled > CLOUD)

    # ----------------------------------------------------------------- you

    def use(self):
        s = self.school
        place = s.level.place_at(s.x, s.height)
        kid = self.at(place.x)
        if self.mine is not None:
            self.come_out()
        elif kid and kid.champ and s.inside <= 0 and self.hush <= 0 and not self.loan:
            chicken.challenge(s, kid)
        elif kid:
            s.engine.tap("locker", 0.25, **s.heard(s.x, 0.0, 0.6))
            s.speak(kid.who, s.fresh(talk.STALL_TAKEN), kid.x)
        elif s.inside > 0:
            s.app.say("Not with the principal watching.")
        else:
            self.mine = s.x = place.x
            s.stand()
            s.engine.fx("stall", **s.heard(s.x, 0.0, 0.7))
            more = "" if self.told else " Nobody can see you in here, but they can hear a blinker, and a big cloud goes over the top. B shares a hit with the next stall, and N asks for one."
            self.told = True
            s.app.say(f"You lock yourself in {place.name}.{more}")
            story.event(s, "stall")

    def come_out(self):
        s = self.school
        s.engine.fx("stall", **s.heard(s.x, 0.0, 0.7))
        self.mine = None
        s.app.say("You come out of the stall.")

    def neighbor(self):
        """Who's near enough to pass something to, once you can. Says why not."""
        s = self.school
        near = [k for k in self.kids if abs(k.x - s.x) <= WITHIN]
        kid = min(near, key=lambda k: abs(k.x - s.x)) if near and s.room == "bathroom" else None
        if s.phase or s.coughing > 0:
            s.app.say("One thing at a time.")
        elif s.room == "bathroom" and (s.inside > 0 or self.hush > 0):
            s.app.say("Not now. Shoes.")
        elif self.loan:
            s.app.say("You're still holding theirs. Hold Backspace to hit it.")
        elif not kid:
            s.app.say("Go up to a stall that somebody's in." if s.room == "bathroom" and self.kids else "Nobody here to share with.")
        elif kid.busy > 0:
            s.app.say("They're busy. Give it a second.")
        else:
            return kid
        return None

    @property
    def under(self):
        return "under the door" if self.mine is None else "under the wall"

    def pass_it(self, kid):
        self.school.engine.tap("locker", 0.15, **self.school.heard((kid.x + self.school.x) / 2, 0.0, 0.5))

    def share(self):
        """Some of yours."""
        s, day = self.school, self.school.day
        kid = self.neighbor()
        if not kid:
            return
        vape = s.current()
        if vape is None or not day.works(vape):
            s.app.say("You pat your pockets. Nothing that works.")
            return
        if kid.had >= ENOUGH:
            self.say(kid, talk.STALL_FULL)
            return
        day.left[vape] = max(0.0, day.left[vape] - TAKES)
        day.score += 40
        kid.had += 1
        kid.owes += 1
        kid.mad = False
        self.pass_it(kid)
        self.puff(kid, "blunt" if vape == "kretek" else vape, self.rng.uniform(1.8, 4.2), 0.6)
        s.soon(kid.busy + 0.3, lambda: self.say(kid, talk.STALL_THANKS))
        s.app.say(f"You pass it {self.under}. 40 points.")
        story.event(s, "pass_it")

    def ask(self):
        """Some of theirs."""
        s = self.school
        kid = self.neighbor()
        if not kid:
            return
        if kid.mad or not kid.owes and (kid.asked or self.rng.random() > KIND):
            kid.asked = True
            self.say(kid, talk.STALL_NO)
            s.app.say("No. Share yours with them first.", interrupt=False)
            return
        kid.owes = max(0, kid.owes - 1)
        kid.asked = True
        self.loan = kid
        self.pass_it(kid)
        self.say(kid, talk.STALL_LEND)
        name = dict(s.engine.vapes())[kid.vape]
        s.app.say(f"A {name} comes {self.under}. Hold Backspace to hit it.")
        story.event(s, "ask_hit")

    def give_back(self, pulled):
        """You've had your hit of it."""
        kid, self.loan = self.loan, None
        self.pass_it(kid)
        kid.wait = max(kid.wait, 5.0)
        kid.mad = pulled >= self.school.engine.blinker_seconds()
        self.school.soon(0.6, lambda: self.say(kid, talk.STALL_GREEDY if pulled > GREEDY else talk.STALL_BACK))

    def strayed(self):
        """You're walking off with it."""
        if self.loan and abs(self.loan.x - self.school.x) > WITHIN + 0.5:
            kid, self.loan = self.loan, None
            self.school.engine.vape_release()
            self.say(kid, talk.STALL_THIEF)
            self.school.app.say("You give it back.", interrupt=False)
