"""More of the strip (the user, 2026-12-27: "we have to add more stuff to the strip"): the smoke
shop, the parking lot, the arcade and the car wash. Strip takes these in as Places.

The arcade's Simon and whack-a-mole, and their sounds, are the car wash simulator's (CWSIM, the
user's own). The car wash is that simulator's, in miniature: get the manager's keys, get into the
equipment room, and run the place, its PA included.
"""

from . import arcade_crowd, pa, rep, story, vapes
from .science import pick

SMOKE, LOT, ARCADE, CARWASH = "smoke", "lot", "arcade", "carwash"
INSIDE = ("chicken", "flowers", SMOKE, ARCADE, CARWASH, "defacto")
TONES = {"flowers": "office", "vip": "office", SMOKE: "office", ARCADE: "cafeteria", CARWASH: "gym", "defacto": "gym"}  # the air in each, from the room hums

# ----------------------------------------------------------------- the smoke shop

CLERK_AT, SHELF_AT = 5.0, 9.0
NICOTINE = ["geekbar", "elfbar", "lostmary", "raz", "xros", "caliburn", "dragx"]  # behind the counter
BOTTLES = ["lavaflow", "allmelon", "nkdsalt"]
CARTS = ["boutiq", "ace", "muha", "stiiizy"]  # the hustler's, out of his backpack


def stock(day):
    """[(what, id, points)] behind the smoke shop's counter. A refillable you have needs only juice."""
    items = [("A Geek Bar, mango", "geekbar", vapes.VAPES["geekbar"]["price"])]
    for v in NICOTINE[1:]:
        if not (vapes.refillable(v) and day.owns(v)):
            items.append((vapes.VAPES[v]["about"].split(".")[0], v, vapes.VAPES[v]["price"]))
    items += [(vapes.JUICE[b]["about"].split(".")[0] + ", a bottle", b, vapes.JUICE[b]["price"]) for b in BOTTLES]
    return items + [("A kretek, from Bali", "kretek", 150)]


def get(day, life, thing):
    """What you bought goes in your pocket."""
    if thing == "kretek":
        life.kreteks += 1
    elif thing in vapes.JUICE:
        day.juice[thing] = day.juice.get(thing, 0.0) + vapes.JUICE[thing]["ml"]
    elif day.owns(thing) and not vapes.refillable(thing):
        day.fresh(thing)
    else:
        day.get(thing)
BOUGHT = 80  # the first thing you get past him, each day
POCKETED, MOST_POCKETED = 150, 2
WATCHING = (6.0, 11.0)  # seconds he watches his show, then
LOOKING = (3.0, 6.0)  # seconds he looks up
LAUGHS = ["Ha. Oh she did not.", "No way. No way he said that.", "Ha ha. This show.", "Oh come on. Come on."]
LOOKS_UP = ["Can I help you?", "You need something?", "I see you."]
CARD = ["Let me see some ID.", "ID.", "How old are you? Don't answer that. ID."]
NO_SALE = ["You're like twelve.", "Get out of here, kid.", "Nice try. Your voice hasn't even dropped.", "Your mom's not buying this from me either."]
FAKE_FAILS = ["This says you're forty one and from Hawaii. Get out.", "This is a library card. I'm keeping it. Out."]
SOLD = ["Whatever. Don't tell anybody where you got it.", "Twenty bucks. Don't come back.", "I didn't see you."]
CAUGHT_STEALING = ["Hey! Put it back. Out! Out of my store!", "You think I'm stupid? Get out, and don't come back today."]

# ----------------------------------------------------------------- the parking lot

SUBS_AT, SKATER_AT = 84.0, 95.0
SKATER = 0  # the kid with the board
PASSED_IN_CAR = 60
ALARMED = 40
CAR_OWNERS = ["Hey! Get away from my car!", "Yo! That's my car!", "You kicking my car? You blind? Oh. Oh shit. My bad."]
SKATER_SAYS = ["Yeah go for it. Just don't eat it.", "Bruh you can skate? Go.", "Bring it back though."]
IN_THE_CAR = ["Yo hop in the back.", "This bass gon make you pee.", "You want a hit? Here."]

# ----------------------------------------------------------------- the arcade

SIMON_AT, MOLES_AT, CLAW_AT, HUSTLER_AT = 5.0, 9.0, 13.0, 17.0
HUSTLER = 7  # the older kid by the change machine
SIMON_KEYS = {"up": 0, "right": 1, "down": 2, "left": 3}
MOLE_KEYS = {"left": 0, "down": 1, "up": 1, "right": 2, "1": 0, "2": 1, "3": 2}
JACKPOT = 8  # rounds of Simon
FAKE_ID, BET = 300, 100  # points
GAME = 10  # points a go on a machine: a dollar, once
OWNER_YELLS = ["Hey! No shaking the claw!", "Do not kick my change machine.", "Out. Out of my arcade. Come back tomorrow."]
CART_LINES = ["Don't hit that in here. The arcade dude got a nose like a beagle.", "That's the real one. Not the gas station kind.", "You ain't get it from me.", "Pleasure doing business. Tell your friends. Actually don't."]
HUSTLES = ["You want something? I got everything.", "You the blind kid that hit the bass drum. Respect.", "Ten bucks says you can't get eight on Simon."]

# ----------------------------------------------------------------- the car wash

MANAGER_AT, JACKET_AT, TUNNEL_AT, EQUIPMENT_AT = 5.0, 8.0, 14.0, 22.0
AT_THE_KIOSK = (18.0, 35.0)  # seconds he's at the kiosk
OUT_ON_THE_LOT = (14.0, 22.0)  # seconds he's out waving a car in
SOAKED, KEYS_POINTS = 120, 100
MANAGER_SAYS = ["Welcome to the car wash. Don't touch anything.", "Basic is eight, deluxe is twelve, the lava shield is a scam but it's fifteen.",
                "If you're not washing a car, I need you to not be here.", "Who's in charge of you?"]
GOES_OUT = "The manager goes out to the lot to wave a car in."
COMES_BACK = "The manager's back at the kiosk."
CAUGHT_IN_THERE = ["What are you doing in my equipment room? Give me those. Out!", "Are those my keys? Out. Now."]
CUSTOMERS = ["Did the car wash just say that?", "What is that speaker saying?", "I'm never coming here again.", "This place has gotten weird.", "Is that a kid on the speaker?"]
CUSTOMER_VOICES = ["seller", "wise", "state", "cart"]
WASH_SPEAKERS = [(3.0, -0.5, False), (6.5, 0.4, False), (11.0, -0.1, False), (17.0, 0.6, False), (24.0, -0.6, False)]  # CWSIM's tunnel and lot speakers


class CarWashPA(pa.Office):
    """The car wash's PA, on the same speakers as the principal's: the car wash simulator's."""

    room = CARWASH

    def sound_room(self):
        return "gym", WASH_SPEAKERS

    def went_out(self, name):
        s = self.school
        self.said += 1
        if self.said <= pa.MOST:
            s.day.score += pa.FIRST if self.said == 1 else pa.EACH
        s.wash_noise()

    def react(self, text, kind, after):
        s = self.school
        if s.room != CARWASH:
            return
        if kind in ("song", "error"):
            groups = pa.reactions(text, kind)  # the kids in the back seats
            line, who = pick(s.rng, groups[0]), s.rng.choice([3, 4, 6])
            s.soon(after, lambda: s.say_kid(line, who, TUNNEL_AT + 4.0, 0.4, excited=1))
            return
        voice = s.rng.choice(CUSTOMER_VOICES)
        line = pick(s.rng, CUSTOMERS)
        s.soon(after, lambda: s.talk(voice, line, TUNNEL_AT + 4.0, 0.0, 0.45, name="A customer"))

    def update(self, dt):
        self.play_lines()


class Simon:
    """The Simon cabinet: it plays its colours, you play them back. Up, Right, Down and Left."""

    types = True

    def __init__(self, scene):
        self.scene = scene
        self.seq = []
        self.round = 0
        self.mine = 0  # how far through it you are
        self.state = "showing"
        self.wait = 1.2
        self.over = False

    def fx(self, name):
        s = self.scene
        s.engine.fx(name, **s.heard(SIMON_AT, 0.0, 0.8))

    def enter(self, app):
        self.fx("arc_coin")
        app.say("Simon. Listen, then play it back. Up, Right, Down and Left are its four. Escape walks away.")
        self.next_round()

    def resume(self, app):
        pass

    def leave(self, app):
        pass

    def next_round(self):
        self.seq.append(self.scene.rng.randrange(4))
        self.round = len(self.seq)
        self.mine = 0
        self.state, self.wait, self.shown = "showing", 1.0, 0

    def update(self, app, dt):
        self.scene.world(dt)
        if self.over or self.state != "showing":
            return
        self.wait -= dt
        if self.wait > 0:
            return
        if self.shown < len(self.seq):
            self.fx(f"arc_tone{self.seq[self.shown]}")
            self.shown += 1
            self.wait = max(0.3, 0.6 - 0.025 * self.round)
        else:
            self.state = "yours"

    def key_up(self, app, key):
        pass

    def key(self, app, key):
        n = key.name
        if n == "escape":
            self.finish(app, walked=True)
            return
        if self.over or n not in SIMON_KEYS or key.repeat:
            return
        if self.state != "yours":
            return
        tone = SIMON_KEYS[n]
        if tone != self.seq[self.mine]:
            self.fx("arc_buzz")
            self.finish(app)
            return
        self.fx(f"arc_tone{tone}")
        self.mine += 1
        if self.mine == len(self.seq):
            if self.round == JACKPOT:
                self.scene.soon(0.5, lambda: self.fx("arc_jackpot"))
            self.next_round()
            self.wait = 1.1

    def finish(self, app, walked=False):
        if self.over:
            return
        self.over = True
        app.pop(sound=False)
        self.scene.simon_over(self.round - 1, walked)  # the round you're in doesn't count


class Moles:
    """Whack-a-mole by ear: a mole squeaks up in the left, middle or right hole. Left, Down and Right, quick."""

    types = True
    LONG = 30.0

    def __init__(self, scene):
        self.scene = scene
        self.t = 0.0
        self.mole = None  # (hole, seconds it's been up)
        self.until = 1.0
        self.hits = self.misses = 0
        self.over = False

    def fx(self, name, hole=1):
        s = self.scene
        s.engine.fx(name, **s.heard(MOLES_AT + (hole - 1) * 1.6, 0.0, 0.8))

    def enter(self, app):
        self.fx("arc_start")
        app.say("Whack-a-mole. Thirty seconds. Left, Down and Right hit the left, middle and right holes. Escape walks away.")

    def resume(self, app):
        pass

    def leave(self, app):
        pass

    def key_up(self, app, key):
        pass

    def window(self):
        return max(0.55, 1.0 - 0.015 * self.t)

    def update(self, app, dt):
        self.scene.world(dt)
        if self.over:
            return
        self.t += dt
        if self.t >= self.LONG:
            self.finish(app)
            return
        if self.mole:
            hole, up = self.mole
            self.mole = (hole, up + dt)
            if up + dt > self.window():
                self.fx(f"arc_duck{hole}", hole)
                self.mole = None
                self.misses += 1
                self.until = self.scene.rng.uniform(0.3, 0.8)
            return
        self.until -= dt
        if self.until <= 0:
            hole = self.scene.rng.randrange(3)
            self.mole = (hole, 0.0)
            self.fx(f"arc_pop{hole}", hole)

    def key(self, app, key):
        n = key.name
        if n == "escape":
            self.finish(app)
            return
        if self.over or key.repeat or n not in MOLE_KEYS:
            return
        hole = MOLE_KEYS[n]
        if self.mole and self.mole[0] == hole:
            self.fx("arc_whack", hole)
            self.hits += 1
            self.mole = None
            self.until = self.scene.rng.uniform(0.25, 0.7)
        else:
            self.fx("arc_miss", hole)
            self.misses += 1

    def finish(self, app):
        if self.over:
            return
        self.over = True
        self.fx("arc_win" if self.hits >= 15 else "arc_lose")
        app.pop(sound=False)
        self.scene.moles_over(self.hits, self.misses)


class Places:
    """The smoke shop, the parking lot, the arcade and the car wash, for the strip."""

    def places_init(self):
        self.banned = set()  # where they've thrown you out of today
        self.fake_id = False
        self.got_past = False  # whether the smoke shop's sold you anything today
        self.pocketed = 0
        self.watching = True  # whether the clerk is watching his show
        self.show = self.rng.uniform(*WATCHING)
        self.laugh = 2.0
        self.alarmed = set()  # the cars you've set off
        self.skated = 0
        self.in_car = False
        self.subs_in = 2.0
        self.bet = False
        self.shakes = self.kicks = 0
        self.best_simon = 0
        self.claws = 0
        self.keys = False
        self.had_keys = False
        self.soaked = False
        self.manager_out = False
        self.manager_in = self.rng.uniform(*AT_THE_KIOSK)
        self.noise_at = -1e9  # when you last made the car wash do something
        self.running = None  # (sound id, seconds left) of the tunnel or the dryers, going
        self.wash_pa = CarWashPA(self)
        self.arcade = None  # who's at the arcade today, made the first time you go in

    def wash_noise(self):
        self.noise_at = self.now

    # ----------------------------------------------------------------- going in

    def go_into(self, room, x, words):
        if room in self.banned:
            self.app.say(f"{words} They threw you out earlier. They'll know you.")
            return False
        if self.cop and abs(self.cop.x - self.x) < 5.0:
            self.app.say("They're right behind you. They'd follow you in.")
            return False
        self.move_to(room, x)
        return True

    def thrown_out(self, room, why):
        self.banned.add(room)
        if room == SMOKE:
            story.event(self, "banned")
        self.close_menus()
        self.held.clear()
        self.use_leave()
        self.app.say(why, interrupt=False)

    def use_smoke(self):
        if self.go_into(SMOKE, 1.0, "The smoke shop."):
            self.engine.fx("shopbell", **self.heard(1.0, 0.0, 0.7))
            self.app.say("The smoke shop. The bell over the door. The clerk's behind the counter, watching something on his phone.")

    def use_arcade(self):
        if self.go_into(ARCADE, 1.0, "The arcade."):
            self.engine.fx("arc_attract", **self.heard(SIMON_AT, 0.0, 0.6))
            if self.arcade is None:
                self.arcade = arcade_crowd.Crowd(self, bool(getattr(self, "school", None)))
            crowd = self.arcade
            if crowd.saturday:
                words = "The arcade, and it's packed. Kids yelling at every machine, and half your school's in here."
            elif crowd.mates:
                words = "The arcade. Some kids on the machines, and a few from your school."
            else:
                words = "The arcade. A few kids who should be in school too, yelling at the machines."
            self.app.say(words)

    def use_carwash(self):
        if self.go_into(CARWASH, 1.0, "The car wash."):
            self.app.say("The car wash. The kiosk, the tunnel, and a door at the back that says employees only.")
            story.event(self, "carwash")

    def places_world(self, dt):
        self.clerk(dt)
        self.lot(dt)
        self.manager(dt)
        if self.running:
            sid, left = self.running
            left -= dt
            if left <= 0 or self.room != CARWASH:
                if sid is not None:
                    self.engine.stop(sid)
                self.running = None
            else:
                self.running = (sid, left)
        if self.room == CARWASH:
            self.wash_pa.play_lines()
        if self.room == ARCADE and self.arcade:
            self.arcade.world(dt)

    # ----------------------------------------------------------------- the smoke shop

    def clerk(self, dt):
        self.show -= dt
        if self.show <= 0:
            self.watching = not self.watching
            self.show = self.rng.uniform(*(WATCHING if self.watching else LOOKING))
            if self.room == SMOKE and not self.watching:
                self.talk("clerk", pick(self.rng, LOOKS_UP), CLERK_AT, 0.0, 0.6)
        if self.room == SMOKE and self.watching:
            self.laugh -= dt
            if self.laugh <= 0:
                self.laugh = self.rng.uniform(3.0, 5.0)
                self.talk("clerk", pick(self.rng, LAUGHS), CLERK_AT, 0.0, 0.4)

    def use_clerk(self):
        self.held.clear()
        day = self.day

        def buy(name, vape, price):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                self.close_menus()
                if not rep.has(self, 4):
                    self.talk("clerk", pick(self.rng, CARD), CLERK_AT, 0.0, 0.7)
                self.carded(name, vape, price)
                return None

            return fn

        self.choose(
            f"The counter. {day.cash} points.",
            *[(f"{name}, {price} points", buy(name, vape, price)) for name, vape, price in stock(day)],
            ("Ask what he's watching", lambda: self.talk("clerk", "None of your business. It's a cooking show. They're all lying to each other.", CLERK_AT, 0.0, 0.7)),
            ("Step away", lambda: "The shelf of vapes is on your right."),
        )

    def carded(self, name, vape, price):
        def sold():
            self.day.cash -= price
            get(self.day, self.life, vape)
            first = " It's empty. Fill it with Control V." if vapes.refillable(vape) and not self.day.left.get(vape) else ""
            if not self.got_past:
                self.got_past = True
                self.day.score += BOUGHT
                first += f" {BOUGHT} points."
            self.engine.fx("arc_tick", **self.heard(CLERK_AT, 0.0, 0.3))
            self.talk("clerk", pick(self.rng, SOLD), CLERK_AT, 0.0, 0.7)
            self.soon(2.0, lambda: story.event(self, "smoke_bought", vape=vape))
            return f"{name}. {self.day.cash} points left.{first}"

        def fake():
            if not self.fake_id:
                return "You pat your pockets. You don't have one. The kid in the arcade might."
            if self.rng.random() < 0.8:
                story.event(self, "carded", how="fake")
                return sold()
            self.fake_id = False
            self.talk("clerk", pick(self.rng, FAKE_FAILS), CLERK_AT, 0.0, 0.8)
            self.soon(1.5, lambda: self.thrown_out(SMOKE, "He keeps the ID and points at the door."))
            return None

        def bluff(chance):
            def fn():
                if self.rng.random() < chance:
                    story.event(self, "carded", how="bluff")
                    return sold()
                self.talk("clerk", pick(self.rng, NO_SALE), CLERK_AT, 0.0, 0.7)
                return None

            return fn

        if rep.has(self, 4):  # he knows who you are
            self.app.say(f"He doesn't even look up. He knows who you are. {sold()}")
            return
        self.choose(
            "He wants ID.",
            ("Show him your fake ID", fake),
            ("Tell him you're twenty one", bluff(0.15)),
            ("Say it's for your mom", bluff(0.1)),
            ("Never mind", lambda: "You put it back."),
        )

    def use_shelf(self):
        self.held.clear()
        if self.pocketed >= MOST_POCKETED:
            self.app.say("The shelf's looking thin. He's going to notice. He's going to notice soon.")
            return
        if not self.watching:
            self.talk("clerk", pick(self.rng, CAUGHT_STEALING), CLERK_AT, 0.0, 0.9)
            self.day.lose(50)
            self.soon(1.2, lambda: self.thrown_out(SMOKE, "He comes round the counter and walks you out by your hood. You lose 50 points."))
            return
        self.pocketed += 1
        story.event(self, "pocketed")
        self.day.fresh("geekbar")
        self.day.score += POCKETED
        self.app.say(f"He's laughing at his show. A Geek Bar goes in your pocket. {POCKETED} points.")

    # ----------------------------------------------------------------- the parking lot

    def lot(self, dt):
        if self.room != "street" or abs(self.x - SUBS_AT) > 20:
            return
        self.subs_in -= dt
        if self.subs_in <= 0:
            self.subs_in = self.rng.uniform(5.0, 8.0)
            self.engine.fx("subs", **self.heard(SUBS_AT, 0.0, 0.5))

    def use_subs(self):
        self.held.clear()
        day = self.day

        def lean():
            vape = self.current()
            if self.in_car:
                return "They're good. One of them is asleep with his eyes open."
            self.in_car = True
            day.score += PASSED_IN_CAR
            self.soon(2.0, lambda: story.event(self, "subs"))
            self.say_kid(pick(self.rng, IN_THE_CAR), 4, SUBS_AT, 0.8, name="A kid in the car")
            if vape and day.works(vape):
                day.left[vape] = max(0.0, day.left[vape] - 10.0)
            return f"You lean in the window. The bass hits you in the chest. They pass it to you. {PASSED_IN_CAR} points."

        def ride():
            day.score += 50
            story.event(self, "ride")
            where = "back to school" if self.school else "home"
            self.soon(0.5, lambda: self.back(f"They drive you {where}, bass first. 50 points.", walked=True))
            return "You get in the back."

        self.choose(
            "A car with its subs going, and older kids in it.",
            ("Lean in the window", lean),
            (f"Ask for a ride {'back to school' if self.school else 'home'}", ride),
            ("Leave them to it", lambda: "You step back. Your ribs keep going."),
        )

    def use_parked(self):
        self.held.clear()
        at = round(self.x)
        if at in self.alarmed:
            self.app.say("It's still going. Somebody's coming.")
            return
        self.alarmed.add(at)
        self.engine.fx("caralarm", **self.heard(self.x + 0.5, 0.0, 0.9))
        self.day.score += ALARMED
        self.soon(3.0, lambda: self.talk("robber", pick(self.rng, CAR_OWNERS), self.x + 6.0, 0.0, 0.8, name="Somebody"))
        self.crime(1, 8.0)
        self.app.say(f"You kick the tire. The whole lot finds out. {ALARMED} points.")
        story.event(self, "tire")

    def use_skater(self):
        self.held.clear()
        if self.skated >= 3:
            self.say_kid("Nah bruh. My board gotta live.", SKATER, SKATER_AT, 0.8)
            return
        self.say_kid(pick(self.rng, SKATER_SAYS), SKATER, SKATER_AT, 0.8)

        def ride():
            self.skated += 1
            for k in range(3):
                self.soon(k * 0.9, lambda k=k: self.engine.fx("skate", **self.heard(SKATER_AT + 2.0 + 3.0 * k, 0.0, 0.7)))
            if self.rng.random() < 0.55:
                self.soon(3.0, lambda: self.engine.fx("ollie", **self.heard(SKATER_AT + 10.0, 0.0, 0.8)))
                self.soon(3.7, lambda: self.app.say("You ollie the curb and land it. Nobody can believe it. 80 points.", interrupt=False))
                self.day.score += 80
                story.event(self, "skate", ok=True)
            else:
                self.soon(3.0, lambda: self.engine.thud(0.9, **self.heard(SKATER_AT + 10.0, 0.0, 0.8)))
                self.soon(3.4, lambda: self.app.say("You eat it. Hard. The board keeps going without you. 20 points for trying.", interrupt=False))
                self.day.score += 20
                story.event(self, "skate", ok=False)
            return "You push off down the lot."

        self.choose("His skateboard.", ("Ride it down the lot", ride), ("Give it back", lambda: "You give it back."))

    # ----------------------------------------------------------------- the arcade

    def pay(self):
        if self.day.cash < GAME:
            self.app.say("You're out of points. The kid by the change machine might know a way.")
            return False
        self.day.cash -= GAME
        return True

    def use_simon(self):
        self.held.clear()
        if self.pay():
            self.app.push(Simon(self), sound=False)

    def simon_over(self, rounds, walked):
        rounds = max(0, rounds)
        points = 20 * rounds + (200 if rounds >= JACKPOT else 0)
        self.day.score += points
        self.best_simon = max(self.best_simon, rounds)
        story.event(self, "simon", rounds=rounds)
        bet = ""
        if self.bet:
            self.bet = False
            story.event(self, "hustle", won=rounds >= JACKPOT)
            if rounds >= JACKPOT:
                self.day.cash += 2 * BET
                bet = f" He pays up: {2 * BET} points."
                self.soon(1.0, lambda: self.say_kid("Bruh what. Okay. Okay here.", HUSTLER, HUSTLER_AT, 0.8))
            else:
                bet = f" He keeps your {BET} points."
                self.soon(1.0, lambda: self.say_kid("Pay me.", HUSTLER, HUSTLER_AT, 0.8))
        how = "You walk away" if walked else "It razzes you"
        self.app.say(f"{how} after {rounds} rounds. {points} points.{bet}", interrupt=False)

    def use_moles(self):
        self.held.clear()
        if self.pay():
            self.app.push(Moles(self), sound=False)

    def moles_over(self, hits, misses):
        points = 10 * hits
        self.day.score += points
        story.event(self, "moles", hits=hits)
        self.app.say(f"{hits} moles, {misses} misses. {points} points.", interrupt=False)

    def use_claw(self):
        self.held.clear()
        day = self.day

        def play():
            if not self.pay():
                return None
            self.claws += 1
            self.engine.fx("claw", **self.heard(CLAW_AT, 0.0, 0.8))
            if self.rng.random() < 0.15:
                self.soon(3.3, lambda: self.engine.fx("arc_prize", **self.heard(CLAW_AT, 0.0, 0.8)))
                day.score += 100
                story.event(self, "claw", won=True)
                self.soon(3.8, lambda: self.app.say("It holds on. A stuffed mango drops down the chute. 100 points.", interrupt=False))
            else:
                self.soon(3.6, lambda: self.app.say("It grabs it, lifts it, and lets go. Of course it lets go.", interrupt=False))
            return f"{GAME} points in. The claw goes."

        def shake():
            self.shakes += 1
            self.engine.fx("vending", **self.heard(CLAW_AT, 0.0, 0.7))
            if self.shakes > 1:
                self.talk("owner", OWNER_YELLS[2], CLAW_AT + 3.0, 0.0, 0.8)
                self.soon(1.5, lambda: self.thrown_out(ARCADE, "The arcade guy walks you out."))
                return None
            self.talk("owner", OWNER_YELLS[0], CLAW_AT + 3.0, 0.0, 0.8)
            if self.rng.random() < 0.4:
                self.soon(1.0, lambda: self.engine.fx("arc_prize", **self.heard(CLAW_AT, 0.0, 0.8)))
                day.score += 150
                return "You rock it. A stuffed mango falls down the chute by itself. 150 points."
            return "You rock it. Nothing falls. Everybody looks."

        self.choose("The claw machine.", (f"Play it, {GAME} points", play), ("Shake it", shake), ("Leave it", lambda: "You leave it."))

    def use_hustler(self):
        self.held.clear()
        day = self.day
        self.say_kid(pick(self.rng, HUSTLES), HUSTLER, HUSTLER_AT, 0.8)

        fake_id = FAKE_ID - (rep.CHEAPER_ID if rep.has(self, 2) else 0)

        def id_card():
            if self.fake_id:
                return "You've already got one. Don't wave it around."
            if day.cash < fake_id:
                return f"He wants {fake_id} points. You have {day.cash}."
            day.cash -= fake_id
            self.fake_id = True
            story.event(self, "fake_id")
            self.soon(0.4, lambda: self.say_kid("It say you twenty two. Don't let them see your face.", HUSTLER, HUSTLER_AT, 0.8))
            return f"A fake ID, still warm from the laminator. {day.cash} points left."

        def bet():
            if self.bet:
                return "The bet's on. Go play Simon."
            if day.cash < BET + GAME:
                return f"You need {BET} points for the bet, and {GAME} for the game."
            day.cash -= BET
            self.bet = True
            return f"You give him {BET}. If you get {JACKPOT} rounds on Simon, he pays you double."

        def kick():
            self.kicks += 1
            self.engine.thud(0.8, **self.heard(HUSTLER_AT, 0.0, 0.8))
            if self.kicks > 1:
                self.talk("owner", OWNER_YELLS[2], HUSTLER_AT - 3.0, 0.0, 0.8)
                self.soon(1.5, lambda: self.thrown_out(ARCADE, "The arcade guy walks you out."))
                return None
            self.talk("owner", OWNER_YELLS[1], HUSTLER_AT - 3.0, 0.0, 0.8)
            if self.rng.random() < 0.5:
                got = 10 * self.rng.randint(2, 6)
                day.cash += got
                self.soon(0.3, lambda: self.engine.fx("arc_coin", **self.heard(HUSTLER_AT, 0.0, 0.7)))
                return f"Quarters pour out of the bottom. {got} points of them."
            return "It eats your kick and gives nothing back."

        def carts():
            self.close_menus()

            def buy(cart):
                def fn():
                    price = vapes.VAPES[cart]["price"]
                    if day.cash < price:
                        return f"He wants {price} points. You have {day.cash}."
                    day.cash -= price
                    get(day, self.life, cart)
                    self.soon(1.5, lambda: story.event(self, "cart_bought", vape=cart))
                    self.soon(0.4, lambda: self.say_kid(pick(self.rng, CART_LINES), HUSTLER, HUSTLER_AT, 0.7))
                    return f"{vapes.VAPES[cart]['about'].split('.')[0]}. It goes straight in your hoodie. {day.cash} points left."

                return fn

            self.choose(
                "He unzips his backpack.",
                *[(f"{vapes.VAPES[c]['about'].split('.')[0]}, {vapes.VAPES[c]['price']} points", buy(c)) for c in CARTS],
                ("Read what's on them", lambda: " ".join(vapes.VAPES[c]["about"] for c in CARTS)),
                ("Zip it back up", lambda: "He zips it up."),
            )

        self.choose(
            "The kid by the change machine.",
            (f"Buy a fake ID, {fake_id} points", id_card),
            ("See what's in his backpack", carts),
            (f"Bet him {BET} you get {JACKPOT} on Simon", bet),
            ("Kick the change machine", kick),
            ("Walk away", lambda: "You walk away."),
        )

    # ----------------------------------------------------------------- the car wash

    def manager(self, dt):
        if self.manager_out:
            self.manager_in -= dt
            if self.manager_in <= 0:
                self.manager_out = False
                self.manager_in = self.rng.uniform(*AT_THE_KIOSK)
                if self.room == CARWASH:
                    self.app.say(COMES_BACK, interrupt=False)
                    if self.now - self.noise_at < 20.0 and (self.keys or self.x >= EQUIPMENT_AT - 1.0):
                        self.caught_in_the_wash()
            return
        self.manager_in -= dt
        if self.manager_in <= 0:
            self.manager_out = True
            self.manager_in = self.rng.uniform(*OUT_ON_THE_LOT)
            if self.room == CARWASH:
                self.app.say(GOES_OUT, interrupt=False)
                self.run("tunnel", 12.0, TUNNEL_AT)  # the car he waved in, going through

    def run(self, name, seconds, x):
        if self.running and self.running[0] is not None:
            self.engine.stop(self.running[0])
        if not self.app.made or self.room != CARWASH:
            self.engine.fx(name, **self.heard(x, 0.0, 0.7))
            self.running = (None, seconds)  # going, as one go of it
            return
        sound = self.app.made(name, self.rng.randrange(1 << 32))
        sid = self.engine.play_made(sound, **self.heard(x, 0.0, 0.7), looping=True)
        self.running = (sid, seconds)

    def caught_in_the_wash(self):
        self.keys = False
        self.day.lose(75)
        self.talk("manager", pick(self.rng, CAUGHT_IN_THERE), self.x + 1.5, 0.0, 0.9)
        self.soon(1.5, lambda: self.thrown_out(CARWASH, "He takes his keys back and walks you to the street. You lose 75 points."))

    def use_manager(self):
        self.held.clear()
        if self.manager_out:
            self.app.say("He's out on the lot, waving a car in. Nobody's at the kiosk. His jacket's on the hook.")
            return
        self.talk("manager", pick(self.rng, MANAGER_SAYS), MANAGER_AT, 0.0, 0.7)

    def use_jacket(self):
        self.held.clear()
        if self.keys:
            self.app.say("You've already got his keys. They're in your pocket, jingling.")
            return
        if not self.manager_out:
            self.app.say("He's right there at the kiosk. Wait till he goes out to the lot.")
            return
        self.keys = True
        first = ""
        if not self.had_keys:
            self.had_keys = True
            self.day.score += KEYS_POINTS
            first = f" {KEYS_POINTS} points."
        self.engine.fx("rattle", **self.heard(JACKET_AT, 0.0, 0.5))
        self.app.say(f"His keys. A whole ring of them, and one says equipment room.{first}")
        story.event(self, "keys")

    def use_tunnel(self):
        self.held.clear()
        if self.running and not self.soaked:
            self.soaked = True
            self.day.score += SOAKED
            story.event(self, "soaked")
            self.engine.fx("tunnel", **self.heard(self.x, 0.0, 1.0))
            self.soon(4.0, lambda: self.engine.fx("blower", **self.heard(self.x, 0.0, 0.9)))
            self.app.say(f"You walk into the wash while it's going. The brushes beat the shit out of you, the dryers blow you back out. {SOAKED} points.")
            return
        self.app.say("It's dripping and quiet. It's only fun when it's going.")

    def use_equipment(self):
        self.held.clear()
        if not self.keys:
            self.app.say("Employees only. It's locked. The manager's keys would open it.")
            return
        self.engine.door(**self.at(self.x, self.height))

        def tunnel():
            self.wash_noise()
            self.run("tunnel", 20.0, TUNNEL_AT)
            self.day.score += 60
            self.soon(1.0, lambda: story.event(self, "tunnel"))
            return "The whole tunnel starts up with nothing in it. Brushes slapping air. 60 points."

        def dryers():
            self.wash_noise()
            self.run("blower", 15.0, TUNNEL_AT + 6.0)
            self.day.score += 40
            story.event(self, "dryers")
            return "The dryers on full. Somebody's hat goes across the lot. 40 points."

        def doors():
            self.wash_noise()
            self.engine.fx("rollup", **self.heard(TUNNEL_AT - 4.0, 0.0, 0.8))
            self.soon(3.2, lambda: self.engine.fx("rollup", **self.heard(TUNNEL_AT + 8.0, 0.0, 0.8)))
            self.day.score += 30
            return "Both roll-up doors, up and down, for no reason. 30 points."

        def speaker():
            self.wash_noise()
            self.close_menus()
            self.app.push(pa.Console(self.wash_pa), sound=False)
            return None

        def put_back():
            self.keys = False
            return "You hang them back on his jacket. Like nothing happened."

        self.choose(
            "The equipment room. Pumps, a compressor, and a control panel with every button labeled.",
            ("Start the tunnel with nothing in it", tunnel),
            ("Run the dryers on full", dryers),
            ("Roll the doors up and down", doors),
            ("Get on the car wash's speakers", speaker),
            ("Put the keys back", put_back),
            ("Close the door", lambda: "You close the equipment room door."),
        )
