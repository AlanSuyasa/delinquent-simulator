"""The hospital game's window and main loop, with this game's own settings."""

import json
import random
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

from medbox_engine.app import App
from medbox_engine.menu import Menu, TextEntry

from . import buffers, vapes
from .places import yours
from .subtitles import KEPT, Captions, Log, Subtitles

SETTINGS_FILE = yours() / "settings.json"

DEFAULT_SETTINGS = {
    "master": 0.6,
    "interface": 0.5,
    "room": 1,  # which of bench.ROOMS you hear everything in
    "vape": 0,
    "coughs": 1,  # long pulls make you cough
    "strength": 0.5,  # how hard you tap
    "effort": 0.5,  # sneaking to running
    "kids": 0.65,  # how loud everybody's voices are
    "adults": 0.8,
    "hum": 0.5,  # how loud the rooms are when nobody is making any noise
    "graphics": 1,  # stick figures, for whoever's watching
    "text_mode": 0,  # what the screen reader says and what people say to you, as subtitles
    "screen_reader": 1,  # whether anything is read out
    "best_science": 0,
    "best_day": 0,
    "breath": 100,  # of a classmate's whisper: 100 has no voice in it, only breath
    "dreams": 1,  # 0 never, 1 some nights, 2 every night
    "real_steps": 2,  # recorded footsteps: 0 never, 1 after a hit of the Geek Bar or a kretek till it's gone, 2 always
    "cerence": 1,  # Paige and Alena with Cerence's Samantha, from the user's NVDA add-on, if it's there
    "nvda_synths": 1,  # old technology with the SSI 263 and the like, from the user's NVDA add-ons (synths.py)
    "jayden": 2,  # how much you say out loud, as Jayden: 0 nothing, 1 only in conversations, 2 a lot
    "slot": 1,  # the save slot you're playing (life.SLOTS)
    "crawls": 1,  # the story's scrolling text between acts (crawl.py)
    "skip_weeks": 1,  # Sunday night skips ahead to the week before the next birthday or holiday (moments.flash_forward)
    "story_done": 0,  # whether you've finished the story, in any save: that opens the debug menu (the user)
    "asked_story": 0,  # whether the main menu has asked if you want to try mission mode
    "achievements": [],  # the ones you have, across every save (achievements.py)
    "tallies": {},  # how far along you are with the ones that count up
    "achievements_on": 1,
}

TOKE = 0.13  # how high a second of the yart gets you
MOST = 1.2
SWEET = (0.12, 0.5)  # the sweet spot
SWIMMY = 0.7

BABBLE = 36.0  # seconds of the hallway's chatter before it goes round again
QUIET = 30.0  # seconds before anybody can say what somebody just said
NICOTINE = 0.07  # how much of it is in a second of the Geek Bar
WATERING, SICK = 0.7, 1.0  # when your mouth waters, and when it's too late
# How loud each room's air is. The bathroom fan is the loudest,
# but any more than this and it overloads by itself with the volume all the way up.
HUMS = {"hallway": 0.2, "classroom": 0.42, "bathroom": 0.5, "office": 0.36, "cafeteria": 0.4, "music": 0.26, "house": 0.28, "street": 0.2, "night": 0.24, "chicken": 0.5, "guitar": 0.4, "gym": 0.4}


class DelinquentApp(App):
    caption = "High school delinquent simulator"
    preach = None  # fn(text, from fire, to fire, seed) -> a sound: delinquent_engine.preach
    grownup = None  # fn(text, "principal" or "tvi", seed) -> a sound, by Klattara
    ping = None  # fn(pitch) -> your friend's ping, to loop
    babble = None  # fn(lines, seconds, seed) -> a room full of kids talking, to loop
    babble_sound = None  # one of those, once it's made
    babble_coming = None  # and while it's being made
    embosser = None  # fn(seconds, seed) -> the braille embosser at work
    room_tone = None  # fn(name, seed) -> the hum of an empty room, to loop
    beat = None  # fn("west" or "east", seed) -> eight bars
    puff = None  # fn(vape, seconds, seed) -> somebody in a stall hitting one
    combo = None  # fn(seed) -> Dr. McMillan's band, to loop
    made = None  # fn(fx name, seed) -> that sound, to loop
    song_file = None  # fn(path) -> a sound file as a sound
    muffle = None  # fn(sound, hz) -> it through a wall
    scratch = None  # fn(sound, start, moves, fader, seed) -> a scratch on the decks (dj.py)
    g722 = None  # fn(sound) -> it as a call hears it, through G.722 (FaceTime)
    pa = None  # fn(sound, room, [(metres, side, through a wall)], seed) -> it, over the school's speakers
    classmate = None  # fn(text, who, breath, speed, seed) -> a sound, or None if ReLoq C wasn't built in
    has_synths = False  # whether any of synths.CAST's NVDA synths were found
    has_cerence = False  # whether Cerence was found in NVDA's add-ons (cerence.py)

    sounder = None  # fn(beat, bass, lead, notes, bpm, ending, cough, pa, seed) -> the news sounder
    sounder_parts = None  # fn() -> the names of the beats, basses, leads and endings
    phone = None  # your Phone, once you're out of bed
    ghost = False  # whether nobody at school can catch you, from the debug menu
    undo = None  # your save, as it was before you opened that

    def __init__(self, *args):
        self.subtitles = Subtitles()
        self.captions = Captions(self.subtitles)
        self.said_lately = deque(maxlen=KEPT)  # what everybody said, the newest last
        from .buffers import Buffers

        self.buffers = Buffers()  # everything said, to read back (buffers.py, as the car wash simulator's)
        self.stopped = None  # when you stopped the world to read those, if you have
        self.let_go = []  # the keys you've let go of since
        self.picture = None  # once there's a window
        self.unpainted = 0.0  # seconds since it was last drawn
        self.broken = False  # whether drawing went wrong, in which case the game goes on without it
        super().__init__(*args)
        self.high = 0.0  # how much of the yart you feel, 0 to MOST
        self.rising = 0.0  # what hasn't hit you yet
        self.swum = 0.0  # what the engine was last told
        self.nic = 0.0  # nicotine, 0 up to SICK
        self.sick = None  # seconds until you throw up
        self.hd = None  # the Geek Bar or kretek whose hit made the steps real, till it's gone (as in the anime's episode 7)
        self.real = None  # what the engine was last told about real steps
        self.hums = {}  # room -> its hum, being made
        self.humming = {}  # room -> [sound id, how loud]
        self.maker = None
        self.clock = 0.0
        self.spoken = {}  # what the kids have said -> when, by that clock
        self.background += [DelinquentApp.feel_it, DelinquentApp.air]
        from . import life

        life.slot[0] = max(1, min(life.SLOTS, int(self.settings.get("slot", 1))))
        self.global_keys = {**self.global_keys, "delete": DelinquentApp.debug, "f3": DelinquentApp.flip_text_mode, "f5": DelinquentApp.flip_speech, "ctrl+u": DelinquentApp.stop_the_world, "ctrl+y": DelinquentApp.tell_time}

    def say(self, text, interrupt=True, buffer="Game"):
        """buffer: which message buffer it's kept in, when it's news (not interrupt): Game, Phone or Dialog."""
        if not interrupt:  # news, and not something you were looking through
            if text and self.stopped is None and not text.isdigit() and not self.buffers.add(buffer, text):
                self.subtitles.say(text, interrupt)
                self.remember(text)
                return  # that buffer's muted: kept, not spoken
            self.remember(text)
        if self.setting("screen_reader"):
            super().say(text, interrupt)
        self.subtitles.say(text, interrupt)

    def read_back(self, text):
        """Reading back a buffer: said, but not kept again."""
        if self.setting("screen_reader"):
            super().say(text, True)
        self.subtitles.say(text, True)

    def tell(self, text):
        """Say something that happened to you, and keep it to read again."""
        self.say(text)
        self.remember(text)
        if text and self.stopped is None:
            self.buffers.add("Game", text, speak=False)

    # ----------------------------------------------------------------- what everybody said

    def remember(self, text):
        if text and self.stopped is None and not text.isdigit():
            self.said_lately.append(text)

    def heard(self, name, words, seconds=0.0, aimed=True):
        """Somebody just said this out loud. If it's `aimed` at you, it goes on the screen too."""
        self.remember(f"{name}: {words}")
        self.buffers.add("Dialog", f"{name}: {words}", speak=False)
        if aimed:
            self.captions.add(name, words, seconds)

    def stop_the_world(self):
        """Everything stops halfway through whatever it was doing, and you can read what was said."""
        if self.stopped is not None:
            self.carry_on()
            return
        log = Log(list(self.said_lately))
        self.stopped = time.monotonic()
        self.let_go = []
        self.engine.frozen = True
        self.stack.append(log)
        log.enter(self)

    def carry_on(self):
        """From exactly where it was. Whatever is underneath never knows."""
        late = time.monotonic() - self.stopped
        self.timers = [(when + late, fn) for when, fn in self.timers]
        self.stopped = None
        self.stack.pop()
        self.engine.frozen = False
        self.say("Carrying on.")
        for key in self.let_go:
            self.key_up(key)

    def tell_time(self):
        """Y: what time it is, by whatever day you're in."""
        day = next((s.day for s in reversed(self.stack) if getattr(s, "day", None) is not None), None)
        if day is None:
            self.say("No clock here.")
            return
        life = getattr(day, "life", None)
        when = ""
        if life is not None and getattr(life, "weekday", ""):
            from . import dates

            when = f"{life.weekday}, {dates.spoken(dates.of(life))}, " if hasattr(life, "began") else f"{life.weekday}, "
        self.say(f"{when}{day.time()}.")

    def typing(self, letter="y"):
        """Whether Y (or U) is a letter, or a note, to whatever you're doing."""
        top = self.stack[-1] if self.stack else None
        if isinstance(top, Menu):
            return any(item.label.lower().startswith(letter) for item in top.items) or letter in (top.hotkeys or {})
        return isinstance(top, TextEntry) or getattr(top, "types", False)

    def dropped(self, path):
        """An add-on file dropped on the window: Cerence from your own copy (addons.py)."""
        if path.lower().endswith(".nvda-addon"):
            from . import addons

            addons.given(self, path)
        else:
            self.say("The game only takes NVDA add-on files.")

    def key_down(self, key):
        if self.stopped is not None:
            if key.name in ("f3", "f5"):
                super().key_down(key)
            else:
                self.stack[-1].key(self, key)
        elif key.name == "u" and not (key.ctrl or key.alt or key.repeat or self.typing("u")):
            self.stop_the_world()
        elif key.name == "y" and not (key.ctrl or key.alt or key.repeat or self.typing()):
            self.tell_time()
        elif not (key.ctrl or key.alt or self.typing()) and buffers.key(self, key):
            pass
        else:
            super().key_down(key)

    def key_up(self, key):
        if self.stopped is not None:
            self.let_go.append(key)
        else:
            super().key_up(key)

    def tick(self, dt):
        if self.stopped is None:
            super().tick(dt)

    def flip_text_mode(self):
        on = not self.setting("text_mode")
        self.set_setting("text_mode", int(on))
        self.say(f"Text mode {'on' if on else 'off'}.")

    def set_speech(self, on):
        self.set_setting("screen_reader", int(on))
        if not on:
            self.speech.stop()

    def flip_speech(self):
        """From anywhere, because if you turned it off by mistake you can't hear a menu."""
        on = not self.setting("screen_reader")
        self.set_speech(on)
        self.say(f"Speech {'on' if on else 'off'}.")

    # ----------------------------------------------------------------- the picture

    def window_size(self, pygame):
        from .picture import window_size

        return window_size(pygame.display.get_desktop_sizes()[0][1])

    def paint(self, pygame, screen, dt):
        """Thirty times a second is plenty for people who don't move their legs."""
        self.subtitles.update(dt)
        if self.stopped is None:
            self.captions.update(dt)
        self.unpainted += dt
        if self.broken or self.unpainted < 0.03:
            return
        dt, self.unpainted = self.unpainted, 0.0
        try:
            if self.picture is None:
                from .picture import Picture

                self.picture = Picture(self, pygame, screen)
            self.picture.draw(dt if self.stopped is None else 0.0)
        except Exception as e:  # whoever's playing can't see it anyway
            self.broken = True
            print(f"the picture broke: {e!r}")

    def cloud(self, x, height, seconds, late=0.0):
        """Somebody other than you breathes out."""
        if self.picture:
            self.picture.puff(x, height, seconds, late)

    # ----------------------------------------------------------------- everything else

    def debug(self):
        from . import debug

        debug.toggle(self)

    def start_babble(self):
        """Have the hallway's chatter made, once. It takes seconds, so it starts at the main menu."""
        if self.babble and not self.babble_coming:
            from . import talk
            from .science import SLOW

            lines = random.sample(talk.BACKGROUND, len(talk.BACKGROUND))
            self.babble_coming = SLOW.submit(self.babble, lines, BABBLE, random.randrange(1 << 32))

    def spoke(self, text):
        """Somebody just said this. Nobody else gets to for a while."""
        self.spoken.pop(text, None)  # so that they stay in order
        self.spoken[text] = self.clock

    def fresh(self, chats, lines=lambda chat: chat):
        """The ones with nothing in them that anybody has said lately."""
        return [c for c in chats if all(self.clock - self.spoken.get(t, -QUIET) >= QUIET for t in lines(c))]

    def fresh_or_oldest(self, lines):
        """The lines nobody has said lately, or if that's none of them, the one from longest ago."""
        return self.rested(self.fresh(lines, lambda t: [t]), lambda t: [t]) or [next(t for t in self.spoken if t in lines)]

    def rested(self, chats, lines=lambda chat: chat):
        """The ones nobody has ever said, or if there are none, the quarter of them from longest ago.
        Picking from all of them brings some back again and again, before others have had a turn."""
        new = [c for c in chats if any(t not in self.spoken for t in lines(c))]
        return new or sorted(chats, key=lambda c: min(self.spoken[t] for t in lines(c)))[: (len(chats) + 3) // 4]

    def toke(self, vape, seconds):
        """Some of a pull. Nicotine only makes you quick, and then sick."""
        nicotine = vape in vapes.VAPES and not vapes.thc(vape)
        if nicotine or vape == "kretek":
            self.hd = vape
        if nicotine:
            before, self.nic = self.nic, self.nic + NICOTINE * seconds
            if before < WATERING <= self.nic:
                self.engine.fx("gurgle")
                self.say("Your mouth is watering. Slow down.", interrupt=False)
            elif self.nic >= SICK and self.sick is None:
                self.sick = 2.5
                self.engine.fx("gurgle")
                self.say("Oh no.", interrupt=False)
        if vapes.thc(vape):
            self.rising = min(MOST - self.high, self.rising + TOKE * seconds)

    def sober_up(self, by=1.0):
        """Take away this share of it."""
        self.high *= 1.0 - by
        self.rising *= 1.0 - by
        self.nic *= 1.0 - by

    def quick(self):
        """How much faster you walk with nicotine in you."""
        return 1.0 + 0.5 * min(1.0, self.nic)

    def top(self, name):
        """The nearest thing you're in that has one of these."""
        return next((getattr(s, name) for s in reversed(self.stack) if hasattr(s, name)), None)

    def air(self, dt):
        """The room you're in, going round and round under everything."""
        if not self.room_tone:
            return
        here = self.top("tone")
        if here and here not in self.hums:
            self.maker = self.maker or ThreadPoolExecutor(1)
            self.hums[here] = self.maker.submit(self.room_tone, here, random.randrange(1 << 32))
        if here and here not in self.humming and self.hums[here].done():
            self.humming[here] = [self.engine.play_made(self.hums[here].result(), 0.0, None, looping=True), 0.0]
        for room, h in list(self.humming.items()):
            want = HUMS[room] * self.setting("hum") if room == here else 0.0
            step = dt * 1.2
            now = max(h[1] - step, min(h[1] + step, want))
            if now == h[1] and now:
                continue
            h[1] = now
            if now <= 0 and room != here:
                self.engine.stop(h[0])
                del self.humming[room]
            else:
                self.engine.sound_gain(h[0], now)

    def focus(self):
        """What a hit is worth: more while you're in the sweet spot."""
        return 1.5 if SWEET[0] <= self.high <= SWEET[1] else 1.0

    def spent(self, vape):
        """That one's gone: if it made the steps real, they aren't any more."""
        if self.hd == vape:
            self.hd = None

    def real_steps(self):
        mode = int(self.setting("real_steps"))
        if mode == 1 and self.hd:
            day = self.top("day")
            if day and not day.works(self.hd):
                self.hd = None
        return mode == 2 or (mode == 1 and self.hd is not None)

    def feel_it(self, dt):
        """It comes on over a few seconds, and wears off over a minute or two."""
        real = self.real_steps()
        if real != self.real and hasattr(self.engine, "set_real_steps"):
            self.engine.set_real_steps(real)
        self.real = real
        self.clock += dt
        self.nic = max(0.0, self.nic - dt / 90.0)
        if self.sick is not None:
            self.sick -= dt
            if self.sick <= 0:
                self.sick, self.nic = None, 0.1
                threw_up = self.top("threw_up")
                if threw_up:
                    self.engine.vape_release()
                    self.engine.fx("hurl")
                    threw_up()
        before = self.high
        up = min(self.rising, 0.16 * dt)
        self.rising -= up
        self.high = max(0.0, self.high + up - dt / 90.0 * (up <= 0))
        if before < SWEET[0] <= self.high:
            self.say("You feel focused.", interrupt=False)
        elif before < SWIMMY <= self.high:
            self.say("Everything is swimming.", interrupt=False)
        swim = min(1.0, self.high)
        if abs(swim - self.swum) > 0.004 or (swim == 0) != (self.swum == 0):
            self.swum = self.engine.swim = swim

    def load_settings(self):
        self.settings = dict(DEFAULT_SETTINGS)
        self.first_run = not SETTINGS_FILE.exists()
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            self.settings.update({k: v for k, v in saved.items() if k in DEFAULT_SETTINGS})
        except (OSError, ValueError, AttributeError):
            pass

    def save_settings(self):
        try:
            SETTINGS_FILE.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        except OSError as e:
            print(f"could not save settings: {e}")
