"""The year going round (the user, 2027-01-01: "all the small story moments", the holiday dialogue,
and how the ring started). dates.py is the calendar; moment_lines.py is what everybody says.

- Holidays: the morning news, the hallway, texts, your mom, Mama Johnson and what you can say to
  people, on the days around Halloween, Thanksgiving, Christmas, New Year's and Valentine's Day.
  Thanksgiving dinner at the stove, Christmas morning, the De Facto's countdown on New Year's Eve.
- Your birthday, October 3, and your twin sister's: texts all day, a card from Mama Johnson, and
  the party at home that night. Paige's, October 29: something to say, and something to give her.
- Alena's last semester: the last two weeks before winter break she's leaving for college full
  time; on the last day there's a goodbye. After that she's only on FaceTime.
- Dinner at Paige's, once you're dating: she invites you for a Saturday; her dad's questions.
- How the ring started: Mama Johnson tells you at her desk once you've been on the payroll long
  enough (Act 3 done, or any time outside the story).
Your dad texts on the days that matter, and once he has, he's in your phone.
"""

import random

from . import dates
from . import moment_lines as L
from .closet import Gadget

GUESTS = {  # who: (voice, name) at the party and the rest
    "mom": ("mom", "Your mom"), "sister": (1, "Your sister"), "alena": (17, "Alena"), "paige": (16, "Paige"),
    "tvi": ("tvi", "Mama Johnson"), "principal": ("principal", "Tyler"), "state": ("state", "The school board"),
    "paige_mom": ("paige_mom", "Paige's mom"), "paige_dad": ("paige_dad", "Paige's dad"), "bigmark": ("bigmark", "Big Mark"),
}
PARTY_POINTS_DAD = 2000  # his card
CHRISTMAS_POINTS = 1500
THANKSGIVING_POINTS = 300
TVI_CHRISTMAS, TVI_BIRTHDAY, TVI_SUMMER = 300, 200, 500
PROM_POINTS, PROM_KING, JULY4_POINTS = 400, 300, 150
PLAN_POINTS, PLAN_REP, ALL_POINTS, STREAK_POINTS, STREAK_MOST = 150, 5, 300, 100, 5
CANDY_POINTS, BIRTHDAY_MATE_POINTS = 20, 20
COUNTDOWN_AFTER = 20.0  # seconds in the De Facto on New Year's Eve before Big Mark counts it down
COUNTDOWN_POINTS, COUNTDOWN_REP = 300, 10
LEAVING_FROM = (12, 8)  # Alena starts talking about leaving


def _friends():
    from . import story

    return {"dre": (story.DRE, "Dre"), "mike": (story.MIKE, "Lil Mike"), "quan": (story.QUAN, "Quan"), "kiara": (story.KIARA, "Kiara")}


def voice(who):
    """(voice, name) for anybody in these scenes."""
    if who in GUESTS:
        return GUESTS[who]
    if who == "jackson":
        from . import story

        return story.JACKSON, "Jackson"
    if who == "devin":
        return 0, "Devin"
    return _friends().get(who, ("mom", who))


def mine(life):
    return life is not None and isinstance(getattr(life, "moments", None), dict)


# ----------------------------------------------------------------- a scene that plays out

class Sequence(Gadget):
    """Lines one after another, with menus in between (what you pick adds lines). Enter skips to
    the next line, Escape to the next menu. beats: ("say", who, text), ("you", text), ("tell", text),
    ("fx", name), ("do", fn -> words or None), ("menu", title, [(label, fn -> [beats])])."""

    def __init__(self, scene, title, beats, done=None, where=None):
        super().__init__(scene)
        self.title, self.beats, self.done = title, list(beats), done
        self.where = where or {}  # who: x, else around you
        self.wait = 0.8
        self.spots = {}

    def enter(self, app):
        self.app = app
        app.say(f"{self.title} Enter skips a line.", interrupt=False)

    def resume(self, app):
        pass

    def place(self, who):
        if who in self.where:
            return self.where[who]
        if who not in self.spots:
            k = len(self.spots)
            self.spots[who] = self.scene.x + (1.5 + 0.9 * (k // 2)) * (1 if k % 2 else -1)
        return self.spots[who]

    def busy(self):
        from . import story

        return story.talking(self.scene)

    def work(self, dt):
        self.wait -= dt
        if self.wait > 0:
            return
        if not self.beats:
            if self.busy() and self.wait > -8.0:
                return
            self.finish()
            return
        kind = self.beats[0][0]
        if kind in ("menu", "do") and self.busy() and self.wait > -8.0:
            return  # let them finish first
        beat = self.beats.pop(0)
        s = self.scene
        if kind == "say":
            who, text = beat[1], beat[2]
            v, name = voice(who)
            kwargs = {"qso": True, "keep": True} if hasattr(s, "qso") else {}
            s.talk(v, text, self.place(who), s.height, 0.75, name=name, **kwargs)
            self.wait = 0.2
        elif kind == "you":
            if not (hasattr(s, "jay") and s.jay(beat[1], qso=True)):
                self.app.say(f"You: {beat[1]}", interrupt=False)
            self.wait = 0.2
        elif kind == "tell":
            self.app.say(beat[1], interrupt=False)
            self.wait = 0.8 + 0.055 * len(beat[1])
        elif kind == "fx":
            self.engine.fx(beat[1], **s.heard(s.x + 1.0, s.height, beat[2] if len(beat) > 2 else 0.6))
            self.wait = 0.9
        elif kind == "do":
            words = beat[1]()
            if words:
                self.app.say(words, interrupt=False)
                self.wait = 0.8 + 0.055 * len(words)
            else:
                self.wait = 0.1
        elif kind == "menu":
            self.ask(beat[1], beat[2])

    def ask(self, title, options):
        from medbox_engine.menu import Action

        from .scene import Live

        def pick(fn):
            def go(app):
                app.pop(sound=False)
                self.beats[0:0] = fn() or []
                self.wait = 0.2

            return go

        items = [Action(label, pick(fn), sound=None) for label, fn in options]
        self.app.push(Live(self.scene, title, items, on_escape=items[0].fn), sound=False)

    def key(self, app, key):
        if key.repeat:
            return
        if key.name in ("return", "enter", "space"):
            self.wait = min(self.wait, 0.0)
        elif key.name == "escape":
            self.beats = [b for b in self.beats if b[0] in ("menu", "do")]
            self.wait = 0.0

    def finish(self):
        news = self.done() if self.done else None
        if self.app.stack and self.app.stack[-1] is self:
            self.app.pop(sound=False)
        if news:
            self.scene.news = news
            self.app.say(news, interrupt=False)
            self.scene.news = ""


def lines(said):
    """[(who, text)] as beats: "you" is Jayden."""
    return [("you", text) if who == "you" else ("say", who, text) for who, text in said]


# ----------------------------------------------------------------- the news, the hallway, texts

def news(life, rng=random):
    """The principal's lines for this morning's holidays and birthdays."""
    if not mine(life) or life.weekend:
        return []
    out = []
    for hid in dates.season(life):
        key = hid
        if hid == "halloween" and dates.the_day(life, hid):
            key = "halloween_day"
        elif hid == "christmas" and dates.last_day_before_break(life):
            key = "last_day"
        elif hid == "school_out" and dates.the_day(life, hid):
            key = "school_out_day"
        if key in L.NEWS:
            out.append(rng.choice(L.NEWS[key]))
    d = life.date
    if d.month == 1 and d.day <= 9 and dates.once(life, "back"):
        out.append(rng.choice(L.NEWS["back"]))
    return out[:2]


def chats(life):
    """What the hallway talks about around now: a list of chats, or []."""
    if not mine(life):
        return []
    return [c for hid in dates.season(life) for c in L.CHATS.get(hid, [])]


def random_text(life, cid, rng=random):
    """Sometimes, a text about the season instead of their usual."""
    if not mine(life):
        return ""
    said = [t for hid in dates.season(life) for t in L.TEXTS.get(hid, {}).get(cid, [])]
    return rng.choice(said) if said and rng.random() < 0.5 else ""


_dad = []


def dad():
    """Your father, the president of Hammer, in your phone once he's texted."""
    if not _dad:
        from .phone import Contact

        _dad.append(Contact("dad", "Your father", "dad", L.DAD_HELLO, list(L.DAD_FIRST.values()), L.DAD_TOPICS))
    return _dad[0]


_college = []


def alena_at_college():
    """Alena after she's gone: on FaceTime from the college."""
    if not _college:
        from . import paige
        from .phone import ALENA, Contact

        topics = [(said, paige.advice if replies == "paige" else replies) for said, replies in L.ALENA_COLLEGE["topics"]]
        _college.append(Contact("alena", "Alena, at college", ALENA.voice, L.ALENA_COLLEGE["hello"], L.ALENA_COLLEGE["first"], topics))
    return _college[0]


def contacts(life, mine_now):
    """The phone's contacts, with these changes: Alena at college, and your dad once he's texted."""
    if not mine(life):
        return mine_now
    if alena_gone(life):
        mine_now = [alena_at_college() if c.cid == "alena" else c for c in mine_now]
    if life.moments.get("dad"):
        mine_now = [*mine_now, dad()]
    return mine_now


def phone_day(phone, scene):
    """Once a day, the texts that go with it: the season's, your dad's, Paige's invite, Alena's."""
    life = getattr(scene, "life", None)
    if not mine(life) or getattr(phone, "_moment_day", None) == life.day:
        return
    phone._moment_day = life.day
    rng = phone.rng
    have = {c.cid: c for c in phone.contacts()}
    for hid in dates.season(life):
        the_day = dates.the_day(life, hid)
        said = L.TEXTS.get(hid, {})
        cids = [cid for cid in said if cid in have]
        for cid in rng.sample(cids, min(2 if the_day else 1, len(cids))):
            phone.arriving.append((rng.uniform(15.0, 90.0), have[cid], rng.choice(said[cid])))
        if the_day and hid in L.DAD_FIRST and dates.once(life, f"dad_{hid}"):
            life.moments["dad"] = True
            phone.arriving.append((rng.uniform(30.0, 120.0), dad(), L.DAD_FIRST[hid]))
    from . import paige

    if paige.dating(life) and "paige" in have and not life.moments.get("paige_dinner") and life.weekday in ("Thursday", "Friday"):
        life.moments["paige_dinner"] = "invited"
        phone.arriving.append((rng.uniform(20.0, 60.0), have["paige"], L.PAIGE_INVITE))
    for plan, done in plans_today(life):  # whoever asked, if they're in your phone
        who = "tvi" if plan[1] == "tvi" else plan[1]
        if not done and who in have and ": " in plan[2]:
            phone.arriving.append((rng.uniform(8.0, 40.0), have[who], plan[2].split(": ", 1)[1].lower()))
    if life.moments.pop("no_bye", False):
        phone.arriving.append((rng.uniform(20.0, 60.0), alena_at_college(), L.ALENA_NO_BYE))
    life.save()


# ----------------------------------------------------------------- what you can say

def topics(scene, contact):
    """More things to say to them, for the season: [(what you say, replies)]."""
    life = getattr(scene, "life", None)
    if not mine(life):
        return []
    season = dates.season(life)
    cid = contact.cid
    out = []
    if cid == "paige":
        for hid in season:
            for said, replies in L.PAIGE_TOPICS.get(hid, []):
                if isinstance(replies, dict):
                    replies = (lambda r, hid=hid: lambda sc: asked_paige(sc, hid, r))(replies)
                out.append((said, replies))
        if "paige_birthday" in season:
            out += paige_birthday(scene)
    elif cid == "alena":
        if alena_gone(life):
            return []
        for hid in season:
            out += L.ALENA_TOPICS.get(hid, [])
        if alena_leaving(life):
            out += L.ALENA_LEAVING
            if alena_last_day(life) and getattr(scene, "room", "") in ("office", "cafeteria"):
                out.append((L.ALENA_LAST_DAY, lambda sc: goodbye(sc)))
    elif cid == "sister":
        for hid in season:
            out += L.SISTER_TOPICS.get(hid, [])
    elif cid == "devin" or _a_classmate(life, cid):
        for hid in season:
            for said, replies in L.MATE_TOPICS.get(hid, []):
                if replies == "candy":
                    replies = (lambda c: lambda sc: candy(sc, c))(cid)
                elif replies == "birthday":
                    replies = (lambda c: lambda sc: happy_birthday(sc, c))(cid)
                out.append((said, replies))
    return out


def _a_classmate(life, cid):
    from . import friends

    return cid in friends.BY_ID and friends.known(life, cid)


def candy(scene, cid):
    life = scene.life
    got = life.moments.setdefault("candy", {})
    if got.get("day") != life.day:
        got.clear()
        got.update({"day": life.day, "from": []})
    if cid in got["from"]:
        return [random.choice(L.NO_MORE_CANDY)]
    got["from"].append(cid)
    if getattr(scene, "day", None):
        scene.day.score += CANDY_POINTS
    return [random.choice(L.CANDY)]


def happy_birthday(scene, cid):
    life = scene.life
    if not dates.once(life, f"bday_{cid}"):
        return [random.choice(L.BIRTHDAY_AGAIN)]
    if getattr(scene, "day", None):
        scene.day.score += BIRTHDAY_MATE_POINTS
    return [random.choice(L.BIRTHDAY_MATE)]


def asked_paige(scene, hid, replies):
    """One of her answers that go by how far you've got. Asking her to prom and getting a yes counts."""
    from . import paige

    f = paige.record(scene.life)
    if hid == "prom" and paige.tier(f) != "cold":
        scene.life.moments["prom_with"] = dates.of(scene.life).year
    return paige.lines_for(replies, f)


def paige_birthday(scene):
    from . import paige
    from .phone import Group

    said, replies = L.PAIGE_BIRTHDAY["hi"]

    def hi(sc):
        paige.like(sc.life, 1, "birthday_hi")
        return replies

    def gift(what, price, n, answer):
        def give(sc):
            life = sc.life
            if dates.done_this_year(life, "paige_gift"):
                return [L.PAIGE_GIFT_DONE]
            day = getattr(sc, "day", None)
            if price and (not day or day.cash < price):
                return [f"You check your pockets. {what} is {price} points, and you have {day.cash if day else 0}. She didn't see. Probably."]
            if price:
                day.cash -= price
            dates.once(life, "paige_gift")
            paige.like(life, n, "birthday_gift")
            life.save()
            return [answer]

        return (f"{what}{f', {price} points' if price else ''}", give)

    return [(said, hi), Group((L.PAIGE_BIRTHDAY["gift"], [gift(*g) for g in L.PAIGE_GIFTS]))]


def pickup(life, contact, rng=random):
    """Somebody else on the line after their hello, now and then: (voice, name, text), or None."""
    if mine(life) and contact.cid == "paige" and life.moments.get("paige_dinner") == "done" and rng.random() < 0.3:
        return ("paige_dad", "Paige's dad", rng.choice(L.PAIGE_DAD_HI))
    return None


# ----------------------------------------------------------------- Alena's last semester

def alena_gone(life):
    return mine(life) and bool(life.moments.get("alena_gone"))


def alena_ready(life):
    """She can leave once the story doesn't need her in the office any more."""
    from . import story

    return not story.on(life) or story.done(life, "second_period")


def alena_leaving(life):
    if not mine(life) or alena_gone(life) or not alena_ready(life):
        return False
    md = (life.date.month, life.date.day)
    return LEAVING_FROM <= md < dates.BREAK[0]


def alena_last_day(life):
    return alena_leaving(life) and dates.last_day_before_break(life)


def goodbye(scene):
    """On her last day: the goodbye, in the office (or at lunch), and then she's gone."""
    life = scene.life
    if alena_gone(life):
        return ["She's gone. FaceTime her."]

    def done():
        life.moments["alena_gone"] = life.day
        life.save()
        if hasattr(scene, "alena"):
            scene.alena = None
        return L.ALENA_GOODBYE_DONE

    def go():
        app = scene.app
        while app.stack and app.stack[-1] is not scene:
            app.pop(sound=False)
        where = {"alena": getattr(scene, "alena", None) and scene.alena[1] or scene.x + 1.5, "tvi": 5.4}
        app.push(Sequence(scene, "Alena's last day.", lines(L.ALENA_GOODBYE), done, where), sound=False)

    scene.soon(0.3, go)
    return ["Yeah. It is."]


def school_over(school):
    """The school day's over: if it was her last day and you never said bye, she's gone anyway."""
    life = school.life
    if alena_last_day(life):
        life.moments["alena_gone"] = life.day
        life.moments["no_bye"] = True
        life.save()


# ----------------------------------------------------------------- in Mama Johnson's office

def in_office(school):
    """Walking into her office: what she has to say about the season, a card, or Alena's chair."""
    from . import story

    life = school.life
    if not mine(life):
        return
    said = []
    gift = 0
    if dates.the_day(life, "school_out") and dates.once(life, "tvi_summer"):
        said.append(L.TVI_LAST_DAY.format(points=TVI_SUMMER))
        gift += TVI_SUMMER
    elif dates.birthday(life) and dates.once(life, "tvi_birthday"):
        said.append(L.TVI_BIRTHDAY_GIFT.format(points=TVI_BIRTHDAY))
        gift += TVI_BIRTHDAY
    elif dates.last_day_before_break(life) and dates.once(life, "tvi_christmas"):
        if story.ring_yet(life) or not story.on(life):
            said.append(L.TVI_GIFT.format(points=TVI_CHRISTMAS))
            gift += TVI_CHRISTMAS
        else:
            said.append("Merry Christmas baby. Go home and rest. Come back smarter.")
    elif alena_gone(life) and not life.moments.get("tvi_alena"):
        life.moments["tvi_alena"] = True
        said.append(random.choice(L.TVI_ALENA_GONE))
    else:
        for hid in dates.season(life):
            if hid in L.TVI_SEASON and dates.once(life, f"tvi_{hid}_{life.day}"):
                said.append(random.choice(L.TVI_SEASON[hid]))
                break
    if gift:
        life.points += gift
        life.save()
    if said:
        school.soon(2.0, lambda: school.talk("tvi", said[0], 5.4, 0.0, 0.7))


def desk(school):
    """What you can ask her at her desk: how the ring started, and then the rest of it. [(label, fn(app))]"""
    from . import story

    life = school.life
    if not mine(life):
        return []
    if story.on(life) and not story.acts_done(school, 3):
        return [(L.RING_ASK, lambda app: app.say(L.RING_LOCKED))] if story.ring_yet(life) and story.acts_done(school, 2) else []
    heard = life.moments.setdefault("ring", [])

    def tell(key, said):
        def go(app):
            while app.stack and app.stack[-1] is not school:
                app.pop(sound=False)

            def done():
                if key not in heard:
                    heard.append(key)
                    life.save()
                return None

            app.push(Sequence(school, "Mama Johnson leans back.", [("say", "tvi", t) for t in said], done, {"tvi": 5.4}), sound=False)

        return go

    out = [(L.RING_ASK if "start" not in heard else f"{L.RING_ASK} Again", tell("start", L.RING_STORY))]
    if "start" in heard:
        out += [(q, tell(q, said)) for q, said in L.RING_FOLLOW]
    return out


# ----------------------------------------------------------------- at home

def mom_home(life):
    """What your mom says when you come in, if there's a season for it: lines, or None."""
    if not mine(life):
        return None
    for hid in dates.season(life):
        if hid in L.MOM_HOME:
            return L.MOM_HOME[hid]
    return None


def morning(life, allowance):
    """What waking up says on a day with no school that isn't a Saturday, or ""."""
    why = dates.why_off(life)
    if not why:
        return ""
    if dates.the_day(life, "thanksgiving"):
        return L.THANKSGIVING_HOME
    if dates.the_day(life, "christmas"):
        return L.CHRISTMAS_HOME
    if why == "It's winter break":
        return L.BREAK_HOME.format(weekday=life.weekday, allowance=allowance)
    return L.OFF_HOME.format(why=why, allowance=allowance)


def at_home(house):
    """Coming in: the birthday party, Christmas morning, or Paige's invitation. True if something's
    about to happen (so your mom doesn't say her usual)."""
    life = house.life
    if not mine(life) or house.alone:
        return False
    if dates.birthday(life) and not dates.done_this_year(life, "party"):
        house.soon(3.0, lambda: party(house))
        return True
    if dates.the_day(life, "christmas") and not dates.done_this_year(life, "christmas_morning"):
        house.soon(3.0, lambda: christmas(house))
        return True
    if paige_dinner_tonight(life):
        house.soon(2.0, lambda: house.app.say(L.PAIGE_INVITED, interrupt=False))
    return False


def guests(life):
    """Who comes to your birthday."""
    from . import paige

    out = ["mom", "sister"]
    if not alena_gone(life):
        out.append("alena")
    if paige.dating(life):
        out.append("paige")
    out += [who for who in ("dre", "mike", "quan", "kiara") if who in (life.met or {})]
    return out


def party(house):
    life = house.life
    if house.app.stack[-1] is not house or not dates.once(life, "party"):
        if not dates.done_this_year(life, "party"):
            house.soon(2.0, lambda: party(house))  # wait for whatever menu's open
        return
    who = guests(life)
    got = [0]
    beats = [("tell", "Your birthday. Everybody's in the living room.")]
    for g in who:
        if g not in ("mom", "sister"):
            beats.append(("fx", "door", 0.5))
        beats.append(("say", g, L.PARTY_ARRIVE[g]))
    beats += [("say", g, t) for g, t in L.PARTY_CLASH if g in who]

    def cake():
        out = [("say", g, t) for g, t in L.CAKE if g in who]
        out += [("fx", "lighter", 0.5), ("fx", "lighter", 0.5), ("tell", "You blow them out. The smoke detector goes off."), ("fx", "detector", 0.6)]
        out += [("say", g, t) for g, t in L.CAKE_AFTER if g in who]
        return out

    def presents():
        out = []
        for g in who:
            said, (kind, n) = L.PRESENTS[g]
            out += [("say", g, said), ("do", (lambda g=g, kind=kind, n=n: give(house, g, kind, n, got)))]
        out.append(("do", lambda: dad_card(house, got)))
        return out

    beats.append(("menu", "Cake first, or presents first?", [("Cake first", lambda: cake() + presents()), ("Presents first", lambda: presents() + cake())]))

    def done():
        life.points += got[0]
        life.save()
        return L.PARTY_DONE.format(points=got[0])

    house.app.push(Sequence(house, "The party.", beats, done), sound=False)


def give(house, who, kind, n, got):
    life = house.life
    if who == "sister":
        if life.ious:
            life.ious -= 1
            life.stash.append([100, 80])
            return "One blunt back in your pocket. She writes a new IOU on the card."
        return L.SISTER_CARD
    got[0] += n
    return f"{n} points." if n else ""


def dad_card(house, got):
    got[0] += PARTY_POINTS_DAD
    house.life.moments["dad"] = True
    return L.DAD_CARD.format(points=PARTY_POINTS_DAD)


def christmas(house):
    life = house.life
    if house.app.stack[-1] is not house:
        house.soon(2.0, lambda: christmas(house))
        return
    if not dates.once(life, "christmas_morning"):
        return

    def done():
        life.points += CHRISTMAS_POINTS
        life.kreteks += 2
        life.save()
        return L.CHRISTMAS_DONE.format(points=CHRISTMAS_POINTS)

    house.app.push(Sequence(house, "Christmas morning.", lines(L.CHRISTMAS), done), sound=False)


def thanksgiving_dinner(house):
    """At the stove on Thanksgiving: True if it's that (and it's started)."""
    life = house.life
    if not mine(life) or not dates.the_day(life, "thanksgiving"):
        return False
    if life.cooked == life.day:
        house.app.say("Dinner's done. There's turkey for a week. Mostly the outside.")
        return True
    from . import paige

    guest = "paige" if paige.dating(life) else "alena" if not alena_gone(life) else "sister"
    said = [(guest if who == "guest" else who, text) for who, text in L.THANKSGIVING]

    def done():
        life.cooked = life.day
        house.day.score += THANKSGIVING_POINTS
        p = house.app.phone
        if dates.once(life, "dad_thanksgiving"):
            life.moments["dad"] = True
            p.arriving.append((2.0, dad(), L.DAD_FIRST["thanksgiving"]))
        else:  # it's on its way already: it comes now, while the table's still there
            p.arriving = [(min(t, 2.0) if c.cid == "dad" else t, c, text) for t, c, text in p.arriving]
        life.save()
        return L.THANKSGIVING_DONE.format(points=THANKSGIVING_POINTS)

    house.app.push(Sequence(house, "Thanksgiving dinner.", lines(said), done), sound=False)
    return True


# ----------------------------------------------------------------- the front door

def front_door(house):
    """What's waiting at the front door tonight: (title, [(words, fn)]), or None."""
    life = house.life
    if not mine(life):
        return None
    from . import flowers

    title, going = None, []
    if paige_dinner_tonight(life):
        title, going = "The front door. Paige's mom is outside in the car.", [("Go to Paige's for dinner", lambda: paige_dinner(house))]
    elif dates.the_day(life, "prom") and not dates.done_this_year(life, "prom"):
        title, going = L.PROM_DOOR, [("Go to prom", lambda: prom(house))]
    elif dates.the_day(life, "july4") and not house.alone and not dates.done_this_year(life, "july4"):
        title, going = L.JULY4_DOOR, [("Watch the fireworks from the porch", lambda: july4(house))]
    if flowers.can_visit(house):
        going.append((flowers.door_words(life), lambda: flowers.visit(house)))
    if not going:
        return None
    return title or "The front door.", going


def prom(house):
    from . import paige, rep

    life = house.life
    if not dates.once(life, "prom"):
        return
    with_her = paige.dating(life) or life.moments.get("prom_with") == dates.of(life).year
    got = [PROM_POINTS]
    beats = lines(L.PROM_PAIGE if with_her else L.PROM_GROUP)
    beats += [b if b[0] == "tell" else ("say", b[0], b[1]) for b in L.PROM_GYM]

    def dance(n, said, after):
        def fn():
            return [*lines(said), ("do", lambda: (paige.like(life, n) if n else None, after)[1])]

        return fn

    choices = L.PROM_CHOICES_PAIGE if with_her else L.PROM_CHOICES_GROUP
    beats.append(("menu", L.PROM_DANCE, [(label, dance(n, said, after)) for label, n, said, after in choices]))
    if rep.has(house, 3) or house.rng.random() < 0.3:
        beats += [b if b[0] == "tell" else ("say", b[0], b[1]) for b in L.PROM_CROWN]
        got[0] += PROM_KING

    def done():
        house.day.score += got[0]
        rep.gain(house, 10)
        life.save()
        return L.PROM_DONE.format(points=got[0])

    house.app.push(Sequence(house, "Prom night.", beats, done), sound=False)


def july4(house):
    life = house.life
    if not dates.once(life, "july4"):
        return
    beats = []
    for line in L.JULY4:
        beats.append(("fx", line[1], line[2]) if line[0] == "fx" else ("say", line[0], line[1]))

    def done():
        house.day.score += JULY4_POINTS
        life.save()
        return L.JULY4_DONE.format(points=JULY4_POINTS)

    house.app.push(Sequence(house, "The Fourth of July.", beats, done), sound=False)


# ----------------------------------------------------------------- dinner at Paige's

def paige_dinner_tonight(life):
    return mine(life) and life.moments.get("paige_dinner") == "invited" and life.weekday == "Saturday"


def paige_dinner(house):
    from . import paige

    life = house.life

    def answer(said, n, back):
        def fn():
            return [("you", said), ("say", "paige_dad", back), ("do", lambda: (paige.like(life, n) if n else None) and None)]

        return fn

    beats = [("tell", "Her mom picks you up. She tells you every turn she takes. At Paige's the door is already open.")]
    beats += lines(L.PAIGE_DINNER_ARRIVE)
    for question, answers in L.PAIGE_QUESTIONS:
        beats += [("say", "paige_dad", question), ("menu", question, [(said, answer(said, n, back)) for said, n, back in answers])]
    beats += lines(L.PAIGE_MANGO)

    def mango(n, said, after):
        def fn():
            return [*lines(said), ("do", lambda: (paige.like(life, n), after)[1])]

        return fn

    beats.append(("menu", "Paige hates mango, her dad says.", [(label, mango(n, said, after)) for label, n, said, after in L.PAIGE_MANGO_CHOICES]))
    beats += lines(L.PAIGE_DINNER_BYE)

    def done():
        life.moments["paige_dinner"] = "done"
        life.save()
        return L.PAIGE_DINNER_DONE

    house.app.push(Sequence(house, "Dinner at Paige's.", beats, done), sound=False)


# ----------------------------------------------------------------- New Year's Eve

def countdown(strip):
    """Big Mark counts it down on the De Facto's stage."""
    from . import defacto, rep

    life = strip.life
    if getattr(strip, "room", "") != defacto.DEFACTO or not mine(life) or not dates.the_day(life, "new_year") or not dates.once(life, "countdown"):
        return
    at = defacto.STAGE_AT
    strip.talk("bigmark", L.COUNTDOWN_START, at, 0.0, 0.85)
    for k, n in enumerate(L.COUNTDOWN):
        strip.soon(4.0 + 1.1 * k, lambda n=n: strip.talk("bigmark", n, at, 0.0, 0.85))
    end = 4.0 + 1.1 * len(L.COUNTDOWN) + 0.5

    def happy():
        strip.talk("bigmark", L.COUNTDOWN_END, at, 0.0, 0.9)
        strip.chorus("Happy new year!")
        strip.day.score += COUNTDOWN_POINTS
        rep.gain(strip, COUNTDOWN_REP)
        strip.app.say(L.COUNTDOWN_DONE.format(points=COUNTDOWN_POINTS), interrupt=False)

    strip.soon(end, happy)


# ----------------------------------------------------------------- skipping the quiet weeks

FLASH_LEAD = 7  # days: you wake up on the Monday a week before the week it's in
FIRST_WEEKS = 14  # days played one by one before it starts skipping (the user: "allow the first two weeks to cycle through")
LEAST = 5  # days: a gap shorter than this isn't worth skipping
WHAT = {  # the days worth waking up for: (month, day) or a function of the year, and what it's called
    "birthday": (dates.BIRTHDAY, "Your birthday is {when}. Your sister's too."),
    "paige_birthday": (dates.PAIGE_BIRTHDAY, "Paige's birthday is {when}, and Halloween is that Friday."),
    "halloween": ((10, 31), "Halloween is {when}."),
    "thanksgiving": (dates.thanksgiving, "Thanksgiving is {when}."),
    "christmas": ((12, 19), "The last day before winter break is {when}. Alena's leaving for college."),
    "christmas_day": ((12, 25), "Christmas is {when}."),  # in the break: it never skips past these two
    "new_year": ((12, 31), "New Year's Eve is {when}."),
    "valentines": ((2, 14), "Valentine's Day is {when}."),
    "spring_break": (dates.spring_break, "Spring break starts {when}."),
    "prom": (dates.prom, "Prom is {when}."),
    "school_out": (dates.last_day, "The last day of school is {when}."),
    "july4": ((7, 4), "The Fourth of July is {when}."),
    "first_day": (dates.first_day, "The first day of the new school year is {when}. Senior year."),
}


def _on(when, year):
    from datetime import date

    return when(year) if callable(when) else date(year, *when)


def next_big_day(life, after):
    """(id, date, name) of the next day worth playing the week before, on or after that date."""
    found = []
    for hid, (when, name) in WHAT.items():
        for year in (after.year, after.year + 1):
            d = _on(when, year)
            if d >= after:
                found.append((d, hid, name))
                break
    d, hid, name = min(found)
    return hid, d, name


def flash_forward(life, app=None):
    """Going to bed with nothing coming up for a while (the user, 2027-01-01: "make a lot of the
    monotonous weeks go by fast", "where you go to bed any night", after the first two weeks): wake up on
    the Monday a week before the week of the next birthday or holiday. life.day is already tomorrow.
    Returns what to say, or "". Saturdays you slept through still left you your allowance."""
    from datetime import timedelta

    from .house import ALLOWANCE

    if not mine(life) or (app is not None and not app.setting("skip_weeks")) or life.day <= FIRST_WEEKS:
        return ""
    tomorrow = life.date
    hid, big, name = next_big_day(life, tomorrow)
    wake = big - timedelta(days=big.weekday() + FLASH_LEAD)
    gone = (wake - tomorrow).days
    if gone < LEAST:
        return ""
    saturdays = sum(1 for k in range(gone) if (tomorrow + timedelta(days=k)).weekday() == 5)
    school_days = sum(1 for k in range(gone) if (tomorrow + timedelta(days=k)).weekday() < 5)
    life.day += gone
    life.points += saturdays * ALLOWANCE
    life.strikes = max(0, life.strikes - school_days)
    life.news, life.week_longest = [], 0.0
    life.save()
    weeks = max(1, round(gone / 7))
    how_long = {1: "A week goes by", 2: "Two weeks go by", 3: "Three weeks go by", 4: "A month goes by", 5: "Five weeks go by",
                6: "Six weeks go by", 7: "Seven weeks go by", 8: "Two months go by"}.get(weeks, "Months go by")
    off = sum(1 for k in range(gone) if dates.summer(tomorrow + timedelta(days=k)))
    what = ("Summer. Sleeping in, the strip, the heat. Nothing much happens." if off * 2 > gone
            else "School, the office, lunch, home, the weekends. Nothing much happens.")
    if hid == "christmas" and (alena_gone(life) or not alena_ready(life)):
        name = name.replace(" Alena's leaving for college.", "")
    return (f"{how_long}. {what} "
            f"Your mom left you {saturdays * ALLOWANCE} points of allowance in that time. "
            f"It's Monday, {dates.spoken(wake)}. {name.format(when=f'{big:%A}, {dates.spoken(big)}')} ")


# ----------------------------------------------------------------- weekend plans (the user, 2027-01-01: "Saturday and Sunday
# days need more progression... right now you're supposed to just fuck around and do shit and that's cool for like a minute")

def _asks(life, who):
    """Whether they'd be the one asking: you know them."""
    from . import friends, paige

    if who in ("mom", "sister", "bigmark", "alena"):
        return True
    if who == "devin":
        return friends.knows_devin(life)
    if who == "paige":
        return paige.dating(life) or bool(life.friends.get("paige", {}).get("number"))
    if who in ("quan", "mike"):
        return who in (life.met or {})
    if who == "og":
        return bool(life.stash)
    return friends.known(life, who)


def make_plans(life, rng=random):
    """A day off's three plans, from people you know. What to say about them, or ""."""
    if not mine(life):
        return ""
    before = life.moments.get("plans")
    if before and before.get("day") != life.day and len(before.get("done", [])) < len(before.get("ids", [])):
        life.moments["streak"] = 0  # a day off with plans left undone
    if before and before.get("day") == life.day:
        return ""
    day = "sun" if life.sunday else "sat"
    pool = [p for p in L.PLANS if p[5] in ("any", day) and _asks(life, p[1])]
    picked = rng.sample(pool, min(3, len(pool)))
    life.moments["plans"] = {"day": life.day, "ids": [p[0] for p in picked], "done": []}
    life.save()
    return L.PLANS_MORNING.format(plans=". ".join(p[2] for p in picked)) if picked else ""


def plans_today(life):
    """[(plan, done)] for today, or []."""
    if not mine(life):
        return []
    p = life.moments.get("plans")
    if not p or p.get("day") != life.day:
        return []
    by_id = {q[0]: q for q in L.PLANS}
    return [(by_id[i], i in p["done"]) for i in p["ids"] if i in by_id]


def plan_fits(plan, name, what):
    if name != plan[3]:
        return False
    for k, v in plan[4].items():
        got = what.get(k)
        if isinstance(v, bool) or not isinstance(v, int):
            if got != v:
                return False
        elif not isinstance(got, (int, float)) or got < v:
            return False
    return True


def notice(scene, name, what):
    """Something happened: is it one of today's plans?"""
    from . import rep

    life = getattr(scene, "life", None)
    today = plans_today(life)
    if not today:
        return
    p = life.moments["plans"]
    app = getattr(scene, "app", None)
    day = getattr(scene, "day", None)
    for plan, done in today:
        if done or not plan_fits(plan, name, what):
            continue
        p["done"].append(plan[0])
        points = PLAN_POINTS
        said = [L.PLAN_DONE.format(what=plan[2].split(": ", 1)[-1], points=PLAN_POINTS)]
        if len(p["done"]) == len(p["ids"]):
            points += ALL_POINTS
            said.append(L.ALL_PLANS.format(points=ALL_POINTS))
            life.moments["streak"] = life.moments.get("streak", 0) + 1
            n = life.moments["streak"]
            if n > 1:
                bonus = STREAK_POINTS * min(n, STREAK_MOST)
                points += bonus
                said.append(L.STREAK.format(n=n, points=bonus))
        if day is not None:
            day.score += points
        else:
            life.points += points
        rep.gain(scene, PLAN_REP, quiet=True)
        life.save()
        if app:
            app.say(" ".join(said), interrupt=False)


def plans_menu(scene):
    """The phone's Today's plans."""
    from medbox_engine.menu import Info

    from .scene import Live

    today = plans_today(getattr(scene, "life", None))
    items = [Info(f"{'Done: ' if done else ''}{plan[2]}") for plan, done in today] or [Info("No plans today. It's a school day, or you did them all.")]
    streak = scene.life.moments.get("streak", 0) if today else 0
    if streak:
        items.append(Info(f"{streak} days off in a row with every plan done."))
    return Live(scene, "Today's plans", items)
