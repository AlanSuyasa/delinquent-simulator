"""The De Facto (the user, 2026-12-28: "It's literally just a nightclub except people under 21 are
allowed... So it's just vapes instead of alcohol basically. It was opened by big mark").

At the end of the strip, before the fence. A bouncer at the door who cards you to make sure you're
NOT twenty one. Inside: the beat, our own, never anybody's song; a vape bar where Gary from the
smoke shop works nights and doesn't card anybody, because that's the point; a dance floor; the
stage, for a gig once a night once you've got something to play; Big Mark himself; and a velvet
rope for the VIP couch, which is a rep perk.
"""

from . import arcade_crowd, career, paige, places, rep, story, vapes
from .closet import Gadget
from .science import pick

DEFACTO = "defacto"
DOOR_AT = 140.0  # on the strip
BAR_AT, FLOOR_AT, STAGE_AT, MARK_AT, VIP_AT = 6.0, 12.0, 18.0, 22.0, 26.0
BUSK_AT = 64.0  # the corner on the strip, past the shopping cart
COVER = 100  # points at the door, unless you're somebody
VIP = 500  # points for the rope
MOCKTAIL = 60  # points at the bar, unless you're somebody
VIP_LEVEL = 3  # rep level that gets you past the rope for nothing
LIST_LEVEL = 2  # rep level that gets you on the list: no cover
BEAT = 60.0 / 124.0  # seconds between kicks: the engine's club::TEMPO
MUSIC, UNDER = 0.55, 0.15  # how loud the beat is, and under a gig
OUTSIDE = 0.5  # the beat through the wall, out on the strip
HEARD_FROM = 45.0  # metres up the strip you start to hear it
DANCE_KICKS, ON_BEAT = 16, 0.11  # kicks to a dance, and how close counts
# Your own music (the user, 2026-12-29: "id rather have my own music, i have some turntablism
# stuff"; "a music folder inside the game that I can put stuff in"): any sound files in the music
# folder in the game's folder play in the De Facto in place of the made beat, shuffled, one after
# another, and on Savory's decks. Through the wall on the strip you hear them muffled. With them
# on there's no beat to keep, so the dance floor is just dancing.
SONGS = [places.music()]
THROUGH_THE_WALL = 380.0  # Hz
DANCE_POINTS = 8  # for each kick you hit
CLUB_HITS, CLUB_HIT_REP = 25, 2  # points and rep for a hit in here
HIT_REP_A_DAY = 10
COUCH = 50  # points, once a day, for sitting on the VIP couch
WRISTBAND = 7  # days a paid VIP wristband is good for
BOTTLES, BOTTLE_POINTS, BOTTLE_REP = 200, 150, 10  # bottle service: mocktails, with sparklers
SHOUT_POINTS, SHOUT_REP = 100, 15  # Big Mark shouts you out on the mic
TRENT_VOICE = 3  # a ReLoq C kid: never 1 or 2
TRENT_GIVES = (200, 500)  # points, once a day: his dad owns three car washes
VIP_HITS = 2  # a hit in VIP is worth this many of one on the floor
VIP_HEADLINER = 1.5  # a VIP's gig pays this much more: Big Mark books you as the headliner

CARDS = ["Lemme see some ID. Seventeen? Good. Go head.",
         "ID. Sixteen. Perfect. You the target audience.",
         "How old you is? Don't lie to me. Fifteen? Great. Go on in."]
FAKE = ["This say you twenty two. Get outta here grandpa. I'm playing. Put that away before Big Mark see it.",
        "Twenty two? This a club for kids. Who made this? Ricky made this. Put it away."]
ON_THE_LIST = ["You on the list. Big Mark put you on the list himself.", "Oh you good. Go head. People talk about you."]
NO_CASH = ["Hundred point cover little man. No cover no dance.", "It's a hundred. I don't take no IOUs. I'm old."]
GARY = ["Oh. It's you. Yes I work here too. Rent's high.",
        "Here I don't card anybody. Here not being twenty one is the point. I'm still getting used to it."]
MARK = {
    "Why'd you open this place?": [
        "When I was your age it wasn't nowhere to go. You stood in a parking lot. So I made somewhere that ain't a parking lot.",
        "Cause every club in this town want you to be twenty one. You know what twenty one year olds do? Nothing. Y'all dance.",
    ],
    "What are the rules?": [
        "No alcohol. Vapes fine. Fights not fine. Unless it's a dance battle. Dance battles encouraged.",
        "Be nice to Gary. He had a long day. He had a long life.",
        "If somebody bothering you you tell me. I'm the biggest thing in here. That's on purpose.",
    ],
    "Can I play here?": [
        "If you got something to play the stage yours. Once a night. If they like you I'ma pay you.",
        "Bring a guitar. Bring a keyboard. Bring anything but a recorder. I had a bad experience.",
    ],
    "Who's on the decks?": [
        "That's me. It's a laptop. I press space. Don't tell nobody.",
        "The beat? I made it. In my kitchen. Took me a week. My wife hate it.",
    ],
    "How's business?": [
        "We sell more water than anything. Water and mocktails. I'm basically a juice bar with a subwoofer.",
        "It's good. The cops come by every Friday to check it ain't a real club. Then they stay for the wings.",
    ],
}
KIDS = [
    "This song go so hard. It's the same song. It been the same song all night. It go so hard.",
    "Big Mark said I can't dance on the speaker. I'ma dance near the speaker.",
    "Who got a Geek Bar? Somebody got a Geek Bar. I can smell blue razz.",
    "My mama think I'm at a study group. This a study group. We studying the dance floor.",
    "Bruh the bass so loud my phone keep vibrating. Ain't nobody calling me. It's the bass.",
    "Gary made me a mocktail with a lil umbrella. I'ma keep the umbrella forever.",
    "I ain't dancing. I'm moving in a way that suggest dancing.",
    "It's a kid from the arcade in the VIP. How. He twelve. He twelve and he in VIP.",
    "That's the cane kid? Bruh he got more rhythm than me. He can't even see the floor.",
    "Everybody make a circle! Somebody get in the circle! Not me!",
    "Who told the DJ it's my birthday? It ain't my birthday. Okay it's my birthday now.",
    "Big Mark just picked a kid up and moved him like a lamp.",
    "This the best night of my life and it's four in the afternoon.",
    "I lost my shoe. I ain't looking for it. That's the club shoe now.",
    "The water free here. I had eleven. I'm the most hydrated person in the state.",
    "Bruh the drop! Wait for the drop! That wasn't the drop. That was a sneeze.",
]
MATES = {
    "marcus": ["Everybody here bruh. Everybody. I seen three teachers kids. I'm writing it down.",
               "Big Mark let me hold the door for a minute. I ain't never felt power like that."],
    "aaliyah": ["Somebody bet me I wouldn't dance on the stage. Somebody finna lose five dollars.",
                "This my song. I don't know what it's called. It's mine now."],
    "ethan": ["I can tell you exactly which speaker blown. The left one. Don't nobody believe me.",
              "Big Mark laptop from 2014. I offered to fix it. He said it ain't broke it's vintage."],
    "brianna": ["The kick drum on every beat. Every beat. It's like marching band but don't nobody yell at you.",
                "Don't tell the section I'm here. They think I'm home doing long tones."],
    "jordan": ["Coach said dancing is cardio. So this count. This practice.",
               "I been dancing for a hour. I ain't tired. I'm lying. I'm so tired."],
    "nate": ["It ain't no hall monitoring in a club. I checked. I'm just standing here like a regular person.",
             "Somebody finna fall off that stage. I'ma be so right."],
}
PAIGE = ["I've never been to a club. It's so loud. I love it. Don't tell my mom.",
         "Gary made me a mango mocktail. I didn't even ask. How did he know.",
         "I don't really dance. I kind of bounce. Is bouncing okay?"]
PAIGE_MINE = ["Dance with me. Badly. We'll be bad together.",
              "Everybody's looking at us. I don't even care.",
              "This is the best date. Even the part where I stepped on your foot."]
DANCED = ["Ayo the cane kid can dance!", "Circle! Circle! Get around him!", "Okay okay okay he's on beat!", "Big Mark nodding! Big Mark don't never nod!"]
OFF_BEAT = ["He dancing to a different song.", "Bruh is that the worm? He okay?", "It's okay! Feel it!"]
HIT_LINES = ["Ayo! Look at that cloud!", "He fogging up the dance floor!", "That's a lot of vape for a lil dude!",
             "Big Mark gon have to open a window!"]
SHOUT_OUTS = ["Shout out to my VIP over there! The cane kid! Everybody say what's up!",
              "Hold on hold on. VIP in the building. My man right there. Make some noise!",
              "This one for my VIP. He know who he is. Y'all know who he is now."]
BOTTLE_CROWD = ["Ayo who got bottle service?", "Sparklers! He got sparklers!", "Them mocktails. That's still so hard.", "I wanna be him so bad."]
TRENT = ["My dad own three car washes. Here. Don't tell him. He won't notice.",
         "Money boring. You ain't boring. Take this.",
         "I'm Trent. I'm in VIP every night. My parents think I'm at tennis."]
VIP_HIT_LINES = ["VIP fogging up the whole back!", "That cloud came out of VIP like a dragon!", "Ayo the VIP is smoking out the VIP!"]
GIG_LINES = {
    0: "Big Mark takes the mic. Okay. That happened. Let's hear it for trying y'all.",
    1: "Big Mark takes the mic. Aye. They ain't boo. That's something. Give it up.",
    2: "Big Mark takes the mic. Make some noise for my man right there.",
    3: "Big Mark takes the mic. De Facto! Y'all heard that? That's what I opened this place for.",
}


def wristband(life):
    return life.vip.get("until", 0) >= life.day


def vip_done(life, thing):
    return life.vip.get("day") == life.day and thing in life.vip.get("done", [])


def vip_did(life, thing):
    if life.vip.get("day") != life.day:
        life.vip["day"], life.vip["done"] = life.day, []
    life.vip["done"].append(thing)
    life.save()


class DanceCrowd(arcade_crowd.Crowd):
    kids, mate_lines, machines = KIDS, MATES, []
    spots = [3.0, 9.0, 15.0, 24.0, 28.0]
    span = (2.0, 28.0)

    def paige_lines(self, mine):
        return PAIGE_MINE if mine else PAIGE

    @property
    def saturday(self):
        return self.yells == arcade_crowd.BUSY["Saturday"][1]


class Dance(Gadget):
    """Space on every kick. It knows when the beat started."""

    def __init__(self, scene):
        super().__init__(scene)
        self.kicks = self.good = 0
        self.next_kick = None
        self.pressed = False

    def enter(self, app):
        self.app = app
        app.say("The dance floor. Space on every kick. Escape steps off.")
        self.next_kick = self.scene.kick_after(self.scene.now + 1.0)

    def key(self, app, key):
        if key.repeat:
            return
        if key.name == "escape":
            self.finish()
        elif key.name == "space":
            s = self.scene
            off = min(abs(s.now - self.next_kick), abs(s.now - (self.next_kick - BEAT)))
            if off <= ON_BEAT and not self.pressed:
                self.pressed = True
                self.good += 1
                s.engine.step("concrete", "boots", 0.5, **s.heard(s.x, 0.0, 0.6))

    def work(self, dt):
        s = self.scene
        if s.now >= self.next_kick + ON_BEAT:
            self.kicks += 1
            self.next_kick += BEAT
            self.pressed = False
            if self.kicks >= DANCE_KICKS:
                self.finish()

    def finish(self):
        if self.app.stack and self.app.stack[-1] is self:
            self.app.pop(sound=False)
        self.scene.danced(self.good, max(self.kicks, 1))


def songs():
    """Your own music, if you've put any in."""
    from medbox_engine.sounds import EXTENSIONS

    found = []
    for folder in dict.fromkeys(SONGS):
        if folder.is_dir():
            found += sorted(p for p in folder.rglob("*") if p.suffix.lower() in EXTENSIONS)
    return found


class DeFacto:
    """The club, a mixin of the Strip."""

    def defacto_init(self):
        self.club = None  # [sound id, which] of the beat going, in here or through the wall
        self.club_made = {}  # which: the sound, once it's made
        self.club_started = self.now  # when the beat went round from the top
        self.club_crowd = None
        self.paid_cover = False
        self.vip = False  # past the rope
        self.best_dance = 0
        self.club_hits = 0
        self.gary_said = False
        self.playlist = songs()
        self.rng.shuffle(self.playlist)
        self.song = None  # {"path", "made" (inside, through the wall), "ids", "until"} of the one going
        self.song_next = 0

    def own_music(self):
        return bool(self.playlist) and bool(getattr(self.app, "song_file", None))
    # ----------------------------------------------------------------- the beat

    def kick_after(self, t):
        """The first kick at or after t."""
        k = -(-(t - self.club_started) // BEAT)
        return self.club_started + k * BEAT

    def beat_wanted(self):
        if self.room == DEFACTO:
            return "defacto"
        if self.room == "street" and abs(self.x - DOOR_AT) < HEARD_FROM:
            return "defacto_out"
        return None

    def club_loudness(self, which):
        if which == "defacto":
            return dict(gain=UNDER if self.app.stack and isinstance(self.app.stack[-1], career.Jam) else MUSIC, pos=None)
        return self.heard(DOOR_AT, 0.0, OUTSIDE)

    def songs_world(self, want):
        """Your music: both ways of hearing it start together, so walking in or out it doesn't
        jump. When the song's over, the next."""
        song = self.song
        if not want:
            if song:
                self.stop_song()
            return
        if song is None:
            path = self.playlist[self.song_next % len(self.playlist)]
            self.song_next += 1
            app = self.app

            def load(path=str(path)):
                inside = app.song_file(path)
                return inside, app.muffle(inside, THROUGH_THE_WALL) if app.muffle else inside

            self.song = song = {"path": path, "made": self.reader.slow(load), "ids": None, "until": 0.0}
        if song["ids"] is None:
            if not song["made"].done():
                return
            try:
                inside, outside = song["made"].result()
            except Exception as e:
                print(f"could not play {song['path']}: {e}")
                self.playlist.remove(song["path"])
                self.song = None
                return
            song["ids"] = (self.engine.play_made(inside, 0.0, None, looping=False), self.engine.play_made(outside, 0.0, None, looping=False))
            song["until"] = self.now + inside.seconds
            self.club_started = self.now
        if self.now >= song["until"]:
            self.stop_song()
            return
        inside_id, outside_id = song["ids"]
        if want == "defacto":
            self.engine.sound_gain(inside_id, self.club_loudness(want)["gain"])
            self.engine.sound_gain(outside_id, 0.0)
        else:
            heard = self.club_loudness(want)
            self.engine.sound_gain(inside_id, 0.0)
            self.engine.move_sound(outside_id, heard["gain"], heard["pos"])

    def stop_song(self):
        if self.song and self.song["ids"]:
            for i in self.song["ids"]:
                self.engine.stop(i)
        self.song = None

    def defacto_world(self, dt):
        want = self.beat_wanted()
        if self.own_music():
            self.songs_world(want)
            if self.room == DEFACTO and self.club_crowd:
                self.club_crowd.world(dt)
            return
        if self.club and self.club[1] != want:
            self.engine.stop(self.club[0])
            self.club = None
        if want and not self.club and self.app.made:
            if want not in self.club_made:
                self.club_made[want] = self.app.made(want, self.rng.randrange(1 << 32))
            heard = self.club_loudness(want)
            self.club = [self.engine.play_made(self.club_made[want], heard["gain"], heard["pos"], looping=True), want]
            self.club_started = self.now
        elif self.club:
            heard = self.club_loudness(self.club[1])
            if heard["pos"] is None:
                self.engine.sound_gain(self.club[0], heard["gain"])
            else:
                self.engine.move_sound(self.club[0], heard["gain"], heard["pos"])
        if self.room == DEFACTO and self.club_crowd:
            self.club_crowd.world(dt)

    def stop_the_beat(self):
        if self.club:
            self.engine.stop(self.club[0])
            self.club = None
        self.stop_song()

    # ----------------------------------------------------------------- the door

    def use_defacto(self):
        self.held.clear()
        day, life = self.day, self.life
        if not self.paid_cover:
            if self.fake_id and self.rng.random() < 0.5:
                self.talk("bouncer", pick(self.rng, FAKE), DOOR_AT + 1.0, 0.0, 0.8)
            if rep.has(self, LIST_LEVEL):
                self.talk("bouncer", pick(self.rng, ON_THE_LIST), DOOR_AT + 1.0, 0.0, 0.8)
            elif day.cash < COVER:
                self.talk("bouncer", pick(self.rng, NO_CASH), DOOR_AT + 1.0, 0.0, 0.8)
                return
            else:
                day.cash -= COVER
                self.talk("bouncer", pick(self.rng, CARDS), DOOR_AT + 1.0, 0.0, 0.8)
            self.paid_cover = True
        if self.go_into(DEFACTO, 1.0, "The De Facto."):
            if self.club_crowd is None:
                self.club_crowd = DanceCrowd(self, bool(getattr(self, "school", None)))
            busy = "packed, wall to wall" if self.club_crowd.saturday else "full of kids" if self.club_crowd.mates else "half full, and nobody here should be"
            self.app.say(f"The De Facto. It's dark, the bass is in your chest, and it's {busy}. The vape bar, the dance floor, "
                         "the stage, Big Mark, and the rope at the back.", interrupt=False)

    # ----------------------------------------------------------------- inside

    def use_bar(self):
        self.held.clear()
        day = self.day
        if not self.gary_said:
            self.gary_said = True
            self.talk("clerk", pick(self.rng, GARY), BAR_AT, 0.0, 0.7)

        def buy(name, vape, price):
            def fn():
                if day.cash < price:
                    return f"It's {price} points, and you have {day.cash}."
                day.cash -= price
                from .strip_places import get

                get(day, self.life, vape)
                return f"{name}. No ID. He slides it over like it's a business card."

            return fn

        def mocktail():
            if day.cash < MOCKTAIL:
                return f"It's {MOCKTAIL} points. You have {day.cash}."
            day.cash -= MOCKTAIL
            day.score += 30
            return "Juice in a fancy glass, with a little umbrella. It's very good. 30 points."

        nicotine = [(n, v, p) for n, v, p in self.club_stock() if not vapes.thc(v)]
        self.choose(
            f"The vape bar. Gary's behind it. {day.cash} points.",
            *[(f"{name}, {price} points", buy(name, vape, price)) for name, vape, price in nicotine],
            (f"A mocktail, {MOCKTAIL} points", mocktail),
            ("Water. It's free. Big Mark insists", lambda: "A cup of water. Big Mark gives you a thumbs up from across the room."),
            ("Step away", lambda: "Gary goes back to wiping the same spot."),
        )

    def club_stock(self):
        from .strip_places import stock

        return stock(self.day)

    def use_dance(self):
        self.held.clear()
        self.engine.vape_release()
        if self.own_music():
            self.free_dance()
            return
        self.app.push(Dance(self), sound=False)

    def free_dance(self):
        """To your music there's no kick to keep: you just dance."""
        self.engine.step("concrete", "boots", 0.5, **self.heard(self.x, 0.0, 0.6))
        x = FLOOR_AT + self.rng.uniform(-3.0, 3.0)
        self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, DANCED), x, 0.0, 0.8, name="Somebody")
        story.event(self, "dance", good=DANCE_KICKS, out_of=DANCE_KICKS)
        if self.best_dance >= DANCE_KICKS:
            self.app.say("You dance. The floor's yours.")
            return
        self.best_dance = DANCE_KICKS
        points = DANCE_KICKS * DANCE_POINTS
        self.day.score += points
        rep.gain(self, 5)
        self.app.say(f"You get in the middle and go. Whatever the DJ throws on you're with it. {points} points.")

    def danced(self, good, out_of):
        crowd = self.club_crowd
        x = FLOOR_AT + self.rng.uniform(-3.0, 3.0)
        if good >= out_of * 0.75:
            self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, DANCED), x, 0.0, 0.8, name="Somebody")
        elif good < out_of * 0.4:
            self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, OFF_BEAT), x, 0.0, 0.7, name="Somebody")
        points = max(0, good - self.best_dance) * DANCE_POINTS
        story.event(self, "dance", good=good, out_of=out_of)
        self.best_dance = max(self.best_dance, good)
        self.day.score += points
        words = f"You hit {good} of {out_of} kicks."
        if points:
            words += f" {points} points."
            if good >= DANCE_KICKS * 0.75:
                rep.gain(self, 5)
        self.app.say(words, interrupt=False)
        return crowd

    def use_stage(self):
        self.held.clear()
        life = self.life
        if life.gigged == life.day:
            self.talk("bigmark", "You already played tonight. Leave them wanting more.", MARK_AT, 0.0, 0.8)
            return
        mine = career.owned(life)
        if not mine:
            self.talk("bigmark", "You need something to play little man. Guitar Center a bus ride.", MARK_AT, 0.0, 0.8)
            return
        self.app.push(career.pick_instrument(self, "The stage. What do you play?", mine, self.gig, STAGE_AT), sound=False)

    def gig(self, instrument):
        life = self.life
        n = career.skill(life, instrument)
        headliner = self.vip and n >= career.OPEN_MIC
        if headliner:
            self.talk("bigmark", "Ladies and gentlemen. Straight out of VIP. Your headliner. Make some noise.", STAGE_AT, 0.0, 0.8)
        elif n < career.OPEN_MIC:
            self.talk("bigmark", "Ladies and gentlemen it's open mic. Be nice. I'm watching y'all.", STAGE_AT, 0.0, 0.8)
        else:
            self.talk("bigmark", "Ladies and gentlemen. One of my favorites. Make some noise.", STAGE_AT, 0.0, 0.8)

        def done(got, out_of):
            pay, points, gained = career.gig_pay(life, instrument, got, out_of)
            if headliner:
                pay = round(pay * VIP_HEADLINER)
            life.gigged = life.day
            career.get_better(life, instrument, career.GIG_BETTER, capped=False)
            self.day.score += pay + points
            rep.gain(self, gained)
            life.save()
            said = GIG_LINES[min(3, got * 4 // (out_of + 1))]
            self.talk("bigmark", said.split(". ", 1)[1], STAGE_AT, 0.0, 0.8)
            extra = " You sing the hook into the mic. Badly. They sing it back." if "mic" in life.gear and got else ""
            loop = " The looper keeps your riff going under the beat." if "looper" in life.gear and got else ""
            self.app.say(f"{got} of {out_of}.{extra}{loop} Big Mark hands you {pay} points. {points} points.", interrupt=False)
            story.event(self, "gig", got=got, out_of=out_of)

        career.play(self, instrument, "gig", STAGE_AT, done)

    def use_bigmark(self):
        self.held.clear()
        step = story.step_of(self.life)
        if step and step.event == "bigmark":
            story.event(self, "bigmark")
            return
        self.choose(
            "Big Mark. He's the size of a vending machine and he's wearing sunglasses indoors.",
            *[(q, (lambda q=q: self.talk("bigmark", pick(self.rng, MARK[q]), MARK_AT, 0.0, 0.8, keep=True) and None)) for q in MARK],
            ("Step away", lambda: "He nods at you. It's a big nod."),
        )

    def use_vip(self):
        self.held.clear()
        day, life = self.day, self.life
        if not self.vip:
            if rep.has(self, VIP_LEVEL):
                self.vip = True
                self.talk("bigmark", "You? You always VIP. Go on.", VIP_AT, 0.0, 0.8)
            elif wristband(life):
                self.vip = True
                self.talk("bigmark", "The wristband. Still good. Go on in.", VIP_AT, 0.0, 0.8)
            else:
                def pay():
                    if day.cash < VIP:
                        return f"It's {VIP} points, and you have {day.cash}."
                    day.cash -= VIP
                    self.vip = True
                    story.event(self, "vip")
                    life.vip["until"] = life.day + WRISTBAND
                    life.save()
                    self.close_menus()
                    self.app.say(f"Big Mark snaps a gold wristband on you. It's good for {WRISTBAND} days.", interrupt=False)
                    self.use_vip()
                    return None

                self.choose(f"The velvet rope. VIP is {VIP} points, with a wristband good for {WRISTBAND} days. Or be somebody.",
                            (f"Pay {VIP} points", pay),
                            ("Step away", lambda: "Big Mark says get your rep up little man. People have to know your name."))
                return
        self.choose(f"VIP. Quieter, a couch, a tower of chargers, and Trent. {day.cash} points.", *self.vip_things(),
                    ("Step away", lambda: "Back into the noise."))

    def vip_things(self):
        day, life = self.day, self.life

        def once(thing, fn, again):
            def go():
                if vip_done(life, thing):
                    return again
                vip_did(life, thing)
                said = fn()
                if thing != "bottles" or day.cash >= 0 and "points, and you have" not in said:
                    story.event(self, "vip_thing", thing=thing)
                return said

            return go

        def couch():
            day.score += COUCH
            return f"The VIP couch. It's leather, or something like it. You've never felt so important. {COUCH} points."

        def tower():
            v = self.current()
            if v not in vapes.VAPES or not day.owns(v):
                return "The tower's got chargers for everything, but you're not holding a vape."
            if vapes.refillable(v):
                day.tanks[v] = "nkdsalt" if vapes.VAPES[v].get("salt") else "lavaflow"
                day.left[v] = 100.0
                return "The tower has a little bar of house juice. Somebody fills your pod with the right one and wipes it down."
            if day.left.get(v, 0) >= 95:
                return "It's already full. The tower blinks at you anyway."
            day.left[v] = 100.0
            return "The tower has a charger for everything. It's full. Even the ones that aren't meant to charge."

        def bottles():
            if day.cash < BOTTLES:
                return f"Bottle service is {BOTTLES} points, and you have {day.cash}."
            day.cash -= BOTTLES
            day.score += BOTTLE_POINTS
            rep.gain(self, BOTTLE_REP)
            self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, BOTTLE_CROWD), FLOOR_AT, 0.0, 0.8, name="Somebody")
            return (f"Gary walks a tray of mocktails through the whole club with sparklers on it, so everybody sees it's for you. "
                    f"{BOTTLE_POINTS} points.")

        def shout():
            self.talk("bigmark", pick(self.rng, SHOUT_OUTS), STAGE_AT, 0.0, 0.9, keep=True)
            day.score += SHOUT_POINTS
            rep.gain(self, SHOUT_REP)
            self.soon(4.0, lambda: self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, DANCED), FLOOR_AT, 0.0, 0.8, name="Somebody"))
            return f"The whole club turns around and looks at you. {SHOUT_POINTS} points."

        def trent():
            cash = 10 * self.rng.randint(TRENT_GIVES[0] // 10, TRENT_GIVES[1] // 10)
            day.score += cash
            self.talk(TRENT_VOICE, pick(self.rng, TRENT), VIP_AT + 2.0, 0.0, 0.8, name="Trent")
            return f"Trent peels {cash} points off a roll and doesn't look at it. You have {day.cash}."

        things = [
            ("Sit on the couch", once("couch", couch, "You're already on it. You've sunk in. You live here now.")),
            ("Put the vape in your hand on the tower", tower),
            (f"Bottle service. A tray of mocktails with sparklers. {BOTTLES} points", once("bottles", bottles, "Gary says one tray a night. The sparklers are a fire code thing.")),
            ("Ask Big Mark for a shout out", once("shout", shout, "He already did. He says twice and it's weird.")),
            ("Talk to Trent", once("trent", trent, "Trent's on the phone with his dad's accountant. He gives you a thumbs up.")),
        ]
        if paige.dating(life):
            def date():
                paige.like(life, 2, "vip")
                life.save()
                return "You bring Paige past the rope. She sits on the couch like it might bite her, then puts her head on your shoulder."

            things.append(("Bring Paige in", once("paige", date, "She's right here. She's not leaving this couch.")))
        things.append(("Wave at everybody who isn't VIP", lambda: "You wave. A kid waves back and walks into a pole."))
        return things

    # ----------------------------------------------------------------- on the strip

    def use_busk(self):
        mine = career.owned(self.life)
        if not mine:
            self.app.say("A good corner for busking. You'd need something to play. Guitar Center sells everything but talent.")
            return
        self.held.clear()
        self.app.push(career.pick_instrument(self, "Busk. What do you play?", mine, lambda i: career.play(self, i, "busk", BUSK_AT), BUSK_AT), sound=False)

    def club_hit(self, blinker):
        """A hit on the dance floor: they love it."""
        x = self.x + self.rng.uniform(-3.0, 3.0)
        in_vip = self.vip and self.x >= VIP_AT - 1.0
        self.talk(self.rng.choice(arcade_crowd.stranger_voices()), pick(self.rng, VIP_HIT_LINES if in_vip else HIT_LINES), x, 0.0, 0.8, name="Somebody")
        prize = CLUB_HITS * (2 if blinker else 1) * (VIP_HITS if in_vip else 1)
        self.day.score += prize
        if self.club_hits < HIT_REP_A_DAY:
            self.club_hits += CLUB_HIT_REP
            rep.gain(self, CLUB_HIT_REP)
        self.app.say(f"And {prize} for {'VIP' if in_vip else 'the dance floor'}.", interrupt=False)
        story.event(self, "seen", n=3, room=DEFACTO)
