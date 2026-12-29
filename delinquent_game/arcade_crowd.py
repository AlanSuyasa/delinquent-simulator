"""The arcade full of kids (the user, 2026-12-28: "the arcade should have a bunch of kids in it and
on Saturdays and Sundays your classmates show up. Sundays is less busy. But Saturdays are pretty
damn busy").

Kids you don't know yell at the machines all over the room, and the machines go off around them.
On a weekend some of your classmates are here too, standing between the machines and saying
something now and then so you can find them. Enter talks to them, the same talk as at school.
"""

from . import friends, paige

# How busy it is: (classmates about, seconds between kids yelling, seconds between machines going off)
BUSY = {
    "Saturday": (5, (1.0, 2.6), (0.5, 1.4)),
    "Sunday": (2, (3.5, 7.0), (1.5, 3.5)),
}
WEEKDAY = (0, (6.0, 12.0), (3.0, 6.0))  # kids skipping, like you
SPOTS = [3.0, 7.0, 11.0, 15.0, 19.0]  # between the machines, out of reach of them
SPAN = (2.0, 19.5)  # where the kids you don't know are, along the room
STRANGERS = [0, 3, 4, 5, 6, 7]  # ReLoq C kids: never 1 (your sister) or 2 (Jayden), nor the classmates' own voices
MACHINES = ["arc_attract", "arc_coin", "arc_start", "arc_win", "arc_lose", "arc_prize", "arc_pop0", "arc_pop2", "arc_whack", "arc_buzz", "arc_jackpot", "arc_miss", "arc_duck1"]
REACH = 1.3

KIDS = [
    "Bro that machine just ate my dollar. It looked me in the eyes and ate it.",
    "Who's on Simon? You've been on Simon for an hour. Other people have dreams.",
    "Ayo the claw almost had it! It had it! It let go on purpose!",
    "I'm one token away from the big panda. One. Somebody lend me a token.",
    "Bro you can't pause it. It's an arcade. There's no pause.",
    "Watch watch watch watch. Oh. Oh no. Don't watch.",
    "My mom said be home by six. It's six. I'm not going home.",
    "Who keeps putting gum on the joystick? I know it's you Tyler.",
    "There's a kid in the back who's been playing the same game since 2019.",
    "Bro I got seven thousand tickets. I'm getting the pencil. The good pencil.",
    "Stop hitting the machine! It's not gonna give you money! I tried!",
    "This game is rigged. I'm playing it again.",
    "Yo the owner's coming. Act normal. Everybody act normal.",
    "I'm so good at this. Okay that didn't count. Best of five.",
    "Somebody threw up by the racing game. Don't go by the racing game.",
    "Bro it says insert coin. I inserted my soul.",
    "The change machine gave me Canadian money. How. We're nowhere near Canada.",
    "Let me hold a dollar. I'll pay you back in tickets. Tickets are basically money.",
    "Who's got the high score on whack-a-mole? Whoever it is I'm coming for you.",
    "My little brother is somewhere in here. If you find him keep him.",
    "This is my third slushie. I can hear colors.",
    "Ayo the cane kid's here. He's crazy good at Simon. He doesn't even look. Oh.",
    "I'm not crying. The claw is crying. I'm just near it.",
    "Two player? Two player. Two player! Nobody? Okay.",
    "The whack-a-mole bit me. I don't care what anybody says. It bit me.",
    "Bro the prize counter lady hates me. I asked for change one time.",
    "Everybody shut up I'm on the last level.",
    "Bro I've been here since it opened. I'm part of the building now.",
]

# What each classmate says to nobody at the arcade, so you can find them.
MATES = {
    "marcus": ["Bro I know a guy who knows how to beat the claw. The guy is me. I'm the guy. I've never won.",
               "Everybody from school is here. This is where the tea is. The tea is next to the slushies.",
               "I'm not playing. I'm watching. Watching is a sport. Ask anybody."],
    "aaliyah": ["Okay who wants to watch me destroy this machine? Not literally. Probably not literally.",
                "I came for one game. That was three hours ago. I don't know what day it is.",
                "If one more boy says let me show you how to play I'm unplugging something."],
    "ethan": ["Every machine in here has a USB port if you know where to look. I know where to look.",
              "I fixed the racing game. The owner doesn't know. He thinks it fixed itself.",
              "This joystick has a loose wire. I can hear it. Nobody believes me."],
    "brianna": ["I'm not practicing today. I'm off. Flutes have days off. Don't tell the section.",
                "The flutes are in the back playing air hockey. They're terrible. It's beautiful.",
                "Whack-a-mole is just rhythm. That's why I'm good at it. That's my whole secret."],
    "jordan": ["Ten more tickets and I'm getting the inflatable bat. I've been saving for weeks.",
               "Coach would be so mad if he saw how many slushies I've had.",
               "I've been doing the basketball one for an hour. Coach says I can't shoot. I'm proving him wrong. Slowly."],
    "nate": ["I'm not hall monitoring. It's Saturday. I'm off duty. That kid is running though.",
             "Somebody's going to get hurt on the racing game and I'll have to write it up. In my head.",
             "I come here to relax. Then I see somebody cutting the line and I can't relax."],
}
PAIGE = ["I'm terrible at these. I just like the sounds. The coin one is my favorite.",
         "The claw has a stuffed mango in it. A mango. I'm not leaving without it.",
         "I won twelve tickets. I'm going to get a sticker. I'm so happy right now."]
PAIGE_MINE = ["Come help me with the claw. You hold the cane. I'll hold the hope.",
              "I saved you some tickets. Don't tell anybody I'm this nice.",
              "Everybody can see us here. I don't care. Stay by me."]


def busy(life, from_school):
    if from_school or not life:
        return WEEKDAY
    return BUSY.get(life.weekday, WEEKDAY)


class Crowd:
    """Who's at the arcade today: classmates by the machines, and kids you can only hear."""

    kids, spots, span, machines, mate_lines = KIDS, SPOTS, SPAN, MACHINES, MATES

    def __init__(self, scene, from_school):
        self.scene = scene
        life, rng = scene.life, scene.rng
        mates, self.yells, self.beeps = busy(life, from_school)
        who = []
        if mates:
            if mates > 2 or rng.random() < 0.5:
                who.append(paige.PAIGE)  # she likes the coin sound
            others = [m for m in friends.ROSTER if m.cid in self.mate_lines]
            who += rng.sample(others, min(len(others), mates - len(who)))
        spots = rng.sample(self.spots, len(who))
        # [classmate, x, seconds until they say something]
        self.mates = [[mate, x, rng.uniform(1.0, 6.0)] for mate, x in zip(who, spots)]
        self.yell_in = rng.uniform(*self.yells)
        self.beep_in = rng.uniform(*self.beeps)
        self.deck = []
        self.talking_to = None

    @property
    def saturday(self):
        return self.yells == BUSY["Saturday"][1]

    def name(self, mate):
        life = self.scene.life
        if friends.known(life, mate.cid):
            return mate.name
        return "A girl with a flute keychain" if mate is paige.PAIGE else "A kid from school"

    def paige_lines(self, mine):
        return PAIGE_MINE if mine else PAIGE

    def near(self, x):
        here = [m for m in self.mates if abs(m[1] - x) <= REACH]
        return min(here, key=lambda m: abs(m[1] - x)) if here else None

    def others(self):
        return [(self.name(m[0]), m[1]) for m in self.mates]

    def world(self, dt):
        s = self.scene
        rng = s.rng
        self.beep_in -= dt
        if self.beep_in <= 0 and self.machines:
            self.beep_in = rng.uniform(*self.beeps)
            s.engine.fx(rng.choice(self.machines), **s.heard(rng.uniform(*self.span), 0.0, rng.uniform(0.25, 0.55)))
        if s.app.stack[-1] is not s:
            return  # nobody yells over a conversation or a game
        self.yell_in -= dt
        if self.yell_in <= 0:
            self.yell_in = rng.uniform(*self.yells)
            if not self.deck:
                self.deck = rng.sample(self.kids, len(self.kids))
            s.talk(rng.choice(stranger_voices()), self.deck.pop(), rng.uniform(*self.span), 0.0, rng.uniform(0.4, 0.75), name="A kid")
        for m in self.mates:
            mate, x = m[0], m[1]
            if mate is self.talking_to or abs(x - s.x) > friends.HEARD:
                continue
            m[2] -= dt
            if m[2] <= 0:  # CQ: they call out to anybody
                m[2] = rng.uniform(*friends.IDLE)
                if mate is paige.PAIGE:
                    lines = self.paige_lines(paige.dating(s.life))
                else:
                    lines = self.mate_lines[mate.cid]
                s.talk(mate.voice, rng.choice(lines), x, 0.0, 0.5, name=self.name(mate))

    def talk_to(self, m):
        from .school import Chat

        s = self.scene
        mate, x = m[0], m[1]
        s.held.clear()
        s.engine.vape_release()
        self.talking_to = mate
        s.talking_to = mate
        if mate is paige.PAIGE:
            met, contact = (lambda: paige.talked(s.life)), paige.talking(s)
        else:
            met, contact = (lambda: friends.talked(s.life, mate.cid)), friends.talking(s, mate)
        chat = Chat(s, x, 0.0, met, contact)
        leave = chat.leave

        def left(app):
            leave(app)
            self.talking_to = None

        chat.leave = left
        s.app.push(chat, sound=False)


def stranger_voices():
    from .classmates import STRANGERS as CERENCE

    return STRANGERS + list(CERENCE)
