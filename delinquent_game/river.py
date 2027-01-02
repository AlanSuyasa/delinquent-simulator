"""Riversight, the nightlife (the user, 2026-12-29: Lakeview-adjacent, "there's a dispensary there,
but there's also like a fancy ass restaurant... and an Irish pub right across the road"; "a lot
of people who are tweaking... I heard a few shots or two outside... Especially around 10 PM and
later").

Up the stairs from the end of the line. On this side Green to Go, a Delta-8 shop with a weed leaf
in the window, and Savory next door: sushi and Thai, a DJ in the corner, a lounge after ten. Across
the road Galway's, an Irish pub with a pretty damn high cover that cards everybody, and a kitchen
door down the side where the cook takes his smoke breaks. The river at the end. Quiet enough
in the day; after ten, people tweaking and shots outside.

Riverside is First Avenue's street (Avenue) with rooms you can go into, the way the strip has.
"""

from . import arcade_crowd, rep, story, strip_places, vapes, world
from .app import MOST
from .avenue import Avenue, KEYS as AVENUE_KEYS, SHOTS
from .defacto import DANCED, songs
from .science import pick
from .street import Robber, Stranger

SAVORY, GREEN, GALWAYS = "savory", "greentogo", "galways"
INSIDE = (SAVORY, GREEN, GALWAYS)
DOORS = {SAVORY: 18.0, GREEN: 10.0, GALWAYS: 44.0}
KITCHEN_DOOR = 50.0
TONES = {SAVORY: "chicken", GREEN: "office", GALWAYS: "cafeteria"}
LATE = 22 * 60  # ten at night: Savory's a lounge, Galway's DJ is on, and outside gets bad
COVER = {"early": 150, "late": 300}  # Galway's, before and after nine
FAKE_GETS_YOU_IN = {GREEN: 0.7, GALWAYS: 0.4}
SPOTTED = (60.0, 120.0)  # seconds in Galway's before somebody clocks how old you are
COOK_IN, COOK_OUT = (25.0, 50.0), (12.0, 20.0)  # seconds in the kitchen, and out on his smoke break
MUSIC_IN = {SAVORY: 0.3, GALWAYS: 0.5}
MUSIC_OUT = 0.35  # Galway's, through the wall

FOOD = [("A spicy tuna roll", 250), ("Pad see ew", 220), ("Mango sticky rice", 150), ("The omakase, chef's choice", 900)]
DRINKS = [("A Thai iced tea", 80), ("A lychee mocktail", 100)]
HOST_SAYS = ["Welcome to Savory. Do you have a reservation?", "Good evening. Just one tonight?", "Hi. Are you meeting someone?"]
HOST_LATE = ["Kitchen's closed, but the bar's open and the DJ's on. Come in.", "It's the lounge now. Find a spot."]
SEATED = "Right this way. A table by the window. Well. You'll feel the window."
MANGO = "Mango sticky rice. Warm rice, cold mango, coconut over the top. You might cry."
BAR_SAYS = ["What can I get you?", "We do a great lychee mocktail.", "Anything without alcohol, my man. Yes. I can tell."]
REAL_DRINK = ["Baby you are not twenty one.", "Nice try. Thai iced tea it is."]
DJ_SAYS = ["What's good. You feel that?", "Don't touch nothing on the table.", "I got you. What you want to hear?"]
DJ_HOW = [
    "It's all in the crossfader. Cut it in and out while you push the record. That's a transformer.",
    "A baby scratch is just the record. Forward and back. Everybody start there.",
    "Two copies of the same record. You go back and forth between em. That's beat juggling.",
    "A flare is when you click the fader off while the record's moving. One click, two click. Listen.",
    "You don't need eyes for this. You need ears and hands. Honestly eyes get in the way.",
]
DJ_REQUEST = ["Say less.", "Oh you got taste.", "I'll run it back for you next."]
DJ_DECKS = "Aight. It's yours. Eight bars. Push, pull, cut it on the beat. Don't scratch my good record. I mean do. Just not that one."
DJ_AFTER = ["Aight aight. You got hands.", "Not bad for your first time on real decks. Was it your first time?", "Yo. Come back. I'm serious. Come back."]
WASHROOM = "The bathroom is all black stone and a towel somebody folds for you. There's a man in here whose whole job is the towel."
PATIO = ["Somebody at the next table is talking to their own hand.", "A woman on the patio keeps saying the river is breathing.",
         "Two guys argue over a lighter. Neither of them has a cigarette."]
BUDTENDER_CARD = ["You twenty one?", "Gotta see some ID, chief.", "It's legal, but you still gotta be twenty one. ID."]
BUDTENDER_NO = ["Nah. Come back in like five years.", "I can't man. I'd lose my job and my job is great."]
BUDTENDER_YES = ["Respect. What we doing today?", "Aight. You good. Welcome to Green to Go."]
BUDTENDER_SAYS = ["The gummies hit slow. Like an hour slow. Don't take two.", "That's a sativa. You gonna clean your whole room.",
                  "This one taste like a mango smoothie. Real mango, not that gas station mango."]
CASE = ["Don't touch the glass. Everybody touch the glass.", "That's all carts on the top. Gummies in the middle. Merch on the bottom. You want a hat?"]
GUMMIES = 150
BOUNCER_CARD = ["ID.", "Twenty one and up. ID.", "Let me see it."]
BOUNCER_NO = ["You're a child. Go home.", "This ain't the club for you, shorty.", "Not tonight. Not any night."]
BOUNCER_FAKE_FAILS = ["This says you're thirty and from Ohio. Get out of my line.", "I'm keeping this. Bye."]
BOUNCER_IN = ["Go on.", "Enjoy your night."]
COOK_SAYS = ["You ain't see me. I ain't see you.", "Whoo. Fifteen minutes. That's all I get.", "You want in? Everybody want in."]
COOK_LETS_YOU = "Go on through. Don't touch the fryer. Don't tell nobody."
BARTENDER = ["What'll it be?", "You look young. You look real young.", "Coke? I'm getting you a Coke."]
REGULAR = [
    "My grandfather came over from Galway. Wouldn't recognize this place. Neither do I.",
    "Riversight used to be quiet. You could hear the river from in here.",
    "The trick to darts is you don't look at the board. You'd be good at it.",
    "Twenty years on this stool. The stool knows me better than my wife.",
    "Listen. Never pay the cover. Go round the side, the cook's a soft touch.",
]
CLOCKED = ["How old are you? Out. Now.", "Who let a child in here? Out!", "Nope. Out. Back to the playground."]
PUB_VAPING = "Not in my pub! Out!"
DRUNK = ["You looking at me?", "Ay. Ay. You think you're funny?", "Watch where you're going, you."]
DARTS_WIN, DARTS_LOSE = ["How? How did he do that?", "Bullseye. The blind kid hit a bullseye."], ["Unlucky.", "Ah, next time."]
RIVER = "You lean on the railing. The river's loud and fast down there, and it smells like rain."

KEYS = [
    "Left and Right walk. Hold Shift to run. The stairs down to the train are all the way left",
    "Green to Go and Savory are on this side. Across the road is Galway's, and its kitchen door down the side. The river's at the end",
    "Green to Go cards you. So does Galway's, and its cover is high. The cook goes out the kitchen door for a smoke now and then",
    "In Savory, the host seats you, then order at the table. The DJ's in the corner. After ten it's a lounge",
    "After ten at night it gets bad out here. Down gets you on the ground if a car slows down",
] + AVENUE_KEYS[6:7] + AVENUE_KEYS[8:]


class Drunk(Robber):
    """Somebody at Galway's who's had a few."""

    def say(self, words, x):
        self.scene.talk("robber", self.rng.choice(words), x, self.scene.height, 0.8, name="A drunk guy")

    def won(self):
        s = self.scene
        s.day.fights += 1
        s.day.score += 120
        rep.gain(s, rep.FIGHT)
        return "He sits down on the floor and stays there. The whole pub goes quiet, then cheers. 120 points."

    def lost(self):
        s = self.scene
        s.soon(1.0, lambda: s.thrown_out("They throw you both out. Him back in, later."))
        return "You're on the floor of an Irish pub. That's an experience."


class Riverside(Avenue):
    keys = KEYS
    level_name = "river"
    place = "Riversight"
    where_at = "in Riversight"
    road_spans = [(30.0, 37.0)]
    dog_at = -1000.0
    far_end = 79.0
    night_from = LATE
    shot_gaps = {"day": (70.0, 160.0), "night": SHOTS["night"]}
    drive_by_gaps = {"day": (1e9, 2e9), "night": (150.0, 300.0)}

    def __init__(self, strip, rng, reader):
        super().__init__(strip, rng, reader)
        late = self.when() == "night"
        kinds = ["cart", "cart"] + (["robber", "cart", "robber"] if late else ["wise"])
        spots = sorted(rng.sample([6.0, 14.0, 27.0, 40.0, 56.0, 60.0, 70.0], len(kinds)))
        self.people = [Stranger(k, x, rng) for k, x in zip(kinds, spots)]
        self.levels = {"street": self.level, **{name: world.load(name) for name in INSIDE}}
        self.outdoors = None
        self.seated = self.dj_tipped = self.on_decks = self.danced_here = False
        self.carded = set()  # where your ID got you in tonight
        self.came_round = False  # in Galway's by the kitchen
        self.spotted_in = None
        self.cook_out = False
        self.cook_in = rng.uniform(*COOK_IN)
        self.music = None  # (id, which)
        self.song = None
        self.playlist = songs()
        rng.shuffle(self.playlist)
        self.song_next = 0
        self.river_heard = False
        self.drunk_in = rng.uniform(25.0, 60.0)

    def enter(self, app):
        self.begin(app)
        self.settle()
        late = self.when() == "night"
        how = " It's late. Somebody's yelling at nobody, and there's a shot somewhere across the water." if late else " A nice night, mostly."
        app.say(f"Up the stairs. Riversight.{how} Green to Go and Savory are ahead on this side, Galway's across the road. F1 for the keys.")
        if late:
            self.soon(2.0, lambda: self.shots(self.x + 60.0, 2, 0.2))
        story.event(self, "riversight")

    @property
    def tone(self):
        return TONES.get(self.room) or self.outdoors_tone

    def status(self):
        where = {SAVORY: "In Savory.", GREEN: "In Green to Go.", GALWAYS: "In Galway's."}.get(self.room, "")
        return f"{where} {super().status()}".strip()

    # ----------------------------------------------------------------- not a corner

    def corner(self, dt):
        pass

    def police_car(self, dt):
        pass

    def drive_bys(self, dt):
        if self.room == "street" or self.drive_by is not None:
            super().drive_bys(dt)

    def shots(self, x, n, loud):
        super().shots(x, n, loud if self.room == "street" else loud * 0.3)

    def police(self, dt):
        if self.room == "street":
            super().police(dt)
        elif self.wanted:
            self.lost += dt
            if self.lost >= 5.0:
                self.give_up()

    # ----------------------------------------------------------------- rooms

    def move_to(self, room, x):
        self.engine.door(**self.heard(self.x, 0.0, 0.7))
        self.let_go()
        self.coming = []
        self.left_the_room()
        if room != "street":
            if self.room == "street":
                self.outdoors = self.roads, self.people
            self.roads, self.people = [], []
        elif self.outdoors:
            self.roads, self.people = self.outdoors
            for r in self.roads:
                r.passing = []
        self.flat = False
        self.room, self.level = room, self.levels[room]
        self.x = x
        self.near = self.level.place_at(x, 0.0)
        self.settle()
        story.event(self, "room", room=room)

    def use_leave(self):
        room = self.room
        if room == GALWAYS:
            self.spotted_in = None
        self.move_to("street", DOORS[room])
        self.app.say("Back outside.")

    def thrown_out(self, why):
        self.clear_menus()
        self.held.clear()
        self.spotted_in = None
        if self.room != "street":
            self.move_to("street", DOORS.get(self.room, self.x))
        self.app.say(why, interrupt=False)

    def world(self, dt):
        super().world(dt)
        if self.done or self.fighting:
            return
        self.cook(dt)
        self.pub(dt)
        self.play_music()

    # ----------------------------------------------------------------- music

    def music_wanted(self):
        if self.room == SAVORY:
            return "songs" if self.playlist and self.app.song_file else "savory_beat"
        if self.room == GALWAYS:
            return "galways"
        if self.room == "street" and abs(self.x - DOORS[GALWAYS]) < 30:
            return "galways_out"
        return None

    def play_music(self):
        want = self.music_wanted()
        if self.music and self.music[1] != want:
            if self.music[0] is not None:
                self.engine.stop(self.music[0])
            self.music = None
            self.song = None
        if not want or not self.app.made:
            return
        if want == "songs":
            self.dj_songs()
            self.quiet_for_the_decks(want)
            return
        if self.music is None:
            name = "defacto_out" if want == "galways_out" else "defacto"
            sound = self.app.made(name, self.rng.randrange(1 << 32))
            heard = self.music_loudness(want)
            self.music = (self.engine.play_made(sound, heard["gain"], heard["pos"], looping=True), want)
        elif want == "galways_out":
            heard = self.music_loudness(want)
            self.engine.move_sound(self.music[0], heard["gain"], heard["pos"])
        else:
            self.quiet_for_the_decks(want)

    def quiet_for_the_decks(self, want):
        """While you're on the decks, Savory's own music is off."""
        from . import dj

        if self.music and self.music[0] is not None and want in ("songs", "savory_beat"):
            self.engine.sound_gain(self.music[0], 0.0 if dj.playing(self.app) else self.music_loudness(want)["gain"])

    def music_loudness(self, want):
        late = self.when() == "night"
        if want == "galways_out":
            return self.heard(DOORS[GALWAYS], 0.0, MUSIC_OUT * (1.0 if late else 0.5))
        if want == "galways":
            return dict(gain=MUSIC_IN[GALWAYS] * (1.0 if late else 0.5), pos=None)
        return dict(gain=MUSIC_IN[SAVORY] * (1.4 if late else 1.0), pos=None)

    def dj_songs(self):
        """Savory's DJ plays your music, if you've put any in (defacto.SONGS)."""
        if self.song is None:
            path = self.playlist[self.song_next % len(self.playlist)]
            self.song_next += 1
            self.song = {"made": self.reader.slow(self.app.song_file, str(path)), "until": None, "path": path}
            return
        song = self.song
        if song["until"] is None:
            if not song["made"].done():
                return
            try:
                sound = song["made"].result()
            except Exception as e:
                print(f"could not play {song['path']}: {e}")
                self.playlist.remove(song["path"])
                self.song = None
                return
            self.music = (self.engine.play_made(sound, self.music_loudness("songs")["gain"], None, looping=False), "songs")
            song["until"] = self.now + sound.seconds
        elif self.now >= song["until"]:
            if self.music:
                self.engine.stop(self.music[0])
            self.music = None
            self.song = None

    def leave(self, app):
        if self.music and self.music[0] is not None:
            self.engine.stop(self.music[0])
        self.music = None
        super().leave(app)

    def back_down(self, news):
        if self.music and self.music[0] is not None:
            self.engine.stop(self.music[0])
        self.music = None
        super().back_down(news)

    # ----------------------------------------------------------------- the street

    def use_bench(self):
        self.held.clear()
        if self.when() == "night":
            self.app.say("You sit on the bench. Somebody comes and sits right next to you, says the moon owes him money, and leaves.")
        else:
            self.app.say("You sit on the bench. People going by, a car with its windows down, the river at the end.")

    def use_river(self):
        self.engine.fx("fence", **self.heard(self.x, 0.0, 0.3))
        if not self.river_heard:
            self.river_heard = True
            self.day.score += 25
            self.app.say(RIVER + " 25 points.")
        else:
            self.app.say(RIVER)

    def use_patio(self):
        self.held.clear()
        line = pick(self.rng, PATIO)
        late = " Across the road at Galway's somebody's getting thrown out." if self.when() == "night" else ""
        self.app.say(f"Savory's patio. Candles, the river smell. {line}{late}")

    # ----------------------------------------------------------------- Savory

    def use_savory(self):
        self.held.clear()
        self.seated = False
        self.move_to(SAVORY, 1.0)
        late = self.day.clock() % (24 * 60) >= LATE
        self.app.say("Savory. Low lights, low music, chopsticks and glasses. The host stand is right in front of you." + (" It's the lounge now, the DJ's turned up." if late else ""))

    def use_host(self):
        self.held.clear()
        late = self.day.clock() % (24 * 60) >= LATE
        if late:
            self.talk("host", pick(self.rng, HOST_LATE), 4.0, 0.0, 0.7)
            return
        self.talk("host", pick(self.rng, HOST_SAYS), 4.0, 0.0, 0.7)

        def seat():
            self.seated = True
            self.talk("host", SEATED, 4.0, 0.0, 0.7)
            return "She walks you to a table. It's on your right."

        self.choose("The host.", ("A table for one", seat), ("Just looking", lambda: "You're just looking. She smiles like she means it."))

    def use_table(self):
        self.held.clear()
        day = self.day
        if self.day.clock() % (24 * 60) >= LATE:
            self.app.say("The kitchen's closed. People are sitting on the tables now.")
            return
        if not self.seated:
            self.app.say("The host has to seat you first. She's watching.")
            return

        def order(food, price):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                self.engine.munch(**self.heard(self.x, 0.0, 0.6))
                high = self.app.high > 0.3
                points = price // 2 + (120 if high else 0)
                day.score += points
                self.app.sober_up(0.3)
                story.event(self, "savory_food", food=food)
                said = MANGO if food.startswith("Mango") else f"{food}. It's the best thing you've eaten this year."
                return f"{said} {points} points." + (" Being this high, it's a religious experience." if high else "")

            return fn

        self.choose(f"Your table. The menu, read to you by the waiter. {day.cash} points.",
                    *[(f"{food}, {price} points", order(food, price)) for food, price in FOOD],
                    ("Just the water", lambda: "Water with cucumber in it. Fancy."))

    def use_bar(self):
        self.held.clear()
        day = self.day
        self.talk("host", pick(self.rng, BAR_SAYS), 9.0, 0.0, 0.6, name="The bartender")

        def drink(what, price):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                day.score += price // 3
                return f"{what}. Cold, sweet, and in a glass that weighs a pound. {price // 3} points."

            return fn

        self.choose(f"Savory's bar. {day.cash} points.",
                    *[(f"{what}, {price} points", drink(what, price)) for what, price in DRINKS],
                    ("Ask for a real drink", lambda: self.talk("host", pick(self.rng, REAL_DRINK), 9.0, 0.0, 0.6, name="The bartender")),
                    ("Step away", lambda: "You step away."))

    def use_dj(self):
        self.held.clear()
        day = self.day
        self.talk("dj", pick(self.rng, DJ_SAYS), 19.0, 0.0, 0.7)

        def tip():
            if day.cash < 50:
                return f"You've got {day.cash}."
            day.cash -= 50
            self.dj_tipped = True
            self.talk("dj", "Ayy. Appreciate you. For real.", 19.0, 0.0, 0.7)
            return "You put 50 points in his jar."

        def decks():
            if not (self.dj_tipped or rep.has(self, 2)):
                self.talk("dj", "Ha. Nah. Maybe if I knew you.", 19.0, 0.0, 0.7)
                return None
            from . import dj

            self.on_decks = True
            self.close_menus()
            self.talk("dj", DJ_DECKS, 19.0, 0.0, 0.8, keep=True)

            def done(points, good, cuts, kinds, words):
                day.score += points
                if cuts and good / cuts >= 0.6:
                    rep.gain(self, 6)
                self.talk("dj", pick(self.rng, DJ_AFTER), 19.0, 0.0, 0.8)
                story.event(self, "decks")
                self.app.say(f"{words} {good} of {cuts} cuts on the beat. {points} points.", interrupt=False)

            def hot(line):
                self.talk(self.rng.choice(arcade_crowd.stranger_voices()), line, 15.0, 0.0, 0.8, name="Somebody")

            self.app.push(dj.DjSet(self, 19.0, done, hot), sound=False)
            return None

        self.choose(
            "The DJ booth. Two turntables and a mixer, and him.",
            ("Request a song", lambda: self.talk("dj", pick(self.rng, DJ_REQUEST), 19.0, 0.0, 0.7)),
            ("Ask how he cuts like that", lambda: self.talk("dj", self.fresh(DJ_HOW), 19.0, 0.0, 0.7)),
            *([] if self.dj_tipped else [("Tip him 50 points", tip)]),
            *([] if self.on_decks else [("Ask to get on the decks", decks)]),
            ("Step away", lambda: "You step away."),
        )

    def use_washroom(self):
        self.held.clear()
        day = self.day

        def tip():
            if day.cash < 20:
                return "You pat your pockets. He nods anyway."
            day.cash -= 20
            day.score += 30
            return "You tip the towel man. He tells you you're doing great. 30 points."

        self.choose(WASHROOM, ("Tip him 20 points", tip), ("Wash your hands", lambda: "The soap smells like a spa you'll never go to."))

    # ----------------------------------------------------------------- Green to Go

    def use_greentogo(self):
        self.held.clear()
        self.move_to(GREEN, 1.0)
        self.app.say("Green to Go. A fan in the window, something sweet in the air, glass cases all round. The counter's ahead.")

    def fake(self):
        return bool(getattr(self.strip, "fake_id", False))

    def use_budtender(self):
        self.held.clear()
        self.engine.vape_release()
        if GREEN not in self.carded:
            self.talk("budtender", pick(self.rng, BUDTENDER_CARD), 5.0, 0.0, 0.7)

            def show():
                if self.rng.random() < FAKE_GETS_YOU_IN[GREEN]:
                    self.carded.add(GREEN)
                    self.talk("budtender", pick(self.rng, BUDTENDER_YES), 5.0, 0.0, 0.7)
                    return "He hands it back. You're in."
                self.talk("budtender", pick(self.rng, BUDTENDER_NO), 5.0, 0.0, 0.7)
                return "He hands it back slowly."

            def mom():
                self.talk("budtender", pick(self.rng, BUDTENDER_NO), 5.0, 0.0, 0.7)
                return "Nobody's mom is buying anything today."

            self.choose("The budtender wants ID.", *([("Show the fake ID", show)] if self.fake() else []),
                        ("Say it's for your mom", mom), ("Leave it", lambda: "You leave it."))
            return
        self.counter()

    def counter(self):
        day, life = self.day, self.life
        self.talk("budtender", pick(self.rng, BUDTENDER_SAYS), 5.0, 0.0, 0.6)

        def cart(v):
            price = vapes.VAPES[v]["price"]

            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                strip_places.get(day, life, v)
                story.event(self, "greentogo", what=v)
                return f"{vapes.VAPES[v]['about'].split('.')[0]}. In a little bag with a leaf on it."

            return fn

        def gummies():
            if day.cash < GUMMIES:
                return f"It's {GUMMIES} points, and you have {day.cash}."
            day.cash -= GUMMIES
            app = self.app
            app.rising = min(MOST - app.high, app.rising + 0.6)
            day.score += 40
            story.event(self, "greentogo", what="gummies")
            return "You eat one. Nothing. Nothing. You'll feel it later, he says, and he's right. 40 points."

        self.choose(
            f"Green to Go's counter. {day.cash} points.",
            *[(f"{vapes.VAPES[v]['about'].split('.')[0]}, {vapes.VAPES[v]['price']} points", cart(v)) for v in strip_places.CARTS],
            (f"Delta-8 gummies, {GUMMIES} points", gummies),
            ("Step away", lambda: "You step away."),
        )

    def use_case(self):
        self.engine.tap("glass", 0.4, **self.heard(self.x, 0.0, 0.6))
        self.talk("budtender", pick(self.rng, CASE), 5.0, 0.0, 0.7)

    # ----------------------------------------------------------------- Galway's

    def use_galways(self):
        self.held.clear()
        self.engine.vape_release()
        day = self.day
        if GALWAYS in self.carded:
            self.go_in_pub(False)
            return
        cover = COVER["late" if self.day.clock() % (24 * 60) >= 21 * 60 else "early"]
        self.talk("bouncer", pick(self.rng, BOUNCER_CARD), DOORS[GALWAYS] + 1.0, 0.0, 0.8, name="Galway's bouncer")

        def show():
            if self.rng.random() >= FAKE_GETS_YOU_IN[GALWAYS]:
                self.talk("bouncer", pick(self.rng, BOUNCER_FAKE_FAILS), DOORS[GALWAYS] + 1.0, 0.0, 0.8, name="Galway's bouncer")
                if getattr(self.strip, "fake_id", False) and self.rng.random() < 0.5:
                    self.strip.fake_id = False
                    return "He keeps your fake ID."
                return "He hands it back without looking at you."
            if day.cash < cover:
                return f"The cover's {cover} points, and you have {day.cash}."
            day.cash -= cover
            self.carded.add(GALWAYS)
            self.talk("bouncer", pick(self.rng, BOUNCER_IN), DOORS[GALWAYS] + 1.0, 0.0, 0.7, name="Galway's bouncer")
            self.soon(1.5, lambda: self.go_in_pub(False))
            return f"He looks at it a long time. In. That's {cover} points."

        def beg():
            self.talk("bouncer", pick(self.rng, BOUNCER_NO), DOORS[GALWAYS] + 1.0, 0.0, 0.8, name="Galway's bouncer")
            return "There's a side door down there, somebody in line says. The cook's soft."

        self.choose(f"Galway's door. The cover is {cover} points, and twenty one and up.",
                    *([("Show the fake ID", show)] if self.fake() else []),
                    ("Ask nicely", beg), ("Walk away", lambda: "You walk away."))

    def go_in_pub(self, round_the_back):
        self.came_round = round_the_back
        self.move_to(GALWAYS, 29.0 if round_the_back else 1.0)
        self.spotted_in = self.rng.uniform(*SPOTTED) * (0.7 if round_the_back else 1.0)
        late = self.day.clock() % (24 * 60) >= LATE
        how = "Through the kitchen, past the fryer, and you're in." if round_the_back else "Galway's."
        self.app.say(f"{how} Wood and brass and people shouting over each other. The bar's on the left." + (" The DJ's on and the floor's full." if late else ""))
        story.event(self, "galways", back=round_the_back)

    def cook(self, dt):
        self.cook_in -= dt
        if self.cook_in > 0:
            return
        self.cook_out = not self.cook_out
        self.cook_in = self.rng.uniform(*(COOK_OUT if self.cook_out else COOK_IN))
        if self.room == "street" and abs(self.x - KITCHEN_DOOR) < 20:
            if self.cook_out:
                self.engine.door(**self.heard(KITCHEN_DOOR, 0.0, 0.5))
                self.soon(1.0, lambda: self.engine.fx("lighter", **self.heard(KITCHEN_DOOR, 0.0, 0.5)))
                self.app.say("The kitchen door bangs open. Somebody steps out and lights up.", interrupt=False)
            else:
                self.engine.door(**self.heard(KITCHEN_DOOR, 0.0, 0.5))
                self.app.say("The kitchen door bangs shut.", interrupt=False)

    def use_kitchen_door(self):
        self.held.clear()
        if not self.cook_out:
            self.app.say("It's shut. Pots banging in there, and the fryer.")
            return
        day = self.day
        self.talk("cook", pick(self.rng, COOK_SAYS), KITCHEN_DOOR, 0.0, 0.7)

        def pay():
            if day.cash < 50:
                return f"You've got {day.cash} points."
            day.cash -= 50
            return let_in()

        def hit():
            vape = self.current()
            if vape is None or not day.works(vape):
                return "You've got nothing that works."
            day.left[vape] = max(0.0, day.left[vape] - 10.0)
            return let_in()

        def let_in():
            self.talk("cook", COOK_LETS_YOU, KITCHEN_DOOR, 0.0, 0.7)
            self.soon(2.0, lambda: self.go_in_pub(True))
            return "He holds the door."

        self.choose("The cook, on his smoke break.", ("Give him 50 points to let you in", pay),
                    ("Give him a hit of your vape", hit), ("Leave him to it", lambda: "You leave him to it."))

    def pub(self, dt):
        if self.room != GALWAYS:
            return
        if self.spotted_in is not None:
            self.spotted_in -= dt
            if self.spotted_in <= 0:
                self.talk("bartender", pick(self.rng, CLOCKED), self.x + 2.0, 0.0, 0.9)
                self.soon(1.5, lambda: self.thrown_out("They walk you out the front by your hood."))
                self.spotted_in = None
                return
        if self.day.clock() % (24 * 60) >= LATE and self.app.stack[-1] is self:
            self.drunk_in -= dt
            if self.drunk_in <= 0:
                self.drunk_in = self.rng.uniform(60.0, 120.0)
                self.drunk_comes()

    def drunk_comes(self):
        x = self.x + 1.2
        self.talk("robber", pick(self.rng, DRUNK), x, 0.0, 0.9, name="A drunk guy")

        def swing():
            self.app.stack.pop()
            from .fight import Fight

            self.app.push(Fight(self, Drunk(self)), sound=False)

        self.choose("A drunk guy's in your face.", ("Swing on him", swing),
                    ("Walk away", lambda: "You walk away. He tells your back all about it."))

    def use_pub_bar(self):
        self.held.clear()
        day = self.day
        self.talk("bartender", pick(self.rng, BARTENDER), 6.0, 0.0, 0.7)

        def coke():
            if day.cash < 30:
                return f"You've got {day.cash} points."
            day.cash -= 30
            day.score += 15
            return "A Coke with a lime in it. He doesn't even ask. 15 points."

        def crisps():
            if day.cash < 30:
                return f"You've got {day.cash} points."
            day.cash -= 30
            self.engine.munch(**self.heard(self.x, 0.0, 0.6))
            day.score += 20
            return "Crisps. Salt and vinegar. Your mouth hurts and it's great. 20 points."

        def pint():
            if self.spotted_in is not None:
                self.spotted_in = max(0.0, self.spotted_in - 30.0)
            return "He laughs right in your face and puts a Coke down. He's watching you now."

        self.choose(f"The bar. {day.cash} points.", ("A Coke, 30 points", coke), ("Crisps, 30 points", crisps),
                    ("Ask for a pint", pint), ("Step away", lambda: "You step away."))

    def use_darts(self):
        self.held.clear()
        day = self.day

        def play():
            if day.score < 50:
                return f"That's 50 on you, and you have {day.score} on you."
            self.engine.tap("wood", 0.5, **self.heard(self.x + 2.0, 1.5, 0.6))
            win = self.rng.random() < 0.45
            day.score += 50 if win else -50
            line = pick(self.rng, DARTS_WIN if win else DARTS_LOSE)
            self.soon(1.0, lambda: self.talk("regular", line, 15.0, 0.0, 0.7))
            return "You throw by ear, at the sound of his darts landing. " + ("You win 50 points." if win else "You lose 50 points.")

        self.choose("The dartboard. A guy says 50 says you can't.", ("Play him for 50 points", play), ("Step away", lambda: "You step away."))

    def use_regular(self):
        self.talk("regular", self.fresh(REGULAR), 15.0, 0.0, 0.7)

    def use_pub_floor(self):
        self.held.clear()
        self.engine.step("wood", "boots", 0.5, **self.heard(self.x, 0.0, 0.6))
        late = self.day.clock() % (24 * 60) >= LATE
        if not late:
            self.app.say("Nobody's dancing yet. The DJ's not on till ten.")
            return
        if self.danced_here:
            self.app.say("You dance. Somebody spills on you.")
            return
        self.danced_here = True
        self.day.score += 120
        self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, DANCED), self.x + 2.0, 0.0, 0.8, name="Somebody")
        self.app.say("You get in the middle of a pub full of grown people and they lose it. 120 points.")

    def use_pub_kitchen(self):
        self.spotted_in = None
        self.move_to("street", KITCHEN_DOOR)
        self.app.say("Out through the kitchen, past the fryer. The side door.")

    def breathed_out(self):
        hit = self.pulled >= 0.3
        super().breathed_out()
        if hit and self.room == GALWAYS:
            self.talk("bartender", PUB_VAPING, self.x + 2.0, 0.0, 0.9)
            self.soon(1.2, lambda: self.thrown_out("Thrown out of Galway's, for vaping."))
        elif hit and self.room == SAVORY:
            self.talk("host", "Sir. Sir. Not inside. Please.", self.x + 1.5, 0.0, 0.7)
