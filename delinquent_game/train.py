"""The train (the user, 2026-12-29: "I wanna be able to walk around it and stuff cuz some trains
have like things you can go do while you wait to get to your stop").

Up the stairs at the end of the strip there's a station. The line runs from the strip to First
Avenue to Riversight and back, two trains on it half a lap apart, so one is never far. A train
is four cars you walk through: the preacher up front, the man selling things and the auntie, the
snack bar, and at the back the bathroom and two kids rolling dice. The conductor comes through for
tickets. Strip takes this in as Rails.

Up the stairs from First Avenue's platform is First Avenue (avenue.py), and from Riversight's,
Riversight and its nightlife (river.py).
"""

from . import pa, rep, story
from .day import clock
from .science import pick

STATION, TRAIN, BATH = "station", "train", "trainbath"
PLATFORMS = {"strip": STATION, "firstave": "firstave", "riversight": "riversight"}
STOP_OF = {room: stop for stop, room in PLATFORMS.items()}
ROOMS = (STATION, TRAIN, BATH, "firstave", "riversight")
NAMES = {"strip": "The Strip", "firstave": "First Avenue", "riversight": "Riversight"}
TONES = {STATION: "street", "firstave": "street", "riversight": "street", TRAIN: "house", BATH: "bathroom"}

# The timetable: one lap is the strip, First Avenue, Riversight, First Avenue, and back.
ROUTE = ["strip", "firstave", "riversight", "firstave"]
DWELL = 18.0  # seconds the doors are open at a stop
RIDE = 55.0  # seconds from one stop to the next
LEG = DWELL + RIDE
LAP = LEG * len(ROUTE)
TRAINS = 2  # half a lap apart
CLOSING = 5.0  # seconds before the doors shut that they say so
ARRIVING = 12.0  # seconds before a stop that they say so, and it starts to brake (tube.rs STOP)
COMING = 15.5  # seconds before it stops that you hear it coming, on the platform (tube.rs arrive)
START_LONG = 14.0  # seconds of pulling away (tube.rs START)
# How loud the train is (the user, 2026-12-29: the recordings were entirely too loud).
INSIDE = {"start": 0.32, "stop": 0.32, "tube_run": 0.28, "tube_idle": 0.22, "doors": 0.45}
PLATFORM = {"arrive": 0.55, "depart": 0.5, "idle": 0.3, "doors": 0.4}

STATION_AT = 146.0  # the stairs on the strip
YELLOW = {STATION: 22.0, "firstave": 14.0, "riversight": 14.0}  # the doors, on each platform
BOARD_AT = 27.0  # the second car's doors, where you get on
BATH_AT, DICE_AT, PREACHER_AT, SELLER_AT, AUNTIE_AT, SNACKS_AT = 67.0, 72.0, 15.0, 31.0, 35.0, 44.0
GANGWAYS = (20.0, 40.0, 60.0)
CARS = 4
CAR_SPEAKERS = [(1.5, -0.2, False), (6.0, 0.5, False), (10.5, -0.5, False), (16.0, 0.3, True)]
PLATFORM_SPEAKERS = [(3.0, -0.4, False), (9.0, 0.5, False), (16.0, -0.2, False)]

TICKET, DAY_PASS, ON_BOARD, FINE = 30, 80, 100, 50  # points
WALK = 1.1  # metres a second, the conductor
DICE_KIDS = [5, 3]  # never 1 or 2: your sister and you

MACHINE = ["Please select your fare.", "Insert payment.", "Thank you for riding.", "Please take your ticket."]
TICKETS = ["Tickets. Tickets please.", "Have your tickets out.", "Tickets. Passes. Let me see them.", "Tickets please. All the way down."]
THANKS = ["Thank you.", "Appreciate you.", "You're good.", "Alright."]
NO_TICKET = ["No ticket? Hm.", "You don't got a ticket. You know I gotta do something about that.", "Where's your ticket at, young man?"]
BLIND_WORKS = ["Man. Just sit down. I didn't see you. Get one next time.", "Alright. Alright. Next time you get a ticket. I'm serious."]
BLIND_FAILS = ["Blind folks ride half price. Not free. Nice try.", "My uncle blind. He buys a ticket."]
OFF_YOU_GO = ["Next stop you're off. I'll walk you to the door myself.", "You getting off at the next stop. That's not a question."]
WALKED_OFF = "The conductor walks you to the doors and stands there till you're off."
NO_VAPING = ["Hey! No smoking on my train! Next stop you're off.", "You vaping on my train? Off. Next stop."]
KNOCKS = ["Tickets. Anybody in there?", "Conductor. Tickets.", "I know somebody in there. I'll catch you."]
DRIVER = ["Can I help you?", "Don't knock on my door.", "This the driver. Go sit down.", "What? I'm driving."]
DRIVER_HORN = "Alright. One time. Hold on. Pull it when I say. Now."
PREACHES = [
    "He that rides this train rides it with the Lord. Even you in the back.",
    "Turn your phones down and your hearts up!",
    "I been on this train eleven years and the Lord ain't missed one stop.",
    "Somebody on this car needs a word today. I know who you are.",
    "The Lord got a plan for you. It might not include this train. But it's a plan.",
    "Riversight. First Avenue. Heaven. All on the same line if you believe.",
]
AMEN = ["Amen! Somebody said amen! Can I get another one?", "Did y'all hear that? The young man said amen!", "That's what I'm talking about! Amen!"]
PRAY_VAPE = "Lord. Bless this young man's Geek Bar. Let it hit like it's brand new. In Jesus name."
PREACHER_DOLLAR = "Here. The Lord provides. Mostly it's me providing. Go on."
SELLS = ["Socks. Charger. Candy. Earbuds. I got it.", "Everything a dollar. Almost everything.", "Charger for any phone. Any phone.", "Young man. You need socks. Everybody need socks."]
AUNTIE_SAYS = [
    "Baby you look hungry. Here. Take some.",
    "You going home? Your mama know where you at?",
    "I been on my feet since five this morning. Five.",
    "My grandson your age. He don't call me.",
    "Sit down baby. This train jerk.",
]
AUNTIE_WHERE = ["Riversight. I work at the hospital and I live by the lake. Well. Near the lake.", "First Avenue. Then a bus. Then another bus. Don't ever get old."]
SNACK_GUY = ["What you want?", "Card machine broke. Points only.", "We got chips, honey buns, sodas. Coffee if you grown. You grown?"]
SNACKS = [("Hot chips", 25), ("A honey bun", 30), ("A soda", 20), ("A coffee", 20)]
CANDY = 20
DICE_SAY = ["You trying to roll? Fifty to get in.", "Shoot. Hurry up before the conductor come.", "Blind man rolling. Bet."]
DICE_WIN = ["Nah. Nah he did not.", "Bro got lucky.", "Run it back. Run it back."]
DICE_LOSE = ["Run that. Pay up.", "Thank you thank you.", "Better luck next stop."]
DICE_HIT = ["Ayy pass that.", "Oh he on the train with it.", "He wild for that."]
RIDERS_SEE = ["Really? On the train?", "Some people.", "I'm moving seats."]
GANGWAY = "The door to the next car. It's loud between them, and the floor moves."


def where(t):
    """(stop, seconds left, "in") while its doors are open at a stop, or (from, seconds left,
    "moving", to) on the way."""
    t %= LAP
    leg = int(t // LEG)
    u = t - leg * LEG
    stop, after = ROUTE[leg], ROUTE[(leg + 1) % len(ROUTE)]
    if u < DWELL:
        return stop, DWELL - u, "in", after
    return stop, LEG - u, "moving", after


def heading(t):
    """Where this train's going, by the stop it's at or just left."""
    t %= LAP
    leg = int(t // LEG)
    return "Riversight" if leg in (0, 1) else "The Strip"


def until_in(t, stop):
    """Seconds until this train's doors open at `stop` (0 if they're open now)."""
    t %= LAP
    for k in range(len(ROUTE) * 2 + 1):
        leg = (int(t // LEG) + k) % len(ROUTE)
        start = (int(t // LEG) + k) * LEG
        if ROUTE[leg] == stop:
            if start <= t < start + DWELL:
                return 0.0
            if start > t:
                return start - t
    return LAP


def ceelo(rng):
    """Three dice till they mean something. Returns (how strong, what it was, the dice)."""
    for _ in range(20):
        d = sorted(rng.randint(1, 6) for _ in range(3))
        if d == [4, 5, 6]:
            return 100, "Four five six. That's an automatic", d
        if d == [1, 2, 3]:
            return -1, "One two three. That's an automatic loss", d
        if d[0] == d[2]:
            return 10 + d[0], f"Trip {d[0]}s", d
        if d[0] == d[1] or d[1] == d[2]:
            point = d[2] if d[0] == d[1] else d[0]
            return point, f"A point of {point}", d
    return 0, "Nothing", d


def say_dice(d):
    words = ["", "one", "two", "three", "four", "five", "six"]
    return ", ".join(words[n] for n in d)


class Rails:
    """The station, the train and the stops beyond, for the Strip."""

    def rails_init(self):
        self.rail_t = self.rng.uniform(0.0, LAP)  # where the line is in its lap
        self.riding = None  # which train you're on
        self.ticket = 0  # rides you've paid for and not used
        self.day_pass = False
        self.paid = False  # for the ride you're on
        self.checked = False  # the conductor has seen you this ride
        self.kicked = False  # off at the next stop
        self.conductor = None  # where he is, walking back through the cars
        self.conductor_said = 0.0
        self.conductor_step = 0.0
        self.knocked = False
        self.ride_sound = None  # (id, which) the train going round under you
        self.tube_made = {}  # the train's sounds, made once
        self.idle = {}  # train: the sound of it waiting at your platform
        self.stuck = False  # the vending machine has your chips
        self.announcing = []  # [(sound to come, text, where)]
        self.announce_until = 0.0
        self.preach_in = self.rng.uniform(3.0, 6.0)
        self.hawk_in = self.rng.uniform(5.0, 9.0)
        self.dice_in = self.rng.uniform(4.0, 8.0)
        self.shots_in = self.rng.uniform(20.0, 50.0)
        self.rail_x = self.x
        self.rail_room = self.room
        self.done_today = set()  # the things that pay once a visit
        self.lucky = self.blind_tried = False

    # ----------------------------------------------------------------- the line

    def trains_at(self, stop):
        """The trains whose doors are open at this stop. At First Avenue that can be both, one
        each way."""
        return [k for k in range(TRAINS) if where(self.rail_t + k * LAP / TRAINS)[2] == "in" and where(self.rail_t + k * LAP / TRAINS)[0] == stop]

    def going(self, k):
        return heading(self.rail_t + k * LAP / TRAINS)

    def next_train(self, stop):
        """(seconds, toward) of the next train to open its doors here."""
        best = min(range(TRAINS), key=lambda k: until_in(self.rail_t + k * LAP / TRAINS, stop))
        t = self.rail_t + best * LAP / TRAINS
        wait = until_in(t, stop)
        return wait, heading(t + wait)

    def mine(self):
        """Where your train is: where(...)."""
        return where(self.rail_t + self.riding * LAP / TRAINS)

    def on_board(self):
        return self.riding is not None and self.room in (TRAIN, BATH)

    def rails_world(self, dt):
        if self.room not in ROOMS:
            self.rail_x = self.x
            self.rail_t += dt
            return
        before = [where(self.rail_t + k * LAP / TRAINS) for k in range(TRAINS)]
        self.rail_t += dt
        after = [where(self.rail_t + k * LAP / TRAINS) for k in range(TRAINS)]
        for k, (b, a) in enumerate(zip(before, after)):
            self.train_news(k, b, a)
        self.ride_noise()
        self.speakers()
        if self.room != self.rail_room:  # through a door: you didn't walk here
            self.rail_x, self.rail_room = self.x, self.room
        if self.room == TRAIN:
            self.between_cars()
            self.walk_conductor(dt)
            self.passengers(dt)
        elif self.room == BATH:
            self.walk_conductor(dt)
        elif self.room in ("firstave", "riversight"):
            self.late_night(dt)
        self.rail_x = self.x

    def train_news(self, k, b, a):
        """What one train just did, if you can hear it."""
        mine = self.riding == k and self.on_board()
        platform = STOP_OF.get(self.room)
        if b[2] == "moving" and a[2] == "in":  # it pulls in
            stop = a[0]
            if mine:
                self.tube("tube_doors_open", INSIDE["doors"])
                end = " End of the line. This train goes back to The Strip." if stop == "riversight" else " End of the line. This train goes to Riversight." if stop == "strip" else ""
                self.announce(f"{NAMES[stop]}.{end} Doors are open.", "train")
                if self.kicked:
                    self.kicked = False
                    self.close_menus()
                    self.soon(2.0, lambda: self.get_off(WALKED_OFF))
            elif platform == stop:
                self.tube("tube_doors_open", PLATFORM["doors"], YELLOW[self.room])
                self.announce(f"Now boarding. This train goes to {self.going(k)}.", "platform")
                self.stop_idle(k)
                self.idle[k] = self.tube("tube_idle", PLATFORM["idle"], YELLOW[self.room], looping=True)
        elif b[2] == "in" and a[2] == "in" and b[1] > CLOSING >= a[1]:
            if mine:
                self.tube("tube_doors_close", INSIDE["doors"])
                self.announce("Doors closing. Stand clear.", "train")
            elif platform == a[0]:
                self.tube("tube_doors_close", PLATFORM["doors"], YELLOW[self.room])
                self.announce("Doors closing. Stand clear of the doors.", "platform")
        elif b[2] == "in" and a[2] == "moving":  # it pulls out
            if mine:
                self.tube("tube_start", INSIDE["start"])
                self.announce(f"Next stop, {NAMES[a[3]]}.", "train")
                self.conductor_walks()
            elif platform == b[0]:
                self.stop_idle(k)
                self.tube("tube_depart", PLATFORM["depart"], YELLOW[self.room])
        elif b[2] == "moving":
            if mine and b[1] > ARRIVING >= a[1]:
                self.tube("tube_stop", INSIDE["stop"])
                self.announce(f"Now arriving, {NAMES[a[3]]}.", "train")
            elif platform == a[3] and b[1] > COMING >= a[1]:
                self.tube("tube_arrive", PLATFORM["arrive"], YELLOW[self.room])

    def tube(self, name, loud, x=None, looping=False):
        """One of the train's made sounds (engine tube.rs): here in the car, or from x on the
        platform. Returns its id."""
        if self.room == BATH and x is None:
            loud *= 0.5
        where = self.heard(x, 0.0, loud) if x is not None else dict(gain=loud, pos=None)
        if not self.app.made:
            if looping:
                return None
            self.engine.fx(name, **where)
            return None
        if name not in self.tube_made:
            self.tube_made[name] = self.app.made(name, self.rng.randrange(1 << 32))
        return self.engine.play_made(self.tube_made[name], where["gain"], where["pos"], looping=looping)

    def stop_idle(self, k=None):
        for t in [k] if k is not None else list(self.idle):
            sid = self.idle.pop(t, None)
            if sid is not None:
                self.engine.stop(sid)

    def ride_noise(self):
        """The train under you: at speed it goes round, standing it hums. Pulling away and
        braking are their own sounds (train_news)."""
        want = None
        if self.on_board():
            stop, left, state, after = self.mine()
            if state == "in":
                want = "tube_idle"
            elif RIDE - left > START_LONG - 0.8 and left > ARRIVING:
                want = "tube_run"
        if self.ride_sound and self.ride_sound[1] != want:
            if self.ride_sound[0] is not None:
                self.engine.stop(self.ride_sound[0])
            self.ride_sound = None
        if want and not self.ride_sound:
            self.ride_sound = (self.tube(want, INSIDE[want], looping=True), want)
        elif self.ride_sound and self.ride_sound[0] is not None:
            self.engine.sound_gain(self.ride_sound[0], INSIDE[want] * (0.5 if self.room == BATH else 1.0))

    def leave_rails(self):
        """Out of the station altogether: nothing of the train goes with you."""
        self.stop_idle()
        if self.ride_sound and self.ride_sound[0] is not None:
            self.engine.stop(self.ride_sound[0])
        self.ride_sound = None
        self.announcing = []

    # ----------------------------------------------------------------- the speakers

    def announce(self, text, where):
        grown = self.app.grownup
        if not grown:
            self.app.say(f"Over the speakers: {text}", interrupt=False, buffer="Dialog")
            return
        room, spots = ("train", CAR_SPEAKERS) if where == "train" else ("platform", PLATFORM_SPEAKERS)
        make = lambda words, seed: grown(words, "conductor", seed)
        self.announcing.append((self.reader.slow(pa.render, self.app, make, text, self.rng.randrange(1 << 32), room, spots), text, where, self.room))

    def speakers(self):
        if not self.announcing or self.now < self.announce_until or not self.announcing[0][0].done():
            return
        sound, text, where, room = self.announcing.pop(0)
        if room != self.room and not (where == "train" and self.room in (TRAIN, BATH)):
            return  # you've gone: it's said where you aren't
        try:
            made = sound.result()
        except Exception:
            made = None
        if made is None:
            self.app.say(f"Over the speakers: {text}", interrupt=False, buffer="Dialog")
            return
        loud = (0.8 if self.room != BATH else 0.45) * self.app.setting("adults")
        self.engine.play_made(made, gain=loud, pos=None, looping=False)
        seconds = getattr(made, "seconds", 2.0)
        self.app.heard("The speakers", text, seconds)
        self.announce_until = self.now + seconds + 0.3

    # ----------------------------------------------------------------- getting on and off

    def use_station(self):
        self.held.clear()
        self.move_to(STATION, 1.0)
        self.app.say(f"Up the stairs. The station. {self.board_words('strip')} The ticket machine is on your right.")
        story.event(self, "station")

    def board_words(self, stop):
        here = self.trains_at(stop)
        if len(here) > 1:
            return "Two trains in, doors open: one to Riversight and one to The Strip."
        if here:
            return f"There's a train in going to {self.going(here[0])}, doors open."
        wait, going = self.next_train(stop)
        return f"The next train to {going} is in {clock(wait + 0.5)}."

    def rail_status(self):
        paid = " You've got a day pass." if self.day_pass else f" You've got {self.ticket} ticket{'s' * (self.ticket != 1)}." if self.ticket else " No ticket."
        if self.on_board():
            stop, left, state, after = self.mine()
            car = max(1, min(CARS, int(self.x // 20) + 1)) if self.room == TRAIN else 4
            going = self.going(self.riding)
            if state == "in":
                return f"Car {car} of the train to {going}. The doors are open at {NAMES[stop]}.{paid}"
            return f"Car {car} of the train to {going}. Next stop {NAMES[after]}, in {clock(left + 0.5)}.{paid}"
        stop = STOP_OF.get(self.room)
        return (self.board_words(stop) + paid) if stop else ""

    def use_board(self):
        self.app.say(self.board_words(STOP_OF[self.room]))

    def use_wait(self):
        self.held.clear()
        self.app.say(f"You sit on the bench. {self.board_words(STOP_OF[self.room])}")

    def use_board_train(self):
        stop = STOP_OF[self.room]
        here = self.trains_at(stop)
        if not here:
            wait, going = self.next_train(stop)
            if wait < 8.0:
                self.app.say("You can hear it coming. Stand back off the line.")
            else:
                self.app.say(f"No train. You're at the edge of the platform. The next one is in {clock(wait + 0.5)}.")
            return
        self.held.clear()
        if len(here) > 1:
            self.choose(
                "Two trains, doors open.",
                *[(f"The train to {self.going(k)}", lambda k=k: self.step_on(k)) for k in here],
                ("Stay on the platform", lambda: "You stay where you are."),
            )
            return
        self.app.say(self.step_on(here[0]))

    def step_on(self, k):
        if k not in self.trains_at(STOP_OF.get(self.room, "")):
            return "The doors shut in your face."
        self.stop_idle()
        self.riding = k
        self.paid = self.day_pass or self.ticket > 0
        if self.ticket > 0 and not self.day_pass:
            self.ticket -= 1
        self.checked = False
        self.conductor = None
        self.move_to(TRAIN, BOARD_AT)
        going = self.going(k)
        story.event(self, "train", going=going)
        return f"You step on. The second car of four. This train goes to {going}. The front is on your left and the back on your right."

    def use_doors(self):
        if self.riding is None:
            return
        stop, left, state, after = self.mine()
        if state == "moving":
            self.app.say(f"The doors are shut. Next stop, {NAMES[after]}, in {clock(left + 0.5)}.")
            return
        self.get_off()

    def get_off(self, why=""):
        if self.riding is None:
            return
        stop = self.mine()[0]
        self.riding = None
        self.kicked = False
        self.conductor = None
        self.leave_rails()
        room = PLATFORMS[stop]
        self.move_to(room, YELLOW[room])
        self.app.say(f"{why} You step off. {NAMES[stop]}.".strip())
        story.event(self, "off_train", stop=stop)

    def use_gate(self):
        name = NAMES[STOP_OF[self.room]]
        if self.room in ("firstave", "riversight"):
            from .avenue import Avenue
            from .river import Riverside

            self.held.clear()
            self.engine.door(**self.heard(self.x, 0.0, 0.6))
            self.leave_rails()
            self.app.push((Avenue if self.room == "firstave" else Riverside)(self, self.rng, self.make_reader), sound=False)
            return
        self.engine.fx("fence", **self.heard(self.x, 0.0, 0.6))
        self.app.say(f"The gate at the top of the stairs is chained shut. A sign says closed for repairs. You can hear {name} up there: cars, music, somebody yelling.")

    def train_leave(self):
        """The leave spot, in one of the train's rooms."""
        if self.room == BATH:
            self.engine.door(**self.heard(self.x, 0.0, 0.6))
            self.move_to(TRAIN, BATH_AT)
            self.app.say("Back in the last car.")
            return
        self.leave_rails()
        self.move_to("street", STATION_AT)
        self.app.say("Down the stairs. The strip.")

    # ----------------------------------------------------------------- the station

    def use_ticket(self):
        self.held.clear()
        day = self.day
        self.app.sounds.play("dat/vendingbeepinfo", **self.heard(self.x, 0.0, 0.5))
        self.talk("machine", MACHINE[0], self.x, 0.0, 0.5, name="The ticket machine")

        def buy(price, kind):
            def fn():
                if day.cash < price:
                    self.app.sounds.play("dat/vendingbeeperror", **self.heard(self.x, 0.0, 0.5))
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                self.app.sounds.play("dat/vendinginsert", **self.heard(self.x, 0.0, 0.5))
                self.soon(1.6, lambda: self.app.sounds.play("dat/vendingbeepsuccess", **self.heard(self.x, 0.0, 0.5)))
                self.soon(2.0, lambda: self.talk("machine", MACHINE[3], self.x, 0.0, 0.5, name="The ticket machine"))
                if kind == "pass":
                    self.day_pass = True
                    return f"A day pass. Every train, all day. {day.cash} points left."
                self.ticket += 1
                return f"A ticket for one ride. You have {self.ticket}. {day.cash} points left."

            return fn

        self.choose(
            f"The ticket machine. {day.cash} points.",
            (f"One ride, {TICKET} points", buy(TICKET, "ride")),
            *([] if self.day_pass else [(f"A day pass, {DAY_PASS} points", buy(DAY_PASS, "pass"))]),
            ("Step away", lambda: "You step away."),
        )

    def use_vending(self):
        self.held.clear()
        day = self.day

        def get():
            if day.cash < CANDY:
                return f"It's {CANDY} points, and you have {day.cash}."
            day.cash -= CANDY
            self.app.sounds.play("dat/vendinginsert", **self.heard(self.x, 0.0, 0.6))
            self.soon(1.2, lambda: self.app.sounds.play("dat/vendingbutton", **self.heard(self.x, 0.0, 0.6)))
            if self.rng.random() < 0.2:
                self.soon(1.8, lambda: self.app.sounds.play("dat/vendingbeeperror", **self.heard(self.x, 0.0, 0.6)))
                self.stuck = True
                return "It hums. Something moves. Nothing comes down. It's stuck."
            self.soon(1.6, lambda: self.app.sounds.play("dat/vendingdrop", **self.heard(self.x, 0.0, 0.6)))
            self.bag.append("A bag of chips")
            return f"Chips. {day.cash} points left."

        def kick():
            self.engine.thud(0.7, **self.heard(self.x, 0.0, 0.8))
            if self.stuck:
                self.stuck = False
                self.soon(0.6, lambda: self.app.sounds.play("dat/vendingdrop", **self.heard(self.x, 0.0, 0.6)))
                self.bag += ["A bag of chips", "A bag of chips"]
                return "One good kick. Two bags come down."
            return "It rocks back and forth. Nothing."

        self.choose(f"The vending machine. Chips, {CANDY} points.", ("Buy chips", get), ("Kick it", kick), ("Step away", lambda: "You step away."))

    # ----------------------------------------------------------------- walking through the cars

    def between_cars(self):
        for g in GANGWAYS:
            if (self.rail_x - g) * (self.x - g) < 0 or (self.rail_x != self.x and self.x == g):
                self.engine.door(**self.heard(g, 0.0, 0.7))
                car = int(g // 20) + (1 if self.x > self.rail_x else 0)
                self.app.say(f"Car {max(1, min(CARS, car))}.", interrupt=False)
                return

    def use_gangway(self):
        self.app.say(GANGWAY)

    def use_seat(self):
        self.held.clear()
        stop, left, state, after = self.mine()
        if "seat" not in self.done_today:
            self.done_today.add("seat")
            self.day.score += 10
            extra = " 10 points."
        else:
            extra = ""
        if state == "moving":
            self.app.say(f"You sit down. The seat's warm from whoever got off. Next stop, {NAMES[after]}, in {clock(left + 0.5)}.{extra}")
        else:
            self.app.say(f"You sit down. The doors are open at {NAMES[stop]}.{extra}")

    def use_backwindow(self):
        self.app.sounds.play("dat/wallrail", **self.heard(self.x, 0.0, 0.5))
        if "window" not in self.done_today:
            self.done_today.add("window")
            self.day.score += 15
            self.app.say("You lean your head on the back glass. It's cold. The tracks run away from under you, clack after clack. 15 points.")
        else:
            self.app.say("The tracks, running away from you.")

    def use_cab(self):
        self.held.clear()
        self.engine.thud(0.4, **self.heard(0.0, 0.0, 0.7))
        if "horn" not in self.done_today and self.mine()[2] == "moving" and self.rng.random() < 0.4:
            self.done_today.add("horn")
            self.talk("conductor", DRIVER_HORN, 0.0, 0.0, 0.6, name="The driver")
            self.soon(4.0, lambda: self.engine.fx("horn", **self.heard(-2.0, 0.0, 1.0)))
            self.soon(4.0, lambda: self.app.say("The train's horn. That was you. 60 points.", interrupt=False))
            self.day.score += 60
            rep.gain(self, 3)
            return
        self.talk("conductor", pick(self.rng, DRIVER), 0.0, 0.0, 0.5, name="The driver")

    # ----------------------------------------------------------------- the conductor

    def conductor_walks(self):
        """He comes back through the cars after the doors shut, from the front."""
        if self.checked or self.rng.random() < 0.2:
            return
        self.conductor = -self.rng.uniform(6.0, 14.0)  # still in the cab, a few seconds yet
        self.conductor_said = self.rng.uniform(1.0, 3.0)
        self.conductor_step = 0.0
        self.knocked = False

    def walk_conductor(self, dt):
        if self.conductor is None or self.riding is None:
            return
        before = self.conductor
        self.conductor += WALK * dt
        if self.conductor < 0:
            return
        if self.conductor > 80.0:
            self.conductor = None
            return
        self.conductor_step -= dt
        if self.conductor_step <= 0:
            self.conductor_step = 0.55
            if abs(self.conductor - self.x) < 25 and self.room == TRAIN:
                self.engine.step("linoleum", "boots", 0.4, **self.heard(self.conductor, 0.0, 0.5))
        self.conductor_said -= dt
        if self.conductor_said <= 0:
            self.conductor_said = self.rng.uniform(4.0, 7.0)
            if self.room == TRAIN and abs(self.conductor - self.x) < 30:
                self.talk("conductor", pick(self.rng, TICKETS), self.conductor, 0.0, 0.7)
        if self.room == BATH:
            if before < BATH_AT <= self.conductor and not self.knocked:
                self.knocked = True
                for k in range(3):
                    self.soon(0.3 * k, lambda: self.engine.thud(0.5, **self.heard(0.0, 0.0, 0.8)))
                self.talk("conductor", pick(self.rng, KNOCKS), 0.0, 0.0, 0.8)
                self.soon(1.5, lambda: self.app.say("He knocks on the bathroom door, waits, and walks on.", interrupt=False))
            return
        if self.checked:
            return
        if (before - self.x) * (self.conductor - self.x) <= 0 or abs(self.conductor - self.x) < 1.2:
            self.check_ticket()

    def check_ticket(self):
        self.checked = True
        self.conductor = self.x + 0.8
        if self.paid:
            self.app.sounds.play("dat/vendingbutton", **self.heard(self.x + 0.8, 0.0, 0.5))
            self.talk("conductor", pick(self.rng, THANKS), self.x + 0.8, 0.0, 0.7)
            self.app.say("He punches your ticket.", interrupt=False)
            return
        self.held.clear()
        self.talk("conductor", pick(self.rng, NO_TICKET), self.x + 0.8, 0.0, 0.8)
        day = self.day

        def pay():
            if day.cash < ON_BOARD:
                return off(f"You've only got {day.cash} points.")
            day.cash -= ON_BOARD
            self.paid = True
            return f"You pay on the train. That's {ON_BOARD} points. He punches a ticket and hands it to you."

        def blind():
            self.blind_tried = True
            if self.rng.random() < 0.5:
                self.paid = True
                self.talk("conductor", pick(self.rng, BLIND_WORKS), self.x + 0.8, 0.0, 0.7)
                return "He lets it go."
            self.talk("conductor", pick(self.rng, BLIND_FAILS), self.x + 0.8, 0.0, 0.7)
            return off("")

        def off(first):
            self.kicked = True
            day.lose(FINE)
            self.soon(2.5, lambda: self.talk("conductor", pick(self.rng, OFF_YOU_GO), self.x + 0.8, 0.0, 0.7))
            return f"{first} You lose {FINE} points, and you're off at the next stop.".strip()

        self.choose(
            "The conductor, no ticket.",
            (f"Pay on the train, {ON_BOARD} points", pay),
            *([] if self.blind_tried else [("Tell him you're blind and you got lost", blind)]),
            ("Say nothing", lambda: off("He waits. You say nothing.")),
        )

    def train_hit(self, blinker):
        """You hit it on the train."""
        if self.room == BATH:
            if "hotbox" not in self.done_today:
                self.done_today.add("hotbox")
                self.day.score += 100
                rep.gain(self, 5)
                self.app.say("You hotbox the train bathroom. The fan in here hasn't worked since before you were born. 100 points.", interrupt=False)
            return
        if self.room != TRAIN or self.riding is None:
            return
        if self.conductor is not None and 0 <= self.conductor and abs(self.conductor - self.x) < 10:
            self.talk("conductor", pick(self.rng, NO_VAPING), self.conductor, 0.0, 0.9)
            self.day.lose(FINE)
            self.kicked = True
            self.app.say(f"He saw. You lose {FINE} points, and you're off at the next stop.", interrupt=False)
            return
        if abs(self.x - DICE_AT) < 6:
            self.say_kid(pick(self.rng, DICE_HIT), DICE_KIDS[0], DICE_AT, 0.8, excited=1, name="A kid rolling dice")
            if "dice_hit" not in self.done_today:
                self.done_today.add("dice_hit")
                self.day.score += 40
                rep.gain(self, 2)
                self.app.say("The back of the train loves it. 40 points.", interrupt=False)
            return
        self.talk("auntie" if self.rng.random() < 0.5 else "wise", pick(self.rng, RIDERS_SEE), self.x + 2.0, 0.0, 0.5, name="Somebody on the train")

    # ----------------------------------------------------------------- the people on it

    def passengers(self, dt):
        if self.app.stack[-1] is not self:
            return
        self.preach_in -= dt
        if self.preach_in <= 0:
            self.preach_in = self.rng.uniform(8.0, 13.0)
            if abs(self.x - PREACHER_AT) < 16:
                self.talk("preacher", self.fresh(PREACHES), PREACHER_AT, 0.0, 0.8)
        self.hawk_in -= dt
        if self.hawk_in <= 0:
            self.hawk_in = self.rng.uniform(10.0, 16.0)
            if abs(self.x - SELLER_AT) < 12:
                self.talk("seller", self.fresh(SELLS), SELLER_AT, 0.0, 0.7, name="The man selling things")
        self.dice_in -= dt
        if self.dice_in <= 0:
            self.dice_in = self.rng.uniform(5.0, 9.0)
            if abs(self.x - DICE_AT) < 12:
                self.app.sounds.play("dat/dicers", **self.heard(DICE_AT, 0.0, 0.5))

    def use_preacher(self):
        self.held.clear()
        day = self.day

        def listen():
            self.talk("preacher", self.fresh(PREACHES), PREACHER_AT, 0.0, 0.8)
            if "listened" in self.done_today:
                return "You listen."
            self.done_today.add("listened")
            day.score += 15
            return "You listen. He's got a voice for it. 15 points."

        def amen():
            self.jay("Amen.")
            self.talk("preacher", pick(self.rng, AMEN), PREACHER_AT, 0.0, 1.0)
            if "amen" in self.done_today:
                return None
            self.done_today.add("amen")
            day.score += 25
            return "The whole car looks at you. 25 points."

        def bless():
            vape = self.current()
            if vape is None:
                return "You don't have anything for him to bless."
            self.done_today.add("blessed")
            self.talk("preacher", PRAY_VAPE, PREACHER_AT, 0.0, 0.9)
            left = day.left.get(vape)
            if left is not None and left < 100:
                day.left[vape] = min(100.0, left + 10.0)
            day.score += 40
            return "He lays a hand on it. It feels a little fuller. That's probably not real. 40 points."

        def dollar():
            self.done_today.add("dollar")
            self.talk("preacher", PREACHER_DOLLAR, PREACHER_AT, 0.0, 0.8)
            day.score += 10
            return "He gives you a dollar. 10 points."

        self.choose(
            "The preacher, walking the front car with a Bible open.",
            ("Listen", listen),
            ("Say amen", amen),
            *([] if "blessed" in self.done_today else [("Ask him to bless your vape", bless)]),
            *([] if "dollar" in self.done_today else [("Ask him for a dollar", dollar)]),
            ("Step away", lambda: "You step away."),
        )

    def use_hustle(self):
        self.held.clear()
        day = self.day
        self.talk("seller", pick(self.rng, SELLS), SELLER_AT, 0.0, 0.7, name="The man selling things")

        def buy(price, fn):
            def go():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                return fn() + f" {day.cash} points left."

            return go

        def charger():
            left = day.left
            if "geekbar" not in left or "geekbar" in day.gone:
                return "A charger. It doesn't fit anything you own."
            left["geekbar"] = min(100.0, left["geekbar"] + 30.0)
            return "A charger with a little battery on it. It fits the Geek Bar. Somehow. It's about thirty percent fuller."

        def socks():
            return "Three pairs of socks. They're nice socks, actually."

        def candy():
            self.bag.append("Sour candy")
            return "A pack of sour candy."

        self.choose(
            f"The man selling things, with a duffel bag open on the seat. {day.cash} points.",
            ("A charger, 60 points", buy(60, charger)),
            ("Socks, three for 30 points", buy(30, socks)),
            (f"Candy, {CANDY} points", buy(CANDY, candy)),
            ("Step away", lambda: "You step away."),
        )

    def use_auntie(self):
        self.held.clear()
        day = self.day

        def hi():
            self.talk("auntie", self.fresh(AUNTIE_SAYS), AUNTIE_AT, 0.0, 0.7)
            if "auntie_snack" in self.done_today:
                return None
            self.done_today.add("auntie_snack")
            self.bag.append("Her peppermints")
            return "She presses a handful of peppermints into your hand."

        def where_to():
            self.talk("auntie", pick(self.rng, AUNTIE_WHERE), AUNTIE_AT, 0.0, 0.7)

        def bags():
            self.done_today.add("bags")
            day.score += 30
            rep.gain(self, 2)
            self.talk("auntie", "Thank you baby. Somebody raised you right.", AUNTIE_AT, 0.0, 0.7)
            return "You hold her bags up on the seat for her. 30 points."

        self.choose(
            "An auntie, with grocery bags and a big purse.",
            ("Say hi", hi),
            ("Ask where she's going", where_to),
            *([] if "bags" in self.done_today else [("Help her with her bags", bags)]),
            ("Step away", lambda: "You step away."),
        )

    def use_snacks(self):
        self.held.clear()
        day = self.day
        self.talk("owner", pick(self.rng, SNACK_GUY), SNACKS_AT, 0.0, 0.6, name="The snack bar guy")

        def order(food, price):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                if len(self.bag) >= 4:
                    return "Your hands are full. Eat something first. The booth is on your right."
                day.cash -= price
                self.bag.append(food)
                return f"{food}. {day.cash} points left. The booth is on your right."

            return fn

        self.choose(
            f"The snack bar. {day.cash} points.",
            *[(f"{food}, {price} points", order(food, price)) for food, price in SNACKS],
            ("Step away", lambda: "You step away."),
        )

    def use_booth(self):
        self.held.clear()
        if not self.bag:
            self.app.say("You slide into the booth with nothing. The table's sticky.")
            return
        self.app.sounds.play("dat/eat_chips", **self.heard(self.x, 0.0, 0.5))
        self.app.say(self.sit_and_eat())

    def use_trainbath(self):
        self.held.clear()
        self.engine.door(**self.heard(self.x, 0.0, 0.6))
        self.move_to(BATH, 1.0)
        self.app.say("The train bathroom. Steel everything. The lock works most of the time.")

    def use_sink(self):
        self.app.sober_up(0.3)
        self.app.say("You splash your face. The water smells like pennies.")

    # ----------------------------------------------------------------- the dice

    def use_dice(self):
        self.held.clear()
        day = self.day
        self.say_kid(pick(self.rng, DICE_SAY), DICE_KIDS[0], DICE_AT, 0.7, name="A kid rolling dice")

        def roll(bet):
            def fn():
                if day.score < bet:
                    return f"That's {bet} on you, and you only have {day.score} on you."
                you = ceelo(self.rng)
                them = ceelo(self.rng)
                self.app.sounds.play("dat/dicers", **self.heard(self.x + 0.5, 0.0, 0.7))
                self.soon(3.0, lambda: self.app.sounds.play("dat/dicers", **self.heard(DICE_AT + 0.6, 0.0, 0.7)))
                words = f"You shake them and let go. {say_dice(you[2])}. {you[1]}."
                if you[0] in (100, -1):
                    win = you[0] == 100
                else:
                    self.soon(3.0, lambda: self.app.say(f"He rolls. {say_dice(them[2])}. {them[1]}.", interrupt=False))
                    if them[0] == you[0]:
                        self.soon(5.0, lambda: self.app.say("Same. Nobody wins. Run it back.", interrupt=False))
                        return words
                    win = you[0] > them[0]
                later = 2.0 if you[0] in (100, -1) else 5.0
                if win:
                    day.score += bet
                    self.soon(later, lambda: self.say_kid(pick(self.rng, DICE_WIN), DICE_KIDS[1], DICE_AT, 0.8, excited=1, name="A kid rolling dice"))
                    self.soon(later + 0.3, lambda: self.app.say(f"You win {bet} points.", interrupt=False))
                    story.event(self, "dice", won=True)
                else:
                    day.score -= bet
                    self.soon(later, lambda: self.say_kid(pick(self.rng, DICE_LOSE), DICE_KIDS[0], DICE_AT, 0.8, name="A kid rolling dice"))
                    self.soon(later + 0.3, lambda: self.app.say(f"You lose {bet} points.", interrupt=False))
                    story.event(self, "dice", won=False)
                return words

            return fn

        self.choose(
            f"Two kids rolling cee-lo on the floor of the last car. {day.score} points on you.",
            ("Roll for 50 points", roll(50)),
            ("Roll for 100 points", roll(100)),
            ("Ask how it works", lambda: "Three dice. Four five six wins, one two three loses. Three the same beats everything but four five six. A pair and something, the something is your point. Higher point wins."),
            ("Step away", lambda: "You step away."),
        )

    # ----------------------------------------------------------------- late at night out there

    def late_night(self, dt):
        """Riversight and First Avenue after ten (the user: worse around 10 PM and later)."""
        minute = self.day.clock() % (24 * 60)
        if not (minute >= 22 * 60 or minute < 4 * 60):
            return
        self.shots_in -= dt
        if self.shots_in <= 0:
            self.shots_in = self.rng.uniform(25.0, 70.0)
            far = self.rng.choice([-1, 1]) * self.rng.uniform(40.0, 90.0)
            n = self.rng.choice([1, 1, 2, 3])
            for k in range(n):
                self.soon(0.35 * k, lambda: self.engine.fx("shot", **self.heard(self.x + far, 6.0, 0.12)))
            self.soon(1.5, lambda: self.app.say("Shots, a few blocks off. Up there somewhere.", interrupt=False))
