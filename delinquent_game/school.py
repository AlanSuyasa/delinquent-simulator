"""The school, on a bell schedule. You walk to everything: class, the bathroom, your friend,
and the TVI's office.

You can't see the number on your own Geek Bar, so you find your friend Devin (J tracks him) and
press Enter on him, and he reads it to you. The TVI's office is where everything comes from.
"""

import random

from medbox_engine.menu import Action, Menu

from . import band, buffers, closet, fightclub, events, friends, gym, music_room, pa, paige, play, rep, sounder, story, talk, world
from .club import Club
from .crowd import Crowd
from .day import STRIKES, Day, clock
from .fight import Bully, Fight
from .flutes import Flutes
from .house import morning
from .math_class import Math
from .phone import ALENA, CONTACTS, Contact, FaceToFace
from .play import snap
from .life import JAR, Life
from .scene import TALKING, Live, Scene
from .science import SEAT, Reader, Science, pick
from .stalls import Stalls
from .street import Street
from .subtitles import said_by

FRIEND, CUSTOMER = 0, 4  # which of the engine's kids
PRINCIPAL, TVI, LUNCH_LADY = "principal", "tvi", "lunch"  # and its grown-ups
ROOMS = ("school", "bathroom", "office", "cafeteria", "club", "music", "band", "gym", "bleachers", "principal", "locker")
WATCHED = ("school", "bathroom", "cafeteria", "band", "gym")  # where people lose it when you hit it
LESSONS = {"science": Science, "math": Math}
REACH = 1.3  # metres at which you can talk to someone
SIGHT = 7.0  # how far the principal sees
EARSHOT = 12.0
PAPER = 25.0  # seconds the embosser runs
PRICE = {"geekbar": 200, "yart": 250}  # points: they're the money (2026-12-28)
PAPRIKA = 400
NEWS_AT = 14.0  # seconds into the day before the morning news

# Where your friend can be between classes: (room, x, height)
HANGOUTS = [
    ("school", 14.0, 0.0), ("school", 38.0, 0.0), ("school", 60.0, 0.0), ("school", 71.0, 0.0),
    ("school", 27.0, 3.5), ("school", 49.0, 3.5), ("school", 59.0, 3.5),
    ("bathroom", 5.0, 0.0), ("bathroom", 6.0, 0.0), ("bathroom", 7.0, 0.0),
    ("gym", 21.0, 0.0), ("band", 10.0, 0.0),
]
LUNCH_HANGOUTS = [("cafeteria", 12.0, 0.0), ("cafeteria", 19.0, 0.0), ("bathroom", 6.0, 0.0), ("school", 38.0, 0.0)]
BULLIES = [("bathroom", 7.5, 0.0), ("cafeteria", 17.0, 0.0), ("school", 36.0, 0.0)]
CUSTOMERS = [(8.0, 0.0), (24.0, 0.0), (42.0, 0.0), (52.0, 0.0), (69.0, 0.0), (25.0, 3.5), (46.0, 3.5), (58.0, 3.5)]
BEATS = [(3.0, 44.0, 0.0), (51.0, 79.0, 0.0), (24.0, 60.0, 3.5)]  # where the principal walks
AWAY = "away"  # the room he's in when he's looking where you told him to
LUNCH_BEAT = (2.0, 22.0, 0.0)  # in the cafeteria
DESK_BEAT = (2.0, 9.0, 0.0)  # in his own office, behind his desk
AT_HIS_DESK = 0.2  # how often a period finds him there
TYLER = next(c for c in CONTACTS if c.cid == "tyler")
EATING = 9.0  # seconds a tray of food takes

KEYS = [
    "You're on a bell schedule. O says the time left and where to be",
    "M says your points: what's on you and what's saved at home. Points are the money, and you spend them",
    "Left and Right walk. Hold Shift to run, or Control to sneak",
    "Your friend Devin is somewhere about. J tracks a person and W says where they are. Press Enter on him and he tells you what percent your Geek Bar is on",
    "T tracks something, a door or a spot, in any room. W says where it is from you, and it pings once if it's in the room. Both menus end with Stop tracking",
    "Enter opens a door, talks to someone, or uses what you're at",
    "The office at the far right end is your TVI's. Start the embosser, deal at her desk, then look in volume 23",
    "Someone knocking on a locker is waiting for the package you're carrying",
    "Hard shoes are the principal. Don't let them come towards you while you're pulling, or when you should be in class",
    "The bathroom has a window. It goes to the strip: your friends, and Chick-fil-A. Bells keep ringing without you",
    "The music room is near the front doors. Dr. McMillan lets you skip in there, and there's a piano. Don't vape in his room",
    "Play that piano for long enough and a flute player hears it. Keep playing and more of them come, up to twelve, and when you stop, they're after you. More flutes, more points for getting away. Run: they can't climb, cross the hole, or go into the boys' bathroom, and they won't go behind the bleachers. A big cloud slows them down",
    "When the flutes are after you, X tells them you have a girlfriend. If you don't, they can tell, and they're faster",
    "Paige plays second chair flute. She's about between classes and at lunch. Talk to her every day, say the right things, get her number, and when she likes you enough, ask her out. Alena can tell you how it's going",
    "The band hall is next to the music room, and there's a back door between them. There's a drum, a tuba, and a podium: whoever's on it is in charge",
    "In the gym, sneak past Coach if you should be in class. He'll believe one inhaler a day",
    "Behind the bleachers, nobody can see you. Nobody knows what goes on back there, and it's different every day",
    "The office also has a computer she needs help with, a braille typewriter, a closet of old machines, a phone that rings, and your IEP, which you can add one thing to a day",
    "Your friend Alena is only here for second period, at your TVI's office, and lunch. She's at college the rest of the day. You'll hear her brother's car",
    "The Geek Bar makes you faster. Too much of it makes you sick, and your mouth waters first",
    "In the bathroom, hard shoes outside mean you have about two seconds",
    "Your cane finds people's ankles sometimes. They'll want to help. You can outrun them",
    "X fights whoever has it coming: a kid who won't stop helping you, the fiend, the kid who wants to fight you. Fight club is in the gym locker room, at the far end of the gym: X steps in the circle",
    "There might be a fiend in the bathroom. Enter talks to them",
    "Past the sinks are three stalls. Enter locks you in an empty one, where the principal can't see you. You can hear who's vaping in the others",
    "At lunch, somebody in the stalls wants to go lung for lung. Enter at their door, and bet something",
    "Hit it where people can see you and they'll lose their minds. That's points, but it's loud",
    "B passes your vape to whoever is in the next stall, and N asks for a hit of theirs. Share first, and they'll never say no",
    "At lunch, get a tray in the cafeteria line and sit at a table to eat it. Don't run with a tray",
    "Somebody at lunch wants to fight. Press Enter on them if you do too. You never have to",
    "In a fight you both move. Left and Right walk, Control hits with the cane or your fists, W changes which, and holding Space guards. A stomp is a punch coming: step out of reach, guard it, or hit them first. Three hits in a row is a combo",
    "Last period is braille club, upstairs. It's the whole operation, and everybody's in on it. Enter at the table settles what's going where. There's also a map, brownies, a lookout, and Devin, who's counting",
    "After the last bell, go out of the front doors and walk home. Nothing counts until you're in your house",
    "A little of the yart makes your hits worth more. A lot makes everything swim. Food brings you back down",
    "Hold Backspace to pull, let go to breathe out. V changes vape, Shift V goes back, Control V for your vapes and their juice. Hold Control to hold a cough in",
    "C sweeps the cane. When it catches on the other side of a hole, Space hooks over",
    "Up and Down climb a ladder when you're at one",
    "P is your phone: text people, or FaceTime them. In class too, if you're brave",
    "Tyler, in your phone, is the principal. Tell him where the vapes are, and he runs off to look. He only falls for each place once a day",
    "L says what's around you. R repeats what was last said to you. F folds the cane",
    "Y tells the time. At the piano, or anywhere you type, it's Control Y",
    "I has all your stuff: Enter on something holds it, or says what it's for",
    "U stops everything, halfway through a word if it has to, and lets you read the last 50 things anybody said. U again carries on. At the piano, or anywhere you type, it's Control U",
    buffers.HELP,
    "F3 turns text mode on or off: what your screen reader says, and what people say to you, as subtitles. F5 turns speech on or off",
    "Escape pauses, and stops the clock",
]


class Principal:
    """Hard shoes, up and down one stretch of hallway."""

    def __init__(self, beat, x, room="school", sight=SIGHT):
        self.beat = beat
        self.room = self.home = room  # home is where he goes back to
        self.left, self.right, self.height = beat
        self.x = x
        self.way = 1 if x < (self.left + self.right) / 2 else -1
        self.wait = 0.0
        self.calm = 0.0  # seconds until he'll bother with you again
        self.sight = sight

    def walk(self, dt):
        """Returns whether his foot came down."""
        self.calm = max(0.0, self.calm - dt)
        self.wait -= dt
        if self.wait > 0:
            return False
        end = self.right if self.way > 0 else self.left
        if (end - self.x) * self.way < 0.4:
            self.way = -self.way
            self.wait = 1.6
            return False
        self.x = snap(self.x + self.way * 1.0)  # two points of the grid, at his old speed
        self.wait = 0.75
        return True

    def near(self, x, height, far):
        return height == self.height and abs(x - self.x) <= far

    def sees(self, x, height):
        return self.near(x, height, self.sight) and (x - self.x) * self.way >= -0.5

    def turn_to(self, x):
        self.way = 1 if x > self.x else -1

    def hear(self, room, x, height):
        """Something loud happened there."""
        if room == self.room and self.near(x, height, EARSHOT):
            self.turn_to(x)


class Chat(FaceToFace):
    """Talking to a classmate where they stand, upstairs or down."""

    def __init__(self, scene, x, height, met, contact, again=None):
        super().__init__(scene, x, met, contact)
        self.height = height
        self.again = again  # who they are to you after you've asked their name

    def ask(self, topic):
        super().ask(topic)
        if self.again and topic[0] == "What's your name?":
            self.retopic(self.again())

    def place(self):
        return self.x, self.height

    def leave(self, app):
        self.scene.talking_to = None


class School(Scene):
    keys = KEYS

    def __init__(self, rng=random, reader=Reader, life=None, first="", asleep=0.0):
        self.levels = {name: world.load(name) for name in ROOMS}
        self.life = life or Life()
        super().__init__(self.levels["school"], Day(rng, self.life), rng, reader)
        self.resumed = self.life.paused  # a day saved in the middle: where you were (save_and_stop)
        if self.resumed:
            self.life.paused = None
            self.life.save()
        else:
            self.life.points += self.life.pocket()  # lunch money: it spends like the rest
        self.day.t = asleep  # how much of the morning you slept through
        self.first = first
        self.day.event = events.today(self.life)
        if self.resumed:
            self.day.keep_on(self.resumed.get("day", {}))
        self.gone_before = set(self.day.gone)  # so the news knows which vape he took today
        self.puked = False
        self.headlines = events.news(self.life, self.day.event, rng)
        self.news_in = NEWS_AT if self.life.song or self.headlines else None  # seconds until the morning news
        if self.resumed and (self.day.now or self.day.t >= NEWS_AT):
            self.news_in = None  # you heard it before you saved
        self.drill = None  # seconds into lunch the fire alarm goes, on a fire drill day
        if self.day.event == "fire_drill":
            self.drill = rng.uniform(25.0, 60.0)
        self.elsewhere = 0.0  # seconds more the principal is out front, or at the pep rally
        self.cheer = 0.0  # seconds until the pep rally cheers again
        self.mates = []  # classmates hanging about: [classmate, room, x, height, seconds till they say something]
        self.talking_to = None
        self.alarm = None  # [began, ends] on the app's clock, while the fire alarm sounds
        self.on_air = 0.0
        self.playing_sounder = False
        self.sent_away = False  # whether today's thing took the principal, not a goose
        self.room = "school"
        self.lesson = None  # the Science you're sitting in
        self.friend = None  # (room, x, height)
        self.asked = False
        self.pinging = None  # (sound id, pitch, x, height, your x, your height)
        self.pings = {}
        self.customer = None  # (x, height)
        self.knock = 0.0
        self.crowd = Crowd(self)
        self.principal = None
        self.bully = None  # (room, x, height)
        self.heckle = 4.0
        self.fiend = None  # [x, seconds until they ask again], in the bathroom
        self.tray = None  # what's on your lunch tray
        self.sitting = False
        self.eating = 0.0  # seconds of food left
        self.bite = 0.0
        self.served = False
        self.strides = 0  # run with a tray
        self.check_in = 0.0  # seconds until he looks into the bathroom
        self.inside = 0.0  # how long he'll be in there
        self.paper = None  # the embosser's noise, being made
        self.embossing = 0.0  # seconds of it left
        self.emboss_id = None
        self.dealing = None  # the menu at her desk
        # Today, in the TVI's office: what's wrong with her computer, and what you've had points for.
        self.tickets = None
        self.felt = self.raced = self.caned = False
        self.caller = None  # who's ringing her phone, once you've been in there
        self.called = False
        self.ringing = 6.0  # seconds until it rings again
        self.rings = 0  # how many times it's rung for this caller
        self.iep = ""  # what you've added to it today
        self.alena = None  # (room, x, height), when Alena is here
        self.heard_shoes = False  # whether Jayden's said anything about the principal this period
        self.saw_paige = False  # or about Paige
        # And in Dr. McMillan's room.
        self.combo = None  # his band, being made
        self.combo_id = None
        self.rest = 0.0  # seconds until they start again
        self.choruses_played = self.best_lick = 0
        self.lying = None  # seconds you've been on the couch
        self.pa = pa.Office(self)  # his office: the vending machine, the PA, him at the door
        self.club = Club(self)
        self.stalls = Stalls(self)
        self.flutes = Flutes(self)
        # In the band hall and the gym, today.
        self.drummed = 0
        self.fogged = False  # whether you've done it through the tuba
        self.band_styles = set()  # ways you've conducted
        self.best_shots = 0
        self.wheezed = self.excused = False  # whether Coach has seen your inhaler, and this very cloud
        self.badminton = False  # whether you've found the principal at it
        self.saw = self.told_on = False  # what goes on behind the bleachers
        self.secret = self.life.day - 1  # and which it is
        self.seen_by = 0  # how many times somebody lost it over this hit
        self.wave = 0.0  # seconds until more of them do

    # ----------------------------------------------------------------- the scene

    def enter(self, app):
        self.begin(app)
        app.start_babble()
        self.settle()
        if self.resumed:
            self.back_where_you_were(app)
            return
        self.new_period()
        empty = "" if self.current() or not story.ring_yet(self.life) else "You don't have any vapes. Your TVI's office is open before school. "
        app.say(f"{self.first}You're at school, by the front doors. {empty}{self.day.status()} F1 for the keys.")
        story.begin_day(self)

    # ----------------------------------------------------------------- saved in the middle of the day

    def save_and_stop(self, app):
        """Save today where you are, then the main menu. Out the window, you're saved by the window;
        in class, you're back in class (it starts over)."""
        self.life.paused = {"day": self.day.kept(), "room": self.room, "x": self.x, "height": self.height,
                            "class": bool(self.lesson) or any(isinstance(s, Science) for s in app.stack)}
        self.life.save()
        while app.stack and app.stack[-1] is not self:
            app.pop(sound=False)
        self.done = True
        app.sober_up()
        app.pop()

    def back_where_you_were(self, app):
        """Continue, after save_and_stop."""
        kept, self.resumed = self.resumed, None
        self.new_period(quiet=True)
        room = kept.get("room", "school")
        if room in self.levels and room != "school":
            self.through(room)
        self.x, self.height, self.near = kept.get("x", self.x), kept.get("height", 0.0), None
        self.settle()
        self.app.say(f"Back where you saved. {self.level.name}. {self.day.status()} F1 for the keys.")
        story.begin_day(self)
        if kept.get("class") and self.day.period.room and not self.day.why_over:
            self.go_to_class("Back in class. It's starting over. ")

    def resume(self, app):
        self.held.clear()
        if self.done:
            return
        self.settle()
        if not self.lesson:
            app.say(self.news or self.around())
            self.news = ""
            return
        lesson, self.lesson = self.lesson, None
        if lesson.rang:
            self.new_period()
        if self.day.why_over:
            self.end()
        else:
            app.say(f"{lesson.why} {self.day.status()}")

    def leave(self, app):
        self.hush()
        self.crowd.hush()
        super().leave(app)

    def hush(self):
        """Stop what goes on by itself: the ping, the band and the embosser."""
        self.stop_ping()
        self.stop_band()
        if self.emboss_id is not None:
            self.engine.stop(self.emboss_id)
        self.emboss_id = None
        self.embossing = 0.0

    def let_go_of_keys(self):
        super().let_go_of_keys()
        self.hush()
        self.crowd.hush()

    def pause(self):
        self.pause_menu(Action("Start the day again", self.again))

    def again(self, app):
        app.stack.pop()
        life = Life.load(self.life.path) if self.life.path else self.life
        app.sober_up()
        app.replace(morning(life, self.rng, self.make_reader))

    def riskier(self):
        if self.room != self.principal.room:
            return
        if self.principal.near(self.x, self.height, 15.0):
            self.risk = 3.0
        elif self.day.should_be_in_class():
            self.risk = max(self.risk, 2.0)

    @property
    def risk_here(self):
        return 0.5 if self.room in ("office", "club", "bleachers") else 1.0

    # ----------------------------------------------------------------- time

    def world(self, dt):
        """Everything that goes on whether or not you're in a menu."""
        event = self.day.tick(dt)
        if event == "warning":
            coming = self.day.next_class()
            self.engine.bell(0.5, gain=0.5)
            self.app.say(f"{clock(self.day.remaining + 0.5)} to {coming.name.lower()}.")
        elif event == "bell":
            self.engine.bell(2.0)
            if not self.day.why_over:
                self.app.tell(self.new_period() or self.bell_news())
        self.happenings(dt)
        if self.principal.room == AWAY and self.day.goose <= 0 and not self.away_today():
            if not self.sent_away:
                self.come_back()
            else:  # back from the conference, the drill or the pep rally
                p = self.principal
                p.room, p.calm, self.sent_away = p.home, 3.0, False
        self.tick(dt)
        if not self.lesson:
            self.sing()
            self.broadcast(dt)
            self.crowd.update(dt)
            self.mates_talk(dt)
            self.shoes_coming()
            self.picked_on(dt)
            if not self.fighting:
                getattr(self, "in_" + self.room)(dt)
            self.flutes.update(dt)
            story.update(self, dt)
        if self.day.why_over:
            self.end()
        elif not self.lesson:
            self.ping()

    def new_period(self, quiet=False):
        """The bell has gone: everybody moves. Returns any news about you. quiet: no bell, it's a
        day you saved being picked up again (nothing a bell does happens twice)."""
        day = self.day
        self.asked = False
        if day.period.room and not quiet:
            self.flutes.bell()
        self.friend = self.bully = None
        self.crowd.scatter()
        self.stalls.fill()
        if not quiet:
            story.bell(self)
        self.alena = None
        self.heard_shoes = self.saw_paige = False
        from . import moments

        if day.period.room == "office" or day.period.lunch:
            if moments.alena_gone(self.life):
                pass  # she's at college now: FaceTime her
            elif day.period.room == "office" and not quiet:  # she's only here for this and lunch: she sees your TVI too
                self.engine.fx("subs", **self.heard(self.x + 12.0, self.height, 0.35))
                self.app.say("That's Alena's brother's car.", interrupt=False)
            if not moments.alena_gone(self.life):
                self.alena = ("cafeteria", 22.4, 0.0) if day.period.lunch else ("office", 9.4, 0.0)
        elif day.period.room and self.room == "school" and not quiet:
            self.quip("late", 0.5, later=1.5)
        if self.iep == "snacks" and not quiet:
            day.score += 40
            self.engine.munch(**self.heard(self.x, self.height, 0.6))
            self.app.say("Snack time. It's the law. 40 points.", interrupt=False)
        if not day.period.room:
            away = [h for h in (LUNCH_HANGOUTS if day.period.lunch else HANGOUTS) if h[0] != self.room or h[2] != self.height or abs(h[1] - self.x) > 8]
            self.friend = pick(self.rng, away)
            self.crowd.gather(day.period.lunch)
        self.place_mates()
        if day.period.lunch:
            self.bully = pick(self.rng, BULLIES)
            self.served = False
        beat = pick(self.rng, [b for b in BEATS if not self.principal or b != self.principal.beat])
        # He starts from the end of it that's further from you.
        room = "school"
        if day.period.lunch and self.rng.random() < 0.6:
            beat, room = LUNCH_BEAT, "cafeteria"
        elif not day.period.lunch and self.room != pa.OFFICE and not self.pa.busy and self.rng.random() < AT_HIS_DESK:
            beat, room = DESK_BEAT, pa.OFFICE
        self.principal = Principal(beat, max(beat[:2], key=lambda x: abs(x - self.x)), room, min(11.0, SIGHT + 0.5 * (day.n - 1)) * (0.35 if self.iep == "unseen" else 1.0))
        if day.goose > 0:
            self.principal.room = AWAY
        elif self.pa.busy:
            self.principal.room = "coming"  # still on his way to the PA
        if self.room == "music":
            return self.covered()
        if self.room == "club":
            return f"{self.club.over()} {day.status()}"
        return self.sign_in() if self.room == "office" and day.period.room == "office" else ""

    def bell_news(self):
        if self.day.period.room:
            if self.day.goose > 0:
                return f"The late bell. {self.day.status()} The halls are empty."
            return f"The late bell. {self.day.status()} The halls are empty, and the principal is looking for people like you."
        return self.day.status()

    def broadcast(self, dt):
        """The morning news, with your sounder on it, once you're in a hallway to hear it."""
        if self.on_air > 0:
            before, self.on_air = self.on_air, self.on_air - dt
            self.principal.calm = max(self.principal.calm, 1.0)  # he stops to listen
            if self.playing_sounder and before > 10.0 >= self.on_air:
                sounder.perform(self, self.life.song, self.x, self.height + 1.5, 0.9, pa=True)
            elif self.on_air <= 0 and self.playing_sounder:
                self.reviews()
            return
        if self.news_in is None or self.day.period.room:
            return
        self.news_in -= dt
        if self.news_in > 0:
            return
        self.news_in = None
        song = self.life.song
        self.playing_sounder = sounder.fits(song) and bool(self.app.sounder)
        if not self.playing_sounder and not self.headlines:
            return
        self.talk(PRINCIPAL, "Good morning. This is the news.", self.x, self.height + 1.5, 0.9)
        at = 2.2
        for line in self.headlines:
            self.soon(at, lambda line=line: self.talk(PRINCIPAL, line, self.x, self.height + 1.5, 0.9))
            at += 0.6 + 0.36 * len(line.split())  # about how long he takes over it
        self.headlines = []
        self.life.news = []
        self.on_air = at - 2.2 + (13.0 if self.playing_sounder else 0.5)

    # ----------------------------------------------------------------- classmates

    def place_mates(self):
        """A few of them, somewhere between classes and at lunch. In class they're in class."""
        self.mates = []
        day = self.day
        if day.period.room or day.why_over:
            return
        spots = [s for s in (friends.LUNCH_SPOTS if day.period.lunch else friends.SPOTS)
                 if not (self.friend and self.friend[0] == s[0] and abs(self.friend[1] - s[1]) < 3.0)]
        if not spots:
            return
        # Paige is always about, with a few of the others.
        who = [paige.PAIGE] + self.rng.sample(friends.ROSTER, max(0, min(friends.OUT - 1, len(friends.ROSTER), len(spots) - 1)))
        for mate, (room, x, height) in zip(who, self.rng.sample(spots, len(who))):
            self.mates.append([mate, room, x, height, self.rng.uniform(1.0, friends.IDLE[1])])

    def mate_near(self):
        here = [m for m in self.mates if m[1] == self.room and m[3] == self.height and abs(m[2] - self.x) <= REACH]
        return min(here, key=lambda m: abs(m[2] - self.x))[0] if here else None

    def mates_talk(self, dt):
        """They say something now and then, to nobody, so you can find them."""
        if self.on_air > 0:
            return
        for m in self.mates:
            mate, room, x, height = m[:4]
            if room != self.room or height != self.height or abs(x - self.x) > friends.HEARD or mate is self.talking_to:
                continue
            if mate is paige.PAIGE and not self.saw_paige and abs(x - self.x) < 5.0 and friends.known(self.life, "paige"):
                self.saw_paige = True
                self.quip("paige_mine" if paige.dating(self.life) else "paige", 0.6)
            m[4] -= dt
            if m[4] <= 0:  # CQ: they call out to anybody
                m[4] = self.rng.uniform(*friends.IDLE)
                name = mate.name if friends.known(self.life, mate.cid) else "A girl with a flute" if mate is paige.PAIGE else "A kid"
                lines = paige.idle(self.life) if mate is paige.PAIGE else mate.idle
                self.talk(mate.voice, self.rng.choice(lines), x, height, 0.5, name=name)

    def talk_to(self, mate):
        m = next(m for m in self.mates if m[0] is mate)
        self.busy_hands()
        self.talking_to = mate

        if mate is paige.PAIGE:
            self.app.push(Chat(self, m[2], m[3], lambda: paige.talked(self.life), paige.talking(self)), sound=False)
            story.event(self, "talk", who="paige")
            return
        story.event(self, "talk", who=mate.cid)

        def met():
            friends.talked(self.life, mate.cid)

        self.app.push(Chat(self, m[2], m[3], met, friends.talking(self, mate), lambda: friends.talking(self, mate)), sound=False)

    def shoes_coming(self):
        """Jayden hears the principal close, once a period."""
        p = self.principal
        if self.heard_shoes or not p or p.room != self.room or p.height != self.height or abs(p.x - self.x) > 7.0:
            return
        self.heard_shoes = True
        self.quip("principal", 0.6)

    def mate_name(self):
        mate = self.mate_near()
        if not mate:
            return "a classmate"
        if friends.known(self.life, mate.cid):
            return mate.name
        return "a girl with a flute" if mate is paige.PAIGE else "a classmate"

    def paige_here(self):
        """Where Paige is, if she's in this room: (x, height)."""
        m = next((m for m in self.mates if m[0] is paige.PAIGE and m[1] == self.room), None)
        return (m[2], m[3]) if m else None

    # ----------------------------------------------------------------- what's different today

    def away_today(self):
        """Whether today's thing has the principal somewhere else right now."""
        day = self.day
        lunch = next((i for i, p in enumerate(day.periods) if p.lunch), len(day.periods))
        if day.event == "conference" and day.now < lunch:
            return True
        if day.event == "pep_rally" and day.period.lunch:
            return True
        return self.elsewhere > 0

    def happenings(self, dt):
        day = self.day
        self.elsewhere = max(0.0, self.elsewhere - dt)
        if self.drill is not None and day.period.lunch and day.t >= self.drill:
            self.drill = None
            self.fire_alarm()
        p = self.principal
        if p and p.room != AWAY and self.away_today():
            p.room, self.sent_away = AWAY, True
        if day.event == "pep_rally" and day.period.lunch and self.room == "school":
            self.cheer -= dt
            if self.cheer <= 0:  # through the gym doors
                self.cheer = self.rng.uniform(5.0, 12.0)
                self.app.sounds.play(f"dat/applause{self.rng.choice((1, 2, 3))}", **self.heard(33.0, 0.0, 0.12))
                if self.rng.random() < 0.5:
                    self.soon(self.rng.uniform(0.5, 2.0), lambda: self.engine.fx("whistle", **self.heard(33.0, 0.0, 0.25)))

    def fire_alarm(self):
        """The drill: three beeps and a rest, over and over, and the principal's out front counting."""
        cycles = 4
        for t in [cycle * 4.0 + k * 1.0 for cycle in range(cycles) for k in range(3)]:  # temporal three
            self.soon(t, lambda: self.engine.fx("firehorn", **self.heard(self.x, self.height + 2.0, 0.3)))
        self.alarm = [self.app.clock, self.app.clock + cycles * 4.0 - 1.5]  # and the strobes, once a second
        self.elsewhere = 60.0
        self.quip("fire_alarm", 0.8, later=2.2)
        self.app.say("The fire alarm. It's the drill. Everybody's filing out the front doors, and the principal is out there counting heads for a minute.", interrupt=False)
        story.event(self, "fire_alarm")

    def reviews(self):
        """Everybody has heard it."""
        song = self.life.song
        points, why = sounder.worth(song, self.life.last_song, self.life.has("speakers"), song.get("focus", 1.0))
        self.day.score += points
        self.life.last_song, self.life.song = song, None
        self.app.say(f"That was your sounder. {points} points. {why}".strip(), interrupt=False)
        words = talk.COUGHED if song["cough"] else talk.REVIEWS
        for k in range(2):
            self.say_kid(self.fresh(words), self.rng.randrange(1, 8), self.x + 3.0 * (2 * k - 1), 0.6)

    def end(self):
        if self.done:
            return
        self.done = True
        self.life.news = events.deeds(self, self.gone_before)  # for tomorrow morning
        from . import moments

        moments.school_over(self)  # Alena's last day
        if self.day.strikes < STRIKES:
            self.close_menus()
            self.let_go_of_keys()
            self.app.replace(Street(self.life, self.day, self.day.why_over, self.rng, self.make_reader))
            return
        self.close_menus()
        self.let_go_of_keys()
        day = self.day
        text = f"{day.why_over} You made it to day {self.life.day}, with {self.life.points} points at home. {day.summary()} None of it counts now."
        story.event(self, "expelled")
        self.life.expelled()
        self.app.push(
            Menu(
                text,
                [Action("Start over at a new school", self.again), Action("Main menu", self.quit_level, sound=None)],
                on_escape=self.quit_level,
            )
        )

    def key(self, app, key):
        if key.name == "x":
            if not key.repeat and not self.done:
                self.start_something()
        elif key.name in ("b", "n"):
            if key.repeat or self.done:
                return
            if self.person() != "fiend":
                self.stalls.share() if key.name == "b" else self.stalls.ask()
            elif key.name == "n":
                app.say("They don't have one. That's the whole problem.")
            elif self.inside > 0:
                app.say("Not now. Shoes.")
            else:
                app.say(self.feed_fiend())
        else:
            super().key(app, key)

    def start_something(self):
        """X: fight club in the gym's locker room (the user, 2026-12-28), and anywhere else whoever has
        it coming: a kid helping you, the bully, the fiend (the user, 2026-12-29: X stopped fighting)."""
        c = self.crowd
        if self.flutes.girlfriend():
            return
        if self.climbing or self.flight:
            self.app.say("Not up here.")
        elif self.room == "locker":
            fightclub.start(self)
        elif c.helper:
            who, c.helper = c.helper[0], None
            self.fight(Bully(self, who, talk.HELPER_FIGHT, talk.HELPER_LOST))
        elif self.person() == "bully":
            self.fight()
        elif self.person() == "fiend":
            self.fiend = None
            self.fight(Bully(self, talk.FIEND, talk.FIEND_FIGHT, talk.FIEND_LOST))
        else:
            self.app.say("Nobody here to fight. Fight club's in the gym locker room.")

    # ----------------------------------------------------------------- your friend

    def friend_at(self):
        """Where his ping comes from and how loud, or None if you can't hear him."""
        if not self.friend or self.asked or self.fighting or not self.friend_needed():
            return None
        room, x, height = self.friend
        if room == self.room:
            return x, height, 0.35
        if self.room == "school":  # through the door of the room he's in
            door = next(p for p in self.level.places if p.to == room)
            return door.x, door.height, 0.18
        return None

    def friend_needed(self):
        """Devin pings so you can find out what your Geek Bar's on. In the story you start with nothing,
        and don't know him: he's only about once you have one (the user, 2026-12-29)."""
        return not story.on(self.life) or self.day.owns("geekbar")

    def ping(self):
        """Devin doesn't ping any more (the user, 2026-12-29): J tracks him, W says where he is."""
        self.stop_ping()
        return
        where = self.friend_at()
        if not where or not self.app.ping:
            self.stop_ping()
            return
        x, height, loud = where
        up = height - self.height
        pitch = 1.5 if up > 1 else 0.7 if up < -1 else 1.0
        now = (pitch, x, height, self.x, self.height)
        if self.pinging and self.pinging[1:] == now:
            return
        place = self.heard(x, height, loud)
        if self.pinging and self.pinging[1] == pitch:
            sound = self.pinging[0]
            self.engine.move_sound(sound, place["gain"], place["pos"])
        else:
            self.stop_ping()
            if pitch not in self.pings:
                self.pings[pitch] = self.app.ping(pitch)
            sound = self.engine.play_made(self.pings[pitch], **place, looping=True)
        self.pinging = (sound, *now)

    def stop_ping(self):
        if self.pinging:
            self.engine.stop(self.pinging[0])
            self.pinging = None

    def ask(self):
        self.asked = True
        self.stop_ping()
        _, x, height = self.friend
        hello = ""
        if not friends.knows_devin(self.life):  # in the story you meet him here
            friends.meet_devin(self)
            hello = "Yo. You're the new kid with the cane, right? I'm Devin. I'll be your eyes on that thing. "
        n = round(self.day.left.get("geekbar", 0))
        if "geekbar" in self.day.gone:
            text = "Bro, what Geek Bar? They took it." + (" Go see your TVI." if story.ring_yet(self.life) else "")
        elif n <= 0:
            text = "Bro, it's at zero. It's dead. Go see your TVI."
        elif n <= 12:
            text = f"Bro, it's at {n} percent. It's basically dead."
        elif n <= 40:
            text = f"Hold it up. {n} percent. Go easy, bro."
        else:
            text = f"Let me see it. {n} percent. You're good, bro."
        if not self.day.owns("geekbar") and "geekbar" not in self.day.gone:
            text = "Bro, you don't even have a Geek Bar."
        self.talk(FRIEND, hello + text, x, height, name="Devin" if hello else "Your friend")

    # ----------------------------------------------------------------- Tyler

    def send_off(self, place, scene):
        """Somebody told Tyler that the vapes are there. `scene` is where you were when you did: here
        or in class. Returns what he might text back."""
        day, p = self.day, self.principal
        if day.goose > 0:
            return [t.format(at=day.goose_at) for t in talk.GOOSE_BUSY]
        if place in day.searched:
            return [t.format(at=place) for t in talk.GOOSE_AGAIN]
        seconds, going, _ = talk.GOOSE[place]
        day.searched.add(place)
        day.goose, day.goose_at = seconds * (rep.GOOSE if rep.has(self, 4) else 1.0), place
        if self.inside > 0:
            self.inside = 0.01  # out of the bathroom
        if self.club.inside > 0:
            self.club.inside = 0.01
        if scene is self and p.room == self.room and p.height == self.height:
            start, way, loud, where = p.x, 1 if p.x >= self.x else -1, 0.8, "The hard shoes take off, running."
        elif scene is self:
            start, way, loud, where = self.x - 9.0, 1, 0.25, "Somewhere in the building, hard shoes start running."
        elif scene is not self.lesson:
            p.room = AWAY
            return [going]  # you're out on the strip, and can't hear it
        else:
            start, way, loud, where = SEAT - 9.0, 1, 0.3, "Hard shoes go past the door, running."
        p.room = AWAY
        for k in range(14):
            x = start + 1.4 * k * way
            scene.soon(0.8 + 0.24 * k, lambda x=x: self.engine.step("tile", "dress", 1.0, **scene.heard(x, scene.height if scene is self else 0.0, loud)))
        scene.soon(0.8, lambda: self.app.say(where, interrupt=False))
        story.event(self, "goose")
        return [going]

    def come_back(self):
        """He's looked. He starts again from the end of his hallway that's further from you."""
        p = self.principal
        p.room, p.calm = p.home, 3.0
        p.x = max(p.left, p.right, key=lambda x: abs(x - self.x))
        p.turn_to((p.left + p.right) / 2)
        self.check_in = max(self.check_in, 8.0)
        self.app.phone.arrive(TYLER, talk.GOOSE[self.day.goose_at][2])

    # ----------------------------------------------------------------- the hallway

    def patrol(self, dt):
        p = self.principal
        if p.room != self.room:
            return
        if p.walk(dt):
            self.engine.step("tile", "dress", 0.55, **self.heard(p.x, p.height, 0.8))
        blinker = self.phase == "pulling" and self.pulled >= self.engine.blinker_seconds()
        loud_cough = self.loud_cough()
        running = self.day.should_be_in_class() and self.effort() == 1.0 and bool(self.held & {"left", "right"})
        if (blinker or loud_cough or running) and p.near(self.x, self.height, EARSHOT):
            p.turn_to(self.x)
        if p.calm <= 0 and p.sees(self.x, self.height):
            self.seen(p.x)

    def loud_cough(self):
        """Whether a grown-up could make anything of it. In your IEP it can be communication."""
        return self.coughing > 0 and not self.held_in and self.iep != "cough"

    def threw_up(self):
        story.event(self, "threw_up")
        p = self.principal
        self.puked = self.puked or bool(p and p.room == self.room and p.near(self.x, self.height, 3.0))
        if p and p.room == self.room and p.near(self.x, self.height, 3.0):
            self.held.clear()
            p.calm = 45.0
            self.day.score += 500
            self.talk(PRINCIPAL, "These were my good shoes.", p.x, self.height)
            self.app.say("You throw up on the principal. All of it. 500 points. They will tell your children about this.", interrupt=False)
        elif self.room == "bathroom":
            self.day.score += 20
            self.app.say("You throw up, in the one room built for it. 20 points.", interrupt=False)
        else:
            super().threw_up()

    def in_school(self, dt):
        self.patrol(dt)
        if self.day.package and self.customer:
            self.knock -= dt
            if self.knock <= 0:
                self.knock = 1.3
                for late in (0.0, 0.16):
                    self.soon(late, self.knock_once)

    def knock_once(self):
        if self.customer:
            self.engine.tap("locker", 0.4, **self.heard(*self.customer, 0.5))

    def seen(self, x):
        """The principal is looking straight at you, from x."""
        if self.app.ghost:
            return
        if self.phase in ("pulling", "exhaling") and self.pulled > 0:
            if self.vape == "kretek":
                self.ham(x)
            else:
                self.busted(x)
        elif self.day.should_be_in_class() and not self.crowd.helper and not story.talking(self):  # nobody stops a good deed, or a conversation
            self.escort()

    def ham(self, x):
        """Nobody has ever been in trouble for smelling like a kretek. They don't know what it is."""
        self.principal.calm = 12.0
        self.day.score += 100
        self.talk(PRINCIPAL, pick(self.rng, talk.HAM), x, self.height)
        self.app.say("100 points.", interrupt=False)

    # ----------------------------------------------------------------- everybody losing their minds

    def speak(self, who, text, x, loud=0.7, name=None):
        """A kid by number, or a grown-up by name."""
        if isinstance(who, str):
            self.app.spoke(text)
            self.talk(who, text, x, 0.0, loud, name)
        else:
            self.say_kid(text, who, x, loud, name=name)

    def witnesses(self):
        """[(who, x, height)] of everybody near enough to see what you're doing. One of each kid."""
        c = self.crowd
        near = [(k, g[1] + 0.6 * i, g[2]) for g in c.groups if g[0] == self.room for i, k in enumerate(g[3:])]
        near += [(k, w.x, w.height) for k, w in enumerate(c.walkers) if w.room == self.room]
        if self.room == "bathroom":
            near += [(k.who, k.x, 0.0) for k in self.stalls.kids if k is not self.stalls.loan and not isinstance(k.who, str)]
            near += [(talk.FIEND, self.fiend[0], 0.0)] if self.fiend else []
        near = [n for n in near if n[2] == self.height and abs(n[1] - self.x) < 18]
        return list({n[0]: n for n in sorted(near, key=lambda n: -abs(n[1] - self.x))}.values())

    def outcry(self, lines, people, most, loud=0.5, late=0.0, gap=(0.2, 0.75), excited=0.6):
        """Some of these people each say something different, over each other: not together, and
        no two at the same speed. Returns how many."""
        r = self.rng
        lines = self.app.fresh(lines, lambda t: [t])
        n = min(most, len(people), len(lines)) if self.app.classmate else 0
        speeds = r.sample(range(TALKING - 16, TALKING + 17, 4), n)
        for text, (who, x, height), speed in zip(r.sample(lines, n), r.sample(people, n), speeds):
            self.app.spoke(text)
            sound = said_by(self.voice(text, who, speed=speed, excited=int(r.random() < excited)), self.name(who), text)
            voice = (sound, self.room, x, height, loud * r.uniform(0.7, 1.2) * self.app.setting("kids"), who)
            self.soon(late, lambda voice=voice: self.add_voice(voice + (self.now,)))  # one line at a time each
            late += r.uniform(*gap)
        return n

    def lose_it(self, lines, most, late=0.0):
        """You're doing it, and they can see you. Returns how many of them lost it."""
        if self.app.stack[-1] is not self or self.fighting or self.inside > 0 or self.stalls.mine is not None:
            return 0
        n = self.outcry(lines, self.witnesses(), most, 0.36 if self.room == "bathroom" else 0.95, late, (0.12, 0.4), 0.85)
        if n and not self.seen_by:
            self.crowd.chat = []  # whatever they were talking about, it can wait
            self.principal.hear(self.room, self.x, self.height)
            if self.room == "bathroom" and self.check_in > 4.0:
                self.check_in = max(4.0, self.check_in - 3.0)
            self.come_running()
        if n:
            self.crowd.until_chat = max(self.crowd.until_chat, 3.0)
            story.event(self, "seen", n=n, room=self.room)
        self.seen_by += n
        return n

    def come_running(self):
        """People you couldn't even hear before, on their way to see it."""
        for side in (-1, 1):
            start = self.rng.uniform(0.3, 0.9)
            for k in range(8):
                x = self.x + side * (11.0 - 1.2 * k)
                self.soon(start + 0.19 * k, lambda x=x: self.engine.step("tile", "sneakers", 1.0, **self.heard(x, self.height, 0.4)))

    def watch_vape(self, dt):
        before = self.pulled
        super().watch_vape(dt)
        if self.phase != "pulling" or not self.vape or self.room not in WATCHED:
            return
        about = talk.HIT_WITH.get(self.vape, [])
        here = {"bathroom": talk.HIT_BATHROOM, "gym": [], "band": []}.get(self.room, talk.HIT_HALL)
        if before < 0.35 <= self.pulled:
            # One of them notices what it is, and then all of them do.
            if self.lose_it(about, 1):
                self.lose_it(about + here + talk.HIT_WILD, 6, 0.45)
            self.wave = 2.2
        elif before < self.engine.blinker_seconds() <= self.pulled:
            self.lose_it(talk.HIT_LONG, 6)
            self.wave = 2.0
        elif self.pulled > 0.35:
            self.wave -= dt
            if self.wave <= 0:
                self.wave = self.rng.uniform(1.2, 1.9)
                self.lose_it(talk.HIT_WILD + here + (talk.HIT_LONG if self.pulled > 5.0 else about), 3)

    def pull(self):
        kid = self.stalls.loan
        if not self.phase:
            self.seen_by = 0
        if not kid:
            super().pull()
        elif not self.phase and self.coughing <= 0:
            self.vape, self.pulled, self.risk = kid.vape, 0.0, self.risk_here
            self.engine.vape_press(kid.vape)

    def change_vape(self, way=1):
        if self.stalls.loan:
            self.app.say("You're still holding theirs.")
        else:
            before = self.current()
            super().change_vape(way)
            now = self.current()
            if now != before and now in ("blunt", "kretek") and self.room in WATCHED:
                self.seen_by = 0
                if self.lose_it(talk.HIT_WITH[now], 1):  # you only had to take it out
                    self.lose_it(talk.HIT_WITH[now] + talk.HIT_WILD, 5, 0.45)

    def run_down(self, dt):
        return False if self.stalls.loan else super().run_down(dt)

    def busted(self, x, who=PRINCIPAL, words=("I'll take that. I've got a whole drawer of these.", "Is that mango? Hand it over.")):
        if self.app.ghost:
            return
        if self.vape == "kretek":
            self.ham(x)
            return
        vape, had = self.vape, self.day.package
        kid, already = self.stalls.loan, vape in self.day.gone
        if who == PRINCIPAL and not kid and rep.looks_away(self):
            self.pulled = 0.0
            self.engine.vape_release()
            self.principal.calm = 8.0
            self.talk(who, pick(self.rng, rep.LOOKS_AWAY_SIR if rep.has(self, 5) else rep.LOOKS_AWAY), x, self.height)
            self.app.tell("He looks the other way. That's your rep.")
            return
        self.day.caught(vape)
        story.event(self, "busted")
        if kid:  # it was theirs, so you've still got yours
            self.stalls.gone(kid)
            if not already:
                self.day.gone.discard(vape)
        self.customer = None
        self.pulled = 0.0  # this one doesn't count
        self.engine.vape_release()
        self.principal.calm = 8.0
        self.talk(who, pick(self.rng, words), x, self.height)
        name = dict(self.engine.vapes())[vape]
        self.quip("caught", 0.7, later=2.5)
        self.app.tell(f"Caught. {'Coach' if who == 'coach' else 'The principal'} takes the {name}{' and the package' if had else ''}.{" It wasn't even yours." if kid else ''} That's {self.day.strikes} of {STRIKES}.")
        if not self.day.why_over:
            self.soon(3.5, self.escort)

    def escort(self):
        if self.day.should_be_in_class() and not self.lesson and self.room != self.day.period.room:
            self.principal.calm = 8.0
            self.go_to_class("The principal walks you to class. ")

    # ----------------------------------------------------------------- doors

    def surrounded(self):
        if self.flutes.state != "holding":
            return False
        self.held.clear()
        self.app.say("You can't. They're still signing your cane.")
        return True

    def step(self, way):
        if self.surrounded():
            return
        if self.sitting or self.lying is not None:
            self.sitting, self.lying = False, None
            self.app.say("You get up.")
        if self.stalls.mine is not None:
            self.stalls.come_out()
        before = self.x
        super().step(way)
        self.stalls.strayed()
        if self.x != before:
            self.crowd.follow()
            self.crowd.stepped(way)
            self.balance()
        self.notice()

    def notice(self):
        """Say what you've just come to, once."""
        who = self.person()
        at = who or self.level.place_at(self.x, self.height)
        if at and at != self.near and isinstance(who, dict):
            self.app.say(f"{who['name']}.")
        elif at and at != self.near:
            name = {"bully": "somebody who wants to fight", "fiend": "a fiend", "alena": "Alena", "classmate": self.mate_name(), "friend": "Devin" if friends.knows_devin(self.life) else "a kid"}.get(who) or f"your {who}" if who else self.stalls.describe(at) if at.to == "stall" else at.name
            self.app.say(f"{name[0].upper()}{name[1:]}.")
        self.near = at

    def person(self):
        def close(x, height):
            return height == self.height and abs(x - self.x) <= REACH

        someone = story.person_at(self, self.x, self.height, REACH)
        if someone:
            return someone
        if self.friend and not self.asked and self.friend_needed() and self.friend[0] == self.room and close(*self.friend[1:]):
            return "friend"
        if self.day.package and self.customer and self.room == "school" and close(*self.customer):
            return "customer"
        if self.bully and self.bully[0] == self.room and close(*self.bully[1:]):
            return "bully"
        if self.fiend and self.room == "bathroom" and close(self.fiend[0], 0.0):
            return "fiend"
        if self.alena and self.alena[0] == self.room and close(*self.alena[1:]):
            return "alena"
        if self.mate_near():
            return "classmate"
        return None

    def use(self):
        if self.climbing:
            self.app.say("Not while you're on the ladder.")
            return
        if self.surrounded():
            return
        who = self.person()
        thing = self.level.thing_at(self.x, self.height)
        place = self.level.place_at(self.x, self.height)
        if isinstance(who, dict):
            self.busy_hands()
            story.meet(self, who["id"])
        elif who == "friend":
            self.ask()
        elif who == "bully":
            self.fight()
        elif who == "fiend":
            self.meet_fiend()
        elif who == "classmate":
            self.talk_to(self.mate_near())
        elif who == "alena":
            self.busy_hands()
            her = Contact(ALENA.cid, ALENA.name, ALENA.voice, ALENA.hello, ALENA.first, [*ALENA.topics, ("Give her the vape in your hand", lambda scene: rep.give(scene, "alena")), *story.topics(self, "alena")])
            self.app.push(FaceToFace(self, self.alena[1], lambda: None, her), sound=False)
            story.event(self, "talk", who="alena")
        elif who:
            self.deliver()
        elif thing and thing.kind == "exit":
            self.front_doors()
        elif not place:
            self.app.say("Nothing here.")
        elif place.kind == "spot":
            getattr(self, "use_" + place.to)()
        elif place.to in LESSONS or place.to == "club":
            self.class_door(place.to)
        elif place.to == "cafeteria" and not self.day.period.lunch:
            self.app.say("It's locked. Lunch is after second period.")
        elif place.to == pa.OFFICE and not self.his_door():
            return
        elif self.room == pa.OFFICE and self.pa.barricade:
            self.app.say("His vending machine is in front of it. Roll it back first.")
        else:
            news = self.go_through(place.to)
            self.app.say(f"{self.level.name}. {news}".strip())

    def his_door(self):
        """Whether you can go into the principal's office now. He has to be out of it."""
        p = self.principal
        if p.room == pa.OFFICE:
            self.app.say("He's in there. You can hear him on the phone with somebody's mom.")
            return False
        if p.room == self.room and p.calm <= 0 and p.sees(self.x, self.height) and not self.app.ghost:
            p.calm = 6.0
            self.talk(PRINCIPAL, pick(self.rng, pa.NOT_IN), p.x, self.height)
            return False
        return True

    def front_doors(self):
        if self.day.period.room or self.day.next_class():
            self.app.say("Not until the last bell. They're watching these.")
            return
        self.engine.door(**self.at(self.x, self.height))
        self.day.why_over = "You walk out of the front doors."

    def go_through(self, room):
        """Into another room, by the door that leads back here. Returns any news."""
        news = self.through(room)
        if room == "bathroom" and story.current(self.life) is story.FIRST_HIT:
            self.fiend = None  # he's only there to piss
        story.event(self, "room", room=room)
        if room == "office":
            from . import moments

            moments.in_office(self)  # a card on your birthday, the season, Alena's chair
        return news

    def through(self, room):
        if "bleachers" in (room, self.room):
            self.engine.fx("plank", **self.heard(self.x, self.height, 0.8))
        else:
            self.engine.door(**self.at(self.x, self.height))
        door = self.x
        self.hush()
        self.let_go()
        self.coming = []
        self.left_the_room()
        self.crowd.cut_off()
        old, self.room = self.room, room
        if old == pa.OFFICE:
            self.pa.walked_off()
        self.level = self.levels[room]
        self.stand_at(old)
        self.warned = self.stopped_by = None
        self.inside = 0.0
        self.stalls.reset()
        self.check_in = self.rng.uniform(9.0, 22.0)
        self.fiend = [3.0, 1.2] if room == "bathroom" and self.rng.random() < 0.6 and self.iep != "leave" else None
        self.tray, self.sitting = None, False  # trays stay in the cafeteria
        self.lying, self.rest = None, 0.0
        self.settle()
        self.flutes.follow(old, room, door)
        self.quip(room, 0.35, later=1.2)  # what Jayden thinks of it
        if room == "gym":
            return self.into_gym(old)
        if room == "music":
            if self.app.combo and not self.combo:
                self.combo = self.reader.slow(self.app.combo, self.rng.randrange(1 << 32))
            news = self.covered()
            if not news:
                self.talk(music_room.HIM, pick(self.rng, talk.COME_IN), music_room.HIS_SPOT, 0.0, 0.8)
            return news
        if room == "club":
            return self.club.come_in()
        if room != "office":
            return ""
        if self.app.embosser and not self.paper:
            self.paper = self.reader.slow(self.app.embosser, PAPER, self.rng.randrange(1 << 32))
        if self.day.period.room == "office" and not self.day.here:
            return self.sign_in()
        self.talk(TVI, pick(self.rng, ["Hey honorable shut the door.", "There you go. Anybody follow you?"]), 5.4, 0.0)
        return ""

    def stand_at(self, to):
        """At the door that opens on that room."""
        doors = [p for p in self.level.places if p.kind == "door"]
        # The bleachers only open on the gym.
        self.near = next((p for way in (to, "gym") for p in doors if p.to == way), doors[0])
        self.x, self.height = self.near.x, self.near.height

    def sign_in(self):
        """You're where you should be, for once, and she covers for you."""
        late = self.day.arrive()
        self.day.hall_pass = True
        rep.gain(self, rep.SIGN_IN)
        self.talk(TVI, "Your I E P say braille instruction. So this braille instruction.", 5.4, 0.0)
        return ("You're late. " if late else "") + "She marks you present and writes you a hall pass."

    def class_door(self, room):
        day = self.day
        coming = day.next_class()
        if day.period.room == room:
            self.go_to_class()
        elif not day.period.room and coming and coming.room == room:
            # You're early: the bell rings as you sit down.
            day.ring()
            self.engine.bell(1.5)
            self.new_period()
            self.go_to_class()
        else:
            self.app.say("It's locked. You don't have this class now.")

    def go_to_class(self, first=""):
        """However you got there, you're in the class you should be in."""
        self.close_menus()
        self.let_go_of_keys()
        self.flutes.over()
        self.flight = self.climbing = None
        self.left_the_room()
        self.crowd.cut_off()
        room = self.day.period.room
        if self.room != "school":
            self.go_through("school")
        self.stand_at(room)
        if room in ("office", "club"):
            news = self.go_through(room)
            self.app.say(f"{first}{self.level.name}. {news}")
            return
        story.say_waiting(self)  # before its soon goes with the rest
        self.coming = []
        self.settle()
        self.engine.door(**self.at(self.x, self.height))
        late = self.day.arrive()
        first += "You're late. " if late else ""
        self.phase = ""
        self.pulled = self.coughing = 0.0
        self.lesson = LESSONS[room](self.app.preach, self.app.classmate, self.rng, self.make_reader, self.day, first, late)
        self.lesson.life = self.life
        self.app.push(self.lesson, sound=False)
        story.event(self, "class", room=room)

    # ----------------------------------------------------------------- the bathroom

    def in_bathroom(self, dt):
        """Every so often he comes to look."""
        self.begging(dt)
        self.stalls.update(dt)
        self.looking_in(dt)

    def looking_in(self, dt):
        """The principal, at the door of the bathroom or the band hall."""
        self.principal.calm = max(0.0, self.principal.calm - dt)
        if self.inside > 0:
            self.inside -= dt
            if self.inside <= 0:
                self.engine.door(**self.heard(1.0, 0.0, 0.8))
                self.check_in = self.rng.uniform(15.0, 30.0)
            elif self.principal.calm <= 0:
                if self.loud_cough() and self.vape not in self.day.gone:
                    self.busted(1.5)  # nobody coughs like that over nothing
                elif not self.stalls.hides():
                    self.seen(1.5)
            return
        if self.day.goose > 0:
            return
        before, self.check_in = self.check_in, self.check_in - dt
        if before > 0 >= self.check_in:
            self.stalls.hush = 4.0  # everybody in here knows those shoes
            for k in range(4):
                place = self.heard(-3.0 + k, 0.0, 0.25 + 0.1 * k)
                self.soon(0.6 * k, lambda place=place: self.engine.step("tile", "dress", 0.5, **place))
            self.soon(2.3, self.look_in)

    def begging(self, dt):
        """Somebody by the sinks who smelled it on you, and isn't quiet about it."""
        if not self.fiend or self.fighting or self.inside > 0 or self.app.stack[-1] is not self:
            return
        self.fiend[1] -= dt
        if self.fiend[1] <= 0:
            self.fiend[1] = self.rng.uniform(10.0, 16.0)
            self.say_kid(self.fresh(talk.FIENDS), talk.FIEND, self.fiend[0], 0.9, excited=1, name="The fiend")
            self.check_in = max(3.0, self.check_in - 1.5) if self.check_in > 3.0 else self.check_in  # that carries

    def puffing(self, vape, seconds, x, late=0.0):
        """Somebody in the bathroom hits this. It's made on another thread: it takes longer than a frame."""
        if self.app.puff:
            sound = self.reader.ahead(self.app.puff, vape, seconds, self.rng.randrange(1 << 32))
            self.soon(late, lambda: self.voices.append((sound, "bathroom", x, 0.0, 0.9)))
        self.app.cloud(x, 0.0, 0.4 + 0.25 * seconds, late + seconds)

    def feed_fiend(self):
        """Let them hit the yart. Returns what happens."""
        day, x = self.day, self.fiend[0]
        self.fiend = None
        if not day.works("yart"):
            self.say_kid("Bro, it's fucking empty? Why would you do that to me?", talk.FIEND, x, 0.8, name="The fiend")
            return "You don't have any yart to hit. They walk out."
        day.left["yart"] = max(0.0, day.left["yart"] - 18.0)
        paid = 10 * self.rng.randrange(4, 13) + 40
        day.score += 40 + paid
        self.puffing("yart", 6.8, x)
        self.say_kid(self.fresh(talk.FIEND_THANKS), talk.FIEND, x, 0.8, name="The fiend")
        return f"They hit it for way too long, and pay you for it. 40 points, and {paid} more."

    def meet_fiend(self):
        self.held.clear()
        self.engine.vape_release()
        x = self.fiend[0]

        def leave(news):
            def fn(app):
                said = news()
                if said is not None:
                    self.news = said
                    app.pop(sound=False)

            return fn

        def no():
            self.say_kid(self.fresh(talk.FIEND_BEGS), talk.FIEND, x, 0.8, name="The fiend")
            self.fiend[1] = 4.0
            return "They don't take it well."

        def swing():
            self.app.stack.pop()  # the menu
            self.fight_fiend()

        items = [("Let them hit the yart", self.feed_fiend), ("Tell them no", no), ("Swing on them", swing)]
        self.app.push(Live(self, "They want the yart.", [Action(t, leave(fn), sound=None) for t, fn in items]), sound=False)

    def look_in(self):
        if self.day.goose > 0:
            return  # he got a text on the way
        self.engine.door(**self.heard(1.0, 0.0, 0.9))
        for k in range(2):
            self.soon(0.6 + 0.6 * k, lambda k=k: self.engine.step("tile", "dress", 0.5, **self.heard(1.5 + k, 0.0, 0.8)))
        self.inside = 3.5
        if self.room == "bathroom":
            self.stalls.visit()

    def use_stall(self):
        self.stalls.use()

    def use_window(self):
        """It's a long way down to a dumpster, and then you're free."""
        from .strip import Strip

        if self.inside > 0:
            self.app.say("Not with the principal standing there.")
            return
        if self.room == pa.OFFICE:
            self.pa.out_the_window()
        self.engine.fx("sash", **self.heard(self.x, 0.0, 0.8))
        if self.flutes.after_you:
            self.flutes.escape("The flutes are still waiting at the door.")
        self.let_go_of_keys()
        self.coming, self.fiend = [], None
        self.stalls.reset()
        self.app.push(Strip(self, self.rng, self.make_reader), sound=False)

    def bus_home(self):
        """Out of the bathroom window, along the strip, and onto the bus: the rest of the day can
        go without you. Straight home, no walk."""
        from .house import House

        if self.done:
            return
        day = self.day
        day.why_over = "You take the bus home in the middle of the day."
        if day.strikes >= STRIKES:
            self.end()
            return
        self.done = True
        self.life.news = events.deeds(self, self.gone_before)
        self.close_menus()
        self.let_go_of_keys()
        story.event(self, "bus_home")
        first = self.life.bring_home(day)
        home = House(self.life, day, f"{day.why_over} {first}".strip(), self.rng, self.make_reader)
        home.early = True
        self.app.replace(home)

    def climb_in(self, news="", walked=False):
        """Back through the window, or by the front doors with the police."""
        day = self.day
        if day.why_over or not day.should_be_in_class():
            return
        if not walked:
            if day.goose > 0 or self.rng.random() > 0.35:
                return
            day.lose(50)
            self.talk(PRINCIPAL, pick(self.rng, talk.AT_THE_SINKS), 9.0, 0.0)
            news = "You climb in, and the principal is standing at the sinks. You lose 50 points."
        self.principal.calm = 8.0
        self.go_to_class(f"{news} ")

    # ----------------------------------------------------------------- the principal's office

    def in_principal(self, dt):
        self.pa.update(dt)

    def use_vending(self):
        if story.waiting_for(self.life, "vending"):
            def fill():
                vape = self.current()
                if not vape:
                    return "You need a vape on you to put in it."
                self.engine.fx("vending", **self.heard(self.x, 0.0, 0.7))
                self.day.left[vape] = max(0.0, self.day.left.get(vape, 0.0) - 30.0)
                self.soon(1.0, lambda: story.event(self, "vending"))
                return "You open the back with his own key off the hook, and swap row B for vapes. B1 is a Geek Bar now."

            self.choose("His vending machine", ("Fill it with vapes", fill), ("Roll it", lambda: self.pa.roll() or ""), ("Leave it", lambda: "You leave it."))
            return
        self.pa.roll()

    def use_pa(self):
        if story.use_pa(self, self.pa):
            return
        self.pa.microphone()

    # ----------------------------------------------------------------- braille club

    def in_club(self, dt):
        self.club.update(dt)

    def use_meeting(self):
        self.club.meeting()

    def use_lookout(self):
        self.club.lookout()

    def use_map(self):
        self.club.map()

    def use_brownies(self):
        self.club.brownies()

    def use_count(self):
        self.club.count()

    def breathed_out(self):
        hit = self.pulled >= 0.3
        super().breathed_out()
        if hit:
            self.flutes.cloud()
        if hit and self.seen_by:
            prize = min(200, 10 * self.seen_by) * (2 if rep.has(self, 5) else 1)
            self.day.score += prize
            rep.gain(self, min(10, self.seen_by))
            self.app.say(f"And {prize} for the crowd.", interrupt=False)
            self.lose_it(talk.HIT_AFTER, 5, 0.2)
            self.seen_by = 0
        if hit and self.stalls.loan:
            self.stalls.give_back(self.pulled)
        if hit and self.room == "club":
            self.club.hit(self.pulled >= self.engine.blinker_seconds())
        if hit and self.room == "office" and story.ring_yet(self.life):  # your TVI sees everything she can't see
            self.talk(TVI, rep.tvi_saw(self, self.vape, self.pulled >= self.engine.blinker_seconds()), 5.4, 0.0)

    # ----------------------------------------------------------------- lunch

    def in_cafeteria(self, dt):
        self.patrol(dt)
        if not (self.sitting and self.tray):
            return
        self.eating -= dt
        self.bite -= dt
        if self.bite <= 0:
            self.bite = self.rng.uniform(1.3, 1.9)
            self.engine.munch(play.LEVEL * 0.7, self.at(self.x, self.height)["pos"])
        if self.eating <= 0:
            high = self.app.high > 0.3
            points = 150 if high else 50
            food, self.tray = self.tray, None
            self.day.score += points
            self.app.sober_up(0.6)
            self.app.say(f"You finish {food}. {'The best thing you have ever eaten. ' if high else ''}{points} points.")

    def use_line(self):
        if self.tray:
            self.app.say("You have a tray already. Find a table.")
        elif self.served:
            self.talk(LUNCH_LADY, "One per customer, baby.", 6.0, 0.0)
        else:
            self.talk(LUNCH_LADY, "Pizza, or the other thing?", 6.0, 0.0)
            self.held.clear()
            self.engine.vape_release()

            def take(food):
                def fn(app):
                    self.tray, self.eating, self.strides, self.served = food, EATING, 0, True
                    self.news = "You have a tray. Find a table, and don't run."
                    app.pop()
                    story.event(self, "tray")

                return fn

            self.app.push(
                Live(
                    self,
                    "The lunch line",
                    [
                        Action("Pizza", take("the pizza"), sound=None),
                        Action("The other thing", take("the other thing"), sound=None),
                        Action("Nothing", lambda app: app.pop(), sound=None),
                    ],
                )
            )

    def use_table(self):
        if self.tray and story.waiting_for(self.life, "throw"):
            self.tray, self.sitting = None, False
            self.engine.crash(**self.at(self.x + 3.0, self.height))
            self.chorus("Ohhh!")
            self.app.say("You throw your tray. It lands on somebody. Everybody throws theirs.")
            story.event(self, "throw")
            return
        self.sitting = not self.sitting
        if self.sitting:
            story.event(self, "sit")
        if not self.sitting:
            self.app.say("You get up.")
        else:
            self.bite = 0.8
            self.app.say(f"You sit down and eat {self.tray}." if self.tray else "You sit down with everybody.")

    def balance(self):
        """Running with a tray goes how you'd think."""
        if not self.tray or self.effort() < 1.0:
            return
        self.strides += 1
        if self.strides >= 5:
            self.tray = None
            self.engine.crash(**self.at(self.x, self.height - 1.0))
            self.chorus("Ohhh!")
            self.app.say("You drop the tray. The whole cafeteria saw.")

    # ----------------------------------------------------------------- fights

    def picked_on(self, dt):
        """Somebody wants your attention. You can keep walking."""
        if not self.bully or self.fighting or self.bully[0] != self.room or self.app.stack[-1] is not self:
            return
        self.heckle -= dt
        if self.heckle <= 0:
            self.heckle = self.rng.uniform(8.0, 13.0)
            _, x, height = self.bully
            if height == self.height and abs(x - self.x) < 14:
                self.say_kid(self.fresh(talk.HECKLES), talk.BULLY, x, 0.8, name="Somebody who wants to fight")

    def fight(self, foe=None):
        self.held.clear()
        self.engine.vape_release()
        self.stop_ping()
        self.tray, self.sitting = None, False
        for text in (talk.CHANT, "Ohhh!"):
            self.rehearse(text)
        self.app.push(Fight(self, foe or Bully(self)), sound=False)

    # ----------------------------------------------------------------- the office

    def in_office(self, dt):
        if not self.called and self.app.stack[-1] is self:
            self.ringing -= dt
            if self.ringing <= 0:
                if self.caller and self.rings >= closet.RINGS:  # nobody picked up: they hang up, and try again later
                    self.caller, self.rings = None, 0
                    self.ringing = self.rng.uniform(*closet.CALL_BACK)
                    return
                self.caller = self.caller or closet.who_is_calling(self)
                self.rings += 1
                self.ringing = 4.0
                self.engine.fx("ring", **self.heard(closet.PHONE, 0.0, 0.5))
        if self.embossing > 0:
            self.embossing -= dt
            if self.embossing <= 0:
                self.emboss_id = None
                if self.dealing in self.app.stack:
                    self.close_menus()
                    self.held.clear()
                    self.app.say("The embosser stops, and so does she.")
                else:
                    self.app.say("The embosser stops.", interrupt=False)

    def use_embosser(self):
        if self.embossing > 0:
            self.app.say(f"It's still going, for {clock(self.embossing)}.")
        elif self.paper and not self.paper.done():
            self.app.say("It's warming up. Try again.")
        else:
            self.embossing = PAPER
            story.event(self, "embosser")
            if self.paper:
                sound = self.paper.result()
                self.embossing = sound.seconds
                self.emboss_id = self.engine.play_made(sound, 0.5 * play.LEVEL, self.at(3.2, 0.0)["pos"])

    def use_desk(self):
        if not story.ring_yet(self.life):
            self.held.clear()
            self.engine.vape_release()
            asking = story.waiting_for(self.life, "asked")
            self.choose(
                "Mama Johnson's desk",
                *([("Can I vape in here?", lambda: story.event(self, "asked") or "")] if asking else []),
                ("How am I doing?", lambda: f"She says you're a natural. At what, she doesn't say. {rep.standing(self.life, self.day)}"),
                ("Never mind", lambda: "She goes back to her I E P paperwork."),
            )
            return
        if self.embossing <= 0:
            self.talk(TVI, "Not so damn loud. Start the embosser first honorable.", 5.4, 0.0)
            return
        self.held.clear()
        self.engine.vape_release()
        self.dealing = self.deals()
        self.app.push(self.dealing)

    def deals(self):
        from . import moments

        day = self.day
        names = dict(self.engine.vapes())
        off = rep.DISCOUNT if rep.has(self, 2) else 0
        price = {k: v - off for k, v in PRICE.items()}

        def buy(vape):
            def fn(app):
                if vape in day.volume_23:
                    app.say("It's already in volume 23.")
                elif day.cash < price[vape]:
                    app.say(f"You're short. You have {day.cash} points.")
                else:
                    day.cash -= price[vape]
                    day.volume_23.append(vape)
                    app.say(f"It's in volume 23. {day.cash} points left.")
                    story.event(self, "bought")

            return fn

        def paprika(app):
            if day.cash < PAPRIKA:
                app.say(f"You're short. You have {day.cash} points.")
            elif day.jar or self.life.jar or "paprika" in day.volume_23:
                app.say("Finish the jar you have, honorable")
            else:
                day.cash -= PAPRIKA
                day.volume_23.append("paprika")
                app.say(f"One jar of paprika, in volume 23. {day.cash} points left.")
                story.event(self, "bought")

        more = [Action(f"Another jar of paprika, {PAPRIKA} points", paprika, sound=None)] if self.life.met_jar else []

        def job(app):
            if day.package or "package" in day.volume_23:
                app.say("One at a time.")
            else:
                day.volume_23.append("package")
                app.say("Tactile learning materials. It's in volume 23. Somebody in the hallway is knocking on a locker for it.")
                story.event(self, "package")

        return Live(
            self,
            f"{day.cash} points. What do you need?",
            [
                Action("Take a delivery", job, sound=None),
                Action(f"A full {names['geekbar']}, {price['geekbar']} points", buy("geekbar"), sound=None),
                Action(f"A full {names['yart']}, {price['yart']} points", buy("yart"), sound=None),
                *more,
                *([Action("What's braille club?", lambda app: (app.pop(), story.event(self, "asked_club")), sound=None)]
                  if story.waiting_for(self.life, "asked_club") else []),
                Action("How am I doing?", lambda app: app.say(f"For your IEP: {day.summary()} {self.life.standing()} {rep.standing(self.life, day)}"), sound=None),
                *[Action(label, fn, sound=None) for label, fn in moments.desk(self)],  # how the ring started
                Action("That's all", lambda app: app.pop(), sound=None),
            ],
        )

    def use_computer(self):
        if self.tickets is None:
            self.tickets = self.rng.sample(closet.TICKETS, 3)
        if not self.tickets:
            self.talk(TVI, "It's working. Don't breathe on it baby.", 5.4, 0.0)
            return
        self.busy_hands()
        story.event(self, "computer")
        self.app.push(closet.ticket(self))

    def use_closet(self):
        self.busy_hands()
        self.engine.door(**self.heard(self.x, 0.0, 0.5))
        story.event(self, "closet")
        self.app.push(closet.closet(self))

    def use_phone(self):
        self.busy_hands()
        if self.called or not self.caller:
            self.app.say("Nobody's calling. You listen to the dial tone. It's a nice one.")
            return
        self.called = True
        closet.answer(self)
        story.event(self, "office_phone")

    def use_iep(self):
        self.busy_hands()
        if self.iep:
            self.app.say(f"Your IEP, 61 pages. Today's addition: {closet.IEP[self.iep][0]}")
            return
        story.event(self, "iep")
        self.app.push(closet.iep(self))

    def use_typewriter(self):
        self.busy_hands()
        self.app.push(closet.Race(self), sound=False)

    def busy_hands(self):
        """Something else is about to get the keys, but the room goes on."""
        self.held.clear()
        self.engine.vape_release()

    def wooden_cane(self):
        self.engine.tap("wood", 0.7, **self.heard(self.x, 0.0, 0.8))
        if self.caned:
            return "Tok. It's a stick."
        self.caned = True
        self.day.score += 20
        return "Tok. It's just a stick. Somebody's name is carved in it, in dots, from 1911. 20 points."

    # ----------------------------------------------------------------- the band hall

    def in_band(self, dt):
        self.looking_in(dt)

    def use_drum(self):
        band.hit_drum(self)

    def use_podium(self):
        self.busy_hands()
        self.app.push(band.Conduct(self), sound=False)

    def use_tuba(self):
        self.busy_hands()
        band.tuba_menu(self)

    # ----------------------------------------------------------------- the gym, and behind the bleachers

    def into_gym(self, old):
        if self.saw and not self.told_on and old == "bleachers":
            self.told_on = True
            self.outcry(talk.WHAT_SEEN, self.witnesses(), 4, 0.7, 0.5)
            return "Everybody wants to know what's back there. You say, bleachers."
        if old != "bleachers" and self.day.should_be_in_class():
            return "Coach is a few steps in, and you should be in class. Hold Control to sneak past."
        return ""

    def in_gym(self, dt):
        self.patrol(dt)
        near = abs(self.x - gym.COACH)
        if self.phase != "exhaling":
            self.excused = False
        elif self.pulled >= 0.3 and near < gym.SEES and self.vape != "kretek" and not self.excused and not self.app.ghost:
            if self.wheezed:
                self.busted(gym.COACH, "coach", talk.NO_INHALER)
            else:
                self.wheezed = self.excused = True
                self.day.score += 50
                self.talk("coach", self.fresh(talk.INHALER), gym.COACH, 0.0, 0.9)
                self.app.say("Coach thinks it's an inhaler. 50 points. That works once.", interrupt=False)
                story.event(self, "inhaler")
        walking = self.effort() > 0.15 and bool(self.held & {"left", "right"}) and self.app.stack[-1] is self
        if walking and near < gym.HEARS and self.day.should_be_in_class() and not self.app.ghost and not self.flutes.after_you:
            self.engine.fx("whistle", **self.heard(gym.COACH, 0.0, 0.7))
            self.talk("coach", self.fresh(talk.COACH_SAYS), gym.COACH, 0.0, 0.9)
            self.go_to_class("Coach hears you, and walks you to class. ")
            return
        if not self.badminton and self.day.goose > 0 and self.day.goose_at == "in the gym":
            self.badminton = True
            self.talk(PRINCIPAL, pick(self.rng, talk.BADMINTON), 22.0, 0.0, 0.8)

    def in_bleachers(self, dt):
        """Nobody knows."""

    def in_locker(self, dt):
        fightclub.update(self, dt)

    def use_circle(self):
        self.app.say("A ring of kids around a bare stretch of tile. Press X to step in.")

    def use_ref(self):
        self.app.say(fightclub.ref(self))

    def use_benches(self):
        self.app.say(pick(self.rng, ["Wet towels and somebody's left shoe.", "Somebody carved a cane into the bench. Respect.", "It's cold and it's sticky. Locker room bench."]))

    def use_coach(self):
        self.busy_hands()
        self.app.push(FaceToFace(self, gym.COACH, lambda: None, gym.CONTACT), sound=False)

    def use_hoop(self):
        self.busy_hands()
        self.app.push(gym.FreeThrows(self), sound=False)

    def use_secret(self):
        gym.secret_menu(self)

    # ----------------------------------------------------------------- Dr. McMillan's room

    def covered(self):
        """He's the reason you aren't in class, if anybody asks."""
        day = self.day
        if not day.period.room or day.here:
            return ""
        day.here = day.hall_pass = True
        self.talk(music_room.HIM, pick(self.rng, talk.COVERED), music_room.HIS_SPOT, 0.0, 0.8)
        return f"You're skipping {day.period.name.split(', ')[-1]}. Dr. McMillan writes you a pass."

    def in_music(self, dt):
        if self.phase == "exhaling" and self.pulled:
            self.pulled = 0.0  # it doesn't count
            self.stop_band()
            self.rest = 9.0
            self.talk(music_room.HIM, pick(self.rng, talk.NO_SMOKE), music_room.HIS_SPOT, 0.0, 0.9)
            self.app.say("The band stops.", interrupt=False)
        if self.rest > 0:
            self.rest -= dt
            if self.rest <= 0:
                self.talk(music_room.HIM, talk.AGAIN[0], music_room.HIS_SPOT, 0.0, 0.8)
        elif self.combo_id is None and self.combo and self.combo.done():
            self.combo_id = self.engine.play_made(self.combo.result(), **self.heard(music_room.HIS_SPOT, 0.0, music_room.BAND), looping=True)
        if self.lying is not None:
            before, self.lying = self.lying, self.lying + dt
            if before < 12.0 <= self.lying:
                self.day.score += 50
                self.app.say("Nobody in the world knows where you are but him. 50 points.", interrupt=False)

    def stop_band(self):
        if self.combo_id is not None:
            self.engine.stop(self.combo_id)
            self.combo_id = None

    def use_piano(self):
        self.busy_hands()
        story.event(self, "piano")
        self.app.push(music_room.piano_menu(self))

    def use_teacher(self):
        self.busy_hands()
        self.app.push(FaceToFace(self, music_room.HIS_SPOT, lambda: None, music_room.CONTACT), sound=False)

    def use_couch(self):
        if self.lying is None:
            self.lying = 0.0
            self.app.say("You lie down on the couch and listen.")
        else:
            self.lying = None
            self.app.say("You get up.")

    def use_shelf(self):
        day = self.day
        self.engine.page(**self.at(7.8, 0.0))
        if story.waiting_for(self.life, "swap"):
            self.app.say("You slide volume 23 behind the radiator and put the real one on the shelf. The real one is fractions.")
            story.event(self, "swap")
            return
        if not day.volume_23:
            self.app.say("Volume 23 of 40. Nothing in it but fractions.")
            return
        names = dict(self.engine.vapes())
        got = []
        for thing in day.volume_23:
            if thing == "package":
                day.package = True
                self.customer = pick(self.rng, CUSTOMERS)
                got.append("the package")
            elif thing == "paprika":
                day.jar = JAR
                got.append("a jar of paprika")
            else:
                day.fresh(thing)
                got.append(f"a full {names[thing]}")
        day.volume_23 = []
        self.app.say(f"Volume 23. You take {' and '.join(got)}.")
        if day.package:
            story.event(self, "got_package")
        story.event(self, "volume_23")

    def deliver(self):
        day = self.day
        x, height = self.customer
        pay = 10 * self.rng.randrange(15, 26) + 100
        day.package = False
        day.delivered += 1
        day.jobs += 5
        rep.gain(self, rep.DELIVERY)
        day.score += 100 + pay
        self.customer = None
        words = ["Good looking out, bro.", "Tactile learning materials. Nice.", "Bro, you're a legend."]
        self.talk(CUSTOMER, pick(self.rng, words), x, height, name="The customer")
        self.app.say(f"100 points, and {pay} for the trip.")
        story.event(self, "delivered")

    def everybody(self):
        """{key: (name, room, x, height)}: who's about, anywhere in the building, to track."""
        out = {}
        if self.friend and self.friend_needed() and friends.knows_devin(self.life):
            out["devin"] = ("Devin", *self.friend)
        for mate, room, x, height, *_ in self.mates:
            if friends.known(self.life, mate.cid):
                out[mate.cid] = (mate.name, room, x, height)
            elif mate is paige.PAIGE:
                out[mate.cid] = ("A girl with a flute", room, x, height)
        if self.alena:
            out["alena"] = ("Alena", *self.alena)
        p = self.principal
        if p and p.room in self.levels:
            out["principal"] = ("The principal", p.room, p.x, p.height)
        return out

    def cq_where(self):
        day = self.day
        if day.should_be_in_class() and self.room != day.period.room:
            return "skipping"
        return "lunch" if day.period.lunch else "school"

    def place_name(self, p):
        return self.stalls.describe(p) if p.to == "stall" else p.name

    def track_people(self):
        people = [(k, v[0]) for k, v in self.everybody().items()]
        names = {n.lower() for _, n in people}
        return people + [(k, n) for k, n in super().track_people() if n.lower() not in names and k.lower() not in names]

    def track_where(self, kind, key):
        if kind == "person" and key in ("devin", "alena", "principal", *[m[0].cid for m in self.mates]):
            got = self.everybody().get(key)
            return got[1:] if got else None
        return super().track_where(kind, key)

    def others(self):
        found = [("Alena", self.alena[1])] if self.alena and self.alena[0] == self.room else []
        f = self.flutes
        if f.state in ("staring", "chasing", "holding") and f.behind <= 0:
            found.append((f"{'a ' if f.count == 1 else ''}{f.names()}", f.x))
        if self.room == "bathroom":
            found += [(f"somebody vaping in {self.stalls.name(k.x)}", k.x) for k in self.stalls.kids]
        if not self.friend_at() or self.friend[0] != self.room:
            return found
        _, x, height = self.friend
        floors = ", upstairs" if height > self.height else ", downstairs" if height < self.height else ""
        return [*found, (f"{'Devin' if friends.knows_devin(self.life) else 'a kid'}{floors}", x)]


def start(app):
    """Pick up where you left off."""
    from .house import House

    life = Life.load()
    app.push(House(life) if life.home else morning(life), sound=False)
