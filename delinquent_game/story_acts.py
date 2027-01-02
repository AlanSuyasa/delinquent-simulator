"""The story's Acts 3 to 5, and the friends' later missions (the user, 2026-12-28: "I want the game to
have hours of playability... certain missions you have to manipulate the fuck out of people").

Act 3, Henley the plug: he says the other plugs won't sell to blind people because "they don't
endorse that", and he takes your points. You take him apart: his trust, his phone, his plug, his
name in the hallway, and his own tape on the PA.
Act 4, Jackson: his notebook, forged; him reporting the principal; his big brother Colton, who's
been pushing him; the swap; the triangle.
Act 5, the De Facto: Big Mark's ring, the second one (not the home): Colton selling fake
wristbands at his door. You take him apart too, and end up the go-between for both rings.

Your sister's Catholic school is a little side bit, and nothing more (the user).
"""

from . import moment_lines as ML
from . import story as S
from .story import (DRE, HENLEY, JACKSON, KIARA, MAMA, MIKE, QUAN, TYLER, CELESTE, Bonus, Mission, Step, Tail, Way, clean, flagged, how, lines,
                    mark, no_snag, quick, same_day, set_flag, sober, tell, unseen)

COLTON = "colton"  # Jackson's big brother, 19: a grown-up, so Klattara
BIGMARK = "bigmark"
BOUNCER = "bouncer"
BOUNCER_AT, DOOR_KID_AT = 3.5, 4.5  # inside the De Facto, clear of the way out


def lunch(scene):
    day = getattr(scene, "day", None)
    return bool(day and day.period.lunch)


def pay(scene, n):
    """Pay n points if you've got them. Returns whether you did."""
    day = getattr(scene, "day", None)
    if not day or day.cash < n:
        return False
    day.spend(n)
    return True


def owed(scene, n):
    """What Henley's had off you, for Act 3's end."""
    s = scene.life.story
    s["henley_took"] = s.get("henley_took", 0) + n


def holding(scene):
    """The vape in your hand, or ""."""
    return scene.current() if hasattr(scene, "current") else ""


def henley(scene, room=None, x=None, calls=None):
    """Henley, wherever he is for this step: the cafeteria at lunch, else the bathroom."""
    if room is None:
        room = "cafeteria" if lunch(scene) else "bathroom"
    x = x if x is not None else (14.0 if room == "cafeteria" else 6.0)
    return {"id": "henley", "room": room, "x": x, "height": 0.0, "voice": HENLEY, "name": "Henley",
            "calls": calls or ["Psst. Blind kid. Over here.", "Yo. Yo. Over here. It's Henley.", "Bro come here. I got something for you. Kind of."]}


def person(pid, name, voice, room, x, calls=(), use=None, height=0.0):
    p = {"id": pid, "room": room, "x": x, "height": height, "voice": voice, "name": name, "calls": list(calls)}
    if use:
        p["use"] = use
    return p


# ================================================================= Act 3: Henley the plug


def henley_pitch(scene):
    lines(scene, [
        (HENLEY, "Okay so. Real talk. The plugs. The real plugs. They don't sell to blind people."),
        ("you", "Why the fuck not?"),
        (HENLEY, "It's a policy bro. They don't endorse that."),
        ("you", "They don't endorse blind people."),
        (HENLEY, "It ain't me bro. I endorse you. I fully endorse you. Three hundred points and I get you something nice."),
    ], 6.0, 0.0)
    scene.soon(13.0, lambda: henley_wants(scene))


def henley_wants(scene):
    if scene.app.stack[-1] is not scene:
        scene.soon(1.0, lambda: henley_wants(scene))
        return

    def give(n, haggled=False):
        def fn():
            if not pay(scene, n):
                return f"You don't have {n} points. Get them and come back to him."
            owed(scene, n)
            if haggled:
                mark(scene, "haggled")
                lines(scene, [(HENLEY, "Half. Okay. Okay. Cause I fuck with you. Tomorrow bro. Same place.")], 6.0, 0.0)
            else:
                lines(scene, [(HENLEY, "That's what I'm talking bout. Tomorrow bro. Same place. You won't regret it.")], 6.0, 0.0)
            S.event(scene, "paid")
            return f"You give Henley {n} points."
        return fn

    def who():
        lines(scene, [(HENLEY, "Can't say bro. He don't endorse. Saying.")], 6.0, 0.0)
        return None

    scene.choose("Henley wants three hundred points", ("Here. Three hundred.", give(300)), ("Half. A hundred fifty.", give(150, True)),
                 ("Who's your plug?", who), ("Not now", lambda: "He'll be here. He's always here."))


def henley_vintage(scene):
    lines(scene, [
        (HENLEY, "Here. Here. It's a Geek Bar."),
        ("you", "This shit dead."),
        (HENLEY, "It's vintage bro. Vintage. They don't make that flavor no more."),
        ("you", "It say mango."),
        (HENLEY, "Discontinued mango. Collector's item. You welcome."),
    ], scene.x + 1.2)


def henley_stiiizy(scene):
    lines(scene, [
        (HENLEY, "Okay. My guy. My guy got STIIIZY. Real ones. Not vintage."),
        (HENLEY, "But it's five hundred. Supply chain issues bro. It's a boat. It's stuck."),
        ("you", "A boat."),
        (HENLEY, "A big boat. Five hundred. Up front. For the boat."),
    ], scene.x + 1.2)

    def give(n):
        def fn():
            if not pay(scene, n):
                return f"You don't have {n} points. He'll wait. He's very patient with your money."
            owed(scene, n)
            lines(scene, [(HENLEY, "Tomorrow. Probably. Depend on the boat.")], scene.x + 1.2)
            S.event(scene, "paid")
            return f"You give Henley {n} points."
        return fn

    def later():
        if scene.app.stack[-1] is not scene:
            scene.soon(1.0, later)
            return
        scene.choose("Henley wants five hundred", ("Here. Five hundred.", give(500)), ("Half now. Two fifty.", give(250)),
                     ("Can I meet your guy?", lambda: lines(scene, [(HENLEY, "He don't meet blind people. It's a policy. The same policy.")], scene.x + 1.2)),
                     ("Not now", lambda: "He'll be here."))

    scene.soon(12.0, later)


def alena_heard(scene):
    scene.soon(3.0, lambda: lines(scene, [
        (17, "Henley? He was bragging at lunch yesterday. He bought a STIIIZY. He said and I'm quoting. With the blind kid money."),
        ("you", "I'm the blind kid."),
        (17, "I know. I'm the other one. He don't count me. He think I can't hear."),
    ], scene.x + 1.2))


def marcus_heard(scene):
    scene.soon(3.0, lambda: lines(scene, [
        (11, "Henley? Bro. Henley got a brand new STIIIZY and a brand new hoodie. Where the fuck Henley getting money?"),
        ("you", "From me."),
        (11, "From you? Bro. That's crazy."),
    ], scene.x + 1.2))


def paige_heard(scene):
    scene.soon(3.0, lambda: lines(scene, [
        (16, "Henley showed everybody in band his new vape. He said the blind kid paid for it. Is that you? Sorry. That's mean of him."),
        ("you", "It's me."),
        (16, "I don't like him. He talks in the middle of rests."),
    ], scene.x + 1.2))


def gary_no_ban(scene):
    lines(scene, [
        ("you", "Y'all sell to blind people?"),
        ("clerk", "Do I what. Kid I sold to a guy with a hook for a hand yesterday. Money's money."),
        ("you", "There's no blind ban."),
        ("clerk", "There's a no shirt no shoes. That's it. That's the policy."),
    ], scene.x + 1.2)


def hustler_no_ban(scene):
    lines(scene, [
        ("you", "Y'all sell to blind people?"),
        (6, "Blind ban? Bruh I sold to a dog one time. A golden retriever. He had a little vest."),
        ("you", "A service dog."),
        (6, "He served hisself. Respect."),
    ], scene.x + 1.2)


# Trust fall: tell Henley what he wants to hear, and nothing he doesn't.
SWEET = [
    ("So you ain't mad? About the vintage thing?",
     [("Mad? Bro you the only one who look out for me.", 1), ("I'm a little mad.", 0), ("I know what you did.", -3)]),
    ("You got more points? Not that I'm asking. I ain't asking.",
     [("My mom get alimony. From Hammer. It's a lot bro.", 2), ("Some.", 0), ("Why. So you can take them?", -3)]),
    ("We like. Partners. Right?",
     [("Partners.", 1), ("Business partners.", 1), ("No.", -2)]),
]
TRUSTED = 3


def sweet_talk(scene, k=0):
    life = scene.life
    if k == 0:
        life.story.setdefault("trust", {})["henley"] = 0
        S.record(life)["smooth"] = True
    if k >= len(SWEET):
        if S.trust(life, "henley") >= TRUSTED:
            if S.record(life).get("smooth"):
                mark(scene, "smooth")
            lines(scene, [(HENLEY, "Bro. You like. My best customer. My best friend. Customer."), ("you", "Partners.")], scene.x + 1.2)
            S.advance(scene)
        else:
            lines(scene, [(HENLEY, "I don't know bro. You acting weird. I gotta go.")], scene.x + 1.2)
            S.back_a_step(scene, 0, "He doesn't trust you yet. Talk to him again, and lay it on thicker.")
        return
    question, answers = SWEET[k]
    scene.talk(HENLEY, question, scene.x + 1.2, scene.height, 0.7, name="Henley", qso=True, keep=True)

    def answer(text, n):
        def fn():
            scene.jay(text, qso=True)
            S.trust(life, "henley", n)
            if n < 1:
                S.record(life)["smooth"] = False
            if n <= -3:
                scene.soon(2.0, lambda: lines(scene, [(HENLEY, "What? Nothing. I ain't do nothing. Okay bye.")], scene.x + 1.2))
                S.back_a_step(scene, 0, "He's spooked. Give it a minute, then try again. Don't let him know you know.")
                return f"You: {text}"
            scene.soon(3.5, lambda: sweet_talk(scene, k + 1))
            return f"You: {text}"
        return fn

    scene.soon(4.0, lambda: scene.choose(question, *[(text, answer(text, n)) for text, n in answers]))


def embossed(scene):
    lines(scene, [
        (MAMA, "Give me them points baby. Every one of them. In braille. Jayden's."),
        ("you", "He ain't never gonna feel it."),
        (MAMA, "That boy ain't never felt nothing in his life. He got the hands of a baked potato."),
    ], 5.4, 0.0)
    set_flag(scene.life, "marked")


def give_marked(scene):
    def fn():
        if not pay(scene, 600):
            return "You need six hundred points on you or at home. They're marked. They come back."
        owed(scene, 600)
        lines(scene, [(HENLEY, "Six hundred? For me? Bro. Bro. I'ma get you the best stuff. The best. Tomorrow."), ("you", "Spend it however you want bro.")], scene.x + 1.2)
        S.event(scene, "paid")
        return "You give him six hundred marked points."

    scene.soon(1.0, lambda: scene.choose("Give Henley six hundred marked points?", ("Here. Six hundred.", fn), ("Not yet", lambda: "")))


def gary_marked(scene):
    lines(scene, [
        ("clerk", "Kid. These points have bumps on them."),
        (HENLEY, "They're. Textured."),
        ("clerk", "It says Jayden's. In braille. My nephew reads braille. Who's Jayden?"),
        ("you", "Hi."),
        (HENLEY, "I gotta go. I gotta go right now."),
        ("clerk", "Hey! Your STIIIZY!"),
    ], scene.x + 2.0)
    set_flag(scene.life, "caught_spending")


def henley_moves(scene):
    """Act 3's tail: Henley down the hallway to the bathroom, with your points."""
    return Tail("Henley's in the hallway with your marked points. Follow him by ear. Not too close, not too far.", "henley", HENLEY, "Henley", "school",
                [12.0, 22.0, 30.0, 38.0, 48.0, 56.0, 63.0], calls=["La la la. Points. Points points points.", "Nobody's following me. Nobody."])


def henley_phone_use(scene):
    life = scene.life

    def borrow():
        if S.trust(life, "henley") >= TRUSTED:
            lines(scene, [(HENLEY, "Course bro. Course. Partners. Don't read my texts. Don't read them."), ("you", "Bro I can't read.")], scene.x + 1.2)
            S.event(scene, "phone_lifted", how="borrow")
            return "He hands you his phone."
        lines(scene, [(HENLEY, "My phone? Get your own damn phone bro.")], scene.x + 1.2)
        return "He doesn't trust you enough. Talk to him more first."

    def share():
        vape = holding(scene)
        if not vape:
            return "You're not holding anything he'd want."
        if vape in scene.day.left:
            scene.day.left[vape] = max(0.0, scene.day.left[vape] - 15.0)
        lines(scene, [(HENLEY, "Oh yeah. Hold on. Lemme put my phone down. I need both hands for this."),
                      ("you", "Take your time.")], scene.x + 1.2)
        scene.soon(6.0, lambda: S.event(scene, "phone_lifted", how="sink"))
        return "He puts his phone down to take your vape in both hands. You put your hand on it."

    scene.choose("Henley", ("Can I borrow your phone? I gotta call my mom.", borrow), ("Let him hit yours", share), ("Never mind", lambda: ""))


def grab_in_chaos(scene):
    scene.soon(1.5, lambda: lines(scene, [(HENLEY, "MY HOODIE! Who the fuck threw that!"), ("you", "My bad bro! I can't see!")], scene.x + 1.2))
    scene.app.say("Trays everywhere. His phone's on the table. Then it's in your pocket.", interrupt=False)


def phone_back(scene):
    lines(scene, [
        (HENLEY, "My phone! You found my phone! Bro. You like. The best person I know."),
        (HENLEY, "Wait. Why my plug saying lose my number."),
        ("you", "Weird."),
    ], scene.x + 1.2)
    S.trust(scene.life, "henley", 1)


S.SPOOFS["his_phone"] = ("Henley", [
    ("his plug", "yo i been reselling ur stuff to the blind kid. at triple",
     "Blind kid? You told me there was a blind ban. You told me I didn't endorse blind people. Lose my number.", True),
    ("his plug", "i told jackson the hall monitor about u. hes very powerful",
     "Who is Jackson. Why does a hall monitor know my name. Lose my number.", True),
    ("his plug", "ur carts are mid", "Then stop buying them.", False),
    ("his mom", "i stole the blind kids points", "HENLEY. JAMES. Come home RIGHT NOW. Bring the blind boy's points.", False),
    ("Jackson", "its henley. i have info. the info is me", "Noted. Page thirty. Henley has info. The info is Henley.", False),
])

S.RUMORS["henley"] = [
    ("He scams blind kids", ["Bro did you hear Henley scams the blind kid?", "The blind kid? Who scams a BLIND kid?"]),
    ("He's a snitch. He talks to Jackson", ["Henley talks to Jackson. Like every day.", "Henley's a narc? That tracks honestly."]),
    ("He made up a blind ban", ["Henley told the blind kid plugs don't sell to blind people.", "That's not even a thing! That's illegal probably!"]),
    ("He cries at the car wash", ["Henley cries at the car wash. Every time.", "In the tunnel? With the brushes?"]),
    ("He calls his vape his girlfriend", ["Henley calls his vape his girlfriend.", "Her name's Stephanie apparently. He takes her to lunch."]),
]


def henley_unravels(scene):
    s = scene.life.story
    said = [line for told, line in [("car wash", "Somebody said I cry at the car wash. I cried ONE time."),
                                    ("girlfriend", "And Stephanie is a VAPE. Everybody knows that. I KNOW that.")]
            if any(told in r["chat"][0] for r in s.get("rumors", []))]
    lines(scene, [
        (HENLEY, "Everybody saying shit. Everybody. They saying I'm a narc. To my face."),
        *[(HENLEY, line) for line in said],
        (HENLEY, "I'ma find out who saying it. And I'm telling Jackson."),
        ("you", "Who would do some shit like that."),
        (HENLEY, "You right. You right. You the only one I trust."),
    ], 7.0, 0.0)


def backpack(scene):
    if not lunch(scene):
        return []

    def use(scene):
        def vape():
            v = holding(scene)
            if not v:
                return "You're not holding a vape."
            scene.day.left[v] = 0.0  # it's his now, and dead, so you won't miss it
            S.event(scene, "plant", what="vape")
            return "You slip the vape in your hand into the front pocket of his backpack."

        def note():
            S.event(scene, "plant", what="note")
            return "You slip a braille note in his backpack. It says property of the ring. Jackson can't read braille. Jackson will try."

        scene.choose("Henley's backpack", ("Slip the vape in your hand in it", vape), ("Slip a note in it that says property of the ring", note), ("Leave it", lambda: ""))

    return [person("backpack", "Henley's backpack, under his table", HENLEY, "cafeteria", 15.0, use=use)]


def jackson_tip(scene):
    def tip(text, honest=False):
        def fn():
            scene.jay(text, qso=True)
            if honest:
                mark(scene, "honest")
                scene.soon(3.0, lambda: lines(scene, [(JACKSON, "Nice try. You're blind. Who's your source?"), ("you", "Henley backpack.")], 36.0))
            scene.soon(6.5 if honest else 3.0, lambda: lines(scene, [
                (JACKSON, "A tip. A real tip. Henley. His backpack. I knew it. I always knew it."),
                (JACKSON, "Page thirty. Henley. Backpack. Lunch. Thank you citizen."),
            ], 36.0))
            S.event(scene, "tipped")
            return f"You: {text}"
        return fn

    scene.choose("Tip off Jackson", ("Henley. Backpack. Lunch.", tip("Henley. Check his backpack. At lunch.")),
                 ("Anonymous tip. It's Henley.", tip("I'm an anonymous tip. It's Henley.")),
                 ("It was me. I'm the ring.", tip("It was me. I'm the ring.", True)), ("Never mind", lambda: ""))


def henley_called(scene):
    what = S.how_done(scene.life, "tip_line")
    found = "a vape" if what == "Your vape" else "a note in braille"
    lines(scene, [(TYLER, "Henley. To the office. Henley. To. The office.")], 9.0, 0.0)
    scene.soon(6.0, lambda: tell(scene, "Henley", f"bro jackson found {found} in my bag. it wasnt even mine. tyler made me sit in his office for an hour. he talked about being a teen the whole time"))


def jackson_in_hallway(scene):
    return [person("jackson", "Jackson", JACKSON, "school", 36.0, ["Hallway's clear. Hallway's always clear when I'm here.", "Citizen. Got any tips?"], use=lambda s: jackson_tip(s))]


# Wired, and then turning his own wire round on him.
def bait(scene):
    def fn(text, flattered=False):
        def go():
            scene.jay(text, qso=True)
            if flattered:
                mark(scene, "flattered")
            scene.soon(3.0, lambda: lines(scene, [
                (HENLEY, "Bro. Ain't no blind ban. I made that up. Blind people the easiest money in the building. No offense."),
                (HENLEY, "I bought a STIIIZY with your points. And a hoodie. And a second hoodie."),
                (HENLEY, "Wait. Is this shit on."),
            ], scene.x + 1.2))
            scene.life.story.setdefault("tapes", []).append("henley")
            S.event(scene, "confessed")
            return f"You: {text}"
        return go

    scene.soon(2.0, lambda: scene.choose("Get him talking", ("So the blind ban. That's real?", fn("So the blind ban. That's real?")),
                                         ("You so smart Henley. How you do it?", fn("You so smart Henley. How you do it?", True))))


def take_tape(scene):
    return [person("backpack", "Henley's backpack, with his tape in it", HENLEY, "cafeteria", 15.0,
                   use=lambda s: (S.event(s, "tape"), s.app.say("You take the tape out of his backpack. He's in line for pizza.", interrupt=False)))]


S.TAPES["henley"] = ("Henley's tape", [
    (HENLEY, "Okay okay. So like. Where the geek come from."),
    ("you", "Canada. On a moose."),
    (HENLEY, "Bro. Ain't no blind ban. I made that up. Blind people the easiest money in the building. No offense."),
    (HENLEY, "I bought a STIIIZY with your points. And a hoodie. And a second hoodie."),
])


def henley_destroyed(scene):
    if getattr(scene.day, "goose", 0) > 0:
        mark(scene, "goose")
    S.shout(scene, ["HENLEY?", "There's no blind ban!", "He scammed the BLIND kid!", "Two hoodies bro!", "Henley's done. Done.", "Stephanie deserves better!"],
            [0, 3, 4, 5, 6, 7], 4, 0.55, 6.0)
    took = scene.life.story.get("henley_took", 0)

    def after():
        tell(scene, "Henley", "everybody heard it. everybody. the lunch lady heard it. she gave me a smaller pizza")
        scene.soon(7.0, lambda: tell(scene, "Mama Johnson", "Henley banned baby. Gary know his face. Big Mark know his face. The arcade know his face."))
        scene.soon(14.0, lambda: tell(scene, "Mama Johnson", f"And Gary sent your points back. All {took} of them. In braille. With interest."))
        scene.soon(14.5, lambda: give_back(scene, took))

    scene.soon(12.0, after)
    set_flag(scene.life, "henley_banned")


def give_back(scene, took):
    day = getattr(scene, "day", None)
    if day:
        day.score += took * 2
    else:
        scene.life.points += took * 2
    scene.app.say(f"{took * 2} points back.", interrupt=False)


# ================================================================= Act 4: Jackson


def jackson_reports(scene):
    f = scene.life.story.get("flags", [])
    said = [(JACKSON, "Sir. Page thirty one. It says here you are not a teen.")]
    if "forged_tyler_car" in f:
        said += [(JACKSON, "It also says you vape in your car. Mango."), (TYLER, "Who told you about my car.")]
    if "forged_tyler_ring" in f:
        said += [(JACKSON, "And that you run the ring."), (TYLER, "Jackson. I run a school. A school is a ring. Of learning.")]
    if "forged_henley" in f:
        said += [(JACKSON, "And Henley is everything. It says Henley is everything."), (TYLER, "Henley is a lot of things. Everything is not one of them.")]
    said += [(TYLER, "Jackson. I am a fellow teen. I am offended. As a teen."), (TYLER, "Detention. And give me that notebook.")]
    lines(scene, said, 9.0, 0.0)
    scene.soon(25.0, lambda: lines(scene, [("you", "He reading it. He reading the whole damn thing.")]))


FORGED = [
    ("Tyler is not a teen. Tyler is forty-five.", "forged_tyler"),
    ("Tyler vapes in his car. Mango.", "forged_tyler_car"),
    ("The principal runs the ring.", "forged_tyler_ring"),
    ("Henley is the ring. Henley is everything.", "forged_henley"),
    ("The blind kid is innocent. He's blind.", "forged_innocent"),
]


def forge(scene):
    if scene.app.stack[-1] is not scene:
        scene.soon(1.0, lambda: forge(scene))
        return
    f = scene.life.story.get("flags", [])

    def write(text, flag):
        def fn():
            set_flag(scene.life, flag)
            mark(scene, flag)
            S.event(scene, "forged", what=flag)
            if S.FORGERY.steps[0] in S.steps_now(scene.life):
                scene.soon(1.5, lambda: forge(scene))
            return f"You write: {text}"
        return fn

    scene.choose("Write a page in Jackson's notebook", *[(text, write(text, flag)) for text, flag in FORGED if flag not in f])


def colton_overheard(scene):
    lines(scene, [
        (COLTON, "You find the ring yet little bro?"),
        (JACKSON, "I'm close Colton. It's the blind kid. Or the principal. My notebook's confused."),
        (COLTON, "Get me that school. Big Mark door mine next. Then the whole strip."),
        (JACKSON, "Can I come in the club?"),
        (COLTON, "You fourteen. Go home."),
        ("you", "Colton."),
    ], scene.x + 4.0)
    set_flag(scene.life, "colton")


def jackson_on_the_strip(scene):
    return Tail("Jackson's on the strip, walking. Follow him by ear. Not too close.", "jackson", JACKSON, "Jackson", "street",
                [30.0, 48.0, 64.0, 80.0, 100.0, 118.0, 134.0], calls=["Strip's clear. Strip's not my jurisdiction. Still clear.", "Colton said six. It's six."], shoes="sneakers",
                then=colton_overheard)


def colton_at_the_door(scene):
    return [person("colton", "Colton, at the De Facto's door", COLTON, "street", 136.0, use=lambda s: colton_talks(s))]


def colton_talks(scene):
    lines(scene, [
        (COLTON, "You the blind kid. My little brother got a whole notebook about you."),
        (COLTON, "He say you the ring. You the ring?"),
    ], 136.0, 0.0)

    def say(text, flag):
        def fn():
            scene.jay(text, qso=True)
            mark(scene, flag)
            scene.soon(3.0, lambda: lines(scene, [
                (COLTON, {"blind": "That's what he said you'd say.", "tuba": "The tuba player. Okay. I'll look into the tuba player.",
                          "henley": "Henley? Henley's banned from everywhere. That's suspicious. Or it's not."}[flag]),
                (COLTON, "Saturday. Inside. We gon talk business. Real business. Big Mark don't gotta know."),
            ], 136.0, 0.0))
            S.event(scene, "answered")
            return f"You: {text}"
        return fn

    scene.soon(7.0, lambda: scene.choose("Are you the ring?", ("I'm blind.", say("I'm blind.", "blind")), ("The ring? It's the tuba player.", say("The ring is the tuba player.", "tuba")),
                                         ("Look at Henley.", say("You should look at Henley.", "henley"))))


def the_triangle(scene):
    """Act 4's end: Jackson in band (the old finale, without the end of the story)."""
    lines(scene, [
        ("mcmillan", "Jackson. Son. Tyler says you need an activity. You're in band now."),
        (JACKSON, "I don't play anything."),
        ("mcmillan", "Triangle. Stand by the flutes."),
        (8, "NEW GUY!"),
        (9, "He's in OUR section now!"),
        (JACKSON, "This is a hostile environment!"),
    ], scene.x + 3.0)
    scene.soon(20.0, lambda: tell(scene, "Mama Johnson", "Jackson in band now baby. Ding. But his brother ain't in band. His brother at the De Facto."))


# ================================================================= Act 5: the De Facto, the second ring


def mark_reveal(scene):
    lines(scene, [
        (BIGMARK, "Little man. Sit down. You took Henley apart. I heard the tape. Everybody heard the tape."),
        (BIGMARK, "Your mama run the school. I run the nights. Two rings. We don't step on each other."),
        (BIGMARK, "But somebody stepping. Selling at my door. Fake wristbands. Fake everything."),
        ("you", "Colton."),
        (BIGMARK, "Colton. Take him apart little man. Like you did the other one. Slow."),
    ], 22.0, 0.0)
    set_flag(scene.life, "second_ring")


def colton_selling(scene):
    def use(scene):
        def buy():
            if not pay(scene, 300):
                return "Three hundred points. You don't have them."
            lines(scene, [(COLTON, "Gold. VIP. Real as it get. Don't get it wet. Or look at it.")], 12.0, 0.0)
            S.event(scene, "bought_fake")
            return "You buy a gold wristband off Colton. It's a sticker on a rubber band."

        scene.choose("Colton, selling wristbands", ("Buy one. Three hundred.", buy), ("Not yet", lambda: ""))

    return [person("colton", "Colton, on the dance floor", COLTON, "defacto", 12.0, use=use)]


def bouncer_inside(scene):
    return [person("bouncer", "The bouncer, inside the door", BOUNCER, "defacto", BOUNCER_AT)]


def bouncer_checks(scene):
    lines(scene, [
        (BOUNCER, "This a sticker. On a rubber band."),
        (BOUNCER, "Everybody. Wristbands. Now. Hold that shit up."),
    ], BOUNCER_AT, 0.0)

    def angry():
        crowd = getattr(scene, "club_crowd", None)
        say = ["He sold me a sticker!", "COLTON!", "Three hundred points for a STICKER?", "It came off in the bathroom!", "Where's Colton!"]
        for k, text in enumerate(scene.rng.sample(say, 3)):
            scene.soon(0.7 * k, lambda text=text, k=k: scene.say_kid(text, [0, 3, 5, 6, 7][k], 12.0 + k, 0.7))
        lines(scene, [(COLTON, "Everybody relax! It's a limited edition sticker!")], 14.0, 0.0)

    scene.soon(9.0, angry)


def crowd_on_colton(scene):
    lines(scene, [
        (COLTON, "Okay. Okay. Refunds. Everybody get a refund. In wristbands."),
        (BIGMARK, "Colton. Out. You can come back when you real."),
        ("you", "That's one."),
    ], 12.0, 0.0)


# Behind the bar: they ask, you hand over the right thing.
ORDERS = [("Mango. Anything mango bruh.", "mango"), ("Something that taste like watermelon please.", "melon"), ("Y'all got anything blue? Like blue flavor?", "blue"),
          ("Strawberry. Please. Strawberry.", "berry"), ("Just water. I'm driving. I'm fourteen. I'm not driving.", "water")]
SERVE = [("Mango", "mango"), ("Watermelon", "melon"), ("Blue razz", "blue"), ("Strawberry", "berry"), ("Water", "water")]


def bar_people(scene):
    o = bar_order(scene)
    return [person("customer", "Somebody at the bar", o["voice"], "defacto", 6.5, use=lambda s: serve(s))]


def bar_order(scene):
    o = getattr(scene, "_order", None)
    if o is None:
        text, want = scene.rng.choice(ORDERS)
        o = scene._order = {"text": text, "want": want, "voice": scene.rng.choice([0, 3, 4, 5, 6, 7])}
        scene.soon(0.5, lambda: scene.say_kid(text, o["voice"], 6.5, 0.7))
    return o


def serve(scene):
    o = bar_order(scene)
    scene.say_kid(o["text"], o["voice"], 6.5, 0.7)

    def give(want):
        def fn():
            if want != o["want"]:
                mark(scene, "wrong")
                scene.soon(0.6, lambda: scene.say_kid("That's not what I asked for. Whatever. Thanks.", o["voice"], 6.5, 0.7))
                scene._order = None
                return "Wrong one."
            scene.soon(0.6, lambda: scene.say_kid(scene.rng.choice(["Thank you!", "Yes! Thank you.", "You're the best bartender. Are you blind? Respect."]), o["voice"], 6.5, 0.7))
            scene._order = None
            S.event(scene, "served")
            return "Served."
        return fn

    scene.choose("What did they ask for?", *[(label, give(want)) for label, want in SERVE])


def fake_customer(scene):
    if getattr(scene, "room", "") != "defacto":
        return False
    S.go_round(scene, "fake_customer", "One of Colton's guys is at the bar, trying to pay in fake wristbands.")


def thrown_out(scene):
    lines(scene, [(BOUNCER, "Out. And tell Colton stickers ain't money."), (6, "Okay okay! He said they was money!")], BOUNCER_AT, 0.0)


# Working the door: listen to each of them, and let them in or turn them away.
COLTONS = ["Colton sent me.", "I'm on Colton's list. The other list.", "Is Colton here? He said to say I'm with Colton.", "I have a gold wristband. From a guy. Colton.",
           "My cousin Colton said I get in free."]
FINE = ["Is this the De Facto? My mom dropped me off.", "Big Mark said I could come back. I'm the one who cried. Happy crying.",
        "Is there a cover? I have a hundred points. And a granola bar.", "Hi. I'm here to dance. Badly.", "Is Paige here? Never mind. Don't tell her I asked."]


def door_kid(scene):
    k = getattr(scene, "_door", None)
    if k is None:
        colton = scene.rng.random() < 0.5
        k = scene._door = {"colton": colton, "text": scene.rng.choice(COLTONS if colton else FINE), "voice": scene.rng.choice([0, 3, 4, 5, 6, 7])}
        scene.soon(0.5, lambda: scene.say_kid(k["text"], k["voice"], DOOR_KID_AT, 0.7))
    return [person("door_kid", "Somebody at the door", k["voice"], "defacto", DOOR_KID_AT, use=lambda s: judge(s))]


def judge(scene):
    k = scene._door
    scene.say_kid(k["text"], k["voice"], DOOR_KID_AT, 0.7)

    def pick(let_in):
        def fn():
            right = let_in != k["colton"]
            scene._door = None
            if right:
                scene.soon(0.6, lambda: lines(scene, [(BOUNCER, "Good." if not let_in else "Go on in.")], BOUNCER_AT, 0.0))
                S.event(scene, "door_right")
                return "Right."
            mark(scene, "door_wrong")
            scene.soon(0.6, lambda: lines(scene, [(BOUNCER, "That one was Colton's." if let_in else "That kid was fine. Now he's crying.")], BOUNCER_AT, 0.0))
            return "Wrong."
        return fn

    scene.choose("At the door", ("Let them in", pick(True)), ("Turn them away", pick(False)))


def colton_soaked(scene):
    lines(scene, [
        (COLTON, "MY CAR! The windows was DOWN! Who the fuck run a tunnel with the windows DOWN!"),
        ("manager", "Sir. Please stop touching things."),
        (COLTON, "It's a brush in my car! It's a whole brush!"),
        ("you", "That's two."),
    ], scene.x + 6.0)


def mic(scene):
    if not scene.app.stack:
        return  # the game's gone
    if scene.app.stack[-1] is not scene:
        scene.soon(1.0, lambda: mic(scene))
        return

    def say(text, flag):
        def fn():
            scene.jay(text, qso=True, loud=0.9)
            mark(scene, flag)
            say_ = ["OHHHH!", "COLTON!", "He's RIGHT THERE!", "Stickers on rubber bands!", "Bro he's leaving!", "Get him!"]
            for k, line in enumerate(scene.rng.sample(say_, 4)):
                scene.soon(2.5 + 0.6 * k, lambda line=line, k=k: scene.say_kid(line, [0, 3, 5, 6, 7][k], 12.0 + k, 0.8))
            scene.soon(7.0, lambda: lines(scene, [(COLTON, "That's it. I'm out. This town don't deserve me."), (BIGMARK, "That's three little man. That's all of them.")], 14.0, 0.0))
            S.event(scene, "mic")
            return f"Into the mic: {text}"
        return fn

    scene.choose("Big Mark hands you the mic", ("Shout out to Colton, who sell stickers on rubber bands!", say("Shout out to Colton! He sell stickers! On rubber bands!", "stickers")),
                 ("Colton's little brother is a hall monitor!", say("Colton little brother a HALL MONITOR!", "brother")),
                 ("Colton cried at the car wash!", say("Colton cried at the car wash! It was a brush in his car!", "carwash")))


def mark_box(scene):
    lines(scene, [
        (BIGMARK, "From your mama. Good. Here. This one for her. Don't open it. Don't shake it."),
        ("you", "Braille?"),
        (BIGMARK, "Real heavy braille."),
    ], 22.0, 0.0)


def two_rings_end(scene):
    lines(scene, [
        (MAMA, "That's my baby. Set it by the embosser."),
        (MAMA, "Two rings. One go-between. A blind one."),
        (MAMA, "Who gon suspect the blind kid?"),
        ("you", "Nobody."),
        (MAMA, "Nobody baby. He do his work and he go home. What he supposed to do? He blind."),
    ], 5.4, 0.0)
    scene.soon(22.0, lambda: tell(scene, "Mama Johnson", "Henley banned. Colton gone. Jackson play the triangle. You run it now baby. When I feel like it."))
    scene.soon(30.0, lambda: S.finished(scene))


# ================================================================= the little side bit: your sister


def sister_talks(scene):
    for text in ["Sister Agnes found a Geek Bar in my bag at school. Mango. I told her it was my brother's.",
                 "She said a prayer for you. She's praying for you every day now. Like every day. At assembly. Out loud."]:
        scene.talk(1, text, scene.x + 1.0, scene.height, 0.7, name="Your sister", qso=True, keep=True)
    scene.jay("Tell Sister Agnes thanks.", qso=True)


# ================================================================= the friends, later


def distinct_room(scene, what):
    r = S.record(scene.life)
    seen = r.setdefault("rooms", [])
    if what.get("room") in seen:
        return False
    seen.append(what.get("room"))
    return True


def dre_says(text):
    return lambda scene: lines(scene, [(DRE, text)], scene.x + 1.2)


def uncle(scene):
    lines(scene, [("wise", "Aye. You. Kid with the stick. Who been driving my car? The seat all the way up.")], scene.x + 2.0)

    def say(text, flag):
        def fn():
            scene.jay(text, qso=True)
            mark(scene, flag)
            back = {"itself": "...Cars do that now. I read about it.", "quan": "QUAN! Get over here!", "blind": "...You're right son. You're right. God bless."}[flag]
            scene.soon(3.0, lambda: lines(scene, [("wise", back)], scene.x + 2.0))
            S.event(scene, "answered")
            return f"You: {text}"
        return fn

    scene.soon(5.0, lambda: scene.choose("Quan's uncle", ("The car drove itself.", say("The car drove itself sir.", "itself")),
                                         ("It was Quan.", say("It was Quan.", "quan")), ("Sir. I'm blind.", say("Sir. I'm blind.", "blind"))))


def jackson_patrols(scene):
    """Kiara's customs: Jackson in the hallway, and the suitcase. Sneak past him."""
    if getattr(scene, "room", "") != "school":
        return []
    return [person("jackson", "Jackson, on patrol", JACKSON, "school", 50.0, ["Hallway Safety Officer. Patrolling.", "What's in the bags people. What's in the bags."])]


def customs_tick(scene, dt):
    m = S.current(scene.life)
    if not m or m.id != "kiara_customs" or scene.life.story.get("step") != 2 or getattr(scene, "room", "") != "school" or scene.height != 0.0:
        return
    if abs(scene.x - 50.0) < 3.0 and scene.effort() > 0.2 and not getattr(scene, "_stopped", False):
        scene._stopped = True
        mark(scene, "stopped")
        lines(scene, [(JACKSON, "Halt. Citizen. What's in the suitcase."), ("you", "Braille."), (JACKSON, "Carry on.")], 50.0, 0.0)


def celeste_lunch(scene):
    lines(scene, [
        (CELESTE, "Sorry. Sorry. Is this seat taken? Sorry. It's so loud. In Canada lunch is quiet. Sorry."),
        ("you", "It's fine. You're fine."),
        (CELESTE, "The pizza is a rectangle. Sorry. I'm just. It's a rectangle."),
        (KIARA, "She having the best day of her life. Look at her."),
    ], scene.x + 1.2)


# ================================================================= the missions

MISSIONS = [
    # Act 3: Henley the plug
    Mission("middleman", 3, "The middleman", "Henley", "yo. real talk. the other plugs dont sell to blind people. they dont endorse that. i got u tho. bathroom", [
        Step("Henley's in the bathroom. Hear him out.", "talk", who="henley", then=henley_pitch),
        Step("He wants points up front.", "paid"),
        Step("He says tomorrow. Come back tomorrow.", "day"),
        Step("Find Henley. He has your stuff. Supposedly.", "talk", who="henley", then=henley_vintage),
    ], done="A dead Geek Bar. Vintage.", after=["goose"], badge="Vintage",
        bonus=[flagged("Haggler", "haggled", "Talk him down to half")]),
    Mission("supply_chain", 3, "Supply chain issues", "Henley", "ok ok my guy has STIIIZY. real ones. but its 500. supply chain issues. cafeteria at lunch", [
        Step("Henley's in the cafeteria at lunch.", "talk", who="henley", then=henley_stiiizy),
        Step("He wants five hundred. For the boat.", "paid"),
        Step("He'll have it tomorrow. Sure.", "day"),
        Step("Ask around. Somebody knows what Henley does with your points. Alena, Marcus or Paige.", ways=[
            Way("Alena", "talk", who="alena", then=alena_heard),
            Way("Marcus", "talk", who="marcus", then=marcus_heard),
            Way("Paige", "talk", who="paige", then=paige_heard),
        ]),
    ], done="There's no STIIIZY coming. There's no boat. He's spending your points on himself.", after=["middleman"], badge="There is no boat",
        bonus=[how("Asked the other blind kid", "Alena", "Ask Alena"), sober("Clear eyes", "Don't hit anything the whole time")]),
    Mission("blind_ban", 3, "The blind ban", "Jayden", "Plugs don't sell to blind people? Bet. Let's find out.", [
        Step("Go to the strip.", "strip"),
        Step("Buy something yourself: at the smoke shop, or off the hustler in the arcade.", ways=[
            Way("The smoke shop", "smoke_bought", then=gary_no_ban),
            Way("The hustler", "cart_bought", then=hustler_no_ban),
        ]),
    ], done="There's no blind ban. There never was.", after=["middleman"], badge="No blind ban",
        bonus=[same_day("Fact check", "Do it on the day she texts")]),
    Mission("trust_fall", 3, "Trust fall", "Mama Johnson", "Baby. Don't never let him know you know. Make him love you. Then we take every damn thing.", [
        Step("Make Henley trust you. He's in the bathroom, or the cafeteria at lunch. Tell him what he wants to hear.", "talk", who="henley", then=sweet_talk),
        Step("Keep him talking.", None),
        Step("Now your points. Start the embosser in Mama Johnson's office. She'll put braille on every one.", "embosser", then=embossed),
        Step("Give Henley six hundred marked points.", "talk", who="henley", then=give_marked),
        Step("Hand them over.", "paid"),
    ], done="He has six hundred of your points. Every one says Jayden's.", after=["supply_chain", "blind_ban"], badge="Trust fall",
        bonus=[flagged("Smooth talker", "smooth", "Win him over without one wrong word")]),
    Mission("follow_money", 3, "Follow the money", "Jayden", "He spending them today. I can feel it. Literally.", [
        henley_moves(None),
        Step("He went out the bathroom window. Follow him out to the strip.", "strip"),
        Step("He went in the smoke shop. Go in.", "room", room="smoke", then=gary_marked),
    ], done="Your points. In braille. In the smoke shop's register.", after=["trust_fall"], badge="Follow the money",
        bonus=[Bonus("Ghost", "Never get too close", lambda life, r: "close" not in r.get("flags", []))]),
    Mission("his_phone", 3, "His phone", "Mama Johnson", "Get his phone baby. A boy like that keep his whole life in it.", [
        Step("Get Henley's phone, however you want. Ask for it, or get him to put it down, or throw a tray at lunch.", ways=[
            Way("Asked for it", "phone_lifted", how="borrow"),
            Way("Off the sink", "phone_lifted", how="sink"),
            Way("In the food fight", "throw", then=grab_in_chaos),
        ]),
        Step("His phone's in your phone menu now. Text his plug from it. Make it count.", "spoof", works=True),
        Step("Put it back before he notices. Find Henley.", "talk", who="henley", then=phone_back),
    ], done="His plug won't answer his texts. He doesn't know why. He thinks it's the boat.", after=["follow_money"], badge="Lose my number",
        bonus=[how("Pickpocket", "Off the sink", "Get him to put it down"), flagged("Tell his mom", "to his mom", "Text his mom too", True),
               flagged("Page thirty", "to Jackson", "Text Jackson from it too", True)]),
    Mission("word", 3, "Word gets around", "Jayden", "Everybody should know who Henley is.", [
        Step("Tell three classmates something about Henley. Talk to them between classes.", "rumor", count=3, about="henley"),
        Step("Let it go round. Two bells.", "bell", count=2),
        Step("Henley's in the bathroom, losing it. Go listen.", "room", room="bathroom", then=henley_unravels),
    ], done="The whole school knows who Henley is. And he still trusts you.", after=["follow_money"], badge="Word gets around",
        bonus=[flagged("Stephanie", "He calls his vape his girlfriend", "Tell them about Stephanie", True), same_day("Patient zero", "Get it round in one day")]),
    Mission("tip_line", 3, "Tip line", "Mama Johnson", "Jackson want a dealer so bad baby. Give him one.", [
        Step("At lunch, Henley's backpack is under his table while he's in line. Put something in it.", ways=[
            Way("Your vape", "plant", what="vape"),
            Way("A note", "plant", what="note"),
        ]),
        Step("Tip off Jackson. He's in the hallway.", "tipped"),
        Step("Wait for the bell.", "bell", then=henley_called),
    ], done="Henley sat in Tyler's office for an hour. Tyler talked about being a teen the whole time.", after=["his_phone"], badge="Tip line",
        bonus=[flagged("Honest", "honest", "Tell Jackson it was you", True), how("Property of the ring", "A note", "Plant the note")]),
    Mission("wired", 3, "Wired", "Jayden", "Henley texting me questions all day. Normal questions. Jackson put a wire on him.", [
        Step("Henley's in the cafeteria at lunch. Talk to him, and feed him nonsense.", "talk", who="henley", then=lambda s: S.wired(s)),
        Step("Answer his questions.", None),
        Step("Now turn it round. His tape's still running. Get him talking about the blind ban.", "talk", who="henley", then=bait),
        Step("He's talking.", "confessed"),
        Step("Take the tape out of his backpack while he's in line.", "tape"),
    ], done="You've got Henley's tape. Henley's on it. Saying everything.", after=["tip_line"], badge="Wired",
        bonus=[flagged("Flattery", "flattered", "Get it out of him by telling him he's smart")]),
    Mission("on_air", 3, "On the air", "Mama Johnson", "Play it baby. For the whole damn school.", [
        Step("Get into the principal's office while he's out. The tape's long: roll his vending machine in front of the door, then play it on the PA.", "pa", tape="henley",
             then=henley_destroyed),
    ], done="Henley has no plug, no friends and no points.", points=400, gain=30, after=["wired", "word"], badge="Broadcast",
        bonus=[flagged("Prime time", "goose", "Play it while Tyler's on a goose chase"), clean("Untouchable")]),
    # Act 4: Jackson
    Mission("notebook", 4, "The notebook", "Mama Johnson", "Somebody told the hall monitor bout you. And that boy write everything down.", [
        Step("Jackson's in the hallway with his notebook. Take it while he's at the fountain, or get Paige to call him away.", ways=[
            Way("While he drank", "notebook", how="drink", then=lambda s: S.read_notebook(s)),
            Way("Paige", "notebook", how="paige", then=lambda s: S.read_notebook(s)),
        ]),
    ], after=["on_air"], badge="Page fourteen",
        bonus=[how("Accomplice", "Paige", "Get Paige to call him away")]),
    Mission("forgery", 4, "Forgery", "Jayden", "That notebook needs some new pages.", [
        Step("Write two pages in it.", "forged", count=2, start=forge),
        Step("Put it back on the bench before he's back from the fountain. Wait till he goes for a drink.", "notebook_back"),
    ], done="Jackson's notebook says some things now.", after=["notebook"], badge="Forger",
        bonus=[flagged("Fan fiction", "forged_tyler_ring", "Write that the principal runs the ring"), flagged("Innocent", "forged_innocent", "Write that you're innocent", True)]),
    Mission("chain_of_command", 4, "Chain of command", "Jayden", "Jackson finna read them pages. Out loud. To the principal.", [
        Step("Be in the hallway when the next bell goes.", "bell", test=lambda sc, w: getattr(sc, "room", "") == "school", then=jackson_reports),
    ], done="Jackson's in detention. Tyler has the notebook. Tyler's reading the whole thing.", after=["forgery"], badge="Chain of command"),
    Mission("big_brother", 4, "Big brother", "Mama Johnson", "That notebook say Colton on every page baby. Who the hell is Colton. Find out.", [
        Step("After school or on the weekend, go to the strip. Jackson goes there.", "strip"),
        jackson_on_the_strip(None),
    ], done="Colton. Jackson's big brother. He wants the school, and then Big Mark's door.", after=["chain_of_command"], badge="Big brother",
        bonus=[Bonus("Shadow", "Never get too close", lambda life, r: "close" not in r.get("flags", []))]),
    Mission("bad_signal", 4, "Bad signal", "Mama Johnson", "Jackson taking his brother everything. Get on that PA first baby. Tell the school what he is.", [
        Step("Get into the principal's office while he's out, and say something about Jackson on the PA.", "pa", test=lambda sc, w: S.pa_about_jackson(sc, w), then=lambda s: S.hallway_hears(s)),
    ], after=["big_brother"], badge="Bad signal", bonus=[clean("Clean getaway")]),
    Mission("swap", 4, "Swap", "Alena", "Jackson bringing the principal to Mama Johnson office. With a notebook. GO.", [
        Step("Get to your TVI's office before them.", "room", room="office", then=lambda s: S.swap_starts(s)),
        Step("Swap volume 23 for the real one. The shelf.", "swap", then=lambda s: S.swapped(s)),
    ], after=["bad_signal"], badge="He's blind Jackson", bonus=[Bonus("First try", "Do it the first time", lambda life, r: not r.get("failed"))]),
    Mission("colton", 4, "Colton", "Jayden", "Somebody asking for the blind kid at the De Facto door. Somebody big.", [
        Step("Colton's at the De Facto's door on the strip. Talk to him.", "answered"),
    ], done="Saturday. Inside. Real business. He doesn't know Big Mark already knows.", after=["bad_signal"], badge="Real business",
        bonus=[flagged("The tuba player", "tuba", "Tell him it's the tuba player", True)]),
    Mission("triangle", 4, "Triangle", "Mama Johnson", "Dr. McMillan want Jackson in band. Go play that piano till the flutes come baby.", [
        Step("Play the piano in the music room till the flutes come.", "flutes", then=the_triangle),
    ], points=300, gain=30, after=["chain_of_command"], badge="Ding"),
    # Act 5: the De Facto, the second ring
    Mission("second_ring", 5, "The other business", "Mama Johnson", "Big Mark want you baby. For real this time. The De Facto.", [
        Step("Talk to Big Mark at the De Facto.", "bigmark", then=mark_reveal),
    ], done="Two rings. The school by day. The De Facto by night.", after=["swap", "colton", "triangle"], badge="The second ring"),
    Mission("counterfeit", 5, "Counterfeit", "Big Mark", "Colton on my dance floor selling wristbands. Buy one.", [
        Step("Colton's on the De Facto's dance floor. Buy a wristband off him.", "bought_fake"),
        Step("Show it to the bouncer, inside the door.", "talk", who="bouncer", then=bouncer_checks),
        Step("They're all mad. Hit it on the dance floor so they all come over, and point them at him.", "hit", room="defacto", then=crowd_on_colton),
    ], done="Colton's thrown out of the De Facto. That's one.", after=["second_ring"], badge="Stickers on rubber bands",
        bonus=[same_day("One night only")]),
    Mission("behind_bar", 5, "Behind the bar", "Big Mark", "Gary off tonight. You on the bar little man.", [
        Step("Serve five kids at the bar. Listen to what they ask for, and hand it over.", "served", count=5),
    ], done="Five served. You're a bartender now. At a bar with no alcohol. Run by a man named Big Mark.", after=["second_ring"], badge="Bartender",
        bonus=[Bonus("Perfect pour", "Get every order right", lambda life, r: "wrong" not in r.get("flags", [])), no_snag("Nobody tried anything")],
        snags=[fake_customer]),
    Mission("the_door", 5, "The door", "Big Mark", "Colton still sending his people in. They say his name. Find them.", [
        Step("Stand with the bouncer. Listen to each kid at the door, and let them in or turn them away. Four right.", "door_right", count=4),
    ], done="Colton's people are out on the strip. Telling each other Colton sent them.", after=["counterfeit"], badge="Clipboard",
        bonus=[Bonus("Perfect door", "Don't get one wrong", lambda life, r: "door_wrong" not in r.get("flags", []))]),
    Mission("full_service", 5, "Full service", "Big Mark", "Colton drive a white car. He love that car. He leave it at the car wash with the windows down.", [
        Step("Go to the car wash on the strip.", "carwash"),
        Step("Get the manager's keys off his jacket while he's out.", "keys"),
        Step("Colton's car's in the tunnel with the windows down. Run it.", "tunnel", then=colton_soaked),
    ], done="Colton has a brush in his car. That's two.", after=["counterfeit"], badge="Full service",
        bonus=[flagged("Blow dry", "dryers", "Run the dryers on him too"), same_day("Express wash")]),
    Mission("headliner", 5, "Headliner", "Big Mark", "Colton on my floor with everybody he ever lied to. You on stage.", [
        Step("Play a gig on the De Facto's stage.", "gig"),
        Step("Big Mark hands you the mic.", "mic", start=mic),
    ], done="Colton's gone. Out of the De Facto, out of the strip. That's all of them.", after=["behind_bar", "the_door", "full_service"], badge="Headliner",
        bonus=[flagged("Little brother", "brother", "Bring up his little brother")]),
    Mission("two_rings", 5, "Two rings", "Mama Johnson", "Me and Big Mark. You the go-between baby. A box each way.", [
        Step("Get her box out of volume 23, on the shelf in her office.", "volume_23"),
        Step("Take it to Big Mark at the De Facto.", "bigmark", then=mark_box),
        Step("Bring his back to her office on a school day.", "room", room="office", then=two_rings_end),
    ], points=800, gain=50, after=["headliner"], badge="Two rings",
        bonus=[clean("Never caught"), unseen("Nobody saw a thing")]),
    # Your sister: a little side bit
    Mission("sister", 0, "Sister act", "Your sister", "Come talk to me when you're home. It's about Sister Agnes.", [
        Step("Talk to your sister at home.", "talk", who="sister", then=sister_talks),
    ], points=50, after=["reveal"], badge="Pray for him"),
]

# ----------------------------------------------------------------- the school board (the user, 2027-01-01: Tyler tries to save his job)

BOARD_DOOR, BOARD_AT = 9.0, 40.0  # Tyler by his office door; the board, partway down the hallway


def board_tyler(scene):
    return [{"id": "tyler", "room": "school", "x": BOARD_DOOR, "height": 0.0, "voice": TYLER, "name": "Tyler, at his office door", "calls": ML.BOARD_CALLS}]


def board_asks(scene):
    lines(scene, ML.BOARD_ASKS, BOARD_DOOR, 0.0)


def board_calm_start(scene):
    """From now till the bell: no PA, and nobody catching you."""
    r = S.record(scene.life)
    r["calm_from"] = r.get("busted", 0)
    r["flags"] = [f for f in r.get("flags", []) if f != "pa"]
    if getattr(scene, "room", "") == "school" and hasattr(scene, "soon"):
        scene.soon(9.0, lambda: lines(scene, [(JACKSON, ML.BOARD_JACKSON), (TYLER, ML.BOARD_TYLER_HUSH)], BOARD_DOOR + 3.0, 0.0))


def board_calm(scene, what):
    """The bell: was it quiet? If not, it starts over till the next one."""
    r = S.record(scene.life)
    if "pa" in r.get("flags", []) or r.get("busted", 0) > r.get("calm_from", 0):
        scene.app.say(ML.BOARD_SPOILED, interrupt=False)
        board_calm_start(scene)
        return False
    return True


def board_people(scene):
    def talk_to_them(scene):
        lines(scene, [("state", ML.BOARD_MEMBER)], BOARD_AT, 0.0)

        def said(k):
            def go():
                words, back = ML.BOARD_SAY[k]
                scene.jay(words, qso=True)
                S.event(scene, "board_said", which=k)
                scene.soon(5.0, lambda: lines(scene, [(TYLER, back)], scene.x + 2.0, scene.height))
                return ""

            return go

        scene.choose("The school board.", *[(words, said(k)) for k, (words, _) in enumerate(ML.BOARD_SAY)],
                     ("Say nothing", lambda: "They nod at you and write something down."))

    return [{"id": "board", "room": "school", "x": BOARD_AT, "height": 0.0, "voice": "state", "name": "The school board, with clipboards",
             "calls": ["And this is the hallway.", "Very clean. Is that mango?"], "use": talk_to_them}]


FRIEND_MISSIONS = [
    Mission("dre_ambassador", 0, "Brand ambassador", "Dre", "Brand ambassador bro. Hit it where three crowds see it. The hallway. The cafeteria. The De Facto.", [
        Step("Hit it where the hallway sees you.", "seen", room="school"),
        Step("Hit it where the cafeteria sees you.", "seen", room="cafeteria"),
        Step("Hit it where the De Facto sees you.", "seen", room="defacto", then=dre_says("That's reach bro. That's impressions.")),
    ], after=["dre_flavor"], badge="Brand ambassador"),
    Mission("dre_board", 0, "Board meeting", "Dre", "Braille club a board meeting. I'm on the board now. Settle three things.", [
        Step("Settle three things at braille club.", "club_item", count=3, then=dre_says("Motion carried. I don't know what that means.")),
    ], after=["dre_ambassador"], badge="Motion carried"),
    Mission("dre_franchise", 0, "Franchise", "Dre", "The arcade hustler want in. Beat him at his own bet. Then we talk.", [
        Step("Win the hustler's bet in the arcade.", "hustle", won=True, then=dre_says("Now he works for us. Franchise bro.")),
    ], after=["dre_board"], badge="Franchise"),
    Mission("mike_doors", 0, "Doors", "Lil Mike", "Every door in this school hit me in the head bruh. Go through six for me. I'ma watch.", [
        Step("Go through six different doors.", "room", count=6, test=distinct_room),
    ], after=["mike_munchies"], badge="Mind your head"),
    Mission("mike_corner", 0, "Corner man", "Lil Mike", "Fight club. I'm your corner man. I'm big. That's my whole job.", [
        Step("Win a fight at fight club, in the gym locker room.", "fight_won", club=True),
    ], after=["mike_doors"], badge="Corner man"),
    Mission("mike_sparklers", 0, "Sparklers", "Lil Mike", "VIP at the De Facto got bottle service bro. With SPARKLERS.", [
        Step("Get bottle service in the De Facto's VIP.", "vip_thing", thing="bottles"),
    ], after=["mike_corner"], badge="Sparklers"),
    Mission("quan_uncle", 0, "The uncle", "Quan", "My uncle at the lot asking who drove his car. Say something. Anything bro.", [
        Step("Go to the strip's parking lot and lean into his car.", "subs", then=uncle),
        Step("He wants an answer.", "answered"),
    ], after=["quan_drive"], badge="The car drove itself"),
    Mission("quan_ride", 0, "Taxi", "Quan", "Get a ride from the lot. My uncle driving. He don't know you. Be cool.", [
        Step("Get a ride from the strip's parking lot.", "ride"),
    ], after=["quan_uncle"], badge="Taxi"),
    Mission("quan_alarms", 0, "Symphony", "Quan", "Kick three tires. I wanna hear them all go off at once.", [
        Step("Set off three car alarms in the lot.", "tire", count=3),
    ], after=["quan_ride"], badge="Symphony", bonus=[quick("Allegro", 60, "Do it in under a minute")]),
    Mission("kiara_customs", 0, "Customs", "Kiara", "Celeste suitcase still at the bench. Mama Johnson need it. Jackson patrolling.", [
        Step("Get the suitcase off the bench on the strip.", "bench"),
        Step("Back in through the bathroom window with it.", "back"),
        Step("Walk it to Mama Johnson's office. Jackson's in the hallway: sneak past him.", "room", room="office"),
    ], after=["kiara_border"], badge="Customs", bonus=[Bonus("Nothing to declare", "Get past Jackson without him stopping you", lambda life, r: "stopped" not in r.get("flags", []))]),
    Mission("kiara_maple", 0, "Maple mango", "Kiara", "Celeste brought maple mango. Hit it three times on the De Facto floor so everybody ask.", [
        Step("Hit it three times at the De Facto.", "hit", room="defacto", count=3),
    ], after=["kiara_customs"], badge="Maple mango"),
    Mission("tyler_board", 0, "The school board", "Tyler", ML.BOARD_OFFER, [
        Step("Tyler's waiting by his office door, at the left end of the hallway. Talk to him.", "talk", who="tyler", then=board_asks),
        Step("Keep it calm till the next bell: nothing on the PA, and don't get caught.", "bell", test=board_calm, start=board_calm_start),
        Step("The school board is walking the hallway. Find them and say something good about Tyler.", "board_said"),
    ], done=ML.BOARD_DONE, points=200, after=["goose"]),
    Mission("kiara_celeste", 0, "Exchange student", "Kiara", "Celeste wanna see an American high school lunch. Sit with her. She gon apologize a lot.", [
        Step("Get a tray at lunch.", "tray"),
        Step("Sit down. She's at your table.", "sit", then=celeste_lunch),
    ], after=["kiara_maple"], badge="Sorry"),
]


def henleys(scene):
    return [henley(scene)]


PEOPLE = {
    ("middleman", 0): henleys, ("middleman", 1): lambda s: [dict(henley(s), use=lambda s: henley_wants(s))], ("middleman", 3): henleys,
    ("supply_chain", 0): lambda s: [henley(s, "cafeteria")] if lunch(s) else [],
    ("trust_fall", 0): henleys, ("trust_fall", 3): henleys,
    ("his_phone", 0): lambda s: [dict(henley(s), use=henley_phone_use)], ("his_phone", 2): henleys,
    ("word", 2): henleys,
    ("tip_line", 0): backpack, ("tip_line", 1): jackson_in_hallway,
    ("wired", 0): lambda s: [henley(s, "cafeteria")] if lunch(s) else [], ("wired", 2): lambda s: [henley(s, "cafeteria")] if lunch(s) else [],
    ("wired", 4): lambda s: take_tape(s) if lunch(s) else [],
    ("forgery", 1): lambda s: S.notebook_people(s),
    ("colton", 0): colton_at_the_door,
    ("counterfeit", 0): colton_selling, ("counterfeit", 1): bouncer_inside,
    ("behind_bar", 0): bar_people,
    ("the_door", 0): door_kid,
    ("detour", "fake_customer"): bouncer_inside,
    ("kiara_customs", 2): jackson_patrols,
    ("tyler_board", 0): board_tyler, ("tyler_board", 2): board_people,
}
DETOURS = {"fake_customer": Step("Get the bouncer. He's inside the door.", "talk", who="bouncer", then=thrown_out)}

S.TICKS.append(customs_tick)

def lists():
    """Add a list of people per mission to the story's."""
    return MISSIONS, FRIEND_MISSIONS, PEOPLE, DETOURS


def contacts():
    from .phone import Contact

    return {"Big Mark": Contact("bigmark", "Big Mark", BIGMARK, ["Little man. Talk to me."], ["the floor's full tonight", "you eat today little man?", "come by. bring nobody"],
                                [("What's up?", ["Two rings little man. Two rings.", "Everybody's under twenty-one. That's the rule. That's the whole rule."]),
                                 ("How's the door?", ["Clean. Thanks to you.", "My bouncer smiled yesterday. First time. It was scary."])])}

