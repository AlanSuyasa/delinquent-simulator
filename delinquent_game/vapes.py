"""Every vape there is, what it is and what's in it (the user, 2026-12-27: "different vapes besides
the Geek Bar... a Vaporesso or other refillable... e-juice... You just start with the Geek Bar and
the yart... real vape name branding... the real spellings... and what contents they have").

The specs are as the shops and reviews list them (vaping360.com, elementvape.com, weedmaps.com
and others, looked up 2026-12-27). The yart is slang for a cart: it stays our own, with no brand.
The engine's vape.rs has a sound for each, by the same id.
"""

START = ("geekbar", "yart")  # what everybody has from the first day
DISPOSABLE, REFILLABLE, THC = "disposable", "refillable", "thc"

# id: (what it is, what it holds, drain in percent a second of pulling, points a second, price in points)
VAPES = {
    "geekbar": dict(kind=DISPOSABLE, about="Geek Bar Pulse 15000. A disposable, 16 milliliters of 5 percent nicotine salt, about 15000 puffs, or 7500 in pulse mode.", drain=1.7, worth=10, price=200),
    "elfbar": dict(kind=DISPOSABLE, about="Elf Bar BC5000. A disposable, 13 milliliters of 5 percent nicotine salt, about 5000 puffs. Blue Razz Ice.", drain=2.1, worth=10, price=200),
    "lostmary": dict(kind=DISPOSABLE, about="Lost Mary MO5000. A disposable, 13 and a half milliliters of 5 percent nicotine salt, about 5000 puffs. Watermelon Ice.", drain=2.0, worth=10, price=200),
    "raz": dict(kind=DISPOSABLE, about="Raz TN9000. A disposable with a little screen, 12 milliliters of 5 percent nicotine, about 9000 puffs.", drain=2.3, worth=11, price=250),
    "xros": dict(kind=REFILLABLE, about="Vaporesso XROS. A refillable pod, 2 milliliters, a mesh coil. Made for nicotine salt.", drain=9.0, worth=14, price=300, ml=2.0, salt=True),
    "caliburn": dict(kind=REFILLABLE, about="Uwell Caliburn G2. A refillable pod, 2 milliliters, top fill, a tight draw. Made for nicotine salt.", drain=9.5, worth=14, price=280, ml=2.0, salt=True),
    "dragx": dict(kind=REFILLABLE, about="VOOPOO Drag X. A box mod with a 4 and a half milliliter pod and a fire button. Big clouds. Made for low nicotine freebase juice.", drain=6.0, worth=22, price=450, ml=4.5, salt=False),
    "yart": dict(kind=THC, about="A yart. A cart of THC oil on a battery with a button. Nobody knows where it came from.", drain=3.0, worth=30, price=250),
    "boutiq": dict(kind=THC, about="Boutiq Switch V5. Two grams of liquid diamonds in three tanks, Blue Matcha, a sativa, Acai Berry, a hybrid, and Sour Slush, an indica. A dial picks one, and Infinity mode fires all three.", drain=2.4, worth=32, price=400),
    "ace": dict(kind=THC, about="Ace Ultra Premium. A one gram THC disposable. Pina Colada.", drain=3.2, worth=30, price=300),
    "muha": dict(kind=THC, about="Muha Meds. A two gram THC disposable. Strawberry Cough.", drain=2.4, worth=30, price=350),
    "stiiizy": dict(kind=THC, about="STIIIZY. A one gram THC pod on its own battery. Pineapple Express.", drain=3.2, worth=30, price=300),
}

# E-juice, for the refillables: id: (what it is, milliliters in a bottle, nicotine salt or not, price in points)
JUICE = {
    "lavaflow": dict(about="Naked 100 Lava Flow. 60 milliliters of 3 milligram freebase. Strawberry, coconut and pineapple.", ml=60.0, salt=False, price=200),
    "allmelon": dict(about="Naked 100 All Melon. 60 milliliters of 6 milligram freebase. Watermelon, honeydew and cantaloupe.", ml=60.0, salt=False, price=200),
    "nkdsalt": dict(about="NKD 100 Salt. 30 milliliters of 50 milligram nicotine salt. Lava Flow.", ml=30.0, salt=True, price=180),
}

DIAL = ["Blue Matcha, the sativa", "Acai Berry, the hybrid", "Sour Slush, the indica", "Infinity, all three at once"]
INFINITY = 1.6  # points for all three tanks at once
WRONG_JUICE = {True: 2.0, False: 0.5}  # salt in a sub-ohm tank, or freebase in a pod: points
DRAINS = {i: v["drain"] for i, v in VAPES.items()}
WORTHS = {i: v["worth"] for i, v in VAPES.items()}


def thc(vape):
    return VAPES.get(vape, {}).get("kind") == THC or vape == "blunt"


def refillable(vape):
    return VAPES.get(vape, {}).get("kind") == REFILLABLE


def harsh(vape):
    """Coughs: everything but the nicotine disposables and pods catches in your throat."""
    return VAPES.get(vape, {}).get("kind") not in (DISPOSABLE, REFILLABLE) or vape == "dragx"


def owned(engine, day):
    """[(id, name)] of the vapes you have, and haven't had taken."""
    return [(i, name) for i, name in engine.vapes() if i in day.left and i not in day.gone]


def worth(day, vape):
    """Points a second of this one, with what's in it."""
    base = WORTHS.get(vape, 10)
    if vape == "boutiq" and day.dial == len(DIAL) - 1:
        return base * INFINITY
    if refillable(vape):
        juice = JUICE.get(day.tanks.get(vape, ""))
        if juice and juice["salt"] != VAPES[vape]["salt"]:
            return base * WRONG_JUICE[juice["salt"]]
    return base


def describe(day, vape):
    """What it is, and how much is left."""
    info = VAPES[vape]
    left = round(day.left.get(vape, 0))
    if refillable(vape):
        juice = JUICE.get(day.tanks.get(vape, ""))
        inside = f" It's got {juice['about'].split('.')[0]} in it." if juice and left else ""
        return f"{info['about']}{inside} {left} percent full." if left else f"{info['about']} It's empty."
    dial = f" The dial's on {DIAL[day.dial]}." if vape == "boutiq" else ""
    return f"{info['about']}{dial} {left} percent left." if left else f"{info['about']} It's dead."


def refill(day, vape, juice):
    """Fill its pod from a bottle. Returns what to say."""
    info, bottle = VAPES[vape], JUICE[juice]
    have = day.juice.get(juice, 0.0)
    if have <= 0:
        return "That bottle's empty."
    want = info["ml"] * (100.0 - day.left.get(vape, 0.0)) / 100.0
    if want <= 0.01 and day.tanks.get(vape) == juice:
        return "It's full."
    if day.tanks.get(vape) not in (None, juice) and day.left.get(vape, 0) > 0:
        want = info["ml"]  # you can't mix them: tip it out and start again
    put = min(want, have)
    day.juice[juice] = round(have - put, 2)
    day.left[vape] = min(100.0, (day.left.get(vape, 0.0) if day.tanks.get(vape) == juice else 0.0) + 100.0 * put / info["ml"])
    day.tanks[vape] = juice
    day.gone.discard(vape)
    name = bottle["about"].split(".")[0]
    wrong = ""
    if bottle["salt"] and not info["salt"]:
        wrong = " That's 50 milligram salt in a sub-ohm tank. Your throat is going to file a complaint."
    elif not bottle["salt"] and info["salt"]:
        wrong = " Freebase in a salt pod. It'll be like breathing near a candle."
    return f"You fill the {info['about'].split('.')[0]} with {name}. {round(day.juice[juice], 1)} milliliters left in the bottle.{wrong}"
