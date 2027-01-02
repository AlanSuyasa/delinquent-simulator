"""Your phone: texting, and FaceTime, where they answer in their own voice. You choose what to say
from a list, and everything has replies written for it, so nobody ever answers something you
didn't say. Talking to the crackhead works the same way, face to face.
"""

import random

from medbox_engine.menu import Action, Info, Submenu

from . import jayden, talk
from .scene import Live, Scene

KEPT = 20  # lines remembered of each conversation
QUIET = (150.0, 260.0)  # seconds between people texting you first


class Contact:
    def __init__(self, cid, name, voice, hello, first, topics):
        self.cid, self.name, self.voice = cid, name, voice  # voice: an adult's name or a kid's number
        self.hello = hello  # how they pick up
        self.first = first  # what they text you out of nowhere
        self.topics = topics  # [(what you say, [replies])], or fn(scene) for the replies

    @property
    def short(self):
        return self.name.split(",")[0]


class Group(tuple):
    """Topics under one heading, a submenu of a conversation: Group(("Flirt", [topics]))."""

    @property
    def name(self):
        return self[0]

    @property
    def topics(self):
        return self[1]


def flat(topics):
    """Every topic, out of their groups."""
    for t in topics:
        if isinstance(t, Group):
            yield from flat(t.topics)
        else:
            yield t


def prune(topics, keep):
    """The same groups, with only the topics keep(topic) likes, and no empty groups."""
    out = []
    for t in topics:
        if isinstance(t, Group):
            inner = prune(t.topics, keep)
            if inner:
                out.append(Group((t.name, inner)))
        elif keep(t):
            out.append(t)
    return out


def items(topics, act, wrap):
    """Menu items for topics: act(topic) is an item, wrap(title, items) is the menu for a group."""
    out = []
    for t in topics:
        if isinstance(t, Group):
            out.append(Submenu(t.name, lambda t=t: wrap(t.name, items(t.topics, act, wrap)), hint=None))
        else:
            out.append(act(t))
    return out


# ----------------------------------------------------------------- answers that depend on the game


def percent(scene):
    day = scene.day
    if "geekbar" in day.gone:
        return ["Bruh they took it. You ain't got a percent."]
    if "geekbar" not in day.left:
        return ["Bruh you ain't got no Geek Bar. What percent of nothing?"]
    n = round(day.left["geekbar"])
    if n <= 0:
        return ["Zero bruh. It's dead. Go see your TVI."]
    return [f"Last I seen it was {n} percent.", f"Like {n} percent bruh."]


def volume_23(scene):
    if scene.day.volume_23:
        return ["It's in volume 23 honorable. Go read it."]
    return ["Volume 23 just fractions right now honorable.", "Nothing yet. Come by the office. Start the embosser first."]


def standing(scene):
    return [f"On the record, your braille is coming along. {scene.life.standing()}"]


def paprika(scene):
    if scene.life.jar:
        return [f"You have {scene.life.jar} left at home, honorable. Finish your paprika."]
    if scene.life.met_jar:
        return ["Bring four hundred points to my desk and we gon talk about seasoning."]
    return ["Walk home today honorable. Look for my car."]


def police(scene):
    if getattr(scene, "wanted", 0):
        return ["They're looking for you, captain! Dumpster! Get in the dumpster!"]
    return ["Quiet tonight. Too quiet. Regular quiet, actually.", "I haven't heard a siren since I heard the last one."]


def tip(place):
    """Tell Tyler where the vapes are. If the principal's at work, that's the last you'll hear of him for a minute."""

    def answer(scene):
        school = next((s for s in scene.app.stack if hasattr(s, "send_off") and not s.done), None)
        return school.send_off(place, scene) if school else talk.GOOSE_CLOSED

    return answer


CONTACTS = [
    Contact(
        "devin", "Devin, your friend", 0,
        ["Yo bruh why we FaceTiming. I'm right down the hall.", "Bruh. I'm eating. Talk."],
        ["bruh it's a squirrel outside the gym and it know my name", "we had homework? be honest", "bruh I just seen the principal practicing a kickflip"],
        [
            ("What percent am I on?", percent),
            ("Where are you?", ["Bro just track me. J. Then W.", "Behind you. Nah. I don't know bruh. A hallway."]),
            ("Did we have homework?", ["I was finna ask you that.", "It was a sheet. I ate lunch on it."]),
            ("How's the squirrel?", ["He brought a friend bruh.", "We made eye contact. I lost.", "He got my locker combination. I can tell."]),
            ("Is the principal around?", ["I heard them shoes a minute ago. Be careful.", "Bruh he always around. That's his whole job."]),
            ("You good?", ["I'm so good. I had nachos.", "I'm tired bruh. I woke up at like. Today."]),
        ],
    ),
    Contact(
        "tvi", "Mama Johnson", "tvi",
        ["Hey honorable this a braille call. We only talking about braille.", "Make it quick honorable I'm in a I E P meeting."],
        ["Reminder honorable. Bring your tactile learning materials.", "Somebody told the principal braille club real quiet. Good."],
        [
            ("Is there anything in volume 23?", volume_23),
            ("How am I doing in braille club?", standing),
            ("I need more paprika", paprika),
            ("The principal's asking questions", ["Then you tell the principal about the letter A honorable.", "Let me handle that. I'ma invite the principal to a I E P meeting. Don't nobody survive them."]),
            ("Can you write me a pass?", ["Second period honorable. Come to the office. You was with me the whole time.", "I got a whole pad of them. Come get one."]),
            ("I got caught", ["With what honorable? With literacy?", "Keep your head down for a day. They forget. They got email."]),
        ],
    ),
    Contact(
        "mom", "Mom", "mom",
        ["Hello? Hello? I can only see my ceiling. This thing on?", "Hey baby. Why you ain't in class?"],
        ["You ate lunch? Love, Mom.", "Why your backpack smell like a mango? Love, Mom.", "We out of paprika. We got paprika? Love, Mom."],
        [
            ("What's for dinner?", ["Chili. It need paprika. Love, Mom.", "Chili again. Don't make that face. I know you making it. Love, Mom."]),
            ("I'm at braille club", ["I'm so proud of you baby. You there every day. Love, Mom.", "Your TVI say you a natural. A natural what she ain't say. Love, Mom."]),
            ("Why do I smell like mango?", ["That was gon be my question. Love, Mom.", "I ain't bought no mangoes. I checked the receipts. Love, Mom."]),
            ("I'll be home late", ["How late? Wear a jacket. Love, Mom.", "Be careful at the road baby. Listen twice. Love, Mom."]),
            ("Love you", ["I love you too. We still gon talk about the mango. Love, Mom.", "Love you baby. Love, Mom."]),
        ],
    ),
    Contact(
        "tyler", "Tyler, who says he's a student", "principal",
        ["Greetings, fellow teen. It is I, Tyler.", "Yo. It is Tyler, from the student body."],
        ["Greetings fellow student. Where do the cool teens keep their vapes. From, Tyler", "I too dislike the principal, who is actually very fair. From, Tyler", "What room is the braille club in. I am asking as a teen."],
        [
            ("Who is this?", ["It is Tyler. I am sixteen years of age. I enjoy the video game.", "A teen. Please do not check the staff directory."]),
            ("Is this the principal?", ["No. And I am hurt by that. The principal works very hard.", "Absolutely not. Per page nine of the handbook, I am Tyler."]),
            *[(f"The vapes are {place}", tip(place)) for place in talk.GOOSE],
            ("What's your favorite class?", ["Detention. I mean, lunch.", "All of them. Attendance is important. And lit."]),
            ("Stop texting me", ["That is what is up. I will text you tomorrow.", "Understood, bro. This has been noted in your file. My file. My phone."]),
        ],
    ),
]



JUST_BRAILLE = Contact(  # Mama Johnson, before you know (the story)
    "tvi", "Mama Johnson, your TVI", "tvi",
    ["Hey baby this Mama Johnson. This about braille?", "Make it quick baby I'm in a I E P meeting."],
    ["Don't forget your cane baby.", "Second period. My office. Don't be late baby."],
    [
        ("How am I doing?", ["You a natural baby.", "Your I E P say you doing great. I wrote it."]),
        ("Can you write me a pass?", ["Second period. Come to the office. You was with me the whole time.", "Come get one baby."]),
        ("What's the embosser for?", ["Braille baby.", "Don't worry bout the embosser baby."]),
    ],
)


def bully(scene):
    if getattr(scene, "bully", None):
        scene.bully = None
        scene.day.score += 80
        return ["That dude? He cried at the eighth grade science fair. Aye! Kyle! How the volcano doing? ... Yeah. He leaving."]
    return ["Who? Jayden that's a wall bruh."]


def paige_advice(scene):
    """Alena knows how you're doing with Paige, and tells you."""
    from . import paige

    return paige.advice(scene.life)


def debt(scene):
    n = scene.life.ious
    if not n:
        return ["I ain't never took nothing from you in my life. Yet."]
    return [f"I left IOUs. That's {n}. That's a system.", f"It's only {n}. Jesus forgive debts. Look it up."]


SISTER = Contact(
    "sister", "Your twin sister", 1,
    ["What. I'm busy. I'm laying down.", "If this about the shoebox I got a lawyer."],
    ["sister bernadette found my vape. she said it was a good flavor", "you had bible in SCIENCE again? I go to CATHOLIC school and we had science", "we doing confession today what's something normal I can say", "I gave up lying for lent. just kidding"],
    [
        ("How was Catholic school?", [
            "We had biology. With a nun. She drew a better diagram than you ever gon see. I mean. You know what I mean.",
            "Somebody lit the incense and three people asked who holding.",
            "Uniform check. They measured my skirt and missed a whole ounce.",
        ]),
        ("We did Leviticus. In science", [
            "How you getting more Bible than me? I got a crucifix in the gym.",
            "You a atheist at public school and you know more goats than the priest.",
        ]),
        ("You owe me", debt),
        ("Are you high right now?", ["No. Why. Who said that. The dog said that? We don't got a dog.", "I ain't high. I'm just really understanding this ceiling."]),
        ("Want me to put in a word with my TVI?", ["Tell her it's four hundred girls here and one of them dealing oregano.", "She already called me. She said the word expansion and hung up."]),
        ("Don't tell mom", ["Mom in the kitchen asking where YOURS at.", "That's gon cost you. I take IOUs too."]),
    ],
)
ALENA = Contact(  # your friend (the user, 2026-12-26: she was the girlfriend, and now she's a friend who needs a TVI too)
    "alena", "Alena, your friend", 17,
    ["Hey Jayden. I'm in a parking lot between two schools. That's my whole life.", "Hey. Make it good. I got statistics in ten."],
    ["my professor just said the word pedagogy eleven times. I counted. for you", "eat something that ain't a vape today", "my brother dropping me off later. you gon hear the subs",
     "the college disability office lost my braille again. third time. they making a folder about me"],
    [
        ("How's college?", [
            "I'm seventeen and a forty year old man asked me for my notes. I charged him.",
            "They let you just leave. Whenever. I left twice today to see if it was true bruh.",
            "Good. The college send my stuff to our TVI and she braille it. She hate statistics. She say so in braille.",
        ]),
        ("Are you at the office today?", ["Second period like always. Save me the good chair. The one that don't scream.", "Yeah. She making me do the abacus. At seventeen. In college."]),
        ("The principal walked me to class again", ["He held the door for me this morning. He said have a great day professor.", "That's what you get for having an enrollment."]),
        ("That guy wants to fight me", bully),
        ("Are you coming over Sunday?", ["For the steak. I'm coming for the steak. You gon be there too.", "Your mom already texted me. She said the good one mine."]),
        ("Do I smell like mango?", ["You smell like a mango big brother.", "You smell like a fruit salad with a secret."]),
        ("What do I say to Paige?", paige_advice),
    ],
)
CONTACTS += [SISTER, ALENA]

# Not in your phone: you have to go and find them.
CART = Contact(
    "cart", "The crackhead", "cart",
    ["Sit down, sit down. Not there. That's the captain's chair.", "I knew it was you. I heard the stick."],
    [],
    [
        ("Tell me about the boat", [
            "Twenty two feet. Fiberglass. I called her Linda. Then I met a Linda, and it got complicated.",
            "You ever steer a boat blindfolded? You'd be good at it. It's all listening.",
            "It didn't sink. People say it sank. It went to look at the bottom.",
        ]),
        ("What's in the cart?", [
            "Seventeen remotes. One of them does something, somewhere, to somebody.",
            "That's the recycling. That's the other recycling. That's a trumpet. Don't tell the trumpet kid.",
        ]),
        ("How do I cross the road?", [
            "Listen to it. It breathes in, then it breathes out, and then you cross.",
            "Wait for one to go by. Right behind a car is the safest place on a road. I did the math on a bag.",
        ]),
        ("Any police around?", police),
        ("Got any advice?", [
            "Stay in school. They have a roof. I respect a roof.",
            "Don't trust a quiet dog. A loud dog has told you everything.",
            "Be nice to whoever makes the lunch. That's free. That's free money.",
        ]),
        ("How are you doing?", [
            "You know, nobody asks. I'm all right. My feet are cold and the moon's out.",
            "Better, now there's company. What do you hear tonight? I hear a refrigerator.",
        ]),
    ],
)


TRANSFERS = [50, 100, 200, 500, 1000]


def bank(scene):
    """The phone's Bank transfer (the user, 2026-12-29: "a simple transfer"): savings onto you."""
    day, life = scene.day, scene.life

    def move(n):
        def go(app):
            got = day.transfer(n or life.points)
            if not got:
                return "Nothing in your savings to move."
            return f"Moved {got}. {day.wallet()}"

        return Action(f"Move {n}" if n else "Move all of it", go, sound=None)

    amounts = [n for n in TRANSFERS if n <= life.points]
    return Live(
        scene,
        "Bank transfer",
        [
            Info(f"{life.points} in your savings, {day.score} on you. What you move is on you: a robber or the cops can take it, and you can bet it."),
            *[move(n) for n in amounts],
            *([move(0)] if life.points else []),
        ],
    )


def story_topics(scene, cid):
    from . import story

    return story.topics(scene, cid)


class Phone:
    """One for the whole game: the conversations, and what hasn't arrived yet."""

    def __init__(self, app, rng=random):
        self.app = app
        self.rng = rng
        self.logs = {c.cid: [] for c in [*CONTACTS, CART]}  # [("you" or "them", text)]
        self.unread = []  # contact ids
        self.arriving = []  # [(seconds, contact, text)], texts on their way
        self.last = {}  # what each of them last answered each thing with
        self.next = rng.uniform(40.0, 90.0)  # seconds until somebody texts you
        self.friends = []  # classmates whose numbers you've got, as contacts
        app.background.append(lambda app, dt: self.update(dt))

    def contacts(self):
        from . import story

        scene = self.scene()
        life = getattr(scene, "life", None) or getattr(getattr(scene, "scene", None), "life", None)
        mine = CONTACTS
        if story.on(life) and not story.ring_yet(life):
            mine = [JUST_BRAILLE if c.cid == "tvi" else c for c in CONTACTS]  # she's only your TVI, so far
        from .friends import knows_devin

        if not knows_devin(life):  # in the story you haven't met him yet
            mine = [c for c in mine if c.cid != "devin"]
        from . import moments

        return moments.contacts(life, [*mine, *self.friends, *story.contacts(life)])

    def meet(self, life):
        """Everybody whose number is in your phone, from your life."""
        from .friends import BY_ID

        from . import paige

        self.friends = [BY_ID[cid].contact(None, True) for cid, f in life.friends.items() if f.get("number") and cid in BY_ID]
        her = paige.contact(life)
        if her:
            self.friends.insert(0, her)
        for c in self.friends:
            self.logs.setdefault(c.cid, [])

    def reply(self, scene, contact, topic, here=False):
        """What they say to that: not the same twice running, if there's a choice."""
        said, replies = topic
        if callable(replies):
            replies = replies(scene)
        from . import where

        if here:  # face to face: no hallway in the club. On the phone they could be anywhere
            replies = where.fits(replies, scene)
        key = (contact.cid, said)
        fresh = [r for r in replies if r != self.last.get(key)] or replies
        self.last[key] = self.rng.choice(fresh)
        return self.last[key]

    # ----------------------------------------------------------------- time

    def scene(self):
        """Where you are, if you can get to your phone there."""
        scene = next((s for s in reversed(self.app.stack) if isinstance(s, Scene)), None)
        if not scene or scene.done or scene.fighting:
            return None
        lesson = getattr(scene, "lesson", None)
        if not lesson:
            return scene
        # In class only answers get through, and only while you're awake.
        return lesson if hasattr(lesson, "buzzed") and not (lesson.over or lesson.asleep or lesson.phone_gone) else None

    def update(self, dt):
        scene = self.scene()
        if not scene:
            return  # it stays in your bag until class is over
        due = [a for a in self.arriving if a[0] <= dt]
        self.arriving = [(seconds - dt, contact, text) for seconds, contact, text in self.arriving if seconds > dt]
        for _, contact, text in due:
            self.arrive(contact, text)
        if not isinstance(scene, Scene):
            return
        from . import moments

        moments.phone_day(self, scene)  # the day's birthdays and holidays
        self.next -= dt
        if self.next <= 0 and self.app.stack[-1] is scene:
            self.next = self.rng.uniform(*QUIET)
            contact = self.rng.choice(self.contacts())
            self.arrive(contact, moments.random_text(getattr(scene, "life", None), contact.cid, self.rng) or self.rng.choice(contact.first))

    # ----------------------------------------------------------------- texts

    def log(self, contact, who, text):
        self.logs.setdefault(contact.cid, []).append((who, text))
        del self.logs[contact.cid][:-KEPT]

    def arrive(self, contact, text):
        self.log(contact, "them", text)
        scene = self.scene()
        if scene:
            self.app.engine.fx("phone", **scene.heard(scene.x, scene.height, 0.45))
            if not isinstance(scene, Scene):
                scene.buzzed()
        self.app.say(f"{contact.short}: {text}", interrupt=False, buffer="Phone")
        if contact.cid not in self.unread:
            self.unread.append(contact.cid)

    def send(self, scene, contact, topic):
        self.log(contact, "you", topic[0])
        self.app.buffers.add("Phone", f"You to {contact.short}: {topic[0]}", speak=False)
        self.arriving.append((self.rng.uniform(1.5, 4.0), contact, self.reply(scene, contact, topic)))

    # ----------------------------------------------------------------- menus

    def menu(self, scene):
        def chat(contact):
            def text(topic):
                def send(app):
                    self.send(scene, contact, topic)
                    return "Sent."

                return Action(topic[0], send, sound=None)

            def lines():
                last = self.logs.setdefault(contact.cid, [])
                return Live(scene, "Messages", [Info(f"{'You' if who == 'you' else contact.short}: {said}") for who, said in reversed(last)] or [Info("Nothing yet")])

            def build():
                if contact.cid in self.unread:
                    self.unread.remove(contact.cid)
                return Live(
                    scene,
                    contact.name,
                    [
                        Submenu("Send a text", lambda: Live(scene, f"Text {contact.short}", items([*contact.topics, *story_topics(scene, contact.cid)], text, lambda title, i: Live(scene, title, i))), hint=None),
                        Action("FaceTime", lambda app: app.push(Call(self, scene, contact), sound=False), sound=None),
                        Submenu("Read the messages, newest first", lines, hint=None),
                    ],
                )

            new = ", new" if contact.cid in self.unread else ""
            return Submenu(contact.name + new, build, hint=None)

        from . import rep

        standing = Action("Your rep", lambda app: app.say(rep.standing(getattr(scene, "life", None), getattr(scene, "day", None))), sound=None)
        from . import achievements, story

        top = [standing, Submenu("Achievements", lambda: achievements.menu(self.app, scene), hint=None)]
        from . import moments

        if moments.plans_today(getattr(scene, "life", None)):
            top.insert(0, Submenu("Today's plans", lambda: moments.plans_menu(scene), hint=None))
        if getattr(scene, "life", None) and getattr(scene, "day", None):
            top.insert(1, Submenu("Bank transfer", lambda: bank(scene), hint=None))
        if story.on(getattr(scene, "life", None)) and hasattr(scene, "choose"):
            top.insert(0, Submenu("Missions", lambda: story.menu(scene), hint=None))
            theirs = story.phone_of(scene)
            if theirs:
                top.insert(1, Submenu(f"{theirs[0]}'s phone", lambda: story.spoof_menu(scene), hint=None))
        return Live(scene, "Phone", [*top, *[chat(c) for c in self.contacts()]])


SIGNAL = [(0.1, 5), (0.35, 3), (0.7, 2)]  # how rough a call's line is, and how often (the user, 2026-12-29: "lag and stuff")
NO_SIGNAL = ("train", "trainbath", "station", "boiler")  # rooms the signal's worse in
BAD_LINE = 0.6


def connection(rng, room=""):
    rough = rng.choices([r for r, _ in SIGNAL], [w for _, w in SIGNAL])[0]
    return min(1.0, rough + (0.3 if room in NO_SIGNAL else 0.0))


class Call(Live):
    """FaceTime. You pick what to say, and they answer out loud."""

    leaving = "Hang up"
    on_the_phone = True  # their voice comes through G.722 (scene.on_the_phone)

    def __init__(self, phone, scene, contact):
        super().__init__(scene, contact.short, self.said(scene, contact))
        self.phone, self.contact = phone, contact
        self.ringing = phone.rng.uniform(2.2, 4.5)
        self.ring = 0.0
        self.last = ""
        self.rough = connection(phone.rng, getattr(scene, "room", ""))  # how bad this call's line is

    def said(self, scene, contact):
        from . import moments

        said = items([*contact.topics, *moments.topics(scene, contact)], lambda topic: Action(topic[0], lambda app: self.ask(topic), sound=None), lambda title, i: Live(scene, title, i))
        return [*said, Action(self.leaving, lambda app: app.pop(), sound=None)]

    def retopic(self, contact):
        """They're somebody else to you now (you've learned their name): their own things to talk about."""
        self.contact = contact
        self.title = contact.short
        self.items = self.said(self.scene, contact)
        self.pos = 0

    def enter(self, app):
        self.app = app
        app.say(f"Calling {self.contact.short}. Escape hangs up.")

    def update(self, app, dt):
        super().update(app, dt)
        if self.ringing <= 0 or app.stack[-1:] != [self]:
            return
        self.ringing -= dt
        self.ring -= dt
        if self.ringing <= 0:
            self.pick_up()
        elif self.ring <= 0:
            self.ring = 1.5
            app.engine.fx("phone", **self.scene.heard(self.scene.x, self.scene.height, 0.3))

    def pick_up(self):
        if self.on_the_phone and self.rough >= BAD_LINE:
            self.app.say("The connection's bad.", interrupt=False)
        self.speak(self.phone.rng.choice(self.contact.hello))
        from . import moments

        also = moments.pickup(getattr(self.scene, "life", None), self.contact, self.phone.rng)
        if also:  # somebody else on their end, saying hi
            self.speak(also[2], voice=also[0], name=also[1])
        self.app.say(f"Up and Down for what to say, and Enter to say it. Tab repeats them. {self.items[self.pos].text()}", interrupt=False)

    def speak(self, text, voice=None, name=None):
        self.last = text
        self.phone.log(self.contact, "them", text)
        voice, name = voice or self.contact.voice, name or self.contact.short
        call = {"phone": self.rough if self.on_the_phone else None}
        if hasattr(self.scene, "qso") and jayden.mode(self.scene.app) >= jayden.CONVERSATIONS:  # a QSO: they wait for Jayden's over
            self.scene.talk(voice, text, *self.place(), 0.8, name=name, qso=True, **call)
        elif hasattr(self.scene, "add_voice"):  # they finish one line before the next, and answers are never dropped
            self.scene.talk(voice, text, *self.place(), 0.8, name=name, keep=True, **call)
        else:  # in class, on FaceTime under the desk
            self.scene.talk(voice, text, *self.place(), 0.8, name=name, **call)

    def place(self):
        """Where their voice comes from: your hand."""
        return self.scene.x, self.scene.height

    def ask(self, topic):
        self.phone.log(self.contact, "you", topic[0])
        jay = getattr(self.scene, "jay", None)
        if jay:
            jay(topic[0], qso=True)  # Jayden says it, and they come back with their QSL
        self.speak(self.phone.reply(self.scene, self.contact, topic, here=not self.on_the_phone))

    def key(self, app, key):
        if key.name == "tab":
            app.say(self.last or "It's still ringing.")
        elif self.ringing <= 0 or key.name == "escape":
            super().key(app, key)


class FaceToFace(Call):
    """The same, but they're standing right there."""

    on_the_phone = False  # their own voice, not a call's
    leaving = "Say goodbye"

    def __init__(self, scene, x, met, contact=CART):
        super().__init__(scene.app.phone, scene, contact)
        self.ringing = 0.0
        self.x = x
        self.met = met  # called once you've really talked
        self.asked = 0

    def enter(self, app):
        self.app = app
        self.pick_up()

    def place(self):
        return self.x, 0.0

    def ask(self, topic):
        super().ask(topic)
        self.asked += 1
        if self.asked == 2:
            self.met()
