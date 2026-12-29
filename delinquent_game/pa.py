"""The principal's office: his vending machine, rolled in front of his door, and his PA.

The user, 2026-12-27: "I wanna roll the vending machine in front of the principal's office door
when he's out of it if you're in the PA. And then I just get a text to speech console and it uses
the same speaker/Reverb speaker engine as the car wash simulator." The speakers are the engine's
pa.rs: the car wash's speaker chain and room, with the school's ceiling speakers in it.
"""

import math
import re

from medbox_engine.menu import Action, TextEntry

from . import crowd, dectalk, rep, story
from .scene import TALKING, Live
from .subtitles import said_by

OFFICE = "principal"  # the room
DOOR, MACHINE, MIC = 1.0, 3.5, 6.5  # where things are in it
HALL_DOOR = 7.5  # his door, in the hallway
SPEAKERS = [6.0 + 12.0 * k for k in range(7)]  # the hallway's ceiling speakers, every 12 metres
COMING = (12.0, 20.0)  # seconds till he's at the door, after the first thing you say
POUND = (2.5, 4.0)  # seconds between his goes at the door
SIEGE = 40.0  # seconds till the janitor gets it open
FIRST, EACH, MOST = 100, 30, 20  # points: the first thing on the PA, each one after, how many lines count
BARRICADE = 50  # the first time today you roll it there
HELD_OFF = 300  # out of the window while he's pounding on the door
CAUGHT, BROKE_IN = 100, 150  # what you lose when he gets in: straight in, or after the janitor

FAR = {"on the roof": 25.0, "in the boiler room": 20.0, "in the gym": 12.0}  # seconds more to get back from there
HEARD_IT = "I can hear the PA from up here. That is not a teen announcement. I am coming. From, Tyler"

YELLING = [
    "Open this door. Open this door right now.",
    "Is that my vending machine? Is my vending machine in front of my door?",
    "I have a key. Why doesn't the key help.",
    "Get off my PA.",
    "I can hear you breathing on my microphone.",
    "Whoever this is you are done. You are so done.",
    "That machine cost the district four hundred dollars.",
    "Somebody get the janitor. Tell him bring the big screwdriver.",
    "I know that cane. I can hear that cane.",
    "This is my office. I live here.",
]
# Things to say, without typing them (F4 in the console). Tunes are our own, never real songs.
SINGING = "Singing, in DECtalk."
THINGS = [
    ("Attention students. School is cancelled. Go home.", None),
    ("This is the principal. I am geeked out of my mind.", None),
    ("Free mango vapes in the cafeteria. First come first served.", None),
    ("Will the flute section please report to the roof. Immediately.", None),
    ("Coach has lost his whistle. Coach is crying in the gym.", None),
    ("Today's lunch is pizza. It is always pizza now. Forever.", None),
    ("This is not a drill. Just kidding. It's a drill. Or is it.", None),
    ("The math test is cancelled. Forever. By order of me.", None),
    ("The principal's vending machine belongs to the students now.", None),
    ("Whoever keeps finding the bass drum. Respect.", None),
    ("Paige, if you can hear this, hi.", None),
    ("Teachers, please let everybody out early. Thank you, and fuck you.", None),
    ("Sing the school bell, in DECtalk", "[:phoneme on][dah<250,20>dah<250,24>dah<250,27>dah<600,32> _<150> dah<250,27>dah<700,32>]"),
    ("Sing I'm geeked, in DECtalk", "[:phoneme on][ay<250,18>m<100,18> g'iy<350,22>k<80>t<80> _<120> ay<250,18>m<100,18> g'iy<500,25>k<80>t<80> _<120> g'iy<350,29>k<80>t<600,25>]"),
    ("Sing mango, in DECtalk", "[:phoneme on][m'ae<350,20>nx<100,20>g<60>ow<500,24> _<100> m'ae<350,22>nx<100,22>g<60>ow<800,17>]"),
]

# What the kids out in the hallway say back, through his door. Keywords, then their lines.
REACTIONS = [
    (("geeked", "geek", "zooted", "high", "stoned", "baked", "faded"),
     ["Oh my god he's geeked!", "Bro is geeked.", "He's so geeked right now.", "Who let him get geeked on the PA?"]),
    (("mango", "vape", "vapes", "geek bar", "nicotine", "blinker", "kretek"),
     ["Free mango? Where?", "Bro said vape on the PA.", "I'm going to the cafeteria.", "Mango? Who's got mango?"]),
    (("cancelled", "canceled", "no school", "go home", "day off", "out early"),
     ["Wait for real?", "School's cancelled!", "I'm going home. I'm actually going home.", "Let's fucking go!"]),
    (("principal", "tyler", "vending machine"),
     ["Oh he's dead.", "He's in the principal's office? Bro.", "He's so fucking dead.", "Is he in the principal's office right now?"]),
    (("paige", "love", "date", "girlfriend", "crush"),
     ["Oooooh!", "Paige is gonna die.", "That's so cute. That's so cringe.", "Second chair Paige? For real?"]),
    (("flute", "flutes", "band"), ["The flutes are gonna kill him.", "Not the flutes.", "Flutes, it's on."]),
    (("fuck", "shit", "damn", "bitch", "ass", "hell"),
     ["He said that on the PA!", "Bro is cussing on the PA!", "Ayo!", "Oh my god the whole school heard that."]),
    (("lunch", "pizza", "cafeteria", "food", "free"), ["Free food?", "Is it pizza day?", "I'm so hungry now."]),
    (("fire", "drill", "alarm", "evacuate"), ["Is there a fire?", "Do we go outside?", "I'm not going outside, it's cold."]),
    (("coach", "gym", "whistle", "badminton"), ["Coach is gonna lose it.", "Coach is crying?", "Badminton again?"]),
    (("test", "math", "homework", "quiz", "science"), ["No test? Let's go!", "Bro cancelled the test.", "I didn't study anyway."]),
    (("drum", "bass drum"), ["The bass drum guy!", "It's the drum guy."]),
]
SONG = ["He's singing!", "Is that the robot from the computer?", "Bro made the PA sing.", "That's actually fire.", "Why does the PA slap?"]
BROKE = ["Command error!", "The PA broke.", "Bro broke the PA.", "Command error. Ha!"]
ANYTHING = ["Who is that?", "Is that Jayden?", "What did he just say?", "Bro what.", "Is this the announcements?"]
SHOUTS = (58, 92)  # how fast they say it: everybody at their own speed, or they sound like one alien


def reactions(text, kind=""):
    """[lines]: one for each thing in it the hallway has something to say about."""
    if kind == "song":
        return [SONG]
    if kind == "error":
        return [BROKE]
    said = text.lower().replace("high school", "")
    found = [lines for words, lines in REACTIONS if any(re.search(rf"\b{re.escape(w)}\b", said) for w in words)]
    return found or [ANYTHING]


NOT_IN = [
    "Where do you think you're going? That's my office.",
    "Nope. Not my office. Keep walking.",
]
TAKES_IT = [
    "Give me that. Give me the microphone.",
    "Unbelievable. On my own PA.",
    "That was the whole school. The whole school heard that.",
]


def voices(app):
    """[(what to call it, fn(text, seed) -> a sound)]: everybody you can sound like on the PA."""
    found = []
    kid, grown = app.classmate, app.grownup
    if kid:
        found += [
            ("Jayden", lambda text, seed: kid(text, 2, 55, TALKING, seed, 0)),
            ("Jayden, yelling", lambda text, seed: kid(text, 2, 40, TALKING + 8, seed, 1)),
            ("Jayden, whispering", lambda text, seed: kid(text, 2, 80, TALKING - 6, seed, 0)),
        ]
    if grown:
        for who, name in (("principal", "the principal"), ("coach", "Coach"), ("lunch", "the lunch lady"), ("mcmillan", "Dr. McMillan"), ("tvi", "your TVI")):
            found.append((f"Doing {name}", lambda text, seed, who=who: grown(text, who, seed)))
    if kid and app.setting("cerence") and getattr(kid, "names", None):
        found.append(("Samantha", lambda text, seed: kid(text, 16, 0, TALKING, seed, 0)))
        for who, name in sorted(kid.names.items(), key=lambda v: v[1]):
            found.append((name, lambda text, seed, who=who: kid(text, who, 0, TALKING, seed, 0)))
    if grown and app.setting("nvda_synths") and getattr(grown, "voices", None):
        for voice in grown.voices():
            found.append((voice, lambda text, seed, voice=voice: grown(text, "synth:" + voice, seed)))
    return found


def speakers():
    """[(metres away, left -1 to right 1, through a wall)] from his desk: the hallway's ceiling
    speakers come through his door, the near ones first and the far ones late."""
    found = [(4.0, 0.3, False)]  # his own, turned down so it doesn't howl
    for x in SPEAKERS:
        away = x - HALL_DOOR
        found.append((math.hypot(away, 3.0) + 2.0, max(-0.85, min(0.85, away / 20.0)), True))
    return found


def render(app, make, text, seed, room="school", where=None):
    sound = make(text, seed)
    pa = getattr(app, "pa", None)
    return pa(sound, room, where if where is not None else speakers(), seed) if pa else sound


class Console(TextEntry):
    """At his desk, on the microphone. Type, Enter, and the whole school hears it."""

    def __init__(self, office):
        self.office = office
        self.found = voices(office.school.app)
        self.chosen = min(office.voice, len(self.found) - 1) if self.found else 0
        super().__init__(self.heading(), self.said, keep_open=True)

    def heading(self):
        voice = f" Voice: {self.found[self.chosen][0]}." if self.found else ""
        return ("The PA. Type it, Enter, and the whole school hears it. It's an edit box: arrows, Home, End, Delete, and Control V pastes. "
                f"Tab changes your voice, F4 has things to say, F1 says this again, Escape puts the microphone down. To sing, start with [:phoneme on].{voice}")

    def update(self, app, dt):
        self.office.school.world(dt)

    def key(self, app, key):
        if key.name == "tab" and self.found:
            self.chosen = (self.chosen + (-1 if key.shift else 1)) % len(self.found)
            self.office.voice = self.chosen
            app.ui("move")
            app.say(self.found[self.chosen][0])
            return
        if key.name == "f1":
            app.say(self.heading())
            return
        if key.name == "f4":
            self.things(app)
            return
        super().key(app, key)

    def things(self, app):
        def pick(text):
            def go(app):
                app.pop(sound=False)
                self.said(app, text)

            return go

        items = [Action(label, pick(markup or label), sound=None) for label, markup in THINGS]
        app.push(Live(self.office.school, "Things to say", items), sound=False)

    def said(self, app, text):
        if not self.found:
            self.office.on_air(text, None, "you")
            return ""
        self.office.on_air(text, self.found[self.chosen][1], self.found[self.chosen][0])
        return ""


class Office:
    """What goes on in his office today: the machine, the PA and him on the other side of the door."""

    room = OFFICE  # where you have to be to hear anybody react

    def __init__(self, school):
        self.school = school
        self.barricade = False
        self.rolled = False  # whether you've had points for it today
        self.voice = 0
        self.lines = []  # [(sound to come, words, whose voice)], one on the air at a time
        self.until = 0.0  # when the line on the air is over, on the school's clock
        self.said = 0  # lines on the PA today
        self.as_him = False  # whether one of them was in his voice
        self.coming = None  # seconds till he's at the door
        self.pounding = None  # seconds he's been at it
        self.next_pound = 0.0
        self.held_off = False  # whether you got out of the window while he was at it
        self.sieged = False  # whether he's pounded on his own door today
        self.songs = set()  # the DECtalk songs that have had points today
        self.has_dectalk = None  # whether DECtalk is here, once somebody's asked

    @property
    def busy(self):
        """Whether he's on his way, or at the door."""
        return self.coming is not None or self.pounding is not None

    # ----------------------------------------------------------------- the machine

    def roll(self):
        s = self.school
        if self.pounding is not None:
            s.app.say("Not with him on the other side of it.")
            return
        s.engine.fx("vending", **s.heard(MACHINE, 0.0, 0.9))
        if self.barricade:
            self.barricade = False
            s.app.say("You rock it back, foot by foot, to where it was.")
            return
        self.barricade = True
        story.event(s, "barricade")
        s.soon(3.6, lambda: s.engine.fx("barricade", **s.heard(DOOR, 0.0, 0.9)))
        first = ""
        if not self.rolled:
            self.rolled = True
            s.day.score += BARRICADE
            first = f" {BARRICADE} points."
        s.app.say(f"You pull the plug and rock it, foot by foot, cans sliding about inside, till it's flat against the door. Nobody's getting in.{first}")
        s.quip("barricade", 0.8, later=4.5)

    # ----------------------------------------------------------------- the PA

    def microphone(self):
        self.school.let_go_of_keys()
        self.school.app.push(Console(self), sound=False)

    def dectalk(self):
        """fn(text, seed) -> DECtalk saying it, from the user's NVDA add-ons, or None."""
        app = self.school.app
        grown = app.grownup
        if not (grown and app.setting("nvda_synths") and getattr(grown, "voices", None)):
            return None
        if self.has_dectalk is None:
            self.has_dectalk = "dectalk" in grown.voices()
        return (lambda text, seed: grown(text, "synth:dectalk", seed)) if self.has_dectalk else None

    def on_air(self, text, make, name):
        s = self.school
        s.app.spoke(text)
        kind, sung = "", None
        if dectalk.markup(text):
            sung = dectalk.check(text)
            singer = self.dectalk()
            if sung.errors:
                kind = "error"
                story.event(s, "pa_error")
                s.app.say(f"Command error: {sung.errors[0]}.", interrupt=False)
                text = "Command error."  # DECtalk's own words when it can't read it
                make, name = singer or make, "DECtalk"
            elif singer is None:
                s.app.say("That's for DECtalk, and it isn't here. It comes from your NVDA add-ons, with NVDA synths on in the main menu.")
                return
            else:
                kind, make, name = ("song" if sung.song else "dectalk"), singer, "DECtalk"
        if make is None:
            s.app.say(f"Over the PA: {text}")
            self.went_out(name)
            self.sang(sung, text)
            story.event(s, "pa", text=text)
            self.react(text, kind, 0.5)
            return
        self.lines.append((s.reader.slow(render, s.app, make, text, s.rng.randrange(1 << 32), *self.sound_room()), text, name, kind, sung))

    def sound_room(self):
        """The room the speakers ring, and where they are."""
        return "school", speakers()

    def sang(self, sung, text):
        """Points for a song DECtalk got through without a command error, once a day for each."""
        if not sung or not sung.song or text in self.songs:
            return
        self.songs.add(text)
        points = sung.points()
        self.school.day.score += points
        self.school.app.say(f"A clean DECtalk song, {sung.notes} notes. {points} points.", interrupt=False)
        story.event(self.school, "pa_song", song=text)

    def react(self, text, kind, after):
        """The hallway, through his door: a kid or two for each thing they heard, one after another, each at their own speed."""
        s = self.school
        if s.room != self.room:
            return
        groups = reactions(text, kind)
        if groups == [ANYTHING] and s.rng.random() < 0.4:
            return
        kids = s.rng.sample(crowd.anybody(), min(len(crowd.anybody()), 4))
        lines = []
        for group in groups[:3]:
            lines += s.rng.sample(group, min(len(group), 2 if len(groups) == 1 else 1))
        at = after
        for kid, line in zip(kids, lines):
            s.soon(at, lambda kid=kid, line=line: self.shout(kid, line))
            at += s.rng.uniform(0.5, 1.1)

    def shout(self, kid, line):
        s = self.school
        if s.room != OFFICE:
            return
        x = DOOR - s.rng.uniform(1.2, 3.0)  # out in the hallway, the other side of the door
        if not s.app.classmate:
            s.app.say(line, interrupt=False)
            return
        speed = s.rng.randint(*SHOUTS)
        sound = said_by(s.reader.kid(s.app.classmate, line, kid, 0, speed, s.rng.randrange(1 << 32), 1), s.name(kid), line)
        s.add_voice((sound, s.room, x, 0.0, 0.4 * s.app.setting("kids"), kid, s.now))

    def went_out(self, name):
        """A line has just gone out over the whole school."""
        s = self.school
        self.said += 1
        story.event(s, "pa_voice", voice=name)
        self.as_him = self.as_him or name == "Doing the principal"
        if self.said == 1:
            s.day.score += FIRST
            rep.gain(s, rep.PA_LINE)
        elif self.said <= MOST:
            s.day.score += EACH
        if not self.busy:
            self.coming = s.rng.uniform(*COMING)
            if s.day.goose > 0:  # you sent him off after vapes, and he heard it from there
                self.coming += FAR.get(s.day.goose_at, 10.0)
                s.day.goose = 0.0
                from .school import TYLER

                s.soon(2.5, lambda: s.app.phone.arrive(TYLER, HEARD_IT))
            p = s.principal
            if p:
                p.room = "coming"  # on his way, and nowhere you can hear him till he's here
            points = FIRST if self.said == 1 else EACH if self.said <= MOST else 0
            s.soon(1.5, lambda: s.app.say(f"{f'{points} points. ' if points else ''}Somewhere in the building, hard shoes start running.", interrupt=False))
            s.quip("on_air", 0.6, later=3.0)

    def update(self, dt):
        self.play_lines()
        self.him(dt)

    def play_lines(self):
        """The next line, once the last is over and it's made."""
        s = self.school
        if self.lines and s.now >= self.until and self.lines[0][0].done():
            sound, text, name, kind, sung = self.lines.pop(0)
            try:
                made = sound.result()
            except Exception:
                made = None
            if made is not None:
                s.engine.play_made(made, gain=0.9 * s.app.setting("kids"), pos=None, looping=False)
                seconds = getattr(made, "seconds", 2.0)
                s.app.heard("The PA", SINGING if kind in ("song", "dectalk") else text, seconds)
                self.until = s.now + seconds
                self.react(text, kind, seconds + 0.4)
            self.went_out(name)
            self.sang(sung, text)
            story.event(s, "pa", text=text)

    def him(self, dt):
        if self.coming is not None:
            self.coming -= dt
            if self.coming <= 0:
                self.coming = None
                self.at_the_door()
        elif self.pounding is not None:
            self.pounding += dt
            self.next_pound -= dt
            if self.pounding >= SIEGE:
                self.broken_in()
            elif self.next_pound <= 0:
                self.pound()

    # ----------------------------------------------------------------- him

    def at_the_door(self):
        s = self.school
        if s.room != OFFICE:
            self.gave_up()
            return
        if not self.barricade:
            self.caught(CAUGHT, "The door opens. The principal is standing in it.")
            return
        self.pounding = 0.0
        self.sieged = True
        s.app.say("The handle turns. The door opens an inch, and hits the vending machine.", interrupt=False)
        self.pound()

    def pound(self):
        s = self.school
        self.next_pound = s.rng.uniform(*POUND)
        s.engine.fx("pound", **s.heard(DOOR - 0.6, 0.0, 0.9))
        s.talk("principal", s.fresh(YELLING), DOOR - 0.6, 0.0, 0.8)

    def broken_in(self):
        s = self.school
        s.engine.fx("vending", **s.heard(DOOR, 0.0, 1.0))
        self.barricade = False
        story.event(s, "pa_forced")
        self.caught(BROKE_IN, "Keys, a lot of them. The janitor and the principal put their shoulders into it, and the vending machine goes over.")

    def caught(self, points, how):
        s = self.school
        self.calm_down()
        s.close_menus()
        s.held.clear()
        s.day.lose(points)
        story.event(s, "pa_caught")
        s.talk("principal", s.fresh(TAKES_IT), DOOR + 1.0, 0.0, 0.8)
        s.app.say(f"{how} He takes the microphone. You lose {points} points.", interrupt=False)
        s.quip("caught", 0.7, later=2.0)
        s.soon(3.5, self.walked_out)

    def walked_out(self):
        s = self.school
        if s.room != OFFICE:
            return
        if s.day.should_be_in_class() and not s.lesson:
            s.go_to_class("The principal walks you to class. ")
            return
        news = s.go_through("school")
        s.app.say(f"He walks you out. {s.level.name}. {news}".strip())

    def gave_up(self):
        """He got here, and there's nobody in his office."""
        self.calm_down()

    def calm_down(self):
        s = self.school
        self.coming = self.pounding = None
        self.lines = []
        p = s.principal
        if p and p.room in ("coming", OFFICE):
            p.room = "away" if s.away_today() else p.home
            p.calm = max(p.calm, 20.0)
            p.x = max(p.left, p.right, key=lambda x: abs(x - s.x))

    def out_the_window(self):
        """You're going out of his window. If he's at the door, he gets in to an empty office."""
        s = self.school
        self.lines = []
        if self.pounding is not None:
            self.held_off = True
            story.event(s, "pa_window")
            s.day.score += HELD_OFF
            s.app.say(f"Behind you the door gives, and the vending machine goes over. He's got his office back, and nobody in it. {HELD_OFF} points.", interrupt=False)
            self.barricade = False
            self.calm_down()
        elif self.coming is not None:
            self.gave_up()

    def walked_off(self):
        """Out of his door before he got here."""
        self.lines = []
        if self.coming is not None:
            self.gave_up()
            self.school.app.say("Hard shoes run past the other way. He gets to his office, and there's nobody on his PA.", interrupt=False)
