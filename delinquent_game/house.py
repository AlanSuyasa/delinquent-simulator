"""Your house, after school. Everything you brought home is safe. Eat something, roll one up,
smoke it by the window, make tomorrow's news sounder, see what's in the shoebox, and go to bed.
"""

import random

from medbox_engine.menu import Action, Info

from . import buffers, career, dreams, family, sounder, story, talk, tracking, world
from . import day as dy
from .day import Day
from .life import SHOP
from .phone import SISTER, FaceToFace
from .scene import Live, Scene
from .science import Reader, pick

YOUR_ROOM = 14.0  # where the carpet starts
KITCHEN = 5.5
SNIFF, STORM = 0.55, 1.0  # how much your mom has to notice before she says something, and comes
TURNS = 12  # of the grinder
MASS = 150.0  # seconds of a Sunday before they're back from church, if you stay in
THIEF = 0.35  # how likely your sister is to go through the shoebox at night
ALLOWANCE = 200  # points, on a Saturday
MOM_GIVES = (200, 400, 500, 600, 1000)  # points she hands you, once a day: alimony

GEAR_AT = 15.0  # your gear, in the corner of your room
KEYS = [
    "Left and Right walk. Enter uses what you're at",
    "The kitchen is on the left. Your room is on the right",
    "At your desk, roll one up out of the paprika jar",
    "Open the window first, or your mom smells it and wants some. Coughing doesn't help",
    "The stove is in the kitchen. Sunday is steaks, and then the living room",
    "Your mom gives you a kretek for good steaks. V gets to it. It covers up any other smell",
    "Hold Backspace to smoke it, let go to breathe out. Down stubs it out. V changes to a vape and back",
    "If your mom comes down the hall, stub it out and hide it in the shoebox before she gets there",
    "The shoebox keeps blunts for another day, too. One left out overnight belongs to your sister",
    "Your computer makes the news sounder. It plays to the whole school on the next school morning",
    "The shoebox has your saved points, and things to spend them on. Points are the money: what you buy anywhere comes out of the points on you, then your savings. M says how many you have",
    "Your gear is by your desk, once you've bought some at Guitar Center. Practise there: it plays a phrase, you play it back on the home row",
    "The front door, all the way left, goes outside, to the neighborhood, and the bus to your friends, Chick-fil-A and Guitar Center",
    "P is your phone",
    "Your bed ends the day",
    "L says what's around you. O says how you're doing",
    "Y tells the day, the date and the time",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    tracking.HELP,
    "Escape pauses",
]


# How a school night starts.
TONIGHT = {
    "Sunday": "That's the weekend. School's tomorrow.",
    "Monday": "One down, four to go.",
    "Tuesday": "It's only Tuesday.",
    "Wednesday": "Halfway there.",
    "Thursday": "One more day.",
}


class Roll:
    """Rolling one, by ear and hand. How steady you are is how well it burns."""

    def __init__(self, house):
        self.house = house
        self.state = "grind"
        self.turns = []  # when each was
        self.last = None
        self.t = 0.0
        self.packs = 0
        self.held = 0.0  # seconds you've been rolling it
        self.rolling = False
        self.tick = 0.0

    def enter(self, app):
        self.app, self.engine = app, app.engine
        app.say(f"Grind it. Left, Right, Left, Right, {TURNS} times, nice and steady.")

    def resume(self, app):
        pass

    def at(self, loud=0.8):
        h = self.house
        return h.heard(h.x, h.height, loud)

    def update(self, app, dt):
        self.house.world(dt)
        if not app.stack or app.stack[-1] is not self:
            return
        self.t += dt
        if self.rolling:
            self.held += dt
            self.tick -= dt
            if self.tick <= 0:
                self.tick = 0.24
                self.engine.page(**self.at(0.25 + 0.25 * min(1.0, self.held / 1.8)))
            if self.held >= 1.6 > self.held - dt:
                self.engine.tap("wood", 0.3, **self.at(0.7))  # it's tight: now

    def key(self, app, key):
        n = key.name
        if key.repeat:
            return
        if n == "escape":
            app.pop()
        elif self.state == "grind" and n in ("left", "right"):
            if n == self.last:
                return
            self.last = n
            self.turns.append(self.t)
            self.engine.fx("grind", **self.at())
            if len(self.turns) >= TURNS:
                self.state = "pack"
                app.say("That's ground. Down, four times, to pack it.")
        elif self.state == "pack" and n == "down":
            self.packs += 1
            self.engine.thud(0.15, **self.at(0.6))
            if self.packs >= 4:
                self.state = "roll"
                app.say("Hold Space to roll it, and let go on the knock.")
        elif self.state == "roll" and n == "space":
            self.rolling, self.held, self.tick = True, 0.0, 0.0

    def key_up(self, app, key):
        if self.state == "roll" and key.name == "space" and self.rolling:
            self.rolling = False
            if self.held < 0.6:
                app.say("Too quick. Hold Space until it knocks.")
                return
            self.house.rolled_one(self.quality())
            app.pop(sound=False)

    def quality(self):
        """0.3 to 1: how even the grinding was, and how close to the knock you let go."""
        gaps = [b - a for a, b in zip(self.turns, self.turns[1:])]
        mean = sum(gaps) / len(gaps) or 1.0
        wobble = (sum((g - mean) ** 2 for g in gaps) / len(gaps)) ** 0.5 / mean
        even = max(0.0, 1.0 - 1.6 * wobble)
        tight = max(0.0, 1.0 - abs(self.held - 1.75) / 0.8)
        return 0.3 + 0.35 * even + 0.35 * tight


def how_good(quality):
    return "rolled perfectly" if quality > 0.85 else "rolled pretty well" if quality > 0.6 else "lumpy"


def hidden(life):
    n = len(life.stash)
    return "1 blunt" if n == 1 else f"{n} blunts"


def morning(life, rng=random, reader=Reader, first="", asleep=0.0):
    """The start of a day: school, unless it's the weekend."""
    if not life.weekend:
        from .school import School

        return School(rng, reader, life, first, asleep)
    life.home, life.today = True, 0
    from . import moments

    if life.sunday:
        life.save()
        first += "It's Sunday. Your mom and your sister are at Mass, and you've got the house to yourself."
        plans = moments.make_plans(life, rng)  # something to do with the day
        return House(life, None, f"{first} {plans}".strip(), rng, reader)

    life.points += ALLOWANCE
    life.save()
    off = moments.morning(life, ALLOWANCE) if life.weekday != "Saturday" else ""  # Thanksgiving, winter break
    off = off or f"It's Saturday. No school. Your mom left you {ALLOWANCE} points."
    first += f"{off} The front door is where you're standing."
    plans = moments.make_plans(life, rng)  # something to do with the day
    if plans:
        first += f" {plans}"
    return House(life, None, first, rng, reader)


class House(Scene):
    KNOWN = {1: "Your sister", 16: "Paige", 17: "Alena"}
    keys = KEYS

    def __init__(self, life, day=None, first="", rng=random, reader=Reader):
        self.life = life
        super().__init__(world.load("house"), day or Day(rng, life), rng, reader)
        if not day:
            self.day.score = 0  # what you had is already in the shoebox
            self.day.out_of_school(dy.WEEKEND_MORNING if life.weekend else dy.HOME_AT_NIGHT)
        else:
            self.day.out_of_school()
        self.day.left["blunt"] = 0.0
        self.room = "house"
        self.first = first
        self.song = dict(life.song) if sounder.fits(life.song) else sounder.new_song()
        self.song["notes"] = list(self.song["notes"])
        self.lit = False
        self.early = False  # home in the middle of a school day: your sister's still there
        self.window = False
        self.alert = 0.0  # how much your mom has noticed
        self.warned_you = False
        self.mom = None  # where she is, when she's coming
        self.stride = 0.0
        self.angry = False
        self.ate = self.asked = 0
        self.clock = 0.0  # seconds you've been in
        self.chirp = 20.0  # seconds until the smoke detector asks for a battery
        self.scented = 0.0  # seconds the whole house will smell of cloves
        self.searched = False  # whether you've been through the dumpster tonight

    def enter(self, app):
        self.begin(app)
        self.settle()
        app.say(f"{self.first} {self.to_do()} F1 for the keys.".strip())
        from . import story

        story.begin_day(self)
        from . import moments

        if moments.at_home(self):  # the party, or Christmas morning
            return
        if not self.alone and self.mom is None:  # she's home. She's always home
            lines = talk.MOM_EARLY if self.early else (moments.mom_home(self.life) or talk.MOM_HOME)
            self.soon(2.5, lambda: self.talk("mom", pick(self.rng, lines), KITCHEN, 0.0))

    def to_do(self):
        """What there is to do tonight, or today. It depends on the day, and on what you've done."""
        life = self.life
        cooked, passed = life.cooked == life.day, life.passed == life.day
        if life.saturday:
            return "No homework, no bells. The bus goes to your friends, Chick-fil-A and Guitar Center."
        if self.alone:
            return "The bus goes to Guitar Center. The steaks are in the fridge, for when they're back."
        if life.sunday and not cooked:
            return "Everybody's waiting on you to cook the steaks."
        if life.sunday and not passed:
            return "Dinner's done. Everybody's in the living room for the big Sunday pass."
        if life.weekday == "Friday":
            return "It's Friday night, and there's no school tomorrow. Go out, or stay up. Nobody's checking."
        left = [] if self.ate or cooked else ["eat something"]
        if life.jar and not self.blunt():
            left.append("roll one up")
        if not life.song:
            left.append("make tomorrow's news sounder")
        left.append("go to bed")
        words = left[0] if len(left) == 1 else f"{', '.join(left[:-1])}{',' if len(left) > 2 else ''} and {left[-1]}"
        return f"{TONIGHT[life.weekday]} {words[0].upper()}{words[1:]}."

    def when(self):
        """When the next sounder plays."""
        return "for the morning" if self.life.school_tomorrow else "for Monday"

    def status(self):
        parts = [f"Day {self.life.day}, {self.life.weekday}. {self.life.points + self.day.score} points, safe at home.", self.life.standing()]
        parts.append(f"{self.life.jar} left in the paprika jar." if self.life.jar else "The paprika jar is empty." if self.life.met_jar else "")
        if self.life.stash:
            parts.append(f"{hidden(self.life)} in the shoebox.")
        if self.blunt():
            parts.append("You have a blunt out.")
        parts.append(f"There's a sounder ready {self.when()}." if self.life.song else f"There's no sounder {self.when()} yet.")
        parts.append(self.to_do())
        return " ".join(p for p in parts if p)

    def pause(self):
        self.life.save()
        self.pause_menu()

    # ----------------------------------------------------------------- time

    def world(self, dt):
        self.tick(dt)
        self.sing()
        self.burn(dt)
        self.chirp -= dt
        if self.chirp <= 0:
            self.chirp = 47.0
            self.engine.fx("chirp", **self.heard(9.0, 1.0, 0.3))
        before, self.clock = self.alone, self.clock + dt
        if before:
            if not self.alone:
                self.day.back = True
                self.engine.door(**self.heard(1.0, 0.0, 0.8))
                self.talk("mom", pick(self.rng, talk.FROM_MASS), 2.0, 0.0)
            return
        self.smell(dt)

    @property
    def alone(self):
        """On a Sunday morning, until Mass is over."""
        return self.life.sunday and not self.day.back and self.clock < MASS and self.life.cooked != self.life.day

    def burn(self, dt):
        if self.lit:
            self.day.left["blunt"] = max(0.0, self.day.left["blunt"] - 0.5 * dt)
            if self.day.left["blunt"] <= 0 and not self.phase:
                self.lit = False
                self.app.say("It's burned down.", interrupt=False)

    def smell(self, dt):
        """Your mom has a nose, and ears."""
        if self.mom is not None:
            self.storm(dt)
            return
        rate = -0.012
        self.scented = 60.0 if self.vape == "kretek" and self.phase else max(0.0, self.scented - dt)
        if self.scented > 0:
            rate = -0.05
        elif self.lit:
            airy = self.window and self.x > YOUR_ROOM
            rate = 0.008 if airy else 0.045
            if self.phase == "exhaling":
                rate *= 3
            if self.x < YOUR_ROOM:
                rate += 0.3  # she's right there
        if self.coughing > 0 and not self.held_in:
            rate += 0.05
        self.alert = max(0.0, self.alert + rate * dt)
        if self.alert >= STORM:
            self.mom, self.stride, self.angry = KITCHEN, 0.0, False
            self.talk("mom", pick(self.rng, talk.MOM_COMING), KITCHEN, 0.0, 0.8)
        elif self.alert >= SNIFF and not self.warned_you:
            self.warned_you = True
            self.talk("mom", pick(self.rng, talk.MOM_SMELLS), KITCHEN, 0.0, 0.7)
        elif self.alert < 0.2:
            self.warned_you = False

    def storm(self, dt):
        """She's coming down the hall."""
        self.stride -= dt
        if self.stride > 0:
            return
        self.stride = 0.5
        goal = self.x if not self.angry else KITCHEN
        way = 1 if goal > self.mom else -1
        if abs(goal - self.mom) > 1.3:
            self.mom += way * min(1.4, abs(goal - self.mom))
            floor = self.level.floor_at(self.mom, 0.0)
            self.engine.step(floor.material, "sneakers", 0.75, **self.heard(self.mom, 0.0, 0.9))
        elif self.angry:
            self.mom = None
        else:
            self.angry = True
            self.alert = 0.15
            self.stride = 3.5
            if self.lit or self.phase:
                self.engine.vape_release()
                self.pulled = 0.0
                self.share(60.0, talk.MOM_TAKES, "She takes it out of your hand and hits it like it's 1998.")
            elif self.blunt():
                self.share(40.0, talk.MOM_FINDS, "She saw it. She has some. The shoebox is a better place for those.")
            else:
                self.talk("mom", pick(self.rng, talk.MOM_SUSPECTS), self.mom, 0.0)

    def share(self, much, words, happens):
        """She isn't angry that you're smoking. She's angry that you didn't ask her."""
        left = max(0.0, self.day.left["blunt"] - much)
        self.day.left["blunt"] = left
        self.lit = self.lit and left > 0
        self.day.score += 20
        self.talk("mom", pick(self.rng, words), self.mom, 0.0)
        self.app.say(f"{happens} {f'You get {round(left)} percent of it back' if left else 'There is nothing left of it'}. 20 points, for sharing.")

    # ----------------------------------------------------------------- the blunt

    def rolled_one(self, quality):
        self.life.jar -= 1
        how = "It's perfect." if quality > 0.85 else "It's pretty good." if quality > 0.6 else "It's lumpy, but it's yours."
        if self.blunt():  # you've one out already: this one goes in your pocket (the user: "it only lets you hold one")
            self.life.stash.append([100, round(quality, 2)])
            self.life.save()
            n = len(self.life.stash)
            self.news = f"{how} In your pocket. {n} blunt{'s' * (n != 1)} on you, and {self.life.jar} left in the jar. I has all your stuff."
            return
        self.life.save()
        self.day.quality = quality
        self.day.holding = "blunt"
        self.day.left["blunt"] = 100.0
        self.news = f"{how} {self.life.jar} left in the jar. Backspace lights it. {'The window is open.' if self.window else 'The window is shut.'}"

    def pull(self):
        if self.current() == "blunt" and not self.lit and not self.phase:
            self.lit = True
            self.engine.fx("lighter", **self.heard(self.x, self.height, 0.7))
            self.app.say("Lit. Hold Backspace to smoke it.")
            return
        super().pull()

    def climb_on(self, key):
        if key != "down" or not self.lit:
            super().climb_on(key)
            return
        self.put_down()
        self.app.say("You stub it out. There's some left.")

    def put_down(self):
        if not self.lit:
            return ""
        self.engine.vape_release()
        self.lit = False
        self.engine.tap("glass", 0.2, **self.heard(self.x, 0.0, 0.6))
        return "You stub it out. "

    def put_away(self):
        """The blunt goes in the shoebox."""
        self.put_down()
        if self.blunt():
            self.life.stash.append([max(1, round(self.day.left["blunt"])), round(self.day.quality, 2)])
            self.day.left["blunt"] = 0.0

    def quit_level(self, app):
        """Stopping for the night loses nothing."""
        self.put_away()
        self.bank()
        self.life.save()
        super().quit_level(app)

    # ----------------------------------------------------------------- the house

    def step(self, way):
        super().step(way)
        at = self.level.place_at(self.x, self.height)
        if at and at is not self.near:
            self.app.say(f"{at.name[0].upper()}{at.name[1:]}.")
        self.near = at

    def use(self):
        place = self.level.place_at(self.x, self.height)
        if not place:
            self.app.say("Nothing here.")
            return
        self.held.clear()
        self.engine.vape_release()
        getattr(self, "use_" + place.to)()

    def use_outside(self):
        """Out into the night. What you've done at home is safe first."""
        if self.mom is not None:
            self.app.say("Not with your mom in the hall.")
            return
        from . import moments

        tonight = moments.front_door(self)  # dinner at Paige's, prom, the Fourth
        if tonight:
            title, going = tonight
            self.choose(
                title,
                *[(words, (lambda fn: lambda: (self.close_menus(), fn()) and None)(fn)) for words, fn in going],
                ("Go out on your own", lambda: (self.close_menus(), self.go_out()) and None),
                ("Not yet", lambda: "You stay in a minute."),
            )
            return
        self.go_out()

    def go_out(self):
        from .outside import Outside

        self.bank()
        self.life.save()  # so that closing the game while you're out costs you nothing
        self.lit = False
        self.engine.door(**self.heard(self.x, 0.0, 0.8))
        self.app.push(Outside(self, self.rng, self.make_reader), sound=False)

    def bank(self):
        """Everything on you goes in the shoebox."""
        life, day = self.life, self.day
        life.points += day.score
        life.today += day.earned()
        life.best_points = max(life.best_points, life.points)
        life.week_longest = max(life.week_longest, round(day.longest, 1))
        day.score = day.moved = life.out = 0

    def use_fridge(self):
        self.engine.door(**self.heard(self.x, 0.0, 0.4))
        if self.ate >= 3:
            self.app.say("You've eaten everything that isn't mustard.")
            return
        self.ate += 1
        hungry = self.app.high > 0.3
        points = 60 if hungry else 15
        self.day.score += points
        self.app.sober_up(0.4)
        self.soon(0.7, lambda: self.engine.munch(**self.heard(self.x, 0.0, 0.6)))
        self.app.say(f"{pick(self.rng, talk.FRIDGE)} {points} points.")

    def use_mom(self):
        if self.mom is not None:
            self.app.say("She isn't in the kitchen.")
        elif self.alone:
            self.app.say("She's at Mass. Her chair is still warm.")
        else:
            self.held.clear()
            self.choose(
                "Your mom. She doesn't work. She's never going to work.",
                ("What's up?", self.mom_talks),
                ("Can we break out the bong?", self.mom_bong),
                ("Can I have some money?", self.mom_money),
                ("Never mind", lambda: "She goes back to her phone. She's looking at boats."),
            )

    def mom_talks(self):
        if self.life.passed == self.life.day:
            self.talk("mom", pick(self.rng, talk.MOM_HIGH), KITCHEN, 0.0)
        elif self.app.high > 0.5:
            self.talk("mom", "Look at me. You're high. You're high, and you didn't even knock. Next time knock and I'll join you.", KITCHEN, 0.0)
        else:
            lines = talk.MOM_TALKS
            self.talk("mom", lines[self.asked % len(lines)], KITCHEN, 0.0)
            self.asked += 1
        return None

    def mom_bong(self):
        life = self.life
        if life.sunday:
            self.talk("mom", talk.MOM_SUNDAY, KITCHEN, 0.0)
            return None
        if life.passed == life.day:
            self.talk("mom", talk.MOM_DONE, KITCHEN, 0.0)
            return None
        if self.lit:
            return "Put yours out first. She says one thing at a time, and it's her thing."
        self.close_menus()
        self.talk("mom", pick(self.rng, talk.MOM_BONG), KITCHEN, 0.0)
        self.x = family.COUCH
        self.app.push(family.AnyDay(self), sound=False)
        return None

    def mom_money(self):
        life = self.life
        if life.mom_money == life.day:
            self.talk("mom", talk.MOM_NO_MONEY, KITCHEN, 0.0)
            return None
        life.mom_money = life.day
        cash = self.rng.choice(MOM_GIVES)
        life.points += cash
        life.save()
        story.event(self, "mom_money")
        self.talk("mom", pick(self.rng, talk.MOM_MONEY), KITCHEN, 0.0)
        return f"She puts {cash} points in your shoebox without looking. {life.points} saved now."

    def use_sister(self):
        if self.early:
            self.app.say("Her door's open and her room's empty. She's still at school. Somebody in this family has to be.")
            return
        if self.alone:
            self.app.say("She's at Mass. There's a note on her door. It's in print, so you'll never know.")
            return
        if story.waiting_for(self.life, "talk", who="sister"):
            story.event(self, "talk", who="sister")
            return
        self.app.push(FaceToFace(self, self.x, lambda: None, SISTER), sound=False)

    def use_stove(self):
        from . import moments

        if not self.alone and self.mom is None and moments.thanksgiving_dinner(self):
            return
        if not self.life.sunday:
            self.app.say("The stove. It's for steaks, and steaks are for Sunday. There's food in the fridge.")
        elif self.life.cooked == self.life.day:
            self.app.say("You already cooked. Somebody else can wash that pan. They won't.")
        elif self.alone:
            self.app.say("Nobody's home to cook for yet.")
        elif self.mom is not None:
            self.app.say("Not with your mom in the hall.")
        else:
            self.app.push(family.steaks(self), sound=False)

    def use_couch(self):
        if not self.life.sunday:
            if self.alone or self.life.passed == self.life.day:
                self.app.say("The living room. The couch still has the shape of your mom in it.")
            else:
                self.app.say("The living room. Your mom's bong is on the shelf. Ask her. She's been waiting for somebody to ask.")
        elif self.life.passed == self.life.day:
            self.app.say("It's been rinsed and put away until next Sunday.")
        elif self.life.cooked != self.life.day:
            self.app.say("Steaks first. Then the pass.")
        else:
            self.app.push(family.BongPass(self), sound=False)

    def threw_up(self):
        super().threw_up()
        if not self.alone:
            self.soon(1.5, lambda: self.talk("mom", "In the toilet, please. I just did that floor in 2019.", KITCHEN, 0.0))

    def use_gear(self):
        """Practise. Your sister hears all of it."""
        mine = career.owned(self.life)
        if not mine:
            self.app.say("A corner where your gear would go. Guitar Center has gear. The bus goes there.")
            return
        self.held.clear()

        def practise(i):
            if i == "electric" and "amp" in self.life.gear:
                self.soon(4.0, lambda: self.app.say("Your sister bangs on the wall.", interrupt=False))
            career.play(self, i, "practice", GEAR_AT)

        self.app.push(career.pick_instrument(self, f"Your gear. {career.standing(self.life)} What do you play?", mine, practise, GEAR_AT), sound=False)

    def use_desk(self):
        if not self.life.jar:
            self.app.say("There's nothing to roll. Your TVI has more paprika." if self.life.met_jar else "There's nothing to roll yet. Look for your TVI on the way home.")
        else:
            self.app.push(Roll(self), sound=False)

    def use_computer(self):
        if self.app.sounder:
            self.app.push(sounder.studio(self))
        else:
            self.app.say("It won't start. The sound engine needs building again.")

    def use_window(self):
        self.window = not self.window
        self.engine.fx("sash", **self.heard(self.x, 0.0, 0.7))
        self.app.say("Open." if self.window else "Shut.")

    def use_shoebox(self):
        self.app.push(self.shoebox())

    def shoebox(self):
        life = self.life

        def buy(thing):
            def fn(app):
                name, price, _ = SHOP[thing]
                if life.points < price:
                    app.ui("limit")
                    app.say(f"You have {life.points} points saved. It's {price}.")
                    return
                life.points -= price
                life.owned.append(thing)
                life.save()
                self.news = f"{name}. {life.points} points left."
                app.pop()

            return fn

        def hide(app):
            self.put_away()
            life.save()
            self.news = f"Under the money. {hidden(life)} in there."
            app.pop()

        def take(k):
            def fn(app):
                if self.blunt():
                    app.say("You have one out already.")
                    return
                self.day.left["blunt"], self.day.quality = map(float, life.stash.pop(k))
                self.day.holding = "blunt"
                life.save()
                self.news = "You take it out. Backspace lights it."
                app.pop()

            return fn

        items = []
        items += [Action("Hide the blunt in here", hide, sound=None)] if self.blunt() else []
        items += [Action(f"Take out a blunt, {left} percent left, {how_good(quality)}", take(k), sound=None) for k, (left, quality) in enumerate(life.stash)]
        items += [Action(f"{name}, {price} points. {what}", buy(thing), sound=None) for thing, (name, price, what) in SHOP.items() if not life.has(thing)]
        items += [Info(f"You have {SHOP[t][0].lower()}. {SHOP[t][2]}") for t in life.owned if t in SHOP]
        if life.ious:
            items.append(Info(f"{life.ious} IOU{'s' * (life.ious > 1)} from your sister, on the back of a church bulletin"))
        if life.kreteks:
            items.append(Info(f"{life.kreteks} kretek{'s' * (life.kreteks > 1)} from Bali. V gets to them, anywhere"))
        return Live(self, f"{life.points} points saved. {life.standing()}", items)

    def use_bed(self):
        if self.lit:
            self.app.say("Put that out first. Down stubs it out.")
            return
        sounder_ready = " There's no sounder for the morning." if self.life.school_tomorrow and not self.life.song else ""
        if self.blunt():
            sounder_ready += " There's a blunt sitting out."
        self.app.push(
            Live(
                self,
                f"Go to bed?{sounder_ready}",
                [Action("Go to sleep", self.sleep, sound=None), Action("Not yet", lambda app: app.pop(), sound=None)],
            )
        )

    def sleep(self, app):
        app.stack.pop()
        self.done = True
        self.let_go_of_keys()
        woozy = app.high > 0.6
        found = self.blunt()
        self.life.sleep(self.day)
        today = self.life.today
        record = today > int(app.setting("best_day"))
        if record:
            app.set_setting("best_day", today)
        from . import moments

        ahead = moments.flash_forward(self.life, app)  # a Sunday night with nothing coming up: to the week before it
        first = f"{today} points today{', your best day' if record else ''}. {ahead}{self.life.points} in all. Day {self.life.day}. "
        if found:
            self.life.ious += 1
            first += "You left the blunt on your nightstand, and your sister found it. She left an IOU. "
        elif self.life.stash and self.rng.random() < THIEF:
            self.life.stash.pop(0)
            self.life.ious += 1
            first += f"Your sister's been in the shoebox. One blunt is gone, and there's an IOU. That's {self.life.ious}. "
        self.life.save()
        app.sober_up()
        if woozy:
            app.high = 0.35
            first += "You slept through the alarm, and it hasn't worn off. "
        wake = lambda: morning(self.life, self.rng, self.make_reader, first, 45.0 if woozy else 0.0)
        if dreams.tonight(app, self.rng):
            app.replace(dreams.Dream(dreams.pick(self.rng), wake))
        else:
            app.replace(wake())
