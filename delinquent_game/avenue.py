"""First Avenue (the user, 2026-12-29: "This is the high crime all the time. Shots and shots. The
gun will be a good use here. You could also go on the corner and sell blunts.").

Up the stairs from the train's First Avenue platform. There are shots somewhere all the time, and
closer and more of them at night. Post up on the corner and sell the blunts from your shoebox (you
carry them all out here, so they can be taken). Listen to who walks up: a cop sounds like a cop.
A police car rolls by slow now and then, so step off the corner. The Ave boys at the vacant lot
think the corner is theirs. A car slowing down is a drive-by: Down gets you on the ground.

It's pushed on top of the Strip, the way Outside is on top of the House.
"""

from . import buffers, rep, story, tracking
from .house import how_good
from .outside import Outside
from .science import pick
from .street import Robber, Stranger
from .train import ceelo, say_dice

CORNER, OG_AT, WRECK, LAUNDRY, ALLEY, LOT = 33.0, 44.0, 55.0, 88.0, 100.0, 112.0
SPOTS = [16.0, 38.0, 49.0, 68.0, 84.0, 94.0, 106.0]
END = 119.0
NIGHT = (19 * 60, 6 * 60)  # from seven at night till six in the morning it's worse
SHOTS = {"day": (8.0, 22.0), "night": (4.0, 12.0)}  # seconds between shots somewhere out there
CUSTOMERS = {"day": (14.0, 28.0), "night": (7.0, 16.0)}
CRUISER = (45.0, 100.0)  # seconds between police cars rolling by
DRIVE_BY = {"day": (160.0, 320.0), "night": (80.0, 170.0)}
UNDERCOVER = 0.13
RIVAL_AFTER = 3  # sales before the Ave boys come and see who's on their corner
GRAZED = 150  # points
REPORTED = 0.4  # how often anybody calls the police about shots out here
STEP_OFF = 4.5  # seconds you have once the police car is coming
DUCK = 3.0  # seconds from "a car slows down" to the shots

BUYERS = ["cart", "seller", "wise", "robber", "state"]
ASKS = ["You working?", "Ay. You got something?", "Lemme get one.", "What you got? I got cash.", "You straight? I need one bad.", "Young man. You holding?"]
BUYER_NAMES = {"cart": "Somebody shaking", "seller": "A man in a hoodie", "wise": "An old head", "robber": "Somebody in a hurry", "state": "A man in a nice suit"}
UNDERCOVER_ASKS = ["Hello. Would you happen to have any marijuana for sale?", "Hey buddy. I'm looking to purchase one marijuana cigarette.", "So. What kind of narcotics are you selling today, son?"]
THANKS = ["Bet. Bet.", "That's what I'm talking about.", "Good looking out.", "You alright, little man."]
WALKS = ["Man. Forget you then.", "Aight. I'll go down the street.", "You tripping."]
HAGGLE_NO = ["For that? Nah.", "You crazy. I'm good."]
BADGE = "Police. Turn around. Hands where I can see them. Well. Where you can feel them."
WAS_A_COP = "He walks back to a car with two antennas on it. That was a cop."
CRUISER_ROLLS = "A police car rolls up slow, lights off."
CRUISER_GONE = "It rolls on by."
CRUISER_STOPS = "It stops. Doors open."
RIVAL_COMES = ["Ay. Who you? This our corner.", "Little man. You on the wrong corner.", "You selling on our block? For real?"]
RIVAL_BACKS_OFF = ["Whoa whoa. Aight. Aight. It's your corner tonight.", "You crazy. Aight. We gone."]
RIVAL_STEPS = ["Yeah. Walk.", "Smart."]
RIVAL_PAID = ["That's what I thought. Keep it moving.", "Rent due every time."]
OG_SAYS = [
    "Slow car with no music. That's the one you get down for.",
    "Anybody say marijuana to you is the police. Nobody else say that word.",
    "Police roll through every couple minutes. Step off the corner when you hear em.",
    "The Ave boys stand at that lot. They think it's they corner. It's everybody corner.",
    "Been sitting on this crate since before you was born. Crate older than you too.",
    "You blind? On First Avenue? Boy you either crazy or you somebody.",
    "Shots every night. You learn which ones is close. That one wasn't close.",
]
OG_FIRST = "Sit down a minute. You new. Listen. Slow car get down. Somebody say marijuana that's the police. And don't let them Ave boys run you."
LOT_SAYS = ["What you want?", "You lost?", "Ain't nothing over here for you.", "Speak."]
LOT_ROUNDS, LOT_ROUNDS_COST = 6, 250
STORE_GLASS = ["What you need.", "Speak up. Glass thick.", "Put it in the tray."]
DICE_SAY = ["Ten to watch, fifty to roll.", "Blind man in the alley. Somebody watch him.", "You rolling or you looking?"]

KEYS = [
    "Left and Right walk. Hold Shift to run. The stairs down to the train are all the way left",
    "At a road you stop at the curb. Listen for a car to go by, then cross in the gap",
    "Down gets you on the ground. Do it when a car slows down. Up, or walking, gets you up",
    "Enter at the corner posts you up. People walk up to buy your blunts. Listen to them: a cop sounds like a cop. Walk off the corner to stop",
    "A police car rolls by slow now and then. Step off the corner before it gets to you",
    "The Ave boys are at the vacant lot at the end. They think the corner is theirs",
    "If you've got the gun, G fires it the way you're facing. Out here nobody calls about shots much. In a fight, W puts it in your hand",
    "The OG on the milk crate knows everything. The alley has a dice game. The laundromat is warm. The burned out car hides you",
    "Hold Backspace to pull, let go to breathe out. V changes vape",
    "What you're carrying isn't yours until you're home, and that's the blunts too",
    "P is your phone",
    "L says what's around you. O says what you're carrying. R repeats what was last said to you",
    "Y tells the day, the date and the time",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    tracking.HELP,
    "Escape pauses",
]


class AveBoy(Robber):
    """One of the Ave boys, for the corner."""

    def say(self, words, x):
        self.scene.talk("ave", self.rng.choice(words), x, self.scene.height, 0.8)

    def won(self):
        s = self.scene
        s.corner_mine = True
        s.day.fights += 1
        s.day.score += 150
        rep.gain(s, rep.FIGHT + 5)
        story.event(s, "ave_fight", won=True)
        return "He backs off holding his face. The corner's yours tonight. 150 points."

    def lost(self):
        s = self.scene
        taken = s.lose_blunts(2)
        s.posted = False
        story.event(s, "ave_fight", won=False)
        return f"You're on the ground. {s.robbed(0.5)} {taken}".strip()


class Avenue(Outside):
    keys = KEYS
    level_name = "avenue"
    place = "First Avenue"
    where_at = "on First Avenue"
    night_from = NIGHT[0]
    shot_gaps, drive_by_gaps = SHOTS, DRIVE_BY
    road_spans = [(74.0, 81.0), (20.0, 27.0)]
    dog_at = 63.0
    far_end = END

    def __init__(self, strip, rng, reader):
        super().__init__(strip, rng, reader)
        self.strip = strip
        self.house = None
        self.searched = False
        kinds = ["robber", "robber", "cart", "wise", "robber"][: 3 + min(2, self.day.n // 4)]
        spots = sorted(rng.sample(SPOTS, len(kinds)))
        self.people = [Stranger(k, x, rng) for k, x in zip(kinds, spots)]
        self.posted = False
        self.corner_take = self.sales = 0
        self.corner_mine = False
        self.customer = None  # (kind, x) walking up
        self.until_customer = rng.uniform(4.0, 8.0)
        self.cruiser = None  # seconds till it reaches you
        self.until_cruiser = rng.uniform(*CRUISER)
        self.until_shots = rng.uniform(2.0, 6.0)
        self.drive_by = None  # seconds till they shoot
        self.until_drive_by = rng.uniform(*self.drive_by_gaps[self.when()])
        self.flat = False
        self.rival = False  # they've come to the corner tonight
        self.heard_og = False
        self.washed = False

    def when(self):
        m = self.day.clock() % (24 * 60)
        return "night" if m >= self.night_from or m < NIGHT[1] else "day"

    @property
    def outdoors_tone(self):
        return "night" if self.when() == "night" else "street"

    def enter(self, app):
        self.begin(app)
        self.settle()
        gun = f" The gun's in your jacket, {self.life.rounds} in it." if self.life.gun else ""
        n = len(self.life.stash)
        blunts = f" You've got {n} blunt{'s' * (n != 1)} on you." if n else " You've got nothing to sell."
        app.say(f"Up the stairs. First Avenue. Shots somewhere, already.{blunts}{gun} The corner is ahead, past the road. F1 for the keys.")
        self.soon(1.5, lambda: self.shots(self.x + 70.0, 3, 0.25))
        story.event(self, "avenue")

    def status(self):
        n = len(self.life.stash)
        parts = [f"You're carrying {self.day.score} points and {n} blunt{'s' * (n != 1)}."]
        if self.posted:
            parts.append(f"You're posted on the corner. {self.sales} sold, {self.corner_take} points.")
        if self.life.gun:
            parts.append(f"The gun has {self.life.rounds} left in it.")
        if self.wanted:
            parts.append("The police are after you." if self.cop else "The police are on their way.")
        parts.append("The stairs to the train are all the way left.")
        return " ".join(parts)

    # ----------------------------------------------------------------- going back down

    def use_stairs(self):
        if self.cop and abs(self.cop.x - self.x) < 6:
            self.app.say("They're right behind you. They'd follow you down.")
            return
        self.back_down(f"Down the stairs. The {self.place} platform.")

    def back_down(self, news):
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        self.forget()
        self.strip.news = news
        self.strip.x, self.strip.near = 2.0, None
        self.app.pop(sound=False)

    def go_in(self, news=""):
        self.back_down(news)

    def quit_level(self, app):
        self.clear_menus()
        self.done = True
        app.stack.pop()
        self.leave(app)
        self.strip.quit_level(app)

    def arrested(self):
        life, day = self.life, self.day
        lost, day.score = day.score, 0
        day.left["blunt"] = 0.0
        day.lose(100)
        n = len(life.stash)
        life.stash.clear()
        gun = " They keep the gun." if life.gun else ""
        if life.gun:
            life.gun, life.rounds = False, 0
        blunts = f" They take the {n} blunt{'s' * (n != 1)}." if n else ""
        story.event(self, "busted_avenue")
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        self.app.pop(sound=False)
        where = "back to school" if self.strip.school else "home"
        self.strip.back(f"Arrested {self.where_at}. You lose the {lost} points on you.{blunts}{gun} They drive you {where} and your mom hears about it.", walked=True)

    def lose_blunts(self, n):
        n = min(n, len(self.life.stash))
        if not n:
            return ""
        del self.life.stash[:n]
        return f"They take {n} blunt{'s' * (n != 1)} too."

    def robbed(self, share):
        said = super().robbed(share)
        if share >= 1.0 and self.life.stash:
            said += " " + self.lose_blunts(len(self.life.stash))
        return said

    # ----------------------------------------------------------------- keys

    def key(self, app, key):
        n = key.name
        if n == "down" and not key.repeat and not self.done:
            if not self.flat:
                self.flat = True
                self.held -= {"left", "right"}
                self.engine.thud(0.4, **self.heard(self.x, 0.0, 0.6))
                self.app.say("You hit the ground.")
            return
        if n == "up" and self.flat and not key.repeat:
            self.get_up()
            return
        super().key(app, key)

    def get_up(self):
        self.flat = False
        self.app.say("You get up.")

    def step(self, way):
        if self.flat:
            self.get_up()
            return
        super().step(way)
        if self.posted and abs(self.x - CORNER) > 1.5:
            self.posted = False
            self.customer = None
            self.app.say("You step off the corner.", interrupt=False)

    def fire(self):
        before = self.life.rounds if self.life.gun else 0
        self._shooting = True
        try:
            super().fire()
        finally:
            self._shooting = False
        shot = self.life.gun and self.life.rounds < before
        if shot and self.drive_by is not None:
            self.drive_by = None
            self.day.score += 100
            rep.gain(self, 5)
            self.engine.fx("car", **self.heard(self.x + 25.0, 0.0, 0.7))
            self.app.say("Tires. The car peels off before they ever shoot. 100 points.", interrupt=False)
            story.event(self, "drive_by", shot_back=True)

    def crime(self, how_bad, seconds=5.0):
        """Shots out here: hardly anybody calls."""
        if getattr(self, "_shooting", False) and self.rng.random() > REPORTED:
            return
        super().crime(how_bad, seconds * 2.0)

    # ----------------------------------------------------------------- time

    def world(self, dt):
        super().world(dt)
        if self.done or self.fighting:
            return
        self.gunfire(dt)
        self.corner(dt)
        self.police_car(dt)
        self.drive_bys(dt)

    def shots(self, x, n, loud):
        for k in range(n):
            gap = self.rng.uniform(0.12, 0.45)
            self.soon(k * gap, lambda: self.engine.fx("shot", **self.heard(x + self.rng.uniform(-3.0, 3.0), 4.0, loud)))

    def gunfire(self, dt):
        """Shots and shots."""
        self.until_shots -= dt
        if self.until_shots > 0:
            return
        self.until_shots = self.rng.uniform(*self.shot_gaps[self.when()])
        far = self.rng.choice([-1, 1]) * self.rng.uniform(30.0, 140.0)
        n = self.rng.choice([1, 1, 2, 3, 4, 6])
        self.shots(self.x + far, n, 0.35 if abs(far) < 60 else 0.18)
        if self.rng.random() < 0.15:
            self.soon(4.0, lambda: self.engine.fx("siren", **self.heard(self.x + far * 2, 0.0, 0.12)))

    # ----------------------------------------------------------------- the corner

    def use_corner(self):
        self.held.clear()
        self.engine.vape_release()
        n = len(self.life.stash)
        if self.posted:
            self.app.say(f"You're posted. {n} blunt{'s' * (n != 1)} left. {self.sales} sold, {self.corner_take} points.")
            return
        if not n:
            self.app.say("You've got nothing to sell. Roll some blunts at home first.")
            return
        self.posted = True
        self.until_customer = min(self.until_customer, self.rng.uniform(3.0, 7.0))
        self.app.say(f"You post up on the corner with {n} blunt{'s' * (n != 1)}. People will walk up. Walk off to stop.")
        story.event(self, "posted")

    def corner(self, dt):
        if not self.posted or self.customer or self.app.stack[-1] is not self:
            return
        if not self.life.stash:
            self.posted = False
            self.app.say("That's the last one. You're sold out.", interrupt=False)
            return
        self.until_customer -= dt
        if self.until_customer > 0:
            return
        self.until_customer = self.rng.uniform(*CUSTOMERS[self.when()])
        if not self.rival and not self.corner_mine and self.sales >= RIVAL_AFTER:
            self.rival_comes()
            return
        undercover = self.rng.random() < UNDERCOVER
        kind = "cop" if undercover else self.rng.choice(BUYERS)
        x = CORNER + self.rng.choice([-1, 1]) * 1.2
        self.customer = (kind, x)
        for k in range(4):
            self.soon(0.45 * k, lambda k=k: self.engine.step("concrete", "boots", 0.4, **self.heard(x + 3.0 - k, 0.0, 0.5)))
        line = pick(self.rng, UNDERCOVER_ASKS if undercover else ASKS)
        name = BUYER_NAMES[self.rng.choice(BUYERS)] if undercover else BUYER_NAMES[kind]  # by his voice and his words, not his name
        self.soon(1.9, lambda: self.buyer(kind, x, line, name))

    def buyer(self, kind, x, line, name):
        if not self.posted or self.done:
            self.customer = None
            return
        self.talk(kind, line, x, 0.0, 0.8, name=name)
        self.held.clear()
        self.engine.vape_release()
        left, quality = self.life.stash[0]
        price = max(20, round((40 + 110 * float(quality)) * float(left) / 100 / 10) * 10)
        cop = kind == "cop"

        def sell(at):
            if cop:
                self.customer = None
                self.talk("cop", BADGE, x, 0.0, 0.9)
                self.soon(2.5, self.arrested)
                return "You hand it over. He shows you a badge you can't see."
            self.life.stash.pop(0)
            self.day.score += at
            self.corner_take += at
            self.sales += 1
            self.customer = None
            self.talk(kind, pick(self.rng, THANKS), x, 0.0, 0.7, name=name)
            rep.gain(self, 1)
            story.event(self, "sold", points=at)
            return f"Sold, {how_good(float(quality))}. {at} points."

        def more():
            if cop or self.rng.random() < 0.55:
                return sell(round(price * 1.5 / 10) * 10)
            self.customer = None
            self.talk(kind, pick(self.rng, HAGGLE_NO), x, 0.0, 0.7, name=name)
            return "They walk off."

        def no():
            self.customer = None
            if cop:
                self.day.score += 60
                story.event(self, "spotted_cop")
                return WAS_A_COP + " 60 points."
            self.talk(kind, pick(self.rng, WALKS), x, 0.0, 0.7, name=name)
            return "They walk off."

        self.choose(
            f"{name} wants one. Your next is {left} percent, {how_good(float(quality))}.",
            (f"Sell it, {price} points", lambda: sell(price)),
            (f"Ask for {round(price * 1.5 / 10) * 10}", more),
            ("Not to you", no),
        )

    # ----------------------------------------------------------------- the police car

    def police_car(self, dt):
        if self.cruiser is not None:
            self.cruiser -= dt
            if self.cruiser <= 0:
                self.cruiser = None
                if self.posted and abs(self.x - CORNER) <= 1.5 and not self.wanted:
                    self.app.say(CRUISER_STOPS, interrupt=False)
                    self.posted = False
                    self.crime(1, 1.0)
                else:
                    self.app.say(CRUISER_GONE, interrupt=False)
            return
        self.until_cruiser -= dt
        if self.until_cruiser > 0 or self.wanted:
            return
        self.until_cruiser = self.rng.uniform(*CRUISER)
        if abs(self.x - CORNER) > 30:
            return
        self.cruiser = STEP_OFF
        self.engine.fx("car", **self.heard(self.x + 20.0, 0.0, 0.5))
        self.soon(1.0, lambda: self.engine.fx("siren", **self.heard(self.x + 14.0, 0.0, 0.15)))
        self.app.say(CRUISER_ROLLS, interrupt=False)

    # ----------------------------------------------------------------- drive-bys

    def drive_bys(self, dt):
        if self.drive_by is not None:
            self.drive_by -= dt
            if self.drive_by <= 0:
                self.drive_by = None
                self.drive_by_shots()
            return
        self.until_drive_by -= dt
        if self.until_drive_by > 0:
            return
        self.until_drive_by = self.rng.uniform(*self.drive_by_gaps[self.when()])
        self.drive_by = DUCK
        self.engine.fx("car", **self.heard(self.x + 16.0, 0.0, 0.6))
        self.app.say("A car slows down. No music.", interrupt=False)

    def drive_by_shots(self):
        self.shots(self.x + 5.0, self.rng.randint(4, 7), 0.9)
        self.soon(1.6, lambda: self.engine.fx("car", **self.heard(self.x - 10.0, 0.0, 0.7)))
        if self.flat:
            self.day.score += 50
            self.soon(1.0, lambda: self.engine.crash(**self.heard(self.x + 1.5, 1.0, 0.6)))
            self.soon(1.8, lambda: self.app.say("Glass breaks over your head. You were on the ground. 50 points.", interrupt=False))
            story.event(self, "drive_by", ducked=True)
            return
        lost = min(GRAZED, self.day.score)
        self.day.score -= lost
        self.posted = False
        self.soon(1.8, lambda: self.app.say(f"Something burns across your arm. You're grazed. You drop {lost} points running. The car's gone.", interrupt=False))
        story.event(self, "drive_by", ducked=False)

    # ----------------------------------------------------------------- the Ave boys

    def rival_comes(self):
        self.rival = True
        self.held.clear()
        self.engine.vape_release()
        x = CORNER + 1.3
        for k in range(5):
            self.soon(0.4 * k, lambda k=k: self.engine.step("concrete", "boots", 0.5, **self.heard(x + 4.0 - k, 0.0, 0.6)))
        self.soon(2.0, lambda: self.face_them(x))

    def face_them(self, x):
        if self.done:
            return
        self.talk("ave", pick(self.rng, RIVAL_COMES), x, 0.0, 0.9)
        half = (self.corner_take + 1) // 2

        def step_off():
            self.posted = False
            self.talk("ave", pick(self.rng, RIVAL_STEPS), x, 0.0, 0.8)
            return "You step off the corner."

        def pay():
            take = min(half, self.day.score)
            self.day.score -= take
            self.corner_mine = True
            self.talk("ave", pick(self.rng, RIVAL_PAID), x, 0.0, 0.8)
            return f"You give them {take} points. They let you stay."

        def gun():
            self.corner_mine = True
            self.day.score += 100
            rep.gain(self, 8)
            self.talk("ave", pick(self.rng, RIVAL_BACKS_OFF), x, 0.0, 0.9)
            story.event(self, "ave_gun")
            return "You let them see it. They back up all the way to the lot. The corner's yours tonight. 100 points."

        def swing():
            self.app.stack.pop()
            from .fight import Fight

            self.app.push(Fight(self, AveBoy(self)), sound=False)

        self.choose(
            "The Ave boys. Three of them, one doing the talking.",
            ("Step off the corner", step_off),
            (f"Pay them half of tonight, {half} points", pay),
            *([("Show them the gun", gun)] if self.life.gun and self.life.rounds else []),
            ("Swing on him", swing),
        )

    def use_lot(self):
        self.held.clear()
        self.engine.vape_release()
        self.talk("ave", pick(self.rng, LOT_SAYS), LOT, 0.0, 0.8)
        day = self.day

        def rounds():
            if day.cash < LOT_ROUNDS_COST:
                return f"It's {LOT_ROUNDS_COST} points, and you have {day.cash}."
            day.cash -= LOT_ROUNDS_COST
            self.life.rounds += LOT_ROUNDS
            return f"A handful of rounds in a sandwich bag. {self.life.rounds} now."

        def swing():
            self.app.stack.pop()
            from .fight import Fight

            self.app.push(Fight(self, AveBoy(self)), sound=False)

        self.choose(
            "The vacant lot. The Ave boys, on a car with the doors open.",
            ("Ask whose corner it is", lambda: self.talk("ave", "Ours. Whose you think.", LOT, 0.0, 0.8)),
            *([(f"Buy {LOT_ROUNDS} rounds, {LOT_ROUNDS_COST} points", rounds)] if self.life.gun else []),
            ("Start something", swing),
            ("Walk away", lambda: "You walk away. They laugh."),
        )

    # ----------------------------------------------------------------- the rest of the block

    def use_og(self):
        self.held.clear()
        if not self.heard_og:
            self.heard_og = True
            self.day.score += 30
            self.talk("og", OG_FIRST, OG_AT, 0.0, 0.8)
            self.app.say("30 points, for listening.", interrupt=False)
            return
        self.talk("og", self.fresh(OG_SAYS), OG_AT, 0.0, 0.8)

    def use_store(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day
        self.talk("clerk", pick(self.rng, STORE_GLASS), 9.0, 0.0, 0.6, name="The man behind the glass")

        def buy(what, price, then):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                self.engine.tap("locker", 0.5, **self.heard(self.x, 0.0, 0.6))
                return then()

            return fn

        def honey_bun():
            points = 60 if self.app.high > 0.3 else 15
            day.score += points
            self.app.sober_up(0.4)
            self.engine.munch(**self.heard(self.x, 0.0, 0.6))
            return f"The tray slides out with a honey bun. You eat it on the step. {points} points."

        def geek_bar():
            day.fresh("geekbar")
            return "A Geek Bar comes through the tray. Nobody asks how old you are out here."

        self.choose(
            f"The corner store. You talk through a tray under the glass. {day.cash} points.",
            ("A honey bun, 30 points", buy("bun", 30, honey_bun)),
            ("A Geek Bar, 300 points", buy("geekbar", 300, geek_bar)),
            ("Leave", lambda: "You leave."),
        )

    def use_wreck(self):
        """Like the dumpster at home: somewhere to hide."""
        self.engine.tap("locker", 0.7, **self.heard(self.x, 0.0, 0.7))
        if self.wanted:
            if self.cop and abs(self.cop.x - self.x) < 5:
                self.app.say("They'd see you get in.")
            else:
                self.hidden = True
                self.app.say("You climb in the back of the burned out car and stay down. It smells like a fire from years ago.")
        elif not self.searched:
            self.searched = True
            found = 10 * self.rng.randrange(2, 12)
            self.day.score += found
            self.app.say(f"Under the seat: glass, a shoe, and {found} points.")
        else:
            self.app.say("A burned out car. You've been through it.")

    def use_laundry(self):
        self.held.clear()
        if not self.washed:
            self.washed = True
            self.day.score += 20
            self.app.say("The laundromat. It's warm, and a dryer bumps something round and round. Quarters on the floor. 20 points.")
        else:
            self.app.say("The laundromat. Warm. A dryer bumping.")

    def use_alley(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day
        self.say_kid(pick(self.rng, DICE_SAY), 5, ALLEY + 1.0, 0.7, name="Somebody in the alley")

        def roll(bet):
            def fn():
                if day.score < bet:
                    return f"That's {bet} on you, and you only have {day.score} on you."
                you, them = ceelo(self.rng), ceelo(self.rng)
                self.app.sounds.play("dat/dicers", **self.heard(self.x + 0.5, 0.0, 0.7))
                words = f"You shake them against the wall. {say_dice(you[2])}. {you[1]}."
                if you[0] not in (100, -1):
                    words += f" He rolls. {say_dice(them[2])}. {them[1]}."
                    if you[0] == them[0]:
                        return words + " Same. Run it back."
                win = you[0] == 100 or (you[0] != -1 and you[0] > them[0])
                day.score += bet if win else -bet
                story.event(self, "dice", won=win)
                return words + (f" You win {bet} points." if win else f" You lose {bet} points.")

            return fn

        self.choose(
            f"Cee-lo against the alley wall. Grown folks' money. {day.score} points on you.",
            ("Roll for 100 points", roll(100)),
            ("Roll for 200 points", roll(200)),
            ("Walk on", lambda: "You walk on."),
        )
