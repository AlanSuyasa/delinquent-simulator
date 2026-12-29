"""Classmates you can get to know (the user, 2026-12-26; the idea of talking to anybody and making
friends is from Puerto Bravo by hxebolax, written fresh here).

Between classes and at lunch a few of them hang about the hallway and the cafeteria, saying
something now and then so you can find them by ear. Walk up and press Enter to talk. Talking with
someone counts once a day; enough of it and they'll give you their number, and they're in your
phone. Good friends do you a favor once a day: each one their own.
"""

from . import rep, story, whispers
from .phone import Contact

NUMBER_AT = 3  # days of talking before they'll give you their number
FRIENDS_AT = 5  # and before they'll do you a favor
IDLE = (9.0, 18.0)  # seconds between them saying something to nobody
HEARD = 14.0  # metres off you can hear them at it
SPOTS = [("school", 5.0, 0.0), ("school", 29.0, 0.0), ("school", 40.0, 0.0), ("school", 55.0, 0.0), ("school", 66.0, 0.0), ("school", 75.0, 0.0),
         ("school", 31.0, 3.5), ("school", 43.0, 3.5), ("school", 54.0, 3.5)]
LUNCH_SPOTS = [("cafeteria", 3.5, 0.0), ("cafeteria", 9.5, 0.0), ("cafeteria", 16.5, 0.0), ("cafeteria", 22.5, 0.0), ("school", 29.0, 0.0)]
OUT = 4  # of them about at once


def gossip(scene):
    """Marcus knows what's going on today, and what you did."""
    day, life = scene.day, scene.life
    said = []
    news = {
        "conference": "The principal at a conference till lunch bruh. It's lawless. I seen a kid ride a chair down the stairs.",
        "half_day": "Half day bruh. Everybody pretending to care till lunch.",
        "sub": "Math got a sub today. He think I'm a foreign exchange student. I'm from here bruh.",
        "fire_drill": "Fire drill at lunch. I'ma walk out slow. Real slow. I'ma take the scenic route.",
        "pep_rally": "Pep rally at lunch bruh. The principal gon dance. I seen it. Don't nobody recover.",
    }
    if day.event in news:
        said.append(news[day.event])
    deeds = {
        "tuba": "Everybody saying somebody hotboxed the tuba. Was it you? It was you. The tuba smell like a fruit cup.",
        "flutes_caught": "Bruh the flutes signed your cane. Brianna telling everybody. She drew a heart on it.",
        "flutes_escaped": "You outran the whole flute section? They still breathing into bags bruh.",
        "threw_up": "Somebody threw up on the principal shoes. That's legend shit. That's going in the yearbook.",
        "fights": "I heard you fought somebody with your cane. People scared of you now. In a good way.",
        "badminton": "It's true the principal play badminton in the gym? Don't answer. I want it to be true.",
        "drum": "Somebody keep hitting the bass drum. The band teacher think it's a ghost. Don't tell him.",
    }
    said += [deeds[d] for d in life.news if d in deeds][:1]
    p = getattr(scene, "principal", None)
    if p and p.room == scene.room and p.height == scene.height:
        side = "left" if p.x < scene.x else "right"
        said.append(f"Heads up. The principal down the hall to your {side}. I can hear the shoes.")
    return said or ["Nothing bruh. It's dead today. I'm finna start a rumor just to feel something.", "No tea. The tea cold. Somebody do something."]


class Classmate:
    def __init__(self, cid, name, voice, about, idle, hello, topics, texts, favor, thanks):
        self.cid, self.name, self.voice, self.about = cid, name, voice, about
        self.idle = idle  # what they say to nobody, so you can find them
        self.hello = hello  # when you walk up: [to a stranger, to a friend]
        self.topics = topics  # [(what you say, [replies])], or fn(scene) for the replies
        self.texts = texts  # what they text you once you've got their number
        self.favor = favor  # (what you ask, fn(scene) -> what they say, or None if not today)
        self.thanks = thanks  # when you ask for the number and get it

    def contact(self, scene, known):
        """Them, as somebody to talk to or text."""
        name = self.name if known else "A kid"
        topics = list(self.topics)
        if not known:
            # Nothing of their own till you know them, or the questions give away who it is
            # (the user, 2026-12-29): the small talk any kid you don't know has.
            def learn_name(scene, cid=self.cid, said=f"{self.name}. {self.about}"):
                meet(scene.life, cid)
                return [said]

            day = getattr(getattr(scene, "life", None), "day", 0)
            topics = whispers.topics(whispers.kind_of(self.cid, day), learn_name, in_class=bool(getattr(scene, "in_class", False)))
        return Contact(self.cid, name, self.voice, [self.hello[1 if known else 0]], self.texts, topics)


def hall_pass(scene):
    """Nate is a hall monitor. He has a whole pad."""
    if scene.day.hall_pass:
        return None
    scene.day.hall_pass = True
    return "Fine. Here. It say bathroom. It's good till the bell. If anybody ask I ain't never met you."


def charge(scene):
    """Ethan has a charger for everything."""
    left = scene.day.left
    if "geekbar" in scene.day.gone or left.get("geekbar", 0) >= 95:
        return None
    left["geekbar"] = min(100.0, left.get("geekbar", 0) + 25.0)
    return "Give it here. I got a cable for everything. There. It's like twenty five percent fuller. Don't ask how that work."


def call_off_the_flutes(scene):
    """Brianna is the flute section leader."""
    flutes = getattr(scene, "flutes", None)
    if not flutes:
        return None
    flutes.rest = max(flutes.rest, 600.0)
    flutes.over()
    return "Okay. I'ma tell the section you off limits today. They gon cry. They cry anyway."


def cover(scene):
    """Aaliyah can make a scene anywhere: the principal goes to look."""
    p = getattr(scene, "principal", None)
    if not p or p.room != scene.room:
        return None
    p.calm = max(p.calm, 40.0)
    return "Watch this. Oh my god! Oh my god I think I seen a mouse! He coming over here. Go. Go!"


def tip(scene):
    """Jordan knows when Coach isn't looking."""
    scene.day.score += 60
    return "Coach take a nap in his office every day after third. Ten minutes. Everybody know. Now you know. That's worth something."


def rumor(scene):
    """Marcus can start one about anybody."""
    if not hasattr(scene, "elsewhere"):
        return None
    scene.elsewhere = max(scene.elsewhere, 45.0)  # he goes out to the parking lot
    return "Say less. I'm telling everybody the principal car alarm going off. Give it a minute. He love that car."


def record(life, cid):
    return life.friends.setdefault(cid, {"talks": 0, "last": 0, "number": False, "favor": 0})


def known(life, cid):
    """Whether you know who they are: you've asked their name, or really talked."""
    f = life.friends.get(cid)
    return bool(f and (f.get("talks") or f.get("met")))


def knows_devin(life):
    """Devin, your friend who pings: you know him from the start, except in the story, where you meet him
    (the user, 2026-12-29: he pinged and was in your phone before you knew him)."""
    return not story.on(life) or known(life, "devin")


def meet_devin(scene):
    """Asking his name, or the first time you find him by his ping."""
    meet(scene.life, "devin")
    phone = getattr(scene.app, "phone", None)
    if phone is not None and scene.life is not None:
        phone.meet(scene.life)
    return ["Devin. We sit together sometimes. I can see your Geek Bar for you. Find me whenever bro."]


def meet(life, cid):
    """You know their name now, and you'll still know it in another room or another day: saved now
    (the user, 2026-12-26), not only at the end of the day."""
    if life is None:
        return
    f = record(life, cid)
    if not f.get("met"):
        f["met"] = True
        life.save()


def talking(scene, mate):
    """Them, face to face: what they'd talk about, with asking for the number and the favor."""
    life, c = scene.life, mate
    f = record(life, c.cid)
    base = c.contact(scene, known(life, c.cid))

    def number(scene):
        if f["number"]:
            return ["You already got it. Check your phone.", "You got it. I'm in there. Scroll bruh."]
        if f["talks"] < NUMBER_AT - rep.has(scene, 1):
            return ["I don't know you like that yet.", "Maybe. Talk to me more first. Like on a different day."]
        f["number"] = True
        scene.app.phone.meet(life)
        story.event(scene, "number", who=c.cid)
        return [c.thanks]

    def favor(scene):
        if f["favor"] == life.day:
            return ["I already did you one today. Tomorrow.", "One a day. That's the rule. I just made it up."]
        said = c.favor[1](scene)
        if said is None:
            return ["Not right now. Ask me later.", "Can't right now. Timing off."]
        f["favor"] = life.day
        story.event(scene, "favor", who=c.cid)
        return [said]

    def give(scene):
        said = rep.give(scene, c.cid)
        if scene.day and c.cid in scene.day.given and f.get("gift") != life.day:
            f["gift"] = life.day  # a present counts as a day of talking
            f["talks"] += 1
        return said

    topics = [*base.topics, ("Can I get your number?", number), ("Give them the vape in your hand", give), *story.topics(scene, c.cid)]
    if f["talks"] >= FRIENDS_AT:
        topics.append((c.favor[0], favor))
    return Contact(c.cid, base.name, c.voice, base.hello, c.texts, topics)


def talked(life, cid):
    """You've really talked: it counts once a day."""
    f = record(life, cid)
    if f["last"] != life.day:
        f["talks"] += 1
        f["last"] = life.day
        f["met"] = True
        life.save()


ROSTER = [
    Classmate(
        "marcus", "Marcus", 11, "I know everything that happens in this building. Before it happens. Sometimes I make it happen.",
        ["You heard about the lunch lady? Nah? Me neither. I'm finna make something up.", "Who got tea? Somebody got tea. I can smell it.", "Bruh. Bruh. Bruh. Okay ain't nobody listening. Cool."],
        ["Yo. You the cane kid. I heard things about you.", "My guy! Come here. I got updates."],
        [("What's the tea?", gossip),
         ("Who's dating who?", ["Everybody talking to everybody bruh. The flutes talking to the tubas. It's a whole thing.", "I can't tell you that. I can tell you that for five dollars."]),
         ("How you know everything?", ["I listen bruh. Don't nobody listen. I listen to the walls.", "I'm in six group chats. Two of them teachers."])],
        ["bruh you will NOT believe what just happened in the cafeteria", "the principal just said the word lit in a meeting. we gotta move schools", "somebody put a goose in the trophy case. not me. probably not me"],
        ("Can you start a rumor?", rumor), "Put me in your phone. I'll text you first. I always text first.",
    ),
    Classmate(
        "aaliyah", "Aaliyah", 12, "Theater. I'm the lead in the spring play. It's about a lighthouse. I'm the lighthouse.",
        ["To be or not to be! That is literally the question!", "I can't do this. I can't do this. Okay I can do this.", "Somebody tell me I'm good. Anybody. A locker. Please."],
        ["Oh my god hey. You walk like a man with a purpose. I love that.", "Baby! You came! I'm so emotional right now!"],
        [("What you rehearsing?", ["The part where the lighthouse find out it's a lighthouse. It's so powerful.", "My death scene. It's twelve minutes. Ain't nobody allowed to leave."]),
         ("Do a voice", ["Okay. This is my principal. Young man. That is a vape. I can smell the mango. Back to class.", "This my mama on the phone. Hello? Hello? I can only see my ceiling."]),
         ("You okay?", ["No. I'm a artist.", "I'm great. I'm crying but that's just my face."])],
        ["just got cast as the lighthouse AGAIN. range who", "can you pretend to faint in third period. for the art", "the drama teacher said I got presence. I'm framing it"],
        ("Can you make a scene?", cover), "Yes! Text me! I'll send you my monologues. All of them.",
    ),
    Classmate(
        "ethan", "Ethan", 13, "I fix stuff. Phones. Calculators. Your vape. Don't tell anybody that last one.",
        ["Who unplugged my thing? Somebody unplugged my thing.", "Okay if I cross these two wires. Nah. Okay. Yeah.", "This charger for a microwave. Close enough."],
        ["Aye. You the one with the talking calculator in the closet. Respect.", "My dude. What's broke?"],
        [("Can you fix my phone?", ["What's wrong with it? It talk? That ain't broke bruh. That's a screen reader.", "Bring it at lunch. Don't drop it in the toilet first."]),
         ("What you building?", ["A robot that do homework. So far it don't do nothing. It's real relatable.", "A speaker for the bathroom. For ambiance."]),
         ("What's in your backpack?", ["Cables. Mostly cables. And a sandwich from Tuesday bruh.", "A soldering iron and a dream."])],
        ["found a charger in the lost and found that fits NOTHING. so excited", "I can make the bell ring early. I won't. but I can", "my calculator just said 80085 by itself. its alive"],
        ("Can you charge my Geek Bar?", charge), "Bet. Put me in. I'll fix your phone if it break. It's free. It ain't free.",
    ),
    Classmate(
        "brianna", "Brianna", 8, "I'm flute section leader. Yes. That flute section. We real passionate.",
        ["One two three four. No. Again. From the top.", "Where the piano player at? Asking for the section.", "My embouchure perfect today. Somebody notice."],
        ["Oh. It's you. The section talk about you a lot.", "Hey! The section say hi! They ain't allowed near you. They so sad."],
        [("Why the flutes chase me?", ["You play the piano and you mysterious. It's science. We can't help it.", "Honestly? I don't know. Don't nobody know. It started in October."]),
         ("Was it you that signed my cane?", ["That was Kaylee. I drew the heart. Different person.", "I would never. I signed the bent part. Totally different."]),
         ("Play me something", ["Not here. The acoustics in this hallway criminal.", "I only play for the conductor. Unless it's you. Nah. Not even you."])],
        ["the section wanna know if you coming to band. I said no. they crying", "we doing a flute arrangement of your news sounder. dont ask", "all state was cancelled. the section blames you. I defended you"],
        ("Can you call off the flutes today?", call_off_the_flutes), "Okay. But if the section find out I got your number it's over for both of us.",
    ),
    Classmate(
        "jordan", "Jordan", 14, "Point guard. Varsity. I'm the one that can't make a basket. Coach keep me for my energy.",
        ["Let's go! Let's go! Ain't nobody here! Let's go anyway!", "Ball is life. Ball is life. I'm so tired.", "I swear the hoop moves when I shoot."],
        ["Yo it's the kid that made eight in a row without looking! Teach me!", "My man! You working out? You look strong. For a cane guy."],
        [("How the team doing?", ["We lost by forty. It was a moral victory. Coach cried.", "Undefeated in practice. Defeated in games. It's a process bruh."]),
         ("Teach me to shoot", ["Bruh you should teach me. I got two eyes and I ain't never made one.", "Bend your knees. That's all I know. That's all anybody knows."]),
         ("Where Coach at?", ["Office. Napping. He call it film study.", "Out on the field yelling at a sprinkler."])],
        ["coach said I got heart. I asked about my shot. he said heart again", "pep rally friday. I'm doing a backflip. pray for me", "you should try out bruh. we need somebody that can score"],
        ("Got any tips?", tip), "Bet. Text me if you ever wanna shoot around. You'll win. I don't care.",
    ),
    Classmate(
        "nate", "Nate", 15, "Hall monitor. Elected. Unopposed. Ain't nobody else run. I still won.",
        ["Walking feet! Walking feet! Ain't nobody running. Good. Walking feet anyway.", "Where your pass at? Not you. Generally. Everybody.", "I got a lanyard. It mean something."],
        ["You got a pass? You don't. That's fine. I'm watching you.", "Oh. You. Okay. I ain't see nothing. I see everything. I ain't see that."],
        [("You a snitch?", ["I'm a monitor. It's different. I monitor. I don't tell. Usually.", "Snitching is when you tell. I file reports. Completely different bruh."]),
         ("What the lanyard do?", ["It open the teachers lounge. They got a toaster in there. A good one.", "It mean I'm in charge of the hallway. Between eight and three. Mostly."]),
         ("Why you care so much?", ["Somebody gotta. The principal can't be everywhere. Yet.", "My daddy was a hall monitor. And his daddy. It's a legacy."])],
        ["seen somebody running by the gym. it wasnt you. it was me. I was late", "the principal gave me a sticker today. it's a star. I'm keeping it forever", "I ain't texting you about nothing illegal. this a monitored device"],
        ("Can I get a hall pass?", hall_pass), "Fine. But this a professional relationship. Don't text me after eight.",
    ),
]
BY_ID = {c.cid: c for c in ROSTER}
