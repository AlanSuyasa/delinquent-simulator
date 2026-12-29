"""What kids you don't know whisper back (the user, 2026-12-29: "all the whisper lines to every kid are
the same", and the questions a classmate had gave away who they were).

Every kid you don't know yet gets a way of talking, KINDS, the same one for that kid all day: the
same questions, different answers, and nothing that tells you who it is. Once you know a classmate
they have their own things to talk about (friends.py). Few commas: the voices stop at every one.
"""

import zlib

# The questions anybody can be asked. In class there are more (CLASS_ONLY).
ASK = ("How's it going?", "What are we doing?", "Got a pencil?", "Did you do the homework?", "What's your name?")
CLASS_ONLY = ("What's the teacher's deal?",)

KINDS = {
    "chill": {
        "How's it going?": ["It's going. Slow.", "I'm chilling bruh. Always chilling.", "Can't complain. I mean I could."],
        "What are we doing?": ["Something with the board. I stopped looking.", "Page something. Don't stress it."],
        "Got a pencil?": ["Here. Keep it. I got like nine.", "Take mine. I ain't using it anyway."],
        "Did you do the homework?": ["Half. The easy half.", "Nah. Didn't nobody do it. We all in this together."],
        "What's your name?": ["Why. You writing a book?", "Just call me bruh. Everybody do."],
        "What's the teacher's deal?": ["She alright. Just don't wake her up.", "Leave her alone and she leave you alone."],
    },
    "nervous": {
        "How's it going?": ["Shh. Bad. I mean good. Shh.", "We finna get in trouble for this."],
        "What are we doing?": ["The worksheet. The one on your desk. Please do the worksheet.", "I don't know and I'm scared to ask."],
        "Got a pencil?": ["Yeah. Take it. Just stop whispering.", "I got one. It's my only one. Okay take it."],
        "Did you do the homework?": ["Twice. In case I lost the first one.", "Yeah. You did? Oh nah. Oh nah."],
        "What's your name?": ["Why you need my name. You telling on me?", "I'd rather not say right now."],
        "What's the teacher's deal?": ["She see everything. Everything.", "Don't make her look over here. Please."],
    },
    "nerd": {
        "How's it going?": ["Good. I finished early. Again.", "Great actually. We get to the fun chapter Friday."],
        "What are we doing?": ["Chapter four. Page sixty two. Question three.", "It's on the board. Well. You know what I mean. Chapter four."],
        "Got a pencil?": ["Mechanical or wood? I got both.", "Here. It's point five lead. Don't press hard."],
        "Did you do the homework?": ["Yeah. And the extra credit.", "I did it Sunday. For fun."],
        "What's your name?": ["I sit here every day. Okay fine. That's fair. You can't see me.", "We been in class together for weeks. Never mind."],
        "What's the teacher's deal?": ["She grade fair. Show your work.", "She like it when you ask questions. Real ones."],
    },
    "rude": {
        "How's it going?": ["It was going better before you talked.", "Why you talking to me."],
        "What are we doing?": ["Minding our business. Try it.", "Not talking. That's what I'm doing."],
        "Got a pencil?": ["Buy one.", "Nah. Ask somebody that like you."],
        "Did you do the homework?": ["Not for you to copy.", "Mind your homework."],
        "What's your name?": ["None of your business.", "Figure it out."],
        "What's the teacher's deal?": ["Same as yours. Annoying.", "Ask her. Loud. I dare you."],
    },
    "sleepy": {
        "How's it going?": ["Huh. Oh. Tired.", "I been awake since like. Today."],
        "What are we doing?": ["Sleeping. I was. Sleeping.", "Wake me up when it's lunch."],
        "Got a pencil?": ["Somewhere. Check my bag. I ain't moving.", "Mm. Here. Don't wake me again."],
        "Did you do the homework?": ["I dreamed about doing it.", "I fell asleep on it. It got drool on it."],
        "What's your name?": ["Too early for names.", "Ask me after lunch."],
        "What's the teacher's deal?": ["Her voice like a fan. A nice fan.", "She fine. I'm out though."],
    },
    "funny": {
        "How's it going?": ["Better now I'm sitting next to a celebrity.", "Living the dream. The weird one with the teeth."],
        "What are we doing?": ["Learning. Allegedly.", "I think it's science. Or history. One of the old ones."],
        "Got a pencil?": ["I got half a pencil and a dream.", "Here. It been chewed but with love."],
        "Did you do the homework?": ["My dog ate it. I don't got a dog. That's how bad it was.", "I did the name part. Nailed it."],
        "What's your name?": ["Beyonce. Playing. You'll find out.", "Batman. Don't tell nobody."],
        "What's the teacher's deal?": ["She got a whole other life. I can feel it.", "I think she secretly a hundred years old. Respect."],
    },
    "tryhard": {
        "How's it going?": ["Busy. I'm going for a A plus.", "Good. I'm on top of everything this week."],
        "What are we doing?": ["Notes. You should be taking notes. I'll share mine. Later.", "The review. It's on the test. Trust me."],
        "Got a pencil?": ["Yeah. I need it back after.", "Here. I bring spares. Always be prepared."],
        "Did you do the homework?": ["Obviously. You did?", "Yeah. Color coded."],
        "What's your name?": ["I'm in student council. You'd know if you came to meetings.", "I'll tell you after class. We working."],
        "What's the teacher's deal?": ["She writing me a recommendation. So she great.", "She tough. That's good for us."],
    },
    "sweet": {
        "How's it going?": ["Good. You? You doing okay?", "Pretty good. Thanks for asking. Nobody asks."],
        "What are we doing?": ["The worksheet. I can read you the questions if you want.", "Page sixty two. I'll tell you when we turn."],
        "Got a pencil?": ["Here. You can keep it.", "Of course. I have a cute one with a cat on it. Here."],
        "Did you do the homework?": ["Most of it. Number five was hard.", "Yeah. Do you want to go over it later?"],
        "What's your name?": ["I'll tell you some other time. Promise.", "You'll figure it out. I'm not hard to find."],
        "What's the teacher's deal?": ["She's nice when you get to know her.", "She's okay. Just don't get her started on the Bible."],
    },
}
NAMES = list(KINDS)
SWEET = "sweet"  # the girl with the flute is always sweet, known or not (the user: keep Paige sweet)


def kind_of(who, day=0):
    """The way this kid talks today: the same all day, a different kid a different way."""
    return NAMES[zlib.crc32(f"{who}:{day}".encode()) % len(NAMES)]


def topics(kind, name=None, in_class=True):
    """[(question, replies)] for a kid of that kind; `name` answers What's your name? instead."""
    lines = KINDS[kind]
    out = []
    for q in ASK + (CLASS_ONLY if in_class else ()):
        if q == "What's your name?":
            out.append((q, name if name is not None else lines[q]))
        else:
            out.append((q, lines[q]))
    return out
