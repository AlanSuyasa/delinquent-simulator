"""Your rep: what the whole school thinks of you (the user, 2026-12-27: "a reputation system. The
higher the reputation you get the more perks you get. Including perks with the principal. Your TVI
also counts for rep points").

It only goes up. You get it for giving your vapes away, hits in front of people, your TVI (signing in
with her, deliveries, braille club, hitting it in her office), fights you win and the PA. It's kept
like points: the day's rep is safe once you're home, or asleep.
"""

from . import vapes
from .science import pick

LEVELS = [
    (0, "the new kid with the cane"),
    (40, "the kid with the Geek Bar"),
    (120, "a name in the group chat"),
    (250, "somebody"),
    (500, "a legend"),
    (900, "the one who owns the school"),
]
PERKS = [
    "",
    "Classmates give you their number a day sooner.",
    "Your TVI knocks 50 points off everything, and the hustler's fake IDs are 100 points cheaper.",
    "Once a day the principal looks the other way.",
    "The smoke shop clerk doesn't card you, and the principal looks for Tyler's vapes half again as long.",
    "The principal looks the other way twice a day, and he calls you sir. A crowd's worth double.",
]
GIVE = {"geekbar": 12, vapes.DISPOSABLE: 15, vapes.REFILLABLE: 25, vapes.THC: 35}  # rep for giving one away
DEAD = 1  # a dead one: it's the thought
SIGN_IN, DELIVERY, SETTLED, FIGHT, PA_LINE = 5, 8, 5, 10, 15
TVI_HIT, TVI_HITS = 3, 5  # for a hit in her office, and how many count a day
DISCOUNT, CHEAPER_ID = 50, 100  # points off
GOOSE = 1.5


def total(life, day):
    return (life.rep if life else 0) + (day.rep if day else 0)


def level(life, day):
    t = total(life, day)
    return sum(t >= n for n, _ in LEVELS) - 1


def has(scene, n):
    """Whether you're up to perk n (1 to 5)."""
    return level(getattr(scene, "life", None), getattr(scene, "day", None)) >= n


def gain(scene, n, quiet=False):
    """More rep. Says so when you go up a level. Returns the new level's words, or ""."""
    life, day = getattr(scene, "life", None), getattr(scene, "day", None)
    if not day or n <= 0:
        return ""
    before = level(life, day)
    day.rep += n
    after = level(life, day)
    if after <= before:
        return ""
    words = f"Your rep's up. You're {LEVELS[after][1]} now. {PERKS[after]}"
    if not quiet:
        scene.app.say(words, interrupt=False)
    return words


def standing(life, day):
    t, n = total(life, day), level(life, day)
    coming = LEVELS[n + 1] if n + 1 < len(LEVELS) else None
    more = f" {coming[0] - t} more and you're {coming[1]}." if coming else " There's nobody above you."
    perks = " ".join(p for p in PERKS[1 : n + 1])
    return f"Your rep is {t}. To the whole school you're {LEVELS[n][1]}.{more}" + (f" Your perks: {perks}" if perks else "")


# ----------------------------------------------------------------- giving your vapes away

THANKS = {
    "geekbar": ["A Geek Bar? For me? Bro I'm gonna cry.", "Mango. You remembered. You didn't remember. It's always mango.", "I owe you. I owe you like a lot."],
    vapes.DISPOSABLE: ["Oh that's the good one. That's the one from the gas station that isn't a gas station.", "Five thousand puffs. I'll be done by Friday.", "Bro. Respect. Actual respect."],
    vapes.REFILLABLE: ["A pod? I don't know how to fill it. I'm gonna learn. For you.", "This is a real one. This has a coil. I'm an adult now.", "Bro you just gave me a whole hobby."],
    vapes.THC: ["Bro. Bro. Are you sure? I'm putting you in my will.", "I'm not gonna hit this in school. I'm gonna hit this in school.", "You're my favorite person. Don't tell my other favorite person."],
}
DEAD_THANKS = ["It's dead bro. Thanks I guess.", "This is a stick. You gave me a stick.", "I'll keep it. As a memory."]
AGAIN = ["You already gave me one today. I'm good. I'm so good.", "Bro save some for the rest of the school."]
NOT_THAT = ["Not in the hallway bro. Put that away.", "Is that a whole blunt? In here? Respect but no."]


def give(scene, cid):
    """Hand over the vape in your hand. Returns what they say."""
    day, rng = scene.day, scene.rng
    if not day:
        return ["Not now. Later."]
    vape = scene.current()
    if vape is None:
        return ["You don't have any vapes."]
    if vape not in vapes.VAPES:
        return [pick(rng, NOT_THAT)]
    if cid in day.given:
        return [pick(rng, AGAIN)]
    day.given.add(cid)
    from . import story

    story.event(scene, "gave", to=cid, vape=vape)
    dead = not day.works(vape)
    day.left.pop(vape, None)
    day.tanks.pop(vape, None)
    name = dict(scene.engine.vapes())[vape]
    scene.app.say(f"You hand over the {name}.", interrupt=False)
    if dead:
        gain(scene, DEAD)
        return [pick(rng, DEAD_THANKS)]
    gain(scene, GIVE.get(vape) or GIVE[vapes.VAPES[vape]["kind"]])
    return [pick(rng, THANKS["geekbar" if vape == "geekbar" else vapes.VAPES[vape]["kind"]])]


# ----------------------------------------------------------------- the principal

LOOKS_AWAY = [
    "I didn't see that. I'm choosing not to see that.",
    "Is that... You know what. Go to class.",
    "I'm going to pretend that was a humidifier.",
    "Young man. Young man. Have a good day.",
]
LOOKS_AWAY_SIR = ["Sir. I didn't see a thing, sir.", "Morning sir. Lovely mist. Carry on.", "Sir. Whatever that was, I trust you."]


def looks_away(scene):
    """Whether he lets this one go, and keeps count."""
    most = 2 if has(scene, 5) else 1 if has(scene, 3) else 0
    if scene.day.let_go >= most:
        return False
    scene.day.let_go += 1
    return True


# ----------------------------------------------------------------- your TVI, when you hit it in her office

TVI_SEES = ["Honorable. Out the window. We done talked about this.", "Was that mango? Don't answer. That was mango.", "That's going in your I E P. Under strengths.", "Not on the braille baby. It get sticky."]
TVI_BLINKER = ["Oh my god. Breathe. Breathe out. Okay. That was a blinker. I'm documenting that shit.", "Honorable! That's a blinker! In my office! I'm so proud and so fired."]
TVI_THC = ["That ain't mango. That is NOT mango. Shut the blinds baby.", "Is that from the hustler at the arcade? It is. I can tell. Give that boy my number.", "Okay. Okay. We doing tactile graphics today. Real slow."]


def tvi_saw(scene, vape, blinker):
    """She reacts to a hit in her office. Returns the line, and counts the rep."""
    day = scene.day
    if day.tvi_hits < TVI_HITS:
        day.tvi_hits += 1
        gain(scene, TVI_HIT)
    if blinker:
        return pick(scene.rng, TVI_BLINKER)
    return pick(scene.rng, TVI_THC if vapes.thc(vape) else TVI_SEES)
