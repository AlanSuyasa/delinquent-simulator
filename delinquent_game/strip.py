"""The strip: a bench with your friends on it, a shopping cart, and Chick-fil-A.

On a Saturday you take the bus. On a school day you go out of the bathroom window, the bells keep
ringing without you, and Devin texts you what you're missing. The police notice kids who should be
in class. They won't follow you into Chick-fil-A if you've got enough of a lead.
"""

from . import bench, buffers, story, talk, tracking, world
from .day import clock
from .outside import GIVE_UP, Chased
from .phone import CONTACTS
from .science import pick
from .street import Stranger, Street
from .defacto import DEFACTO, DeFacto
from .strip_places import TONES, Places
from .flowers import FlowerShop
from .vip import Vip
from . import train as rails
from .train import Rails

DEVIN = CONTACTS[0]
ROAD = (16.0, 23.0)
BENCH, CART = 34.0, 57.0
REGISTER, REGISTER_KID = 6.0, 7
FRIENDS = [4, 6]  # which of the kids are on the bench (never 2: that's Jayden). Devin comes on Saturdays
MENU = [("A chicken sandwich", 50), ("Waffle fries", 30), ("A milkshake", 40)]  # points
BITE = 3.5  # seconds each thing takes to eat
THANKED = 20  # points for each thank you, until they crack
SAFE = 5.0  # metres of a lead on the police to get in the door unseen
KEYS = [
    "Left and Right walk. Hold Shift to run. The way back is all the way left. On a school day the bus home is there too, if you are done with school today",
    "At the road you stop at the curb. Listen for a car to go by, then cross in the gap",
    "Enter uses what you're at: the bench with your friends, the shopping cart, Chick-fil-A, the flower shop, and past them a corner for busking, the smoke shop, the parking lot, the arcade, the car wash, and the De Facto at the end",
    "In the arcade, and in the De Facto, Enter talks to the classmates you hear. On a Saturday half the school's there",
    "In the De Facto: the vape bar, the dance floor (Space on every kick), Big Mark's decks for eight bars of scratching once a night, the stage for a gig once a night, Big Mark, and the VIP rope. Hits on the dance floor get a crowd",
    "In the arcade, Simon is Up, Right, Down and Left. Whack-a-mole is Left, Down and Right for the left, middle and right holes",
    "In the car wash, get the manager's keys off his jacket while he's out on the lot, then open the equipment room",
    "Up the stairs at the end is the train station. Buy a ticket at the machine, and get on at the yellow line when the doors open. The board says when the next train comes",
    "On the train, walk through the four cars: the preacher, the man selling things, the auntie, the snack bar and its booth, the bathroom, and two kids rolling dice. The conductor comes through for tickets. To get off, go to any doors when they're open",
    "On a school day the bells carry on. Devin texts you. Class still counts if you miss it",
    "In class time the police might wonder about you. Run, go back, or get into Chick-fil-A before they're close",
    "In Chick-fil-A, order at the counter and eat at a table. There's a slide",
    "Hold Backspace to pull, let go to breathe out. V changes vape. Not in Chick-fil-A",
    "P is your phone",
    "L says what's around you. O says how you're doing. R repeats what was last said to you",
    "Y tells the day, the date and the time",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything and lets you read the last 50 things anybody said. U again carries on",
    buffers.HELP,
    tracking.HELP,
    "Escape pauses",
]


class Strip(Chased, Street, Places, FlowerShop, DeFacto, Vip, Rails):
    keys = KEYS
    level_name = "strip"
    road_spans = [ROAD]
    dog_at = -1000.0  # no dog here
    far_end = 148.0

    def __init__(self, parent, rng, reader):
        from .school import School

        super().__init__(parent.life, parent.day, "", rng, reader)
        self.parent = parent
        self.school = parent if isinstance(parent, School) else None
        if self.school and not self.day.why_over:
            self.day.minute = None  # out the window, the bells keep the time (the user: 4:05 in club)
        self.levels = {"street": self.level, **{name: world.load(name) for name in ("chicken", "flowers", "smoke", "arcade", "carwash", DEFACTO, "vip", *rails.ROOMS)}}
        self.her = None
        self.facing = 1
        self.not_hunted()
        self.people = [Stranger(rng.choice(["wise", "seller"]), 48.5, rng)]
        self.outdoors = None  # the roads and people, while you're inside
        self.friends = FRIENDS if self.school else [0, *FRIENDS]
        self.chat = []  # [(sound to come, x)], one after another
        self.until_chat = 2.0
        self.curious = rng.uniform(25.0, 60.0)  # seconds of class before the police wonder about you
        self.passed = self.sat = self.rides = self.thanks = 0
        self.dares = rng.sample(talk.DARES, len(talk.DARES))
        self.birthday = self.slid = False
        self.bag = []  # food
        self.sitting = False
        self.eating = self.bite = 0.0
        self.places_init()
        self.defacto_init()
        self.vip_init()
        self.rails_init()

    # ----------------------------------------------------------------- the scene

    def enter(self, app):
        self.begin(app)
        self.settle()
        how = "You're out. Nobody saw." if self.school else "The bus lets you off."
        app.say(f"{how} The strip. {self.level.goal} F1 for the keys.")
        story.event(self, "strip", bus=not self.school)
        story.begin_day(self)

    @property
    def risk_here(self):
        return 1.5 if self.truant() else 0.5

    def truant(self):
        return bool(self.school and self.day.period.room)

    def status(self):
        bag = f" You have {' and '.join(self.bag).lower()}." if self.bag else ""
        if self.room in rails.ROOMS:
            first = self.day.status() if self.school else f"{self.day.score} points on you."
            return f"{first}{bag} {self.rail_status()}"
        if self.school:
            return self.day.status() + bag
        return f"{self.day.score} points on you.{bag} The bus home is all the way left."

    def world(self, dt):
        if self.school:
            event = self.day.tick(dt)
            if event:
                self.rang(event)
            if self.done:
                return
        super().world(dt)
        if self.done:
            return
        if not self.school:
            self.dinner_time(dt)
        self.hang(dt)
        self.eat(dt)
        self.places_world(dt)
        self.defacto_world(dt)
        self.rails_world(dt)
        self.vaping_inside()
        if self.truant() and not self.wanted and self.room == "street":
            self.curious -= dt
            if self.curious <= 0:
                self.curious = self.rng.uniform(40.0, 80.0)
                self.crime(1, 3.0)
        if not self.fighting and not self.done:
            self.police(dt)
            story.update(self, dt)

    def rang(self, event):
        day = self.day
        if event == "warning":
            text = f"bro {clock(day.remaining + 0.5)} until {day.next_class().name.lower()}. are you coming"
        else:
            self.school.new_period()
            if day.why_over:
                day.why_over = "The last bell goes without you."
                self.back()
                return
            text = f"bro that was the bell. {day.period.name.lower()}. " + (pick(self.rng, talk.MISSED) if day.period.room else "we're out")
        self.app.phone.arrive(DEVIN, text)

    # ----------------------------------------------------------------- going back

    def use_back(self):
        if self.cop:
            self.app.say("Not with the police behind you. Lose them first.")
            return
        if not self.school:
            self.back()
            return
        self.held.clear()
        self.choose(
            "The way back. The bus stop's right here too.",
            ("Back through the bathroom window", lambda: self.back() or None),
            ("Take the bus home", lambda: self.bus_home() or None),
            ("Stay out", lambda: "You stay out. The strip's not going anywhere."),
        )

    def bus_home(self):
        """Skip the rest of the day (the user, 2026-12-28). Your mom won't mind."""
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        self.app.pop(sound=False)
        self.school.bus_home()

    def back(self, news="", walked=False):
        self.clear_menus()
        self.let_go_of_keys()
        self.done = True
        self.parent.news = news or ("" if self.school else "The bus lets you off.")
        self.app.pop(sound=False)
        if self.school:
            story.event(self.school, "back")
            self.school.climb_in(news, walked)

    def arrested(self):
        self.day.lose(100)
        self.day.hall_pass = False
        self.back("The police drive you back to school, with the siren on. You lose 100 points.", walked=True)

    def quit_level(self, app):
        self.clear_menus()
        self.done = True
        app.stack.pop()
        self.leave(app)
        if self.school:
            app.sober_up()
            app.pop()
        else:
            self.parent.quit_level(app)

    # ----------------------------------------------------------------- the police

    def police(self, dt):
        if self.room == "street":
            super().police(dt)
        elif self.wanted:  # they're out there, and you're in here
            self.lost += dt
            if self.lost >= GIVE_UP:
                self.give_up()

    # ----------------------------------------------------------------- your friends

    def hang(self, dt):
        """What they're saying on the bench, whether or not you're in it."""
        if not self.app.classmate or self.room != "street" or abs(self.x - BENCH) > 14:
            return
        self.until_chat -= dt
        if self.until_chat > 0:
            return
        if not self.chat:
            chats = self.app.fresh(talk.HANG)
            if not chats:
                self.until_chat = 2.0
                return
            lines = pick(self.rng, self.app.rested(chats))
            self.chat = [(self.voice(text, self.friends[k % 2]), text, BENCH - 0.6 + 1.2 * (k % 2)) for k, text in enumerate(lines)]
        sound, text, x = self.chat[0]
        if sound.done():
            self.app.spoke(text)
            self.chat.pop(0)
            sound = sound.result()
            self.engine.play_made(sound, **self.heard(x, 0.0, 0.6 * self.app.setting("kids")))
            self.app.heard("Your friend", text, aimed=False)
            self.until_chat = sound.seconds + (0.15 if self.chat else self.rng.uniform(4.0, 8.0))

    def use_bench(self):
        story.event(self, "bench")
        self.sit_on_bench()

    def sit_on_bench(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day

        def sit():
            self.until_chat = 0.0
            self.sat += 1
            if self.sat > 3:
                return "You sit there, and nobody has to say anything."
            day.score += 25
            return "You sit down with them for a while. 25 points."

        def share():
            vape = self.current()
            if vape is None or not day.works(vape):
                return "You pat your pockets. Nothing that works."
            if self.passed >= 3:
                return "They're good. One of them is looking at a tree."
            self.passed += 1
            day.left[vape] = max(0.0, day.left[vape] - 12.0)
            day.score += 60
            strength = self.rng.uniform(0.3, 0.7)
            self.soon(1.5, lambda: self.engine.cough(strength, False, gain=bench.COUGH))
            self.say_kid(self.fresh(talk.PASSED), self.friends[-1], BENCH, 0.8, name="Your friend")
            return "It goes all the way down the bench and comes back warm. 60 points."

        def dare():
            if not self.dares:
                return "They're out of dares. That's never happened before."
            words, happens, points = self.dares.pop()
            self.say_kid(words, self.friends[0], BENCH, 0.9, excited=1, name="Your friend")
            if happens is None:
                self.birthday = True
                return "Go on, then. Chick-fil-A is on your right."
            day.score += points
            return f"{happens} {points} points."

        self.choose(
            "Your friends, on the bench.",
            ("Sit down with them", sit),
            ("Pass it around", share),
            ("Take a dare", dare),
            *([("Eat with them", self.sit_and_eat)] if self.bag else []),
            ("Get up", lambda: "You get up."),
        )

    def use_ride(self):
        """Somebody left a shopping cart at the top of a hill."""
        self.held.clear()
        self.rides += 1
        if self.rides > 3:
            self.app.say("One of the wheels is gone. It's had enough.")
            return
        for k in range(5):
            self.soon(0.7 * k, lambda k=k: self.engine.fx("cart", **self.heard(CART + 2.0 * k, 0.0, 0.7 + 0.05 * k)))
        self.soon(3.6, lambda: self.engine.crash(**self.heard(CART + 10.0, 0.0, 0.8)))
        self.soon(0.3, lambda: self.say_kid(pick(self.rng, talk.CART_GO), self.friends[-1], CART, 0.9, excited=1, name="Your friend"))
        self.soon(4.2, lambda: self.app.say(pick(self.rng, talk.CART_ENDS) + " 50 points."))
        self.day.score += 50
        self.app.say("You get in the cart. Somebody pushes.")

    # ----------------------------------------------------------------- Chick-fil-A

    def use_chicken(self):
        if self.cop and abs(self.cop.x - self.x) < SAFE:
            self.app.say("They're right behind you. They'd follow you in.")
            return
        if self.life.sunday:
            self.app.say("It's Sunday. They're closed. You can smell it, and they're closed.")
            return
        self.move_to("chicken", 1.0)
        self.say_kid(pick(self.rng, talk.WELCOME), REGISTER_KID, REGISTER, 0.8)
        self.app.say("Chick-fil-A." + (" They didn't see you come in." if self.wanted else ""))

    # ----------------------------------------------------------------- the kids at the arcade

    def crowd_here(self):
        return self.arcade if self.room == "arcade" else self.club_crowd if self.room == DEFACTO else None

    def mate_here(self):
        crowd = self.crowd_here()
        return crowd.near(self.x) if crowd else None

    def use(self):
        who = story.person_at(self, self.x, self.height, 1.3)
        if who:
            story.meet(self, who["id"])
            return
        m = self.mate_here()
        if m:
            self.crowd_here().talk_to(m)
            return
        super().use()

    def leave(self, app):
        self.stop_the_beat()
        self.leave_rails()
        super().leave(app)

    def breathed_out(self):
        hit = self.pulled >= 0.3
        blinker = hit and self.pulled >= self.engine.blinker_seconds()
        super().breathed_out()
        if hit and self.room in (DEFACTO, "vip"):
            self.club_hit(blinker)
        if hit and self.room in rails.ROOMS:
            self.train_hit(blinker)

    def notice(self):
        who = story.person_at(self, self.x, self.height, 1.3)
        if who:
            if who != self.near:
                self.app.say(f"{who['name']}.")
            self.near = who
            return
        if isinstance(self.near, dict):
            self.near = None
        m = self.mate_here()
        if m:
            if m is not self.near:
                self.app.say(f"{self.crowd_here().name(m[0])}.")
            self.near = m
            return
        if isinstance(self.near, list):
            self.near = None
        super().notice()

    def others(self):
        found = super().others()
        crowd = self.crowd_here()
        if crowd:
            found += crowd.others()
        return found

    def use_leave(self):
        if self.room in rails.ROOMS:
            self.train_leave()
            return
        if self.room == "vip":
            self.use_rope()
            return
        self.move_to("street", next(p.x for p in self.levels["street"].places if p.to == self.room))
        self.app.say("The strip.")

    @property
    def tone(self):
        return TONES.get(self.room) or rails.TONES.get(self.room) or super().tone

    def move_to(self, room, x):
        self.engine.door(**self.at(self.x, self.height))
        self.let_go()
        self.coming, self.chat = [], []
        self.left_the_room()
        self.sitting = False
        if room != "street":
            if self.room == "street":
                self.outdoors = self.roads, self.people
            self.roads, self.people = [], []
        else:
            self.roads, self.people = self.outdoors
            for r in self.roads:
                r.passing = []
        self.room, self.level = room, self.levels[room]
        self.x, self.lost = x, 0.0
        self.near = self.level.place_at(x, 0.0)
        self.warned = self.stopped_by = None
        self.settle()
        story.event(self, "room", room=room)

    def vaping_inside(self):
        """They're very nice about it."""
        if self.room != "chicken" or self.phase != "exhaling" or not self.pulled:
            return
        self.pulled = 0.0  # it doesn't count
        self.clear_menus()
        self.use_leave()
        self.say_kid(pick(self.rng, talk.NOT_IN_HERE), REGISTER_KID, self.x, 0.8)
        self.app.say("They walk you to the door, holding it open the whole time.")

    def use_counter(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day

        def kid(text, excited=0):
            self.say_kid(text, REGISTER_KID, REGISTER, 0.8, excited)

        def order(food, price):
            def fn():
                if day.cash < price:
                    self.app.say(f"It's {price} points, and you have {day.cash}.")
                elif len(self.bag) >= 4:
                    self.app.say("That's a lot of chicken. Eat what you have.")
                else:
                    day.cash -= price
                    self.bag.append(food)
                    self.app.say(f"{food}. {day.cash} points left.")
                    story.event(self, "food")

            return fn

        def thank():
            """How long can they keep it up?"""
            k, self.thanks = self.thanks, self.thanks + 1
            story.event(self, "thanks")
            kid(talk.PLEASURE[min(k, len(talk.PLEASURE) - 1)], excited=int(k == len(talk.PLEASURE) - 2))
            if k < len(talk.PLEASURE) - 2:
                day.score += THANKED
            elif k == len(talk.PLEASURE) - 2:
                self.bag.append("Free waffle fries")
                day.score += 150
                self.app.say("You broke them. Free waffle fries, and 150 points.", interrupt=False)

        def sauce():
            kid(pick(self.rng, talk.SAUCE))

        def sing():
            self.birthday = False
            self.chorus("Happy birthday!")
            self.bag.append("A free milkshake")
            day.score += 120
            self.app.say("The whole place sings. It isn't your birthday. A free milkshake, and 120 points.")

        self.choose(
            f"The counter. {day.cash} points.",
            *[(f"{food}, {price} points", order(food, price)) for food, price in MENU],
            ("Say thank you", thank),
            ("Ask for eleven sauces", sauce),
            *([("Say it's your birthday", sing)] if self.birthday else []),
            ("Step away", lambda: "Tables are on your right."),
        )

    def use_table(self):
        if not self.bag:
            self.app.say("You sit down with nothing. An employee refills it.")
            return
        self.app.say(self.sit_and_eat())

    def sit_and_eat(self):
        self.sitting, self.eating, self.bite = True, BITE * len(self.bag), 0.6
        return f"You eat {' and '.join(self.bag).lower()}."

    def eat(self, dt):
        if not self.sitting:
            return
        self.eating -= dt
        self.bite -= dt
        if self.bite <= 0:
            self.bite = self.rng.uniform(1.2, 1.8)
            self.engine.munch(**self.heard(self.x, 0.0, 0.6))
        if self.eating <= 0:
            high = self.app.high > 0.3
            points = len(self.bag) * (100 if high else 40)
            self.sitting, self.bag = False, []
            self.day.score += points
            self.app.sober_up(0.6)
            self.app.say(f"{'You have never tasted anything before today. ' if high else 'All gone. '}{points} points.", interrupt=False)

    def step(self, way):
        if self.sitting:
            self.sitting = False
            self.app.say("You get up, and take it with you.")
        super().step(way)

    def use_slide(self):
        if self.slid:
            self.say_kid("I'm sorry, you're too tall for the slide. It's my pleasure to tell you.", REGISTER_KID, REGISTER, 0.8)
            return
        self.slid = True
        self.day.score += 60
        for k in range(4):
            self.soon(0.5 + 0.35 * k, lambda k=k: self.engine.thud(0.2 + 0.1 * k, **self.heard(self.x + 0.4 * k, 0.0, 0.7)))
        self.app.say("The slide is for ages three to eight. You get stuck halfway, and a four year old pushes you out. 60 points.")
