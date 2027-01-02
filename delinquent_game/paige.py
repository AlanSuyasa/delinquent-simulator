"""Paige (the user, 2026-12-26): second chair flute, who secretly loves mango, as in the anime.
She's not your girlfriend to start with. You have to build it: talk to her, say the right things,
and don't say the wrong ones. Each day you can win her over a little, never all at once, and when
she likes you enough, ask her out. Get it wrong and she likes you a little less.

She hangs about with the classmates between classes and at lunch (school.place_mates). Once
you're together she's your girlfriend: she texts, she comes to Sunday dinner, X with the flutes is
true, and if they chase you past her she tells her own section off.
"""

import random

from . import friends, story, where
from . import paige_lines as lines
from .phone import Contact, Group, prune

VOICE = 16  # kid 5 a little higher, as in the anime
NUMBER_AT = 3  # how much she has to like you to give you her number
LUNCH_AT = 5  # to sit with you at lunch
ASK_AT = 6  # before you'd even think of asking
YES_AT = 9  # before she says yes
MOST = 3  # the most she can come to like you in one day
FACE_ONLY = {"Want a hit? It's mango.", "Sit with me?", "Can I kiss you?", "Play me something", "Can I carry your flute case?"}  # not over the phone


def record(life):
    if life is None:  # a lesson that isn't a real day
        return {"talks": 0, "last": 0, "number": True, "favor": 0, "love": 0, "won": 0, "won_on": 0, "asked": 0, "dating": False, "said": []}
    f = friends.record(life, "paige")
    for key, value in (("love", 0), ("won", 0), ("won_on", 0), ("asked", 0), ("dating", False), ("said", [])):
        f.setdefault(key, value)
    if f["won_on"] != life.day:
        f["won"], f["won_on"], f["said"] = 0, life.day, []
    return f


def dating(life):
    return bool(life.friends.get("paige", {}).get("dating"))


def like(life, n, said=None):
    """She likes you n more (or less), once a day for each thing you say, and never more than MOST a day."""
    f = record(life)
    if said is not None:
        if said in f["said"]:
            return
        f["said"].append(said)
    if n > 0:
        n = min(n, MOST - f["won"])
        f["won"] += max(0, n)
    f["love"] = max(0, f["love"] + n)


def advice(life):
    """What Alena says about it."""
    f = life.friends.get("paige")
    if not f or not (f.get("talks") or f.get("met")):
        return ["Who's Paige? Flute Paige? Second chair? Go talk to her. In the hallway. With your mouth."]
    if f.get("dating"):
        return ["You're dating her. Stop asking me. Ask her. She's literally your girlfriend.", "Take her to Sunday dinner. Your mom will adopt her."]
    love = f.get("love", 0)
    if love < NUMBER_AT:
        return ["She barely knows you. Talk to her every day. Compliment the flute. Not the flutes. The flute.", "Don't rate her. Don't say anything about the section. Ask about her plans."]
    if love < ASK_AT:
        return ["She texts you back? That's something. Keep going. And Jayden. Mango. Trust me.", "Ask her to sit with you at lunch. Girls like a lunch."]
    if love < YES_AT:
        return ["Close. Not yet. One more good day. Maybe two. Don't ask yet. If you ask now she'll say no and it'll be weird.", "She talks about you. Like a little. Wait a day."]
    return ["Ask her out. Today. Right now. Why are you calling me. Go.", "She's waiting for you to ask. Everybody can see it. And I can't see anything."]


def talking(scene, phone=False):
    """Paige, face to face or on the phone: what you can say to her, by how far you've got."""
    life = scene.life if scene is not None else None
    return _contact(life, phone, scene)


TIERS = {"cold": ("cold", "warm"), "warm": ("warm", "cold"), "mine": ("mine", "warm", "cold")}


def tier(f):
    """How far you've got: what kind of answer she gives."""
    return "mine" if f["dating"] else "warm" if f["love"] >= NUMBER_AT else "cold"


SIT = {  # "Sit with me?" anywhere but school, where it's lunch or nothing
    "vip": ["We're literally on a couch. Scoot. ... Okay. Now I'm sitting with you. VIP.",
            "On the VIP couch? With you? Obviously. Move your cane. Okay now it's perfect.",
            "I already am. I'm not getting up. I live here now."],
    "club": ["Sit where? Everybody's dancing. There's a couch in VIP. I'm just saying.",
             "There's no chairs Jayden. It's a club. You dance or you lean on a wall. Let's lean on a wall.",
             "We can sit on the edge of the stage. Big Mark's looking. Okay we can't."],
    "arcade": ["On what. The skee ball ramp? ... Okay. Air hockey table. Till the arcade guy yells.",
               "There's a bench by the claw. It's sticky. Everything in here is sticky. Okay."],
    "strip": ["On the curb? Okay. Curb date. I've had worse. I haven't had any.",
              "The bench is full of your friends. We'll make them scoot. Scoot!"],
    "train": ["We're already sitting Jayden. It's a train. ... Okay scoot closer. That's what you meant.",
              "Let's take the seat by the window. I'll tell you what's going by. Mostly walls."],
    "home": ["Sure. On your couch. Your mom's going to come in and say something. I know it."],
    "out": ["Here? On the grass? Okay. Don't tell my mom I sat on the grass in these jeans.",
            "On the steps. Okay. You pick the best places to sit. I mean that."],
    "class": ["I'm literally right behind you. We're in class. Turn around. No don't turn around."],
}


def lines_for(replies, f):
    if isinstance(replies, list):
        return replies
    return next(replies[t] for t in TIERS[tier(f)] if t in replies)


def deal(scene, key, lines, here=True):
    """One of the lines, never the same twice till she's said them all, and kept in your save."""
    life = scene.life if scene is not None else None
    rng = getattr(scene, "rng", random)
    if life is None:
        return [rng.choice(where.fits(lines, scene) if here else lines)]
    heard = record(life).setdefault("heard", {}).setdefault(key, [])
    fit = where.fits(lines, scene) if here else lines
    ok = [k for k in range(len(lines)) if lines[k] in fit]
    fresh = [k for k in ok if k not in heard]
    if not fresh:
        heard[:] = heard[-1:]  # round again, but not the one she said last
        fresh = [k for k in ok if k not in heard] or ok or [0]
    k = rng.choice(fresh)
    heard.append(k)
    return [lines[k]]


def say(said, replies, n=0, phone=False):
    def answer(scene):
        life = scene.life if scene is not None else None
        f = record(life)
        if n and life is not None:
            like(life, n, said)
        return deal(scene, f"{said}|{tier(f)}", lines_for(replies, f), here=not phone)

    return answer


def _contact(life, phone=False, scene=None):
    f = record(life)
    mine = f["dating"]
    known = f["talks"] > 0 or f.get("met")
    name = "Paige, your girlfriend" if mine else "Paige" if known else "A girl with a flute"

    def hit(scene):
        if scene.current() is None:
            return ["You don't even have anything. Tease."]
        like(scene.life, 2, "hit")
        g = record(scene.life)
        if mine:
            lines = ["Give it. Mango. My one weakness. My two weaknesses. You and mango.", "Okay one. One. ... Two.", "You remembered. You always remember. Give it.", "Our little secret. Again. Every day. It's a lot of secrets."]
        elif tier(g) == "warm":
            lines = ["Okay you know me too well now. Give it. ... God that's good.", "Nobody's looking right. Okay. Quick. ... Fuck that's good.", "You keep doing this. You're a bad influence. Do it again."]
        else:
            lines = ["I don't even like mango. ... Okay one more. Nobody can ever know I like mango. Ever.", "Mango? Gross. Give it. ... That's so good. I hate it.", "Why would I want mango. Who told you. Who told you Jayden. Give it."]
        return deal(scene, f"hit|{tier(g)}", lines)

    def middle_name(scene):
        g = record(scene.life)
        if g["love"] < 2:
            return deal(scene, "middle|no", ["Nice try. That's level three information.", "You have to earn that.", "Ask me in a week."])
        g["middle"] = True
        return deal(scene, "middle|yes", ["Marie. Paige Marie. Don't say it all together. My mom says it all together when I'm in trouble.", "It's Marie. Now you know. Use it wisely."])

    def news(scene):
        day = scene.life.day if scene is not None and scene.life is not None else 0
        return [lines.TODAY[day % len(lines.TODAY)]]

    def number(scene):
        g = record(scene.life)
        if g["number"]:
            return ["You have it Jayden. I'm in there. Under P. For Paige. Or for please text me."]
        if g["love"] < NUMBER_AT:
            like(scene.life, -1, "number")
            return ["Ask me again when you know my middle name." if not g.get("middle") else "You know my middle name. That's not enough. Talk to me more.", "Maybe. Not yet. Talk to me more first. On different days. That's how it works."]
        g["number"] = True
        scene.app.phone.meet(scene.life)
        story.event(scene, "paige", stage="number")
        if hasattr(scene, "quip"):
            scene.quip("number", later=2.5)
        return ["Fine. Give me your phone. ... There. Don't text me during sectionals. Text me after sectionals."]

    def lunch(scene):
        here = where.of(scene)
        if here in SIT:  # not at school: wherever you are (the user: in the club she said the hallway)
            if here not in ("class",):
                like(scene.life, 1, "sit")
            return deal(scene, f"sit|{here}", SIT[here])
        day = getattr(scene, "day", None)
        if day is None or not getattr(day.period, "lunch", False):
            return ["It's not lunch Jayden. You can't sit with somebody in a hallway. That's just standing."]
        if record(scene.life)["love"] < LUNCH_AT:
            like(scene.life, -1, "lunch")
            return ["I'm sitting with the section. Sorry. Maybe another day."]
        like(scene.life, 1, "lunch")
        story.event(scene, "paige", stage="lunch")
        return ["Okay. But I'm eating your fries.", "Sure. Brianna's gonna stare. Let her stare."]

    def ask_out(scene):
        if scene.life is None:
            return ["Ask me in person Jayden."]
        g = record(scene.life)
        if g["asked"] == scene.life.day:
            return ["You asked me already today. Ask me tomorrow. Persistence is cute. Once a day."]
        g["asked"] = scene.life.day
        if g["love"] < YES_AT:
            like(scene.life, -1)
            story.event(scene, "paige", stage="no")
            if hasattr(scene, "quip"):
                scene.quip("turned_down", later=2.5)
            return ["Jayden. I like you. I just. Not yet. Ask me again some time.", "No. Not no no. Not yet no."]
        g["dating"] = True
        scene.app.phone.meet(scene.life)
        story.event(scene, "paige", stage="yes")
        if hasattr(scene, "quip"):
            scene.quip("dating", later=3.0)
        return ["Yes. Obviously yes. Took you long enough. Don't tell the section. I'm telling the section."]

    special = {"What's your middle name?": middle_name, "Anything happen today?": news, "Want a hit? It's mango.": hit}

    def group(title, topics):
        return Group((title, [(said, special[said] if replies is None else say(said, replies, n, phone)) for said, replies, n in topics]))

    topics = []
    if not known:
        def learn_name(scene):
            friends.meet(scene.life, "paige")
            return ["Paige. Second chair flute. Brianna's first. We don't talk about it."]

        topics.append(("What's your name?", learn_name))
    asking = []
    if mine:
        asking.append(("Sit with me?", lunch))
    else:
        if not phone:
            asking.append(("Can I get your number?", number))
        if f["number"]:
            asking.append(("Sit with me?", lunch))
        if f["number"] and f["love"] >= ASK_AT:
            asking.append(("Will you go out with me?", ask_out))
    if mine:
        topics.append(group("Us", lines.US))
    topics += [
        group("Get to know her", lines.KNOW),
        group("Just talk", lines.TALK),
        group("Band and the flute", lines.BAND),
        group("Flirt", lines.FLIRT),
        group("Mango", lines.MANGO),
        group("School", lines.SCHOOL),
    ]
    if phone:
        topics.append(group("Texts", lines.PHONE_ONLY))
    if asking:
        topics.append(Group(("Ask her", asking)))
    if phone:
        topics = prune(topics, lambda t: t[0] not in FACE_ONLY)
    hello = ["Hey. You're the piano kid. The section won't shut up about you." if not known else
             "Hey you. Come here." if mine else "Hey Jayden."]
    texts = TEXTS_MINE if mine else TEXTS
    return Contact("paige", name, VOICE, hello, texts, topics)


def contact(life):
    """In your phone, once you've got her number."""
    f = life.friends.get("paige")
    if not f or not f.get("number"):
        return None
    return _contact(life, phone=True)


def talked(life):
    """You've really talked today: that counts for something."""
    friends.talked(life, "paige")
    like(life, 1, "talked")


TEXTS = [
    "hey it's paige. from the hallway. from flute", "brianna says hi. brianna did not say hi", "do NOT tell anybody I like mango",
    "are you coming to band. you're not. ok", "did you get yelled at in science again. I heard", "the tuba kid fell down the stairs again lol",
    "what's the piano song you play in the music room. asking for me", "biscuit says hi. biscuit is my dog. he can't text", "brianna missed the high note. I'm just saying",
    "are you awake", "nvm", "my brother wants to know if you can really see nothing. I told him to stop being weird", "sectionals got cancelled. I'm free. not that you asked",
    "do you vape mango or not. for research", "the cafeteria has fries tomorrow. crispy ones. fyi",
]
TEXTS_MINE = [
    "come find me after the bell", "the section is so mad you picked me lol", "goodnight jayden. don't vape too much. vape a little",
    "I told my mom about you. she asked if you're the piano one", "where are you", "miss you. it's been one period. shut up",
    "save me fries", "brianna asked about you. I said he's taken. by me", "play me something tonight. on the phone. I'll listen",
    "your mom texted me a heart. I'm crying", "I got the solo. I GOT THE SOLO", "bring mango. please. I'm begging", "you're my favorite person. don't tell biscuit",
    "if the flutes chase you say my name. they'll stop. I made them promise", "I can hear you laughing from the band hall. what's so funny",
]

# What she says to nobody, so you can find her.
IDLE = [
    "One and two and three and. Ugh. Again.", "Where did I put my cleaning rod. Who took my cleaning rod.", "Brianna is not first chair material. I'm just saying.",
    "Does anybody smell mango. No. Me neither.", "Okay. Low C. Low C. Why won't you come out low C.", "Kayla. Kayla you're flat. You're always flat.",
    "Has anybody seen the piano kid today. Not that I care.", "If I don't get first chair this year I'm moving to Tacoma.", "Hot Cross Buns. Again. Why do people keep asking for Hot Cross Buns.",
    "Who keeps leaving their spit valve stuff on the floor. Tubas. It's always tubas.", "I need a snack. I need a snack before I eat my flute.", "One more scale. Then lunch. Then cry.",
]
IDLE_MINE = [
    "Where's my boyfriend. Has anybody seen my boyfriend. He's got a cane.", "Jayden! No. That's a locker.", "I'm not waiting for anybody. I'm just standing here.",
    "If anybody sees Jayden tell him I said hi. No tell him I said nothing.", "Brianna stop asking about him. He's mine.", "I can hear that cane from a mile away.",
    "Mango. I need mango. And my boyfriend. In that order. No other order.", "He's late. He's always late. He's cute though.",
]

PAIGE = friends.Classmate(
    "paige", "Paige", VOICE, "Second chair flute.", IDLE,
    ["Hey. You're the piano kid.", "Hey Jayden."], [], TEXTS, ("", lambda scene: None), "",
)


def idle(life):
    return IDLE_MINE if dating(life) else IDLE
