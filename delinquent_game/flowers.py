"""The flower shop on the strip, and going by Paige's house with flowers or without (the user, 2027-01-01).

The flowers you buy are kept in life.moments["flowers"] as [kind, day]: they go home with you,
stay fresh FRESH days, and then they're wilted (she keeps them anyway). Paige's house is off your
own front door once you're dating, once a day; after LATE her dad answers.
"""

from .science import pick

SHOP = "flowers"
FLORIST_AT, BUCKETS_AT = 5.0, 9.0
FRESH = 3  # days they stay fresh
LATE = 21 * 60 + 30  # after 9:30 PM her dad answers the door
EARLY = 7 * 60
VISIT_POINTS = 100
FLOWER_POINTS = 100  # more, with flowers
BIRTHDAY_POINTS = 200  # more, with flowers on her birthday or Valentine's
VISIT_MINUTES = 60

# (id, what it's called, price in points, how much she likes it, what the florist says when you buy it)
BOUQUETS = [
    ("rose", "One red rose", 60, 1, "One rose. Classic. I'll put a little water tube on the end so it makes it."),
    ("daisies", "A handful of daisies", 120, 1, "Daisies. Cheerful. Nobody has ever been mad at a daisy."),
    ("sunflowers", "Sunflowers", 250, 2, "Sunflowers. Big ones. They're heavy, hold them from the bottom. There you go."),
    ("orange", "The orange tulips that smell kind of like mango", 300, 2, "Those. I don't know why they smell like that. Everybody who smells them smiles."),
    ("roses", "A dozen red roses", 500, 3, "A dozen. Okay. Okay. Somebody's serious. I'm wrapping these in the good paper."),
]
KINDS = {kind: (label, price, n) for kind, label, price, n, _ in BOUQUETS}

FLORIST = "auntie"
FLORIST_NAME = "The florist"
WELCOME = [
    "Hi honey. Come in. Watch the buckets, they're all over the floor. Here. Left a little.",
    "Welcome in. Who are we buying for today?",
    "Hi sweetie. Let me guess. A girl.",
]
ASK = [
    "Who's it for? Girlfriend? Don't tell me. Girlfriend.",
    "Sunflowers if you want her to smile. Roses if you want her mom to cry.",
    "Daisies for just because. Just because is the best reason.",
    "Don't buy carnations. I sell carnations. Don't buy them.",
    "A dozen roses on a normal day? That's a lot. Save it for her birthday.",
    "The orange tulips. Trust me. People come back for those.",
]
HER_BIRTHDAY = "It's her birthday? Oh honey. Roses. Or the tulips. Don't you dare walk in there with daisies."
VALENTINES = "Valentine's week. Everybody and their cousin wants roses. Be different. Or don't. Roses work."
HOLDING = "You're already holding flowers. She'll think you robbed a wedding."
BROKE = "It's {price} points, and you have {cash}."
BOUGHT = "{label}, wrapped in paper. {price} points. They're in your hands till you give them to somebody."
SMELLS = [
    "You put your face in the buckets. Roses, and something green, and wet paper.",
    "Lilies. So strong you can taste it. You sneeze.",
    "The tulips. They do smell kind of like mango. Paige would lose it.",
    "Eucalyptus. It smells like a spa. Or a cough drop.",
    "Something wet and cold on your nose. A fern. You got ferned.",
]

# Going by her house. Her mom and dad stay as they are; Paige is sweet; Jayden is Jayden.
WALK = [
    "You walk over. Four blocks. You count the driveways. Hers has the wind chime.",
    "You walk over. The wind chime on her porch tells you which one.",
]
KNOCK = "You knock."
MOM_ANSWERS = [
    "Jayden! Hi sweetheart! Paige! Paige, Jayden's here! Come in come in. Watch the step. There's no step.",
    "Oh it's you! Hi honey! Paige! Your boyfriend! I'm allowed to say boyfriend!",
]
DAD_ANSWERS = [
    "Jayden. Hey bud. Firm handshake. Good. She's upstairs. Paige! It's the radio guy!",
    "Oh. Jayden. Come on in. I was watching the game. Paige! Company!",
]
PAIGE_COMES = "Coming! Hi! Hi. You came over? You just came over?"
WHY = "You just came by, she says."
WHY_CHOICES = [  # (what you say, how she likes it, what she says back)
    ("I wanted to see you", 1, "Jayden. Stop. Okay don't stop. Come sit on the porch with me."),
    ("I was in the neighborhood", 0, "You live four blocks away. You're always in the neighborhood. Come sit."),
    ("I was bored", 0, "Wow. Okay. Come in I guess. I'm bored too. Bored together."),
]
HANG = [
    ("paige", "Want to hear what I'm practicing? Don't laugh. It's the hard part."),
    ("tell", "She plays you eight bars on the porch. She misses one note and says sorry to the flute."),
    ("you", "That was hard for real. You ain't miss nothing I could hear."),
    ("paige", "You heard it. You hear everything. That's so annoying. I love it."),
]
MOM_BYE = "Come back anytime honey! Paige walk him to the sidewalk. Is there a step? There's no step."
PAIGE_BYE = "Text me when you get home. Four blocks. Text me anyway."
DONE = "You walk home. {points} points."

# (Paige's face, what her mom or dad says) for each kind
FLOWERS = {
    "rose": ("A rose? For me? Jayden. Nobody ever gave me a rose. I'm keeping it forever. Even when it's dead.", "paige_mom", "Oh my goodness. One rose. That's how her dad started. Don't tell him I said that."),
    "daisies": ("Daisies! They're so happy. You brought me happy flowers. Just because?", "paige_mom", "Let me get a vase! A jar. We have a jar. It's a nice jar."),
    "sunflowers": ("Sunflowers are my favorite. How did you know? Did Alena tell you? She told you. I love them.", "paige_dad", "Those are big. Those are serious flowers. Okay. I see you Jayden."),
    "orange": ("Wait. These smell like. Jayden. These smell like mango. Shh. Don't say it. Don't say anything. I love them so much.", "paige_mom", "Tulips! What do they smell like? Paige what do they smell like? Why are you whispering?"),
    "roses": ("Jayden. A dozen? Roses? A dozen roses? Mom. MOM.", "paige_mom", "Gary! Gary come look! He brought a dozen roses! I'm going to cry. I'm crying."),
}
DAD_ON_ROSES = "A dozen roses. Okay. Okay. The bar has been raised. Thanks a lot bud."
WILTED = [
    ("paige", "Are these. Jayden. Are these crunchy? How old are these?"),
    ("you", "They was fresh on Tuesday. It's a long story."),
    ("paige", "That's the sweetest thing. They're dead. I'm keeping them. I'm pressing them in a book."),
]
ON_HER_DAY = "On my birthday? You came over with flowers on my birthday? Okay I'm going to cry. I'm not crying."
ON_VALENTINES = "Happy Valentine's Day. You actually did it. Everybody at school is going to hear about this."

# After 9:30 at night
LATE_DAD = [
    "Jayden. Buddy. It's {time}. She's asleep. She's not asleep. Paige go to bed.",
    "Bud. It's {time}. On a {day}. I admire the guts. Go home.",
]
LATE_PAIGE = "Hi! Sorry! Bye! Text me! Dad go away!"
LATE_FLOWERS = "I'll give them to her. I'm not going to smell them. Okay I smelled them. Go home."
LATE_DONE = "You walk home in the dark. Her window's open the whole way to the corner. She's still saying bye."
LATE_DONE_FLOWERS = "You walk home in the dark. From her window you hear her say oh my god at the flowers."


# ----------------------------------------------------------------- what you're carrying

def mine(life):
    return life is not None and isinstance(getattr(life, "moments", None), dict)


def carrying(life):
    """(kind, fresh) of the flowers in your hands, or None."""
    if not mine(life):
        return None
    got = life.moments.get("flowers")
    if not got or got[0] not in KINDS:
        return None
    return got[0], life.day - got[1] < FRESH


def describe(life):
    got = carrying(life)
    if not got:
        return None
    label = KINDS[got[0]][0]
    return f"{label}, fresh" if got[1] else f"{label}, wilted"


def visited_today(life):
    return mine(life) and life.moments.get("paige_visit") == life.day


# ----------------------------------------------------------------- the shop, a mixin of the Strip

class FlowerShop:
    def use_flowers(self):
        if self.go_into(SHOP, 1.0, "The flower shop."):
            self.engine.fx("shopbell", **self.heard(1.0, 0.0, 0.7))
            self.app.say("The flower shop. It's cold in here, and it smells green. Buckets on the floor, and the counter.")
            self.talk(FLORIST, pick(self.rng, WELCOME), FLORIST_AT, 0.0, 0.6, name=FLORIST_NAME)

    def use_florist(self):
        from . import dates

        self.held.clear()
        day, life = self.day, self.life

        def buy(kind, label, price, said):
            def fn():
                if carrying(life):
                    return HOLDING
                if day.cash < price:
                    return BROKE.format(price=price, cash=day.cash)
                day.spend(price)
                if mine(life):
                    life.moments["flowers"] = [kind, life.day]
                self.engine.fx("shopbell", **self.heard(FLORIST_AT, 0.0, 0.4))
                self.talk(FLORIST, said, FLORIST_AT, 0.0, 0.6, name=FLORIST_NAME)
                return BOUGHT.format(label=label, price=price)

            return fn

        def ask():
            if mine(life) and dates.paiges_birthday(life):
                line = HER_BIRTHDAY
            elif mine(life) and "valentines" in dates.season(life):
                line = VALENTINES
            else:
                line = self.fresh(ASK)
            self.talk(FLORIST, line, FLORIST_AT, 0.0, 0.6, name=FLORIST_NAME)
            return None

        self.choose(
            f"The counter. {day.cash} points.",
            *[(f"{label}, {price} points", buy(kind, label, price, said)) for kind, label, price, _, said in BOUQUETS],
            ("Ask her what's good", ask),
            ("Done", lambda: "You step back from the counter."),
        )

    def use_buckets(self):
        self.held.clear()
        self.app.say(self.fresh(SMELLS))


# ----------------------------------------------------------------- going by her house

def can_visit(house):
    from . import moments, paige

    life = house.life
    return mine(life) and paige.dating(life) and not visited_today(life) and not moments.paige_dinner_tonight(life)


def door_words(life):
    got = describe(life)
    return f"Go by Paige's house with the {got[0].lower() + got[1:]}" if got else "Go by Paige's house"


def visit(house):
    """Four blocks to her house, with flowers or without."""
    from . import dates, moments, paige
    from .day import time_of_day

    life, rng = house.life, house.rng
    life.moments["paige_visit"] = life.day
    day = getattr(house, "day", None)
    minute = day.clock() if day is not None and hasattr(day, "clock") else None
    got = carrying(life)
    life.moments.pop("flowers", None)
    points = [VISIT_POINTS]
    beats = [("tell", pick(rng, WALK)), ("tell", KNOCK)]

    def like(n):
        return ("do", lambda: paige.like(life, n) and None)

    if minute is not None and (minute >= LATE or minute < EARLY):
        line = pick(rng, LATE_DAD).format(time=time_of_day(minute), day=life.weekday)
        beats += [("say", "paige_dad", line), ("say", "paige", LATE_PAIGE)]
        if got:
            beats += [("say", "paige_dad", LATE_FLOWERS), like(1)]
        points[0] = 0
        end = LATE_DONE_FLOWERS if got else LATE_DONE
    else:
        if rng.random() < 0.6:
            beats.append(("say", "paige_mom", pick(rng, MOM_ANSWERS)))
        else:
            beats.append(("say", "paige_dad", pick(rng, DAD_ANSWERS)))
        beats.append(("say", "paige", PAIGE_COMES))
        if got:
            kind, fresh = got
            n = KINDS[kind][2]
            if fresh:
                face, parent, says = FLOWERS[kind]
                beats += [("say", "paige", face), ("say", parent, says)]
                if kind == "roses":
                    beats.append(("say", "paige_dad", DAD_ON_ROSES))
                special = dates.paiges_birthday(life) or dates.the_day(life, "valentines") if mine(life) else False
                if special:
                    beats.append(("say", "paige", ON_HER_DAY if dates.paiges_birthday(life) else ON_VALENTINES))
                    points[0] += BIRTHDAY_POINTS
                    n += 1
                points[0] += FLOWER_POINTS
            else:
                beats += [("say", w, t) if w != "you" else ("you", t) for w, t in WILTED]
                n = 1
            beats.append(like(n))
        else:
            def why(n, back):
                def fn():
                    return [("say", "paige", back), *([like(n)] if n else [])]

                return fn

            beats.append(("menu", WHY, [(said, why(n, back)) for said, n, back in WHY_CHOICES]))
        beats += [b if b[0] == "tell" else ("you", b[1]) if b[0] == "you" else ("say", b[0], b[1]) for b in HANG]
        beats += [("say", "paige_mom", MOM_BYE), ("say", "paige", PAIGE_BYE)]
        end = DONE

    def done():
        house.day.score += points[0]
        if day is not None and getattr(day, "minute", None) is not None:
            day.minute += VISIT_MINUTES
        life.save()
        return end.format(points=points[0])

    house.app.push(moments.Sequence(house, "Paige's house.", beats, done), sound=False)
