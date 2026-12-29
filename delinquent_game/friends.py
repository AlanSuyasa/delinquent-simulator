"""Classmates you can get to know (the user, 2026-12-26; the idea of talking to anybody and making
friends is from Puerto Bravo by hxebolax, written fresh here).

Between classes and at lunch a few of them hang about the hallway and the cafeteria, saying
something now and then so you can find them by ear. Walk up and press Enter to talk. Talking with
someone counts once a day; enough of it and they'll give you their number, and they're in your
phone. Good friends do you a favor once a day: each one their own.
"""

from . import rep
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
        "conference": "The principal's at a conference till lunch bro. It's lawless. I saw a kid ride a chair down the stairs.",
        "half_day": "Half day bro. Everybody's pretending to care until lunch.",
        "sub": "Math's got a sub today. He thinks I'm a foreign exchange student. I'm from here.",
        "fire_drill": "Fire drill at lunch. I'm gonna walk out slow. Real slow. I'm gonna take the scenic route.",
        "pep_rally": "Pep rally at lunch bro. The principal's gonna dance. I've seen it. Nobody recovers.",
    }
    if day.event in news:
        said.append(news[day.event])
    deeds = {
        "tuba": "Everybody's saying somebody hotboxed the tuba. Was it you? It was you. The tuba smells like a fruit cup.",
        "flutes_caught": "Bro the flutes signed your cane. Brianna's telling everybody. She drew a heart on it.",
        "flutes_escaped": "You outran the whole flute section? They're still breathing into bags bro.",
        "threw_up": "Somebody threw up on the principal's shoes. That's legend shit. That's going in the yearbook.",
        "fights": "I heard you fought somebody with your cane. People are scared of you now. In a good way.",
        "badminton": "Is it true the principal plays badminton in the gym? Don't answer. I want it to be true.",
        "drum": "Somebody keeps hitting the bass drum. The band teacher thinks it's a ghost. Don't tell him.",
    }
    said += [deeds[d] for d in life.news if d in deeds][:1]
    p = getattr(scene, "principal", None)
    if p and p.room == scene.room and p.height == scene.height:
        side = "left" if p.x < scene.x else "right"
        said.append(f"Heads up. The principal's down the hall to your {side}. I can hear the shoes.")
    return said or ["Nothing bro. It's dead today. I'm about to start a rumor just to feel something.", "No tea. The tea is cold. Somebody do something."]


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
            def learn_name(scene, cid=self.cid, said=f"{self.name}. {self.about}"):
                meet(scene.life, cid)
                return [said]

            topics.insert(0, ("What's your name?", learn_name))
        return Contact(self.cid, name, self.voice, [self.hello[1 if known else 0]], self.texts, topics)


def hall_pass(scene):
    """Nate is a hall monitor. He has a whole pad."""
    if scene.day.hall_pass:
        return None
    scene.day.hall_pass = True
    return "Fine. Here. It says bathroom. It's good till the bell. If anybody asks I've never met you."


def charge(scene):
    """Ethan has a charger for everything."""
    left = scene.day.left
    if "geekbar" in scene.day.gone or left.get("geekbar", 0) >= 95:
        return None
    left["geekbar"] = min(100.0, left.get("geekbar", 0) + 25.0)
    return "Give it here. I've got a cable for everything. There. It's like twenty five percent fuller. Don't ask how that works."


def call_off_the_flutes(scene):
    """Brianna is the flute section leader."""
    flutes = getattr(scene, "flutes", None)
    if not flutes:
        return None
    flutes.rest = max(flutes.rest, 600.0)
    flutes.over()
    return "Okay. I'll tell the section you're off limits today. They'll cry. They cry anyway."


def cover(scene):
    """Aaliyah can make a scene anywhere: the principal goes to look."""
    p = getattr(scene, "principal", None)
    if not p or p.room != scene.room:
        return None
    p.calm = max(p.calm, 40.0)
    return "Watch this. Oh my god! Oh my god I think I saw a mouse! He's coming over here. Go. Go!"


def tip(scene):
    """Jordan knows when Coach isn't looking."""
    scene.day.score += 60
    return "Coach takes a nap in his office every day after third. Ten minutes. Everybody knows. Now you know. That's worth something."


def rumor(scene):
    """Marcus can start one about anybody."""
    if not hasattr(scene, "elsewhere"):
        return None
    scene.elsewhere = max(scene.elsewhere, 45.0)  # he goes out to the parking lot
    return "Say less. I'm telling everybody the principal's car alarm is going off. Give it a minute. He loves that car."


def record(life, cid):
    return life.friends.setdefault(cid, {"talks": 0, "last": 0, "number": False, "favor": 0})


def known(life, cid):
    """Whether you know who they are: you've asked their name, or really talked."""
    f = life.friends.get(cid)
    return bool(f and (f.get("talks") or f.get("met")))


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
            return ["You've already got it. Check your phone.", "You have it. I'm in there. Scroll."]
        if f["talks"] < NUMBER_AT - rep.has(scene, 1):
            return ["I don't know you like that yet.", "Maybe. Talk to me more first. Like on a different day."]
        f["number"] = True
        scene.app.phone.meet(life)
        return [c.thanks]

    def favor(scene):
        if f["favor"] == life.day:
            return ["I already did you one today. Tomorrow.", "One a day. That's the rule. I just made it up."]
        said = c.favor[1](scene)
        if said is None:
            return ["Not right now. Ask me later.", "Can't right now. Timing's wrong."]
        f["favor"] = life.day
        return [said]

    def give(scene):
        said = rep.give(scene, c.cid)
        if scene.day and c.cid in scene.day.given and f.get("gift") != life.day:
            f["gift"] = life.day  # a present counts as a day of talking
            f["talks"] += 1
        return said

    topics = [*base.topics, ("Can I get your number?", number), ("Give them the vape in your hand", give)]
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
        ["Did you hear about the lunch lady? No? Me neither. I'm about to make something up.", "Who's got tea? Somebody has tea. I can smell it.", "Bro. Bro. Bro. Okay nobody's listening. Cool."],
        ["Yo. You're the cane kid. I've heard things about you.", "My guy! Come here. I've got updates."],
        [("What's the tea?", gossip),
         ("Who's dating who?", ["Everybody's dating everybody bro. The flutes are dating the tubas. It's a whole thing.", "I can't tell you that. I can tell you that for five dollars."]),
         ("How do you know everything?", ["I listen bro. Nobody listens. I listen to the walls.", "I'm on six group chats. Two of them are teachers."])],
        ["bro you will NOT believe what just happened in the cafeteria", "the principal just said the word lit in a meeting. we have to move schools", "somebody put a goose in the trophy case. not me. probably not me"],
        ("Can you start a rumor?", rumor), "Put me in your phone. I'll text you first. I always text first.",
    ),
    Classmate(
        "aaliyah", "Aaliyah", 12, "Theater. I'm the lead in the spring play. It's about a lighthouse. I'm the lighthouse.",
        ["To be or not to be! That is literally the question!", "I can't do this. I can't do this. Okay I can do this.", "Somebody tell me I'm good. Anybody. A locker."],
        ["Oh my god hi. You walk like a man with a purpose. I love that.", "Darling! You came! I'm so emotional right now!"],
        [("What are you rehearsing?", ["The part where the lighthouse finds out it's a lighthouse. It's very powerful.", "My death scene. It's twelve minutes. Nobody's allowed to leave."]),
         ("Do a voice", ["Okay. This is my principal. Young man. That is a vape. I can smell the mango. Back to class.", "This is my mom on the phone. Hello? Hello? I can only see my ceiling."]),
         ("Are you okay?", ["No. I'm an artist.", "I'm great. I'm crying but that's just my face."])],
        ["just got cast as the lighthouse AGAIN. range who", "can you pretend to faint in third period. for the art", "the drama teacher said I have presence. I'm framing it"],
        ("Can you make a scene?", cover), "Yes! Text me! I'll send you my monologues. All of them.",
    ),
    Classmate(
        "ethan", "Ethan", 13, "I fix stuff. Phones. Calculators. Your vape. Don't tell anybody that last one.",
        ["Who unplugged my thing? Somebody unplugged my thing.", "Okay if I cross these two wires. No. Okay. Yes.", "This charger's for a microwave. Close enough."],
        ["Hey. You're the one with the talking calculator in the closet. Respect.", "My dude. What's broken?"],
        [("Can you fix my phone?", ["What's wrong with it? It talks? That's not broken. That's a screen reader.", "Bring it at lunch. Don't drop it in the toilet first."]),
         ("What are you building?", ["A robot that does homework. So far it does nothing. It's very relatable.", "A speaker for the bathroom. For ambiance."]),
         ("What's in your backpack?", ["Cables. Mostly cables. And a sandwich from Tuesday.", "A soldering iron and a dream."])],
        ["found a charger in the lost and found that fits NOTHING. so excited", "I can make the bell ring early. I won't. but I can", "my calculator just said 80085 by itself. its alive"],
        ("Can you charge my Geek Bar?", charge), "Sure. Put me in. I'll fix your phone if it breaks. It's free. It's not free.",
    ),
    Classmate(
        "brianna", "Brianna", 8, "I'm flute section leader. Yes. That flute section. We're very passionate.",
        ["One two three four. No. Again. From the top.", "Where's the piano player? Asking for the section.", "My embouchure is perfect today. Somebody notice."],
        ["Oh. It's you. The section talks about you a lot.", "Hi! The section says hi! They're not allowed near you, they're very sad."],
        [("Why do the flutes chase me?", ["You play the piano and you're mysterious. It's science. We can't help it.", "Honestly? I don't know. Nobody knows. It started in October."]),
         ("Was it you who signed my cane?", ["That was Kaylee. I drew the heart. Different person.", "I'd never. I signed the bent bit. Totally different."]),
         ("Play me something", ["Not here. The acoustics in this hallway are criminal.", "I only play for the conductor. Unless it's you. No. Not even you."])],
        ["the section wants to know if you're coming to band. I said no. they're crying", "we're doing a flute arrangement of your news sounder. dont ask", "all state was cancelled. the section blames you. I defended you"],
        ("Can you call off the flutes today?", call_off_the_flutes), "Okay. But if the section finds out I have your number it's over for both of us.",
    ),
    Classmate(
        "jordan", "Jordan", 14, "Point guard. Varsity. I'm the one who can't make a basket. Coach keeps me for my energy.",
        ["Let's go! Let's go! Nobody's here! Let's go anyway!", "Ball is life. Ball is life. I'm so tired.", "I swear the hoop moves when I shoot."],
        ["Yo it's the kid who made eight in a row without looking! Teach me!", "My man! You working out? You look strong. For a cane guy."],
        [("How's the team?", ["We lost by forty. It was a moral victory. Coach cried.", "Undefeated in practice. Defeated in games. It's a process."]),
         ("Teach me to shoot", ["Bro you should teach me. I've got two eyes and I've never made one.", "Bend your knees. That's all I know. That's all anybody knows."]),
         ("Where's Coach?", ["Office. Napping. He calls it film study.", "Out on the field yelling at a sprinkler."])],
        ["coach said I have heart. I asked about my shot. he said heart again", "pep rally friday. I'm doing a backflip. pray for me", "you should try out bro. we need somebody who can score"],
        ("Got any tips?", tip), "Bet. Text me if you ever wanna shoot around. You'll win. I don't care.",
    ),
    Classmate(
        "nate", "Nate", 15, "Hall monitor. Elected. Unopposed. Nobody else ran. I still won.",
        ["Walking feet! Walking feet! Nobody's running. Good. Walking feet anyway.", "Where's your pass? Not you. Generally. Everybody.", "I have a lanyard. It means something."],
        ["Do you have a pass? You don't. That's fine. I'm watching you.", "Oh. You. Okay. I didn't see anything. I see everything. I didn't see that."],
        [("Are you a snitch?", ["I'm a monitor. It's different. I monitor. I don't tell. Usually.", "Snitching is when you tell. I file reports. Completely different."]),
         ("What does the lanyard do?", ["It opens the teacher's lounge. They have a toaster in there. A good one.", "It means I'm in charge of the hallway. Between eight and three. Mostly."]),
         ("Why do you care so much?", ["Somebody has to. The principal can't be everywhere. Yet.", "My dad was a hall monitor. And his dad. It's a legacy."])],
        ["saw somebody running by the gym. it wasnt you. it was me. I was late", "the principal gave me a sticker today. it's a star. I'm keeping it forever", "I'm not texting you about anything illegal. this is a monitored device"],
        ("Can I get a hall pass?", hall_pass), "Fine. But this is a professional relationship. Don't text me after eight.",
    ),
]
BY_ID = {c.cid: c for c in ROSTER}
