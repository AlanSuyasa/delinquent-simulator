"""VIP, a room you walk around in (the user, 2027-01-01: "make the VIP an actual walkable area...
make it pretty damn cool"). Up three steps behind the De Facto's velvet rope: the couch, the charger
tower, Gary's window, Trent's booth, the rail over the dance floor, the VIP sub and the photo wall.
A mixin of the Strip, with the De Facto.

The beat is quieter on the couch and gets louder toward the rail and the sub. A few VIP kids talk
among themselves, Trent talks to nobody, and Paige stays on the couch once you bring her up.
"""

from . import arcade_crowd, paige, rep, story, vapes
from .science import pick

ROOM = "vip"
COUCH_AT, TOWER_AT, SERVICE_AT, TRENT_AT, RAIL_AT, SUB_AT, PHOTOS_AT = 5.0, 9.0, 13.0, 17.0, 21.0, 25.0, 29.0
QUIET, LOUD = 0.45, 1.15  # the beat on the couch, and right in front of the sub, times the floor's
CHATTER = (7.0, 14.0)  # seconds between the VIP kids' lines
KIDS_AT = [7.0, 15.0, 27.0]
TRENT_IDLES = 0.35  # how often the next line is Trent's
RAIN = 100  # points you throw off the rail
RAIN_REP = 8
WAVE_REP = 2
SUB_POINTS = 40
PHOTO_REP = 3
LEAN_POINTS = 20

UP = ("Up three steps past the rope. It's carpet up here, and it's cooler. The beat drops back like somebody closed a door "
      "halfway. The couch is on your left, then the charger tower, Gary's window, Trent's booth, the rail over the dance floor, "
      "the VIP sub, and the photo wall at the back.")
DOWN = "Down the three steps. The floor hits you in the chest again."
CHATTER_LINES = [
    "Who let him up here. Oh he got the wristband. Okay okay.",
    "I been on this couch since nine. My legs asleep. I'm not moving. This is VIP.",
    "Gary! Gary! Another mango one! Please!",
    "Bro the bass up here different. It's in your teeth.",
    "My mom think I'm at Bible study. This kinda like Bible study.",
    "Don't lean on the rail too hard. It wiggle.",
    "I paid five hundred points for this wristband and I'm wearing it to school Monday.",
    "Shh shh Big Mark coming. Act VIP.",
    "Trent bought the whole booth again. He don't even sit in it.",
    "That sub back there done rearranged my organs.",
    "Somebody take my picture. Not like that. Like you ain't know you was taking it.",
    "Down there they sweating. Up here we glistening.",
    "The cane kid in VIP. I told y'all. I told y'all he was somebody.",
    "I can't even hear myself think up here. I love it. I ain't came here to think.",
]
TRENT_IDLE = [
    "My dad called. I told him I'm at tennis. He said how's tennis. I said loud.",
    "I don't even like mocktails. I like buying them.",
    "Come sit in my booth. Nobody ever sits in my booth.",
    "I'ma buy the club one day. Then I'ma make it more VIP. VIP inside VIP.",
]
TRENT_BOOTH = ["You sit in Trent's booth. He looks so happy it's kind of sad.", "The booth is velvet. Trent says his dad picked it. His dad's never been here."]
TRENT_DAD = ["My dad? Three car washes. Four if you count the one that's just a hose. I don't count it.",
             "He says money don't buy happiness. Then he buys another car wash. Make it make sense.",
             "He want me to take over the washes. I want to be a DJ. We don't talk about it at dinner."]
GARY_VIP = ["Yes I work VIP too. Same pay. More sparklers.",
            "Up here people tip. Down there people ask if the mocktails are real. They're mocktails. None of it's real.",
            "The mango one? I make it different for you. Don't ask how. I'm not telling you how."]
MOCKTAIL = "Gary slides you a mango mocktail in a real glass. Up here the glasses are real."
WAVES = ["Somebody on the floor screams VIP! Then the whole floor does.", "The floor waves back. You can hear it. A kid yells I love you cane man."]
RAIN_LINES = ["He making it rain! He making it rain!", "Points! Points from the sky!", "VIP blessing the floor!", "I caught one! I caught one!"]
LEAN = ["You lean over the rail. Down there the floor goes up and down like one big animal.",
        "You lean over the rail. The heat comes up off the floor, and the bass with it. Somebody's singing the wrong words.",
        "You lean over the rail. You can pick out the stage, Big Mark's laugh, and a kid by the bar asking Gary if the mocktails are real."]
SUB = ["The VIP sub. It's the size of a fridge and it's pointed right at you. Your pants flap. Your ribs hum.",
       "You stand in front of the sub. The kick pushes your hair back. Every kick."]
SUB_AGAIN = "You stand in front of it again. Your ribs say please no."
PHOTOS = ["A girl from VIP grabs you for a picture. Click. She says you're going on her story.",
          "Three kids line up with you at the photo wall. Click. One of them says act natural. You're always natural.",
          "Somebody says the cane in the picture is so hard. Click. Flash. You feel it more than see it. You don't see it."]
PHOTOS_AGAIN = "Another one? Click. You've been on eleven stories tonight."
PAIGE_UP = ["It's so soft. Is this couch clean? Don't answer. I'm staying.", "VIP. Me. Second chair flute. In VIP. Brianna could never."]


class Vip:
    def vip_init(self):
        self.vip_chat_in = 3.0
        self.vip_kids = []  # [(voice, x)] for tonight

    def vip_up(self):
        """Past the rope and up the steps."""
        self.move_to(ROOM, 1.0)
        if not self.vip_kids:
            voices = arcade_crowd.stranger_voices()
            self.vip_kids = [(self.rng.choice(voices), x) for x in KIDS_AT]
        self.vip_chat_in = 2.5
        self.app.say(UP, interrupt=False)
        if self.paige_up():
            self.soon(1.5, lambda: self.say_kid(pick(self.rng, PAIGE_UP), paige.VOICE, COUCH_AT, 0.6, name="Paige"))

    def use_rope(self):
        from .defacto import DEFACTO, VIP_AT

        self.move_to(DEFACTO, VIP_AT)
        self.app.say(DOWN)

    def vip_gain(self, music):
        """The beat up here: quiet on the couch, loud at the sub."""
        t = max(0.0, min(1.0, (self.x - COUCH_AT) / (SUB_AT - COUCH_AT)))
        return music * (QUIET + (LOUD - QUIET) * t)

    def vip_world(self, dt):
        if self.room != ROOM or not self.vip_kids:
            return
        self.vip_chat_in -= dt
        if self.vip_chat_in > 0:
            return
        self.vip_chat_in = self.rng.uniform(*CHATTER)
        if self.rng.random() < TRENT_IDLES:
            self.say_kid(self.fresh(TRENT_IDLE), self.trent_voice(), TRENT_AT, 0.5, name="Trent")
            return
        voice, x = self.rng.choice(self.vip_kids)
        self.say_kid(self.fresh(CHATTER_LINES), voice, x, 0.55, name="Somebody in VIP")

    def trent_voice(self):
        from .defacto import TRENT_VOICE

        return TRENT_VOICE

    def floor_says(self, lines, later=0.0):
        """The dance floor, from below the rail."""
        def say():
            self.say_kid(pick(self.rng, lines), self.rng.choice(arcade_crowd.stranger_voices()), RAIL_AT + self.rng.uniform(-2.0, 2.0), 0.5, name="Somebody on the floor")

        self.soon(later, say) if later else say()

    def vip_once(self, thing, fn, again):
        from .defacto import vip_did, vip_done

        def go():
            if vip_done(self.life, thing):
                return again
            said = fn()
            if said is None or "points, and you have" in said:
                return said
            vip_did(self.life, thing)
            story.event(self, "vip_thing", thing=thing)
            return said

        return go

    def paige_up(self):
        from .defacto import vip_done

        return paige.dating(self.life) and vip_done(self.life, "paige")

    # ----------------------------------------------------------------- the couch

    def use_couch(self):
        from .defacto import COUCH, vip_did

        self.held.clear()
        life = self.life

        def sit():
            self.day.score += COUCH
            return f"The VIP couch. It's leather, or something like it. You sink. You've never felt so important. {COUCH} points."

        def bring():
            paige.like(life, 2, "vip")
            vip_did(life, "paige")
            self.soon(1.0, lambda: self.say_kid(pick(self.rng, PAIGE_UP), paige.VOICE, COUCH_AT, 0.6, name="Paige"))
            self.close_menus()
            self.app.say("You bring Paige up past the rope. She sits on the couch like it might bite her, then puts her head on your shoulder.")
            return None

        def talk():
            self.close_menus()
            self.talk_to_paige()
            return None

        items = [("Sit on the couch", self.vip_once("couch", sit, "You're already on it. You've sunk in. You live here now."))]
        if self.paige_up():
            items.append(("Talk to Paige", talk))
        elif paige.dating(life):
            items.append(("Bring Paige up", bring))
        title = "The VIP couch, with Paige on it." if self.paige_up() else "The VIP couch."
        self.choose(title, *items, ("Get up", lambda: "You get up. The couch lets go of you slowly."))

    def talk_to_paige(self):
        from .school import Chat

        self.talking_to = paige.PAIGE
        self.app.push(Chat(self, COUCH_AT, 0.0, lambda: paige.talked(self.life), paige.talking(self)), sound=False)

    # ----------------------------------------------------------------- the tower

    def use_tower(self):
        self.held.clear()
        self.app.say(self.charge())

    def charge(self):
        day = self.day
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

    # ----------------------------------------------------------------- Gary's window

    def use_service(self):
        from .defacto import BOTTLE_CROWD, BOTTLE_POINTS, BOTTLE_REP, BOTTLES

        self.held.clear()
        day = self.day

        def bottles():
            if day.cash < BOTTLES:
                return f"Bottle service is {BOTTLES} points, and you have {day.cash}."
            day.cash -= BOTTLES
            day.score += BOTTLE_POINTS
            rep.gain(self, BOTTLE_REP)
            self.engine.fx("lighter", **self.heard(SERVICE_AT, 0.0, 0.6))
            self.soon(0.6, lambda: self.engine.fx("lighter", **self.heard(SERVICE_AT + 0.5, 0.0, 0.5)))
            self.floor_says(BOTTLE_CROWD, later=2.0)
            self.floor_says(BOTTLE_CROWD, later=4.5)
            return (f"Gary lights the sparklers and walks a tray of mocktails the long way, through the whole club and up the steps, "
                    f"so everybody sees it's for you. {BOTTLE_POINTS} points.")

        def mocktail():
            self.engine.fx("gulp", **self.heard(self.x, 0.0, 0.5))
            return MOCKTAIL

        def gary():
            self.talk("clerk", self.fresh(GARY_VIP), SERVICE_AT, 0.0, 0.7, name="Gary")
            return None

        self.choose(
            f"Gary's window. {day.cash} points.",
            (f"Bottle service. A tray of mocktails with sparklers. {BOTTLES} points",
             self.vip_once("bottles", bottles, "Gary says one tray a night. The sparklers are a fire code thing.")),
            ("A mango mocktail, on the house up here", mocktail),
            ("Talk to Gary", gary),
            ("Step back", lambda: "Gary goes back to polishing a glass he already polished."),
        )

    # ----------------------------------------------------------------- Trent's booth

    def use_trent(self):
        from .defacto import TRENT, TRENT_GIVES

        self.held.clear()
        day = self.day

        def money():
            cash = 10 * self.rng.randint(TRENT_GIVES[0] // 10, TRENT_GIVES[1] // 10)
            day.score += cash
            self.say_kid(pick(self.rng, TRENT), self.trent_voice(), TRENT_AT, 0.8, name="Trent")
            return f"Trent peels {cash} points off a roll and doesn't look at it. You have {day.cash}."

        def dad():
            self.say_kid(self.fresh(TRENT_DAD), self.trent_voice(), TRENT_AT, 0.8, name="Trent")
            return None

        self.choose(
            "Trent's booth. Velvet, and all his.",
            ("Talk to Trent", self.vip_once("trent", money, "Trent's on the phone with his dad's accountant. He gives you a thumbs up.")),
            ("Ask about his dad", dad),
            ("Sit in his booth", lambda: pick(self.rng, TRENT_BOOTH)),
            ("Step away", lambda: "Trent says see you later VIP. He says it like a title."),
        )

    # ----------------------------------------------------------------- the rail

    def use_rail(self):
        from .defacto import DANCED, SHOUT_OUTS, SHOUT_POINTS, SHOUT_REP, vip_did, vip_done

        self.held.clear()
        day, life = self.day, self.life

        def lean():
            if not vip_done(life, "lean"):
                vip_did(life, "lean")
                day.score += LEAN_POINTS
                return f"{self.fresh(LEAN)} {LEAN_POINTS} points."
            return self.fresh(LEAN)

        def wave():
            self.floor_says(DANCED, later=0.8)
            if not vip_done(life, "wave"):
                vip_did(life, "wave")
                rep.gain(self, WAVE_REP)
            return pick(self.rng, WAVES)

        def shout():
            self.talk("bigmark", pick(self.rng, SHOUT_OUTS), RAIL_AT, 0.0, 0.9, keep=True)
            day.score += SHOUT_POINTS
            rep.gain(self, SHOUT_REP)
            self.floor_says(DANCED, later=4.0)
            return f"You point down at the stage. Big Mark points back. The whole club turns around and looks up at you. {SHOUT_POINTS} points."

        def rain():
            if day.cash < RAIN:
                return f"Making it rain is {RAIN} points, and you have {day.cash}."
            day.cash -= RAIN
            rep.gain(self, RAIN_REP)
            for k in range(3):
                self.floor_says(RAIN_LINES, later=0.7 + 1.1 * k)
            return f"You throw {RAIN} points off the rail. You hear them land on everybody."

        self.choose(
            "The rail over the dance floor. It wiggles.",
            ("Lean over and listen", lean),
            ("Wave at the floor", wave),
            ("Point at Big Mark for a shout out", self.vip_once("shout", shout, "He already did. He says twice and it's weird.")),
            (f"Make it rain. {RAIN} points off the rail", self.vip_once("rain", rain, "You're out of rain for tonight. The floor's still picking it up.")),
            ("Step back", lambda: "You step back from the rail."),
        )

    # ----------------------------------------------------------------- the sub and the photo wall

    def use_sub(self):
        from .defacto import vip_did, vip_done

        self.held.clear()
        if vip_done(self.life, "sub"):
            self.app.say(SUB_AGAIN)
            return
        vip_did(self.life, "sub")
        self.day.score += SUB_POINTS
        self.app.say(f"{pick(self.rng, SUB)} {SUB_POINTS} points.")

    def use_photos(self):
        from .defacto import vip_did, vip_done

        self.held.clear()
        self.engine.fx("click", **self.heard(PHOTOS_AT, 0.0, 0.7))
        if vip_done(self.life, "photos"):
            self.app.say(PHOTOS_AGAIN)
            return
        vip_did(self.life, "photos")
        rep.gain(self, PHOTO_REP)
        self.app.say(pick(self.rng, PHOTOS))
