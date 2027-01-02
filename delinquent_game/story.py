"""The story (the user, 2026-12-28: version 1.0). Like GTA: missions, and you can still fuck around the
whole time and after it's over. DESIGN.md has the plan.

You start at a new school with no vapes, just a guy trying not to get in trouble. Your TVI is Mama
Johnson, and you don't know she runs the drug ring: her office is her base because this school has a
strange concentration of blind people. Two of them. The joke under all of it: the blind kid looks
completely innocent. He does his work and goes home. What's he supposed to do? He's blind.

Missions come from the phone's Missions app. People text you when there's a new one. Failing one only
means trying it again. Finishing the story leaves you at full rep, and opens the debug menu in every
save (settings["story_done"]).

The game tells the story what happens with event(scene, name, **what): "room", "class", "talk",
"hit", "delivered" and the rest. Each mission is steps, and each step waits for one of them.
"""

import random
from contextlib import contextmanager

from medbox_engine.menu import Action, Info, Submenu

from . import rep

# ----------------------------------------------------------------- who's in it

MAMA = "tvi"  # Mama Johnson: the TVI's own grown-up voice (the user)
TYLER = "principal"  # the principal, a fellow teen
JACKSON = 18  # the hall monitor: the fiend's voice at pitch 40 (classmates' KIDS)
HENLEY = 19  # the snitch: Cerence's Daniel pro, else ReLoq C's 19
MIKE, DRE, QUAN, KIARA = 21, 22, 23, 20  # their anime voices (kids 4, 7 and 10 there); Kiara is Samantha pro
CELESTE = 5  # Kiara's cousin from Canada, who says sorry a lot
CHICKEN_KID = 3  # strip.REGISTER_KID, behind the counter
NAMES = {JACKSON: "Jackson", HENLEY: "Henley", DRE: "Dre", MIKE: "Lil Mike", QUAN: "Quan", KIARA: "Kiara", CELESTE: "Celeste"}
FRIENDS = {  # who: (voice, what they're about)
    "dre": (DRE, "business"),
    "mike": (MIKE, "food, and chaos"),
    "quan": (QUAN, "cars"),
    "kiara": (KIARA, "mango, from Canada"),
}
MEET_AFTER = "reveal"  # nobody pulls you aside till you're on the payroll
MEET_EVERY = (150.0, 320.0)  # seconds between one of them maybe pulling you aside
OFFER_AFTER = 6.0  # seconds after a mission before the next one texts you


class Step:
    """One thing to do. event: what the game says when it's done (a name, or a tuple of names), or
    None for a step the mission moves on from by itself. match: what the event has to carry.
    count: how many times. then: fn(scene) when it's done. start: fn(scene) when it starts.
    ways: [Way], different ways to get it done, any one of them: which one you took is kept
    (life.story["how"]), and later scenes can tell."""

    def __init__(self, goal, event=None, count=1, then=None, start=None, test=None, ways=None, **match):
        self.goal, self.event, self.count, self.then, self.start, self.test, self.match = goal, event, count, then, start, test, match
        self.ways = ways or []
        if self.ways and not event:
            self.event = tuple(dict.fromkeys(n for w in self.ways for n in (w.event if isinstance(w.event, tuple) else (w.event,))))

    def fits(self, scene, name, what):
        names = self.event if isinstance(self.event, tuple) else (self.event,)
        if name not in names:
            return False
        if any(what.get(k) != v for k, v in self.match.items()):
            return False
        return not self.test or self.test(scene, what)

    def way(self, scene, name, what):
        """The way this event gets it done, or None."""
        return next((w for w in self.ways if w.fits(scene, name, what)), None)


class Way(Step):
    """One way to get a step done. label: what it's called, kept as how you did it."""

    def __init__(self, label, event, count=1, then=None, test=None, **match):
        super().__init__(label, event, count, then, None, test, **match)
        self.label = label


class Bonus:
    """Something extra to do in a mission, for an achievement: check(life, record) at the end,
    where record is what happened in it (life.story["m"]: day, hits, seen, busted, seconds,
    how, flags). name is the achievement's."""

    def __init__(self, name, text, check, secret=False):
        self.aid, self.name, self.text, self.check, self.secret = "", name, text, check, secret


def same_day(name, text="Do it all in one day"):
    return Bonus(name, text, lambda life, r: r.get("day") == life.day)


def unseen(name, text="Nobody sees you hit it the whole time"):
    return Bonus(name, text, lambda life, r: not r.get("seen"))


def clean(name, text="Don't lose a vape to the principal the whole time"):
    return Bonus(name, text, lambda life, r: not r.get("busted"))


def quick(name, seconds, text=None):
    return Bonus(name, text or f"Do it in under {int(seconds // 60)} minutes", lambda life, r: r.get("seconds", 0.0) <= seconds)


def sober(name, text="Don't hit anything the whole time"):
    return Bonus(name, text, lambda life, r: not r.get("hits"))


def how(name, label, text=None):
    return Bonus(name, text or f"Do it this way: {label}", lambda life, r: r.get("how") == label)


def flagged(name, flag, text, secret=False):
    return Bonus(name, text, lambda life, r: flag in r.get("flags", []), secret)


def no_snag(name, text="Have nothing go wrong"):
    return Bonus(name, text, lambda life, r: not r.get("snagged"))


def mark(scene, flag):
    """Something that happened in this mission, for its bonus goals."""
    life = getattr(scene, "life", None)
    if on(life) and current(life):
        f = record(life).setdefault("flags", [])
        if flag not in f:
            f.append(flag)


class Mission:
    def __init__(self, mid, act, title, giver, offer, steps, done="", points=100, gain=10, after=(), auto=False, side=False,
                 bonus=(), snags=(), friend="", badge=None):
        self.id, self.act, self.title, self.giver, self.offer = mid, act, title, giver, offer
        self.steps, self.done, self.points, self.gain = steps, done, points, gain
        self.after, self.auto, self.side = tuple(after), auto, side
        self.bonus = list(bonus)
        for k, b in enumerate(self.bonus):
            b.aid = b.aid or f"{mid}_bonus{k + 1}"
        self.snags = list(snags)  # fn(scene): something going wrong partway through, now and then
        self.friend = friend or (mid.split("_")[0] if mid.split("_")[0] in FRIENDS else "")
        self.badge = badge if badge is not None else (title if act and not side else "")  # the achievement for finishing it


# ----------------------------------------------------------------- the state, in life.story


def on(life):
    return bool(life and getattr(life, "story", None) and life.story.get("on"))


def state(scene):
    life = getattr(scene, "life", None)
    return life.story if on(life) else None


def flag(life, name):
    """Whether this has happened in the story. A life without the story has had all of it."""
    if not on(life):
        return True
    return name in life.story.get("flags", [])


def set_flag(life, name):
    if on(life) and name not in life.story.setdefault("flags", []):
        life.story["flags"].append(name)


def done(life, mid):
    return not on(life) or mid in life.story.get("done", [])


def vapes_yet(life):
    """Whether you've had your first one: Jayden starts with none (the user)."""
    return flag(life, "vapes")


def ring_yet(life):
    """Whether you know who your TVI is: her deals, deliveries and volume 23 till then are just braille."""
    return flag(life, "ring")


def current(life):
    s = life.story if on(life) else None
    return BY_ID.get(s.get("now", "")) if s else None


def step_of(life):
    m = current(life)
    if not m:
        return None
    k = life.story.get("step", 0)
    return m.steps[k] if k < len(m.steps) else None


# Several at once (the user, 2026-12-29: "a way to do multiple missions at the same time so that
# whenever a player accidentally misses or something they could go on head to the next one"): the one
# you're on is in the story's own keys, as before; the others wait in "also", each with its own step.
# Whatever you do counts for all of them, and when one's done the next one you had going comes back.
MINE = ("now", "step", "count", "replay", "m", "detour")  # what each mission keeps for itself


def parked(life):
    """The missions you've got going besides the one you're on: {id: its own keys}."""
    return life.story.setdefault("also", {}) if on(life) else {}


def going(life):
    """Every mission you've got going, the one you're on first."""
    if not on(life):
        return []
    m = current(life)
    return [*([m] if m else []), *[BY_ID[k] for k in parked(life) if k in BY_ID]]


def park(life):
    """Put the one you're on aside, where it is. Nothing's on after."""
    s = life.story
    if s.get("now"):
        parked(life)[s["now"]] = {k: s.get(k) for k in MINE if k in s}
    s["now"], s["step"], s["count"], s["replay"] = "", 0, 0, False
    s.pop("detour", None)


def unpark(life, mid):
    """Back on that one, where you left it."""
    kept = parked(life).pop(mid, None)
    if kept is None:
        return False
    s = life.story
    for k in MINE:
        s.pop(k, None)
    s.update(kept)
    s.setdefault("count", 0)
    s.setdefault("replay", False)
    return True


@contextmanager
def as_on(life, mid):
    """For a while, as if you were on that parked one: its step gets what happens too."""
    s = life.story
    mine = {k: s[k] for k in MINE if k in s}
    unpark(life, mid)
    try:
        yield
    finally:
        if s.get("now") == mid:  # still going: back where it waits
            parked(life)[mid] = {k: s.get(k) for k in MINE if k in s}
        for k in MINE:
            s.pop(k, None)
        s.update(mine)


def steps_now(life):
    """The step each mission you've got going is on."""
    out = []
    for m in going(life):
        if m is current(life):
            k = life.story.get("step", 0)
        else:
            k = parked(life)[m.id].get("step", 0)
        if k < len(m.steps):
            out.append(m.steps[k])
    return out


def waiting_for(life, event, **match):
    """A step of any mission you've got going that waits for this, or None: for what to offer."""
    for step in steps_now(life):
        names = step.event if isinstance(step.event, tuple) else (step.event,)
        if event in names and all(step.match.get(k) == v for k, v in match.items()):
            return step
    return None


def come_back(scene):
    """The one you were on is over: the next one you had going comes back. Returns what to say."""
    life = scene.life
    if current(life) or not parked(life):
        return ""
    mid = next(iter(parked(life)))
    unpark(life, mid)
    m, step = current(life), step_of(life)
    begin_step(scene)
    return f"Back on {titled(m)} {step.goal if step else ''}".strip()


def switch_to(scene, mid):
    """The Missions app: on to that one, and the one you were on waits."""
    life = scene.life
    park(life)
    unpark(life, mid)
    life.save()
    begin_step(scene)
    m = current(life)
    return f"On {titled(m)} {goal(life)}".strip()


def available(life):
    """The missions you could start now, in order."""
    if not on(life):
        return []
    s = life.story
    out = []
    for m in MISSIONS:
        if m.id in s.get("done", []) or m.id == s.get("now") or m.id in parked(life):
            continue
        if m.side and not s.get("finished"):
            continue
        if all(a in s.get("done", []) for a in m.after) and (not m.friend or m.friend in life.met):
            out.append(m)
    return out


def progress(life):
    main = [m for m in MISSIONS if m.act and not m.side]
    n = sum(m.id in life.story.get("done", []) for m in main)
    now = current(life)
    on_it = f", on {now.title}" if now else ""
    if len(parked(life)):
        on_it += f" and {len(parked(life))} more"
    return f"the story, {n} of {len(main)} missions{on_it}"


def goal(life):
    d = detour_of(life)
    if d:
        return d.goal
    step = step_of(life)
    return step.goal if step else ""


def record(life):
    """What's happened in the mission you're on: for its bonus goals, and for anything later."""
    return life.story.setdefault("m", {})


def how_done(life, mid):
    """How you did that mission (a Way's label), or ""."""
    return life.story.get("how", {}).get(mid, "") if on(life) else ""


def trust(life, who, n=0):
    """How much one of the story's people trusts you, after adding n. Only the story uses it."""
    if not on(life):
        return 0
    t = life.story.setdefault("trust", {})
    t[who] = t.get(who, 0) + n
    return t[who]


# ----------------------------------------------------------------- running it


def start(scene, m, replay=False):
    life = scene.life
    s = life.story
    s.setdefault("last_day", life.day)
    if s.get("now") and s.get("now") != m.id:
        park(life)  # it waits in Missions, where you left it
    parked(life).pop(m.id, None)
    s["now"], s["step"], s["count"], s["replay"] = m.id, 0, 0, replay
    s["m"] = {"day": life.day, "hits": 0, "seen": 0, "busted": 0, "seconds": 0.0, "flags": [], "how": ""}
    s.pop("detour", None)
    if m.snags and scene.rng.random() < SNAG_CHANCE:
        s["m"]["snag"] = scene.rng.uniform(*SNAG_AFTER)
    life.save()
    from . import crawl, story_lines, story_scenes

    title, scroll = story_lines.CRAWLS.get(m.id, ("", []))  # an act's opening, before its own
    if replay or (m.id == "first_day" and flag(life, "prologue")):
        title, scroll = "", []
    scene_lines = story_scenes.SCENES.get(m.id, [])
    scroll = [*scroll, *([""] if scroll and scene_lines else []), *scene_lines]
    scrolled = bool(scroll) and crawl.on(scene.app)

    def go():
        scene.app.say(telling(life, m, replay, scrolled), interrupt=False)
        begin_step(scene)

    crawl.show(scene, title or m.title, scroll, go)


def titled(m):
    """The title as a sentence: "Can I vape in here?" keeps its question mark."""
    return m.title if m.title[-1:] in "?!." else f"{m.title}."


def telling(life, m, replay=False, scrolled=False):
    """What you hear as a mission starts: the scene first, then what to do (story_lines.py).
    scrolled: its crawl was just shown, which is the prologue on the first day."""
    from . import story_lines

    parts = [titled(m)]
    if m.id == "first_day" and not replay and not flag(life, "prologue"):
        set_flag(life, "prologue")
        parts += story_lines.PROLOGUE[-1:] if scrolled else story_lines.PROLOGUE
    if story_lines.INTRO.get(m.id) and not scrolled:
        parts.append(story_lines.INTRO[m.id])
    parts.append(m.steps[0].goal)
    return " ".join(parts)


ALREADY_THERE = 1.5  # seconds after the goal is said, a room you're already in counts


def begin_step(scene):
    step = step_of(scene.life)
    if step and step.start:
        step.start(scene)
    already_there(scene, step)


def already_there(scene, step):
    """A step that waits for you to walk into the room you're standing in: you're there, it's done
    (without going out the door and back in)."""
    life = scene.life
    if not step or step.event != "room" or step.count != 1 or step.ways or life.story.get("_aside"):
        return
    room = getattr(scene, "room", None)
    if not room or step.match.get("room") != room:
        return
    what = {"room": room}
    if step.test and not step.test(scene, what):
        return
    mid = current(life).id

    def go():
        m = current(life)
        if m and m.id == mid and step_of(life) is step and getattr(scene, "room", None) == room:
            on_step(scene, "room", what)

    if hasattr(scene, "soon"):
        scene.soon(ALREADY_THERE, go)
    else:
        go()


def advance(scene):
    """On to the next step, or the end of the mission."""
    life = scene.life
    m, s = current(life), life.story
    if not m:
        return
    s["step"] = s.get("step", 0) + 1
    s["count"] = 0
    if s["step"] >= len(m.steps):
        finish(scene, m)
        return
    life.save()
    aside = f"For {titled(m)} " if s.get("_aside") else ""  # a mission you'd parked: say which
    after_talk(scene, aside + m.steps[s["step"]].goal)
    begin_step(scene)


TALK_WAIT = 0.3  # how often to look whether they've finished talking
TALK_MOST = 40.0  # never wait longer than this to say it


def talking(scene):
    """Whether a QSO is going: somebody's line is queued or still being said."""
    return bool(getattr(scene, "qso", None)) or getattr(scene, "now", 0.0) < getattr(scene, "over_at", 0.0)


def say_waiting(scene):
    """Say whatever was waiting for the talk to finish, now: the scene's about to change under it
    (the debug run, 2026-12-29: going to class wiped "Mission done: Swap" with the rest of scene.coming)."""
    waiting = getattr(scene, "story_waiting", None)
    while waiting:
        words, then = waiting.pop(0)
        scene.app.say(words, interrupt=False)
        if then:
            then()


def after_talk(scene, words, waited=0.0, then=None, entry=None):
    """Say it once whoever's talking has finished (the debug run, 2026-12-29: "Mission done" and the next
    goal were read out before Jackson had said a word). The mission has moved on already: only the
    saying waits."""
    if not words:
        if then:
            then()
        return
    waiting = scene.__dict__.setdefault("story_waiting", []) if hasattr(scene, "__dict__") else []
    if entry is None:
        entry = [words, then]
        waiting.append(entry)
    elif not any(e is entry for e in waiting):
        return  # say_waiting said it already
    later = getattr(scene, "keep", None) or getattr(scene, "soon", None)
    if talking(scene) and later and waited < TALK_MOST and not getattr(scene, "done", False):
        later(TALK_WAIT, lambda: after_talk(scene, words, waited + TALK_WAIT, then, entry))
        return
    waiting[:] = [e for e in waiting if e is not entry]
    scene.app.say(words, interrupt=False)
    if then:
        then()


def finish(scene, m):
    from . import achievements

    life, s = scene.life, scene.life.story
    replay = s.get("replay")
    r = dict(record(life))
    s["now"], s["step"], s["count"], s["replay"] = "", 0, 0, False
    s.pop("detour", None)
    said = f"Mission done: {titled(m)}"
    if not replay:
        if m.id not in s["done"]:
            s["done"].append(m.id)
        day = getattr(scene, "day", None)
        if day and m.points:
            day.score += m.points
            said += f" {m.points} points."
        elif m.points:
            life.points += m.points
            said += f" {m.points} points."
        if m.gain:
            rep.gain(scene, m.gain, quiet=True)
    if m.done:
        said = f"{m.done} {said}"
    from . import story_lines

    if not replay and not m.done and story_lines.AFTER.get(m.id):  # its own done line says it otherwise
        said = f"{said} {story_lines.AFTER[m.id]}"
    life.save()

    def then():  # its achievements and the next mission's text, after "Mission done"
        achievements.finished_mission(scene, m, r)
        for b in m.bonus:
            if b.check(life, r):
                achievements.earn(scene, b.aid)
        if not replay:
            offer_soon(scene)

    if not life.story.get("_aside"):  # done while it was parked: what you're on stays on
        back = come_back(scene)
        if back:
            said = f"{said} {back}"
    after_talk(scene, said, then=then)  # the last step's talk is queued by now: after it


def give_up(scene):
    s = scene.life.story
    m = current(scene.life)
    s["now"], s["step"], s["count"], s["replay"] = "", 0, 0, False
    s.pop("detour", None)
    back = come_back(scene)
    scene.life.save()
    if not m:
        return "You're not on one."
    return f"You let {m.title} go. It's in Missions whenever. {back}".strip()


def back_a_step(scene, to=None, why=""):
    """It went wrong: back to that step (or this one, again)."""
    s = scene.life.story
    s["step"] = s.get("step", 0) if to is None else to
    s["count"] = 0
    scene.life.save()
    if why:
        scene.app.say(why, interrupt=False)
    begin_step(scene)


def keep_track(scene, name, what):
    """What the mission you're on counts, for its bonus goals."""
    life = scene.life
    if not current(life):
        return
    r = record(life)
    if name == "hit":
        r["hits"] = r.get("hits", 0) + 1
    elif name == "seen":
        r["seen"] = r.get("seen", 0) + what.get("n", 1)
    elif name == "busted":
        r["busted"] = r.get("busted", 0) + 1
    if name not in ("hit", "seen", "room", "bell", "day", "school_day", "talk", "class"):
        mark(scene, name)  # for bonus goals like "run the dryers on him too"


def event(scene, name, **what):
    """Something happened that a mission might be waiting for. It also counts for achievements,
    in a life with the story or without."""
    from . import achievements

    achievements.notice(scene, name, what)
    from . import moments

    moments.notice(scene, name, what)  # today's plans, on a day off
    life = getattr(scene, "life", None)
    if not on(life):
        return
    keep_track(scene, name, what)
    if name == "hit" and what.get("room") == "office" and done(life, "first_hit") and not ring_yet(life) and getattr(scene, "room", "") == "office":
        if current(life) is not REVEAL:  # you found out before she texted: it starts now
            start_quietly(scene, REVEAL, 1)
        reveal(scene)
        return
    if name == "pa" and tape_over(scene, what):
        return
    if name == "pa_caught" and getattr(scene, "_tape_end", None):
        scene._tape_end = None
        scene.soon(4.0, lambda: scene.app.say("He pulled the tape before the end. It's long: roll his vending machine in front of the door first.", interrupt=False))
    if name == "talk" and what.get("who") == "paige" and step_of(life) is NOTEBOOK.steps[0]:
        paige_calls_him(scene)
    on_step(scene, name, what)
    for mid in list(parked(life)):
        if mid not in parked(life):
            continue
        life.story["_aside"] = True
        try:
            with as_on(life, mid):
                keep_track(scene, name, what)
                on_step(scene, name, what)
        finally:
            life.story.pop("_aside", None)


def on_step(scene, name, what):
    """What happened, for the mission you're on (or a parked one, for a while)."""
    from . import achievements

    life = scene.life
    if detour(scene, name, what):
        return
    step = step_of(life)
    if not step or not step.event or not step.fits(scene, name, what):
        return
    way = step.way(scene, name, what) if step.ways else None
    if step.ways and not way:
        return
    s = life.story
    s["count"] = s.get("count", 0) + 1
    need = way.count if way else step.count
    if s["count"] < need:
        left = need - s["count"]
        scene.app.say(f"{left} more.", interrupt=False)
        return
    if way:
        mid = current(life).id
        s.setdefault("how", {})[mid] = way.label
        record(life)["how"] = way.label
        ways = s.setdefault("ways", {}).setdefault(mid, [])
        if way.label not in ways:
            ways.append(way.label)
            achievements.notice(scene, "mission_way", {"mission": mid, "way": way.label})
        if way.then:
            way.then(scene)
            if step_of(life) is not step:
                return
    if step.then:
        step.then(scene)
        if step_of(life) is not step:  # it moved on by itself
            return
    advance(scene)


def start_quietly(scene, m, at_step):
    s = scene.life.story
    if s.get("now") and s.get("now") != m.id:
        park(scene.life)
    parked(scene.life).pop(m.id, None)
    s["now"], s["step"], s["count"], s["replay"] = m.id, at_step, 0, m.id in s.get("done", [])
    s.setdefault("m", {"day": scene.life.day, "hits": 0, "seen": 0, "busted": 0, "seconds": 0.0, "flags": [], "how": ""})


# ----------------------------------------------------------------- things going wrong

SNAG_CHANCE = 0.55  # how often a mission with snags gets one
SNAG_AFTER = (25.0, 80.0)  # seconds into it
DETOURS = {}  # id: Step, filled in by the acts


def detour_of(life):
    d = life.story.get("detour") if on(life) else None
    return DETOURS.get(d) if d else None


def go_round(scene, did, why):
    """Something's come up: this has to be done before the mission goes on."""
    s = scene.life.story
    s["detour"] = did
    record(scene.life)["snagged"] = True
    scene.life.save()
    scene.app.say(why, interrupt=False)
    d = DETOURS[did]
    scene.soon(1.5, lambda: scene.app.say(d.goal, interrupt=False))
    if d.start:
        d.start(scene)


def detour(scene, name, what):
    """Whether there's a detour: then the mission waits for it, and this event is only for it."""
    life = scene.life
    d = detour_of(life)
    if not d:
        return False
    if not d.fits(scene, name, what):
        return True
    s = life.story
    s.pop("detour", None)
    if d.then:
        d.then(scene)
    life.save()
    step = step_of(life)
    scene.soon(2.0, lambda: scene.app.say(f"Back to it. {step.goal}" if step and step_of(life) is step else "", interrupt=False))
    return True


def snag(scene, dt):
    """Now and then a mission has something go wrong partway through."""
    life = scene.life
    m = current(life)
    if not m or not m.snags:
        return
    r = record(life)
    if r.get("snag") is None or detour_of(life):
        return
    r["snag"] -= dt
    if r["snag"] > 0:
        return
    r["snag"] = None
    fn = scene.rng.choice(m.snags)
    if fn(scene) is False:  # not here: try again in a bit
        r["snag"] = 15.0


# ----------------------------------------------------------------- the phone


def menu(scene):
    """The Missions app."""
    from .scene import Live

    life = scene.life
    items = []
    m = current(life)
    from . import story_lines

    if m:
        items.append(Info(f"On it: {titled(m)} {goal(life)}"))
        if story_lines.INTRO.get(m.id):
            items.append(Info(f"What's going on: {story_lines.INTRO[m.id]}"))
        items.append(Action(f"Give up on {m.title}", lambda app: app.say(give_up(scene)), sound=None))
    for mid, kept in list(parked(life).items()):
        other = BY_ID.get(mid)
        if not other:
            continue
        k = kept.get("step", 0)
        then = other.steps[k].goal if k < len(other.steps) else ""

        def switch(app, mid=mid):
            app.pop(sound=False)
            app.pop(sound=False)
            app.say(switch_to(scene, mid))

        items.append(Action(f"Switch to {other.title}: {then}", switch, sound=None))
    for n in available(life):
        def go(app, n=n):
            app.pop(sound=False)
            app.pop(sound=False)
            start(scene, n)  # the one you're on waits in Missions

        who = f", from {n.giver}" if n.giver else ""
        items.append(Action(f"New: {n.title}{who}", go, sound=None))
    done_ones = [BY_ID[d] for d in life.story.get("done", []) if d in BY_ID]
    if done_ones:
        def replays():
            def again(n):
                def go(app):
                    for _ in range(3):
                        if app.stack and app.stack[-1] is not scene:
                            app.pop(sound=False)
                    start(scene, n, replay=True)

                return go

            return Live(scene, "Play one again", [Action(n.title, again(n), sound=None) for n in done_ones])

        items.append(Submenu("Play one again", replays, hint=None))
        so_far = [Info(f"{n.title}. {story_lines.AFTER.get(n.id) or n.done or 'Done.'}") for n in done_ones if n.act or n.friend]
        so_far.insert(0, Info(" ".join(story_lines.PROLOGUE[:4])))
        items.append(Submenu("The story so far", lambda: Live(scene, "The story so far", list(so_far)), hint=None))
    if not items:
        items.append(Info("Nothing right now. Somebody will text you." if not life.story.get("finished") else "The story's done. Mama Johnson texts when she feels like it."))
    return Live(scene, "Missions", items)


def tell(scene, who, text):
    """A text from somebody, or Jayden thinking it."""
    app = scene.app
    if who == "Jayden":
        if not scene.jay(text):
            app.say(f"You think: {text}", interrupt=False)
        return
    phone = getattr(app, "phone", None)
    contact = contact_for(who, getattr(scene, "life", None))
    if phone and contact:
        phone.arrive(contact, text)
    else:
        app.say(f"{who}: {text}", interrupt=False)


def contact_for(who, life=None):
    from . import phone

    if "unknown henley" not in STORY_CONTACTS:
        ensure_contacts()
    if who == "Henley" and life is not None and not knows_henley(life):
        return STORY_CONTACTS["unknown henley"]
    if who == "Mama Johnson":
        return next(c for c in phone.CONTACTS if c.cid == "tvi")
    if who == "Tyler":
        return next(c for c in phone.CONTACTS if c.cid == "tyler")
    if who == "Alena":
        return phone.ALENA
    if who == "Your sister":
        return phone.SISTER
    return STORY_CONTACTS.get(who)


def offer_soon(scene):
    later = getattr(scene, "keep", None) or getattr(scene, "soon", None)  # keep: a door doesn't drop it
    if later:
        later(OFFER_AFTER, lambda: offer(scene))


def offer(scene):
    """Whoever has a new mission for you texts about it, once."""
    life = getattr(scene, "life", None)
    if not on(life):
        return
    s = life.story
    offered = s.setdefault("offered", [])
    for m in available(life):
        if m.auto and current(life):
            continue  # it starts once you're free
        if m.auto:
            start(scene, m)
            return
        if m.id not in offered:  # every one that's opened up: the acts branch now
            offered.append(m.id)
            life.save()
            tell(scene, m.giver, m.offer)
            scene.app.say(f"New in Missions: {titled(m)}", interrupt=False)


# ----------------------------------------------------------------- going on around you


def begin_day(scene):
    """A new scene: anything waiting starts, or texts. The first scene of a new day is "day"."""
    life = getattr(scene, "life", None)
    if not on(life):
        return
    s = life.story
    if s.get("last_day") != life.day:
        s["last_day"] = life.day
        event(scene, "day", school=type(scene).__name__ == "School")
    if type(scene).__name__ == "School":
        event(scene, "school_day")
    if s.get("finished") and not current(life):
        side_job(scene)
        return
    offer_soon(scene)


def update(scene, dt):
    """The story's people saying things, your four friends pulling you aside, and missions'
    clocks."""
    from . import achievements

    life = getattr(scene, "life", None)
    achievements.update(scene, dt)
    if not on(life) or scene.done or getattr(scene, "fighting", False):
        return
    if current(life):
        r = record(life)
        r["seconds"] = r.get("seconds", 0.0) + dt
        snag(scene, dt)
    for p in people(scene):
        if p["room"] != getattr(scene, "room", "") or not p.get("calls"):
            continue
        key = "_cq_" + p["id"]
        t = getattr(scene, key, None)
        t = scene.rng.uniform(3.0, 6.0) if t is None else t - dt
        if t <= 0:
            t = scene.rng.uniform(6.0, 10.0)
            if abs(p["x"] - scene.x) < 40.0 and isinstance(p["voice"], str):  # a grown-up: Tyler, the school board
                scene.talk(p["voice"], scene.rng.choice(p["calls"]), p["x"], p["height"], 0.6, name=p["name"])
            elif abs(p["x"] - scene.x) < 40.0:
                scene.say_kid(scene.rng.choice(p["calls"]), p["voice"], p["x"], 0.6, name=p["name"])
        setattr(scene, key, t)
    tick_people(scene, dt)
    pull_aside(scene, dt)


def people(scene):
    """The story's people about right now: dicts of id, room, x, height, voice, name, calls, and
    use (fn(scene) for Enter on them, else it's a "talk" event)."""
    life = getattr(scene, "life", None)
    m, step = current(life), step_of(life)
    out = []
    if m and step:
        for_this = PEOPLE.get((m.id, life.story.get("step", 0))) or PEOPLE.get((m.id, "*"))
        out += for_this(scene) if for_this else []
    d = detour_of(life) if on(life) else None
    if d:
        for_this = PEOPLE.get(("detour", life.story.get("detour")))
        out += for_this(scene) if for_this else []
    t = getattr(scene, "_tail", None)
    if t and m and t["mission"] == m.id:
        out.append(t["person"])
    if not life.story.get("_aside"):
        for mid, kept in list(parked(life).items()):
            if not (PEOPLE.get((mid, kept.get("step", 0))) or PEOPLE.get((mid, "*")) or kept.get("detour")):
                continue  # nobody of theirs is about: no need to look
            with as_on(life, mid):
                life.story["_aside"] = True
                try:
                    out += [p for p in people(scene) if all(p["id"] != q["id"] for q in out)]
                finally:
                    life.story.pop("_aside", None)
    return out


TICKED = ("notebook", "forgery", "swap", "kiara_customs")  # missions with clocks of their own (tick_one, TICKS)


def tick_people(scene, dt):
    life = scene.life
    tick_one(scene, dt)
    for mid, kept in list(parked(life).items()):
        m = BY_ID.get(mid)
        k = kept.get("step", 0)
        if mid not in TICKED and not (m and k < len(m.steps) and isinstance(m.steps[k], Tail)):
            continue  # nothing of theirs keeps time
        with as_on(life, mid):
            tick_one(scene, dt)


def tick_one(scene, dt):
    m = current(scene.life)
    if m is NOTEBOOK or m is FORGERY:
        notebook_tick(scene, dt)
    elif m is SWAP:
        swap_tick(scene, dt)
    for fn in TICKS:
        fn(scene, dt)


def person_at(scene, x, height, reach):
    for p in people(scene):
        if p["room"] == getattr(scene, "room", "") and p["height"] == height and abs(p["x"] - x) <= reach:
            return p
    return None


def meet(scene, pid):
    """Enter on one of the story's people."""
    if pid == "notebook":
        take_notebook(scene)
        return
    p = next((p for p in people(scene) if p["id"] == pid), None)
    if p and p.get("use"):
        p["use"](scene)
        return
    event(scene, "talk", who=pid)


# ----------------------------------------------------------------- working people (the user, 2026-12-28:
# "certain missions you have to manipulate the fuck out of people")

TICKS = []  # fn(scene, dt), for the acts' own clocks
TOPICS = []  # fn(scene, cid) -> [(what you say, fn(scene) -> [answers])]: the story's things to say to people


def topics(scene, cid):
    """What the story gives you to say to this person right now."""
    life = getattr(scene, "life", None)
    if not on(life):
        return []
    out = []
    for fn in TOPICS:
        out += fn(scene, cid) or []
    return out


class Tail(Step):
    """Follow somebody by ear without them noticing: not too close, not too far. They walk path,
    a list of x, in room. Done is the event "tailed"."""

    def __init__(self, goal, who, voice, name, room, path, near=3.0, far=16.0, wait=0.75, shoes="sneakers", calls=(), then=None, start=None, height=0.0):
        super().__init__(goal, "tailed", then=then, start=start, who=who)
        self.who, self.voice, self.name, self.room, self.path = who, voice, name, room, path
        self.near, self.far, self.wait, self.shoes, self.calls, self.height = near, far, wait, shoes, list(calls), height


TOO_CLOSE, TOO_FAR = 1.6, 7.0  # seconds before they notice you, or you've lost them


def tail_tick(scene, dt):
    life = scene.life
    step = step_of(life)
    if not isinstance(step, Tail) or detour_of(life):
        scene._tail = None
        return
    room = getattr(scene, "room", "")
    t = getattr(scene, "_tail", None)
    if t is None or t.get("step") is not step:
        if room != step.room:
            return
        x = step.path[0]
        t = scene._tail = {"mission": current(life).id, "step": step, "k": 1, "x": x, "wait": 2.0, "close": 0.0, "lost": 0.0, "warned": "",
                           "person": {"id": step.who, "room": step.room, "x": x, "height": step.height, "voice": step.voice, "name": step.name, "calls": step.calls,
                                      "use": lambda scene: scene.app.say("Don't let him know you're there.", interrupt=False)}}
        scene.app.say(f"{step.name} is moving. Follow him.", interrupt=False)
    p = t["person"]
    away = abs(scene.x - p["x"]) if room == step.room and scene.height == step.height else 999.0
    if away < step.near:
        t["close"] += dt
        if t["close"] > TOO_CLOSE * 0.45 and t["warned"] != "close":
            t["warned"] = "close"
            mark(scene, "close")
            scene.app.say("Too close.", interrupt=False)
        if t["close"] > TOO_CLOSE:
            scene._tail = None
            scene.say_kid("Bro. Why are you following me.", step.voice, p["x"], 0.7, name=step.name)
            back_a_step(scene, why="He turned round. He knows. Try it again: not so close.")
            return
    else:
        t["close"] = max(0.0, t["close"] - dt)
    if away > step.far:
        t["lost"] += dt
        if t["lost"] > TOO_FAR * 0.45 and t["warned"] != "far":
            t["warned"] = "far"
            scene.app.say("He's getting away.", interrupt=False)
        if t["lost"] > TOO_FAR:
            scene._tail = None
            back_a_step(scene, why="You lost him. Try it again.")
            return
    else:
        t["lost"] = 0.0
        if t["warned"] == "far":
            t["warned"] = ""
    t["wait"] -= dt
    if t["wait"] > 0:
        return
    t["wait"] = step.wait * scene.rng.uniform(0.9, 1.3)
    if t["k"] >= len(step.path):
        scene._tail = None
        event(scene, "tailed", who=step.who)
        return
    to = step.path[t["k"]]
    if abs(to - p["x"]) < 0.6:
        t["k"] += 1
        t["wait"] += scene.rng.uniform(0.5, 2.5)  # he stops, looks about
        return
    p["x"] = t["x"] = p["x"] + (1.0 if to > p["x"] else -1.0)
    floor = scene.level.floor_at(p["x"], step.height) if hasattr(scene, "level") else None
    if room == step.room:
        scene.engine.step(getattr(floor, "material", "tile") or "tile", step.shoes, 0.6, **scene.heard(p["x"], step.height, 0.55))


TICKS.append(tail_tick)


# Rumors: tell one kid, and the hallway's saying it by the next bell.
RUMORS = {}  # about: [(what you tell them, [what the hallway says, two or three lines])]
RUMOR_BELLS = 5  # how many bells a rumor goes round for


def rumor_topics(scene, cid):
    s = scene.life.story
    step = step_of(scene.life)
    if not step or step.event != "rumor":
        return []
    about = step.match.get("about")
    told = s.setdefault("told", {})
    if cid in told.get(about, []):
        return [(f"About {about.title()}", lambda scene: ["You already told me bro. I already told everybody."])]
    out = []
    for said, chat in RUMORS.get(about, []):
        def fn(scene, said=said, chat=chat):
            tell_rumor(scene, about, said, chat, cid)
            return [scene.rng.choice(["NO. No way. Okay I'm telling everybody.", "Bro. BRO. That's crazy. Who else knows?", "I knew it. I didn't know it. But I knew it.",
                                      "That tracks honestly.", "Shut up. Shut UP. Okay I have to go."])]
        out.append((said, fn))
    return out




def tell_rumor(scene, about, said, chat, to):
    s = scene.life.story
    s.setdefault("told", {}).setdefault(about, []).append(to)
    s.setdefault("rumors", []).append({"about": about, "chat": chat, "bells": 0})
    del s["rumors"][:-8]
    scene.life.save()
    event(scene, "rumor", about=about, to=to)


def gossip(scene):
    """What the hallway's saying, from the rumors going round: chats, or []."""
    life = getattr(scene, "life", None)
    if not on(life):
        return []
    return [r["chat"] for r in life.story.get("rumors", []) if r["bells"] < RUMOR_BELLS]


def bell(scene):
    """A bell at school: rumors get older, and missions can wait on it."""
    life = getattr(scene, "life", None)
    if not on(life):
        return
    for r in life.story.get("rumors", []):
        r["bells"] += 1
    event(scene, "bell")


TOPICS.append(rumor_topics)


# Somebody's phone: once you've got it, texts from them.
SPOOFS = {}  # mission id: (whose, [(to, what you send, what comes back, whether it works)])


def phone_of(scene):
    """The phone you're holding that isn't yours, for this mission: (whose, [texts]) or None."""
    life = getattr(scene, "life", None)
    if not on(life):
        return None
    m, step = current(life), step_of(life)
    if not m or not step or step.event != "spoof":
        return None
    return SPOOFS.get(m.id)


def spoof_menu(scene):
    from .phone import Contact
    from .scene import Live

    whose, texts = phone_of(scene)
    items = []
    for to, said, back, works in texts:
        def go(app, to=to, said=said, back=back, works=works):
            app.pop(sound=False)
            app.pop(sound=False)
            app.say(f"You send it, as {whose}, to {to}: {said}", interrupt=False)
            mark(scene, f"to {to}")
            contact = Contact("spoof", to, None, [""], [""], [])
            scene.soon(3.5, lambda: (app.phone.arrive(contact, back) if getattr(app, "phone", None) else app.say(f"{to}: {back}", interrupt=False),
                                     event(scene, "spoof", works=works, said=said)))

        items.append(Action(f"To {to}: {said}", go, sound=None))
    return Live(scene, f"{whose}'s phone", items)


# Tapes: what somebody said, played over the whole school.
TAPES = {}  # id: (what to call it, [(who, line)])


def tape_ready(scene):
    """The tape you could play on the PA now, or None."""
    life = getattr(scene, "life", None)
    if not on(life):
        return None
    step = step_of(life)
    if step and step.event == "pa" and step.match.get("tape") in TAPES and step.match["tape"] in life.story.get("tapes", []):
        return step.match["tape"]
    return None


def play_tape(scene, office, tid):
    from .scene import TALKING

    name, said = TAPES[tid]
    app = scene.app
    kid = app.classmate
    scene._tape_end = (said[-1][1], tid)  # it's played when its last line has gone out
    for who, line in said:
        voice = 2 if who == "you" else who
        make = (lambda text, seed, voice=voice: kid(text, voice, 55 if voice == 2 else 0, TALKING, seed, 0)) if kid else None
        office.on_air(line, make, name)


def tape_over(scene, what):
    """Whether this line on the PA was the end of a tape: then the tape's been played."""
    end = getattr(scene, "_tape_end", None)
    if end and what.get("text") == end[0]:
        scene._tape_end = None
        event(scene, "pa", tape=end[1], text="")
        return True
    return False


def use_pa(scene, office):
    """At the principal's microphone: a tape to play, or the console."""
    tid = tape_ready(scene)
    if not tid:
        return False
    scene.choose("The PA", (f"Play {TAPES[tid][0]}", lambda: play_tape(scene, office, tid) or "You hold the tape up to the microphone and press play."),
                 ("Just talk", lambda: (scene.soon(0.2, office.microphone), "")[1]))
    return True


# ----------------------------------------------------------------- your four friends


FRIEND_LINES = {
    "dre": ["Yo. Yo. Come here. You're the blind kid that's always got something. I'm Dre. I'm a businessman.",
            "I got ideas bro. Real ones. Vending machine ideas. I'll text you."],
    "mike": ["Bro! Bro. I'm Lil Mike. Everybody calls me Lil Mike. I'm six foot. Don't ask.",
             "You smell like mango and Chick-fil-A. That's my two favorite things. We're friends now."],
    "quan": ["Ayo blind man. Quan. I heard you be around cars. My uncle got a car. It got subs. Big ones.",
             "You can't drive. I can't really drive either. That's a team bro."],
    "kiara": ["Hey. Kiara. I lived in Canada two years. I know a guy. I know a lot of guys. Mango guys.",
              "Mama Johnson's going to love me. Put my number in your phone."],
}
JAYDEN_MEETS = {
    "dre": "A businessman. At this school. Okay.",
    "mike": "Lil Mike. He's six foot. Sure.",
    "quan": "My man can't drive either. Perfect.",
    "kiara": "She knows mango guys. Plural.",
}


def pull_aside(scene, dt):
    life = scene.life
    if current(life) or not done(life, MEET_AFTER) or len(life.met) >= len(FRIENDS):
        return
    if getattr(scene, "room", "") in ("", "principal", "locker") or getattr(scene, "climbing", None):
        return
    t = getattr(scene, "_pull_aside", None)
    t = scene.rng.uniform(*MEET_EVERY) * 0.4 if t is None else t - dt
    if t > 0 or scene.app.stack[-1] is not scene:
        scene._pull_aside = t
        return
    scene._pull_aside = scene.rng.uniform(*MEET_EVERY)
    where = where_you_are(scene)
    if where in [v.get("where") for v in life.met.values()]:
        return  # they all meet you somewhere different
    who = next(k for k in FRIENDS if k not in life.met)
    pulled_aside(scene, who, where)


def where_you_are(scene):
    return f"{type(scene).__name__.lower()}:{getattr(scene, 'room', '')}"


def pulled_aside(scene, who, where):
    life = scene.life
    voice = FRIENDS[who][0]
    name = NAMES[voice]
    scene.app.say(f"Somebody grabs your arm and pulls you aside. It's {name}.", interrupt=False)
    x = scene.x + 1.0
    for line in FRIEND_LINES[who]:
        scene.talk(voice, line, x, scene.height, 0.7, name=name, qso=True)
    scene.jay(JAYDEN_MEETS[who], qso=True)
    life.met[who] = {"day": life.day, "where": where}
    life.save()
    offer_soon(scene)


# ----------------------------------------------------------------- after the story


SIDE = [
    ("Two deliveries baby. Volume 23. Go on.", "delivered", 2),
    ("Braille club need you baby. Settle two things for me.", "club_item", 2),
    ("Tyler sniffing round again. Send his ass somewhere.", "goose", 1),
    ("Hit it where the whole hallway can see baby. Remind them who run this.", "hit", 1),
]


def side_job(scene):
    """She texts when she feels like it."""
    life = scene.life
    s = life.story
    if s.get("side_day") == life.day or scene.rng.random() > 0.6:
        return
    s["side_day"] = life.day
    words, name, count = scene.rng.choice(SIDE)
    m = Mission("side", 0, "A job for Mama Johnson", "Mama Johnson", words, [Step(words, name, count=count)], points=150, gain=10, side=True)
    BY_ID["side"] = m
    s["now"], s["step"], s["count"], s["replay"] = "side", 0, 0, False
    life.save()
    scene.soon(OFFER_AFTER, lambda: tell(scene, "Mama Johnson", words))


# ----------------------------------------------------------------- the scenes


def lines(scene, said, x=None, height=None):
    """A QSO: [(who, text)], one after another. Jayden is "you"."""
    x = scene.x + 1.2 if x is None else x
    height = scene.height if height is None else height
    for who, text in said:
        if who == "you":
            scene.jay(text, qso=True)
        else:
            scene.talk(who, text, x, height, 0.75, name=NAMES.get(who) if isinstance(who, int) else None, qso=True, keep=True)


def tyler_hello(scene):
    if getattr(scene, "room", "") != "school":
        return
    scene.soon(2.5, lambda: lines(scene, [
        (TYLER, "How do you do fellow teens. I am Tyler. A fellow teen."),
        ("you", "That's the damn principal."),
        (TYLER, "Incorrect. Have a great day at school. Which I also attend."),
    ], scene.x + 2.5))


def mama_meets_you(scene):
    lines(scene, [
        (MAMA, "So you the new one. Come here baby. I'm Miss Johnson. Everybody call me Mama Johnson cause I'm everybody mama."),
        (MAMA, "This cane training. Tap tap. Sweep. Look at you. You a natural baby."),
        ("you", "What the hell is that noise?"),
        (MAMA, "That's the embosser. It do that. Don't worry bout the embosser baby."),
    ], 5.4, 0.0)
    if hasattr(scene, "use_embosser") and getattr(scene, "embossing", 0) <= 0:
        scene.soon(4.0, scene.use_embosser)


def club_explained(scene):
    """Braille club, before you walk in on it (the user, 2026-12-29: you didn't know it was a club,
    or that that many people wanted to learn braille)."""
    lines(scene, [
        ("you", "Mama Johnson. What's braille club?"),
        (MAMA, "Braille club is a club baby. Last period. Upstairs. Left of science."),
        ("you", "For who? It's two blind kids in this whole district."),
        (MAMA, "For everybody. Braille club the most popular club in this school."),
        ("you", "How many people in it?"),
        (MAMA, "Last count? Twenty nine. Thirty with you."),
        ("you", "Thirty people wanna learn braille."),
        (MAMA, "Thirty people wanna learn SOMETHING baby. Go on. You'll see."),
    ], 5.4, 0.0)


def club_crowd(scene):
    lines(scene, [
        ("you", "Why the hell is it so many people in here?"),
        (3, "First day? Bro it's braille club."),
        (6, "Sit anywhere. Not the tuba. That's the tuba's seat."),
        (4, "We on the letter A. We been on the letter A since August."),
        ("you", "Y'all can't read braille."),
        (3, "Nah. Nobody can. That's not the point bro."),
    ], scene.x + 1.5)


def club_meeting(scene):
    from . import friends

    if hasattr(scene, "app") and getattr(scene.app, "phone", None):
        friends.meet_devin(scene)
    lines(scene, [
        (0, "I'm Devin. I'm the treasurer. I count the money. Out loud. Don't talk to me while I'm counting."),
        (MAMA, "This the agenda baby. Every day it's business. Who need what. Where it go. Who watching."),
        (MAMA, "The felt on the table a map of the school. Bumps where the stuff at. Read it with your fingers."),
        ("you", "So braille club is."),
        (MAMA, "A front baby. The best one in the state. Ain't nobody ever gonna walk in on thirty kids learning the letter A."),
        (MAMA, "Next time you settle something. You on the agenda now."),
    ], scene.x + 1.5)


def jackson_writes_you_up(scene):
    lines(scene, [
        (JACKSON, "Hallway Safety Officer Jackson. Freshman. You were walking at an unsafe speed."),
        ("you", "Bro I'm blind. I got one speed."),
        (JACKSON, "That's exactly what a speeder would say. This is a written warning."),
        (JACKSON, "I see everything that happens in this school. Everything."),
        ("you", "Cool. I don't see shit."),
        (JACKSON, "Keep it that way."),
    ])


def geek(scene):
    """The bathroom (the user): "you geek?", and the rest of them losing it, and you pick."""
    scene.fiend = None
    x = scene.x + 2.0
    lines(scene, [
        (6, "Yo. You geek?"),
        (0, "NO! HE BLIND! NO!"),
        (5, "Bro what the fuck is wrong with you!"),
        (0, "He can't even see it bruh!"),
        (6, "Blind people can geek! That's discrimination bruh!"),
    ], x, 0.0)
    scene.soon(9.0, lambda: geek_choice(scene))


def geek_choice(scene):
    if scene.app.stack[-1] is not scene:
        scene.soon(1.0, lambda: geek_choice(scene))
        return
    scene.choose("You geek?", ("Yeah I geek", lambda: geek_yes(scene)), ("No", lambda: geek_no(scene)))


def first_vape(scene):
    day = scene.day
    day.fresh("geekbar")
    day.left["geekbar"] = 60.0
    set_flag(scene.life, "vapes")
    if hasattr(scene, "change_vape") and getattr(scene, "current", None) and not scene.current():
        scene.change_vape(1)


def geek_yes(scene):
    first_vape(scene)
    lines(scene, [(6, "AYYY! Here. Don't drop that shit."), (0, "Oh my god. He geek."), (5, "Hold it! Hold that shit in!")], scene.x + 2.0, 0.0)
    advance(scene)  # on to hitting it
    return "They hand you a Geek Bar. Mango."


def geek_no(scene):
    lines(scene, [(6, "Respect bruh. Respect."), (0, "See? He got morals. He blind and he got morals.")], scene.x + 2.0, 0.0)

    def shoes():
        for k in range(4):
            scene.soon(0.5 * k, lambda k=k: scene.engine.step("tile", "dress", 0.6, **scene.heard(scene.x - 6.0 + k, 0.0, 0.4 + 0.1 * k)))
        lines(scene, [(6, "SHOES! Hold this shit!"), (0, "Go go go!")], scene.x + 1.0, 0.0)
        scene.soon(4.0, after)

    def after():
        first_vape(scene)
        scene.app.say("Somebody shoves a Geek Bar in your hand, and they're all gone. Nobody comes back for it. It's yours now.", interrupt=False)
        s = scene.life.story
        s["step"] = 1  # past "they're waiting"
        s["count"] = 0
        advance(scene)  # past "hit it": you never said you would
        finish_if_done(scene)

    scene.soon(5.0, shoes)
    return "You say no."


def finish_if_done(scene):
    m = current(scene.life)
    if m is FIRST_HIT and scene.life.story.get("step", 0) >= 2:
        s = scene.life.story
        s["step"] = len(m.steps) - 1
        advance(scene)


def they_cheer(scene):
    lines(scene, [(6, "LET'S GO!"), (0, "He coughed! He coughed like a grown ass man!"), (5, "That's the blind kid! That's OUR blind kid bruh!")], scene.x + 2.0, 0.0)


def reveal(scene):
    """She doesn't bust you (the user): "Good. You ain't a narc." """
    life = scene.life
    if ring_yet(life):
        return
    set_flag(life, "ring")
    if hasattr(scene, "day"):
        scene.day.volume_23.append("yart")
    lines(scene, [
        (MAMA, "Baby."),
        (MAMA, "Did you just hit that in my damn office."),
        ("you", "Can I vape in here?"),
        (MAMA, "Good. You ain't a narc."),
        (MAMA, "Sit down. Volume 23. Go on. Open it. I ain't finna say it twice."),
    ], 5.4, 0.0)
    s = life.story
    s["now"], s["step"], s["count"] = REVEAL.id, len(REVEAL.steps) - 1, 0
    life.save()
    scene.soon(10.0, lambda: scene.app.say(REVEAL.steps[-1].goal, interrupt=False))


def ask_to_vape(scene):
    """At her desk, before you know."""
    lines(scene, [("you", "Mama Johnson. Can I vape in here?")], 5.4, 0.0)
    scene.soon(2.5, lambda: reveal(scene))


def volume_23_open(scene):
    lines(scene, [
        (MAMA, "That's a yart baby. That's yours. And that's the family business."),
        (MAMA, "I run this school baby. Two blind kids and the district gave me a whole office. Called it a cluster. Ain't nobody ever looked in it since."),
        (MAMA, "You on the payroll now. Start the embosser when you come to my desk. That motherfucker loud for a reason."),
    ], 5.4, 0.0)
    set_flag(scene.life, "yart")


def knows_henley(life):
    """Whether you've met him (the user, 2026-12-29: "henley appears in the phone and i dont even know
    him"): till then his texts are from a number you don't know."""
    return flag(life, "met_henley") or done(life, "henley")


def henley_hits(scene):
    set_flag(scene.life, "met_henley")  # "I'm Henley"
    lines(scene, [
        (HENLEY, "You the blind kid with the geek? I'm Henley. Let me hit it. Just once bro. I'll pay."),
    ], 6.0, 0.0)

    def let():
        day = scene.day
        vape = scene.current() if hasattr(scene, "current") else ""
        if vape and vape in day.left:
            day.left[vape] = max(0.0, day.left[vape] - 20.0)
        if hasattr(scene, "puffing") and vape:
            scene.puffing(vape, 11.0, 6.0)
        day.score += 60
        lines(scene, [(HENLEY, "Bro that's so good. Bro. Bro. Okay here. Quarters. I'ma be back. I'ma be back a lot."), ("you", "This man hit that for eleven seconds.")], 6.0, 0.0)
        advance(scene)
        return "He hits it way too long and pays you in quarters. 60 points."

    def no():
        lines(scene, [(HENLEY, "Come on. Come on man. Aight I'ma just stand here. Near you.")], 6.0, 0.0)
        return "He doesn't leave."

    scene.soon(5.5, lambda: scene.choose("Henley wants to hit it", ("Let him hit it", let), ("No", no)))


def big_mark_box(scene):
    lines(scene, [
        ("bigmark", "You Mama Johnson's? Little man. Here. It's a box. Don't open it. Don't shake it."),
        ("you", "What's in it?"),
        ("bigmark", "Braille. Real heavy braille. Go on."),
    ], scene.x + 1.5, 0.0)
    set_flag(scene.life, "box")


def mama_gets_box(scene):
    lines(scene, [(MAMA, "That's my baby. Set it by the embosser. Ain't nobody look by the embosser.")], 5.4, 0.0)


def goose_gone(scene):
    lines(scene, [("you", "Somebody told him. And somebody told Jackson.")])
    scene.soon(5.0, lambda: tell(scene, "Mama Johnson", "Somebody running they mouth baby. Find out who."))


# The notebook: Jackson puts it down every so often to get a drink.
NOTEBOOK_AT, FOUNTAIN_AT = 30.0, 44.0
GUARDING, DRINKING = (18.0, 26.0), 9.0


def notebook_people(scene):
    n = notebook_state(scene)
    him = {"id": "jackson", "room": "school", "x": NOTEBOOK_AT if not n["away"] else FOUNTAIN_AT, "height": 0.0, "voice": JACKSON, "name": "Jackson",
           "calls": ["Page fourteen. The blind kid. Hm.", "Hallway's clear. Hallway's always clear when I'm here.", "Note to self. Get a bigger notebook."]}
    if step_of(scene.life) is FORGERY.steps[1]:
        bench = {"id": "notebook", "room": "school", "x": NOTEBOOK_AT, "height": 0.0, "voice": JACKSON, "name": "The bench, where his notebook goes" if n["away"] else "Jackson, patting his pockets"}
        return [him, bench] if n["away"] else [him]
    book = {"id": "notebook", "room": "school", "x": NOTEBOOK_AT, "height": 0.0, "voice": JACKSON, "name": "Jackson's notebook, on the bench" if n["away"] else "Jackson, with his notebook"}
    return [him, book] if n["away"] else [him]


def notebook_state(scene):
    n = getattr(scene, "_notebook", None)
    if n is None:
        n = scene._notebook = {"away": False, "t": scene.rng.uniform(*GUARDING), "why": "drink"}
    return n


def notebook_tick(scene, dt):
    if getattr(scene, "room", "") != "school" or step_of(scene.life) not in (NOTEBOOK.steps[0], FORGERY.steps[1]):
        return
    n = notebook_state(scene)
    n["t"] -= dt
    if n["t"] > 0:
        return
    if n["away"]:
        n["away"], n["t"], n["why"] = False, scene.rng.uniform(*GUARDING), "drink"
        if step_of(scene.life) is FORGERY.steps[1]:
            scene.say_kid("Okay. Back on duty. Has anybody seen a notebook? It's evidence. It's all evidence.", JACKSON, NOTEBOOK_AT, 0.6, name="Jackson")
        else:
            scene.say_kid("Okay. Back on duty. Where was I. Page fourteen.", JACKSON, NOTEBOOK_AT, 0.6, name="Jackson")
    else:
        n["away"], n["t"] = True, DRINKING
        scene.say_kid("Hydration break. I'm putting this down for one second. Nobody look at it.", JACKSON, NOTEBOOK_AT, 0.6, name="Jackson")


def paige_calls_him(scene):
    """The other way to get the notebook: Paige says there's a hazard by the music room."""
    n = notebook_state(scene)
    if n["away"]:
        return
    scene.soon(3.0, lambda: lines(scene, [(16, "Jackson! JACKSON! There's a hazard! By the music room! A wet floor! I think!"),
                                          (JACKSON, "A hazard? Out of my way citizens! Nobody touch anything!")], NOTEBOOK_AT + 3.0, 0.0))

    def go():
        n["away"], n["t"], n["why"] = True, PAIGE_AWAY, "paige"

    scene.soon(9.0, go)


PAIGE_AWAY = 24.0  # seconds he's off looking for a wet floor


def take_notebook(scene):
    n = notebook_state(scene)
    if not n["away"]:
        scene.say_kid("Back up. This is evidence.", JACKSON, NOTEBOOK_AT, 0.7, name="Jackson")
        scene.app.say("He's holding it. He licks his finger every time he turns a page.", interrupt=False)
        return
    if step_of(scene.life) is FORGERY.steps[1]:
        event(scene, "notebook_back")
        scene.app.say("You put it back on the bench, open at page fourteen, the way he left it.", interrupt=False)
        return
    event(scene, "notebook", how=n["why"])


def read_notebook(scene):
    scene.app.say(
        "Jackson's notebook. Page one: the blind kid, walks too fast. Page two: the blind kid, smells like mango. "
        "Page six: Mama Johnson's embosser, too loud for braille? Page nine: source, Henley. Henley says everything. "
        "Page fourteen: a drawing of you. It's pretty good actually.", interrupt=False)
    scene.jay("Henley. Of course it's Henley.", qso=True)
    scene.soon(12.0, lambda: scene.app.say("Page twenty: Colton says find the ring. Colton says then I can come in the club. Page twenty one: Colton. Page twenty two: Colton.", interrupt=False))
    set_flag(scene.life, "notebook")


# Wired: Henley asks, and everything you say goes on his tape.
WIRED = [
    ("Henley leans in. So like. Where the geek come from?",
     [("Canada. On a moose.", True), ("Mama Johnson's office.", False), ("I grow them. In a pot. Like basil.", True)]),
    ("Okay okay. And who in charge? Like the boss.",
     [("The tuba player.", True), ("A guy named Tyler. A fellow teen.", True), ("Mama Johnson.", False)]),
    ("Say it again. Closer to my backpack. What you sell?",
     [("Tactile learning materials.", True), ("Vapes bruh.", False), ("Braille. It's in braille. Read it.", True)]),
]


def wired(scene, k=0):
    if k >= len(WIRED):
        lines(scene, [(HENLEY, "Perfect. Perfect. That's. Perfect."), ("you", "Enjoy the tape bro.")], scene.x + 1.2)
        set_flag(scene.life, "tape")
        advance(scene)
        return
    question, answers = WIRED[k]
    scene.talk(HENLEY, question, scene.x + 1.2, scene.height, 0.7, name="Henley", qso=True, keep=True)

    def answer(text, nonsense):
        def fn():
            scene.jay(text, qso=True)
            if nonsense:
                scene.soon(3.0, lambda: wired(scene, k + 1))
                return f"You: {text}"
            scene.soon(2.0, lambda: lines(scene, [(HENLEY, "Wait wait wait. Say that again. Into the backpack.")], scene.x + 1.2))
            back_a_step(scene, 0)
            return "That's the truth, on his tape. Talk to him again and feed him nonsense this time."

        return fn

    scene.soon(4.0, lambda: scene.choose(question, *[(text, answer(text, nonsense)) for text, nonsense in answers]))


def pa_about_jackson(scene, what):
    return "jackson" in what.get("text", "").lower()


def shout(scene, said, voices, most=3, loud=0.55, late=0.0):
    """Kids through the door, over each other: the hallway hearing something."""
    s = getattr(scene, "school", None) or scene
    if hasattr(s, "outcry"):
        s.outcry(said, [(v, s.x + 3.0 + 2.0 * k, s.height) for k, v in enumerate(voices)], most, loud, late)


def hallway_hears(scene):
    shout(scene, ["JACKSON?", "Bro Jackson's a narc!", "Jackson snitched on the BLIND kid?", "Jackson's got a notebook bro!", "Not Jackson!"], [0, 3, 5, 6])


# The swap: Jackson brings Tyler to her office for proof, and you have till they get there.
SWAP_TIME = 30.0


def swap_starts(scene):
    scene._swap = SWAP_TIME
    scene.app.say(f"Alena: They're in the hallway. You've got like {int(SWAP_TIME)} seconds.", interrupt=False)


def swap_tick(scene, dt):
    t = getattr(scene, "_swap", None)
    if t is None or step_of(scene.life) is not SWAP.steps[1]:
        return
    t -= dt
    scene._swap = t
    if t > 0:
        return
    scene._swap = None
    if getattr(scene, "room", "") != "office":
        scene.app.say("They got there without you. Mama Johnson stalled them. Try it again.", interrupt=False)
    else:
        lines(scene, [(JACKSON, "Volume 23! Open it!"), (TYLER, "Jackson. This is a Geek Bar. In a math book."), (MAMA, "Tactile. Learning. Materials. Damn.")], 5.0, 0.0)
        scene.app.say("They found it. Nobody's in trouble: Mama Johnson talks Tyler into an I E P meeting, and nobody survives those. Try it again.", interrupt=False)
    s = scene.life.story
    s["step"], s["count"] = 0, 0
    record(scene.life)["failed"] = True
    scene.life.save()


def swapped(scene):
    scene._swap = None
    lines(scene, [
        (JACKSON, "Volume 23! Open it! It's full of vapes!"),
        (TYLER, "Fractions. Jackson. It's fractions."),
        (JACKSON, "He did it! The blind kid did all of it! I have a tape! I have a notebook!"),
        (TYLER, "Jackson."),
        (TYLER, "He's blind."),
        (MAMA, "He blind Jackson."),
        ("you", "I'm blind Jackson."),
    ], 5.0, 0.0)


def the_end(scene):
    """Jackson ends up in band, Henley's banned off the strip, and you run it now."""
    life = scene.life
    lines(scene, [
        ("mcmillan", "Jackson. Son. You need an activity. You're in band now."),
        (JACKSON, "I don't play anything."),
        ("mcmillan", "Triangle. Stand by the flutes."),
        (8, "NEW GUY!"),
        (9, "He's in OUR section now!"),
        (JACKSON, "This is a hostile environment!"),
    ], scene.x + 3.0)

    def her():
        tell(scene, "Mama Johnson", "Henley banned baby. Gary know his face. Big Mark know his face. The arcade know his face.")
        scene.soon(6.0, lambda: tell(scene, "Mama Johnson", "You run it now baby. When I feel like it."))
        scene.soon(10.0, lambda: finished(scene))

    scene.soon(18.0, her)


def finished(scene):
    life = scene.life
    s = life.story
    if s.get("finished"):
        return
    s["finished"] = True
    set_flag(life, "henley_banned")
    life.rep = max(life.rep, rep.LEVELS[-1][0] - getattr(getattr(scene, "day", None), "rep", 0))
    life.save()
    scene.app.set_setting("story_done", 1)
    from . import crawl, story_lines

    title, scroll = story_lines.CRAWLS["the_end"]
    crawl.show(scene, title, scroll, lambda: scene.app.say(
        f"That's the story. You're {rep.LEVELS[-1][1]}. The debug menu is open now, in every save: press Delete. "
        "And the whole world's still here.", interrupt=False))


# Friends' missions' bits.

def dre_stocks(scene):
    lines(scene, [(DRE, "Yo it's done? The machine? Bro. B1 a Geek Bar now. That's passive income."), ("you", "Bro that's his machine.")], scene.x + 1.2)


def mike_banned(scene):
    lines(scene, [(MIKE, "Can I get the whole menu. Twice. And whatever he having. Twice."), ("you", "Mike they looking at us."), (CHICKEN_KID, "It's been my pleasure. Please leave. Both of you.")], scene.x + 1.2)


def mike_throws(scene):
    lines(scene, [(MIKE, "FOOD FIGHT!"), (0, "Who the fuck threw that!"), (5, "The blind kid threw it! He can't even aim! That shit PERFECT!")], scene.x + 1.2)


def celeste(scene):
    lines(scene, [
        (KIARA, "That's her bus. That's Celeste. That's my cousin."),
        (CELESTE, "Sorry. Sorry. Hi. Sorry. It's a big suitcase. Sorry."),
        ("wise", "Here you go buddy. Let me get that down for you. Heavy. What's in here?"),
        ("you", "Braille."),
        ("wise", "God bless you son."),
    ], scene.x + 1.5)
    scene.app.say("The bus driver carries her suitcase off for you. Nobody looks twice at the blind kid.", interrupt=False)


def quan_panics(scene):
    lines(scene, [(QUAN, "LEFT! Your other left! You ain't got another left! Okay okay we good. We good. My uncle can't know bro.")], scene.x + 1.0)


# ----------------------------------------------------------------- the missions


def jackson_calls(scene):
    return [{"id": "jackson", "room": "school", "x": 36.0, "height": 0.0, "voice": JACKSON, "name": "Jackson",
             "calls": ["You! With the stick! Halt!", "Sir! Sir! Hallway Safety Officer!", "I'm writing you up right now. I'm writing."]}]


def henley_in_bathroom(scene):
    return [{"id": "henley", "room": "bathroom", "x": 6.0, "height": 0.0, "voice": HENLEY, "name": "Henley",
             "calls": ["Psst. Blind kid. Over here.", "Yo. Yo. I heard you got the geek."]}]


def henley_at_lunch(scene):
    return [{"id": "henley", "room": "cafeteria", "x": 14.0, "height": 0.0, "voice": HENLEY, "name": "Henley",
             "calls": ["Blind kid! Sit with me! I got questions. Normal questions.", "Over here. I'm not recording anything."]}]


MISSIONS = [
    # Act 1: just trying not to get in trouble
    Mission("first_day", 1, "First day", "", "", [
        Step("Your first day. Get to science, first period. It's upstairs.", "class", room="science", start=tyler_hello),
    ], done="You made it to class. Nobody noticed you. That's the plan.", points=50, gain=5, auto=True),
    Mission("second_period", 1, "Second period", "Mama Johnson", "Hey baby this your TVI. Second period. My office. Cane training.", [
        Step("Second period is in your TVI's office, at the far right end of the hallway, past the hole in the floor.", "room", room="office", then=mama_meets_you),
        Step("Alena's in here too, the only other blind kid. Say hi.", "talk", who="alena"),
    ], done="Two blind kids. That's the whole program.", after=["first_day"]),
    Mission("lunch", 1, "Lunch", "Jayden", "Lunch. Don't sit alone. Don't do nothing weird.", [
        Step("Get a tray in the cafeteria at lunch.", "tray"),
        Step("Sit down at a table.", "sit"),
        Step("Paige plays second chair flute. She's about between classes and at lunch. Talk to her.", "talk", who="paige"),
    ], after=["second_period"]),
    Mission("jackson", 1, "Jackson", "Jayden", "Somebody keep yelling for the kid with the stick. That's me.", [
        Step("Somebody's yelling for you in the hallway. Find him.", "talk", who="jackson", then=jackson_writes_you_up),
    ], done="Jackson. He sees everything. Great.", after=["lunch"]),
    Mission("first_hit", 1, "The first hit", "Jayden", "Bro I gotta piss.", [
        Step("You have to piss. Go to the bathroom.", "room", room="bathroom", then=geek),
        Step("They're all looking at you.", None),
        Step("Hold Backspace to hit it.", "hit", then=they_cheer),
    ], done="You geek now.", after=["jackson"]),
    Mission("reveal", 1, "Can I vape in here?", "Jayden", "I wonder if Mama Johnson would give a shit if I hit this in her office.", [
        Step("Go to your TVI's office.", "room", room="office"),
        Step("Hit it in front of her. Or ask her at her desk.", ("asked",), then=ask_to_vape),
        Step("Open volume 23, on the shelf.", "volume_23", then=volume_23_open),
    ], done="Your TVI runs the drug ring. You're on the payroll.", points=200, gain=20, after=["first_hit"]),
    # Act 2: on the payroll
    Mission("tactile", 2, "Tactile learning materials", "Mama Johnson", "Come see me baby. I got a job for you.", [
        Step("Start the embosser, and take a delivery at her desk.", "package"),
        Step("Take it out of volume 23.", "got_package"),
        Step("Somebody in the hallway's knocking on a locker for it. Take it to them.", "delivered"),
    ], after=["reveal"]),
    Mission("braille_club", 2, "Braille club", "Mama Johnson", "Come see me baby. We gotta talk about braille club.", [
        Step("Ask Mama Johnson about braille club, at her desk.", "asked_club", then=club_explained),
        Step("Go to braille club, last period, upstairs left of science.", "room", room="club", then=club_crowd),
        Step("Sit through the lesson till the door shuts.", "club_shut", then=club_meeting),
    ], done="Braille club is the front. It always was. And it's the most popular club in the school.", after=["tactile"]),
    Mission("old_business", 2, "Old business", "Mama Johnson", "Braille club last period baby. It's more than braille.", [
        Step("Go to braille club, last period, upstairs left of science.", "room", room="club"),
        Step("Settle something on the agenda.", "club_item"),
    ], done="You settled business at braille club. You're on the agenda now.", after=["braille_club"]),
    Mission("out_window", 2, "Out the window", "Jayden", "That bathroom window go right down to the strip.", [
        Step("Go out the bathroom window.", "strip"),
        Step("Get something at Chick-fil-A.", "food"),
        Step("Get back in through the window, or take the bus home.", ("back", "bus_home")),
    ], after=["tactile"]),
    Mission("henley", 2, "Henley", "Henley", "yo you the blind kid with the geek? bathroom. now. its henley", [
        Step("Meet Henley in the bathroom. You'll need something to hit.", "talk", who="henley", then=henley_hits),
        Step("Henley wants to hit it.", None),
    ], done="That dude talks too much.", after=["tactile"]),
    Mission("restock", 2, "Restock", "Mama Johnson", "Baby I'm low. Big Mark at the De Facto got a box for me. After school or on the weekend.", [
        Step("Go to the De Facto on the strip and talk to Big Mark.", "bigmark", then=big_mark_box),
        Step("Bring the box to her office on a school day.", "room", room="office", then=mama_gets_box),
    ], after=["out_window"]),
    Mission("clean_money", 2, "Clean money", "Mama Johnson", "The car wash on the strip. The manager know me. Run the tunnel for me baby.", [
        Step("Go to the car wash on the strip.", "carwash"),
        Step("Run the tunnel from the equipment room. The manager's keys are on his jacket when he's out.", "tunnel"),
    ], done="Every car that goes through that tunnel comes out clean. So does her money.", after=["restock"]),
    Mission("goose", 2, "Goose chase", "Tyler", "Greetings fellow teen. A freshman says the blind kid is involved in vapes. Where are the vapes. From, Tyler", [
        Step("Text Tyler where the vapes are. Somewhere far.", "goose"),
        Step("While he's gone, hit it in the hallway.", "hit", room="school", then=goose_gone),
    ], after=["old_business", "henley", "clean_money"]),
    # Your four friends: three each, once they've pulled you aside.
    Mission("dre_machine", 0, "Passive income", "Dre", "Yo. The principal vending machine. Fill that shit with vapes. That's passive income.", [
        Step("Get into the principal's office while he's out, and fill his vending machine.", "vending", then=dre_stocks),
    ]),
    Mission("dre_delivery", 0, "Dre Delivers", "Dre", "Delivery service bro. Two deliveries. I'm the brand.", [
        Step("Do two deliveries from Mama Johnson's desk.", "delivered", count=2),
    ], after=["dre_machine"]),
    Mission("dre_flavor", 0, "Dre's flavor", "Dre", "My own flavor bro. Dre Berry. Hit it at the De Facto so everybody smell it.", [
        Step("Hit it on the De Facto's dance floor.", "hit", room="defacto"),
    ], after=["dre_delivery"]),
    Mission("mike_banned", 0, "Banned", "Lil Mike", "Chick-fil-A. Now. I'm hungry bruh. Like hungry hungry.", [
        Step("Order three things at Chick-fil-A with Mike.", "food", count=3, then=mike_banned),
        Step("Say thank you till they let you back in.", "thanks", count=3),
    ], points=80),
    Mission("mike_food_fight", 0, "Food fight", "Lil Mike", "Lunch. Bring a tray. Trust me bruh.", [
        Step("Get a tray at lunch.", "tray"),
        Step("Throw it. At your table.", "throw", then=mike_throws),
    ], after=["mike_banned"]),
    Mission("mike_munchies", 0, "Munchies", "Lil Mike", "Bro everybody geeked on the bench and ain't nobody got food.", [
        Step("Buy three things at Chick-fil-A.", "food", count=3),
        Step("Bring it to the bench on the strip.", "bench"),
    ], after=["mike_food_fight"]),
    Mission("quan_subs", 0, "Subs", "Quan", "My uncle car on the strip. The subs bro. You gotta feel it.", [
        Step("Go to the strip's parking lot and lean into the car with the subs.", "subs"),
    ]),
    Mission("quan_keys", 0, "The keys", "Quan", "The car wash manager leave his keys on his jacket. I'm just saying.", [
        Step("Get the car wash manager's keys off his jacket while he's out.", "keys"),
        Step("Run the tunnel.", "tunnel"),
    ], after=["quan_subs"]),
    Mission("quan_drive", 0, "Quan panics", "Quan", "You drive. I'ma tell you where. What could go wrong.", [
        Step("Outside your house at night, drive the car to the garage.", "drove", then=quan_panics),
    ], after=["quan_keys"]),
    Mission("kiara_mango", 0, "The connect", "Kiara", "I got a box of mango. Real mango. Take it to Mama Johnson for me.", [
        Step("Take Kiara's box to Mama Johnson's office on a school day.", "room", room="office"),
    ]),
    Mission("kiara_line", 0, "Mango line", "Kiara", "She said yes. It's a product line now. Go buy one so it's official.", [
        Step("Buy something at Mama Johnson's desk.", "bought"),
    ], after=["kiara_mango"]),
    Mission("kiara_border", 0, "Border run", "Kiara", "My cousin Celeste coming down from Canada. With a suitcase. You pick her up. Ain't nobody looking twice at the blind kid.", [
        Step("Take the bus to the strip and meet Celeste's bus.", "strip", bus=True, then=celeste),
        Step("Carry her suitcase to the bench.", "bench"),
    ], after=["kiara_line"]),
]
from . import story_acts  # noqa: E402  Acts 3 to 5, your sister, and the friends' later missions: they need what's above

ACT_ONE_TWO, FIRST_FRIENDS = MISSIONS[:13], MISSIONS[13:]
MISSIONS = [*ACT_ONE_TWO, *story_acts.MISSIONS, *FIRST_FRIENDS, *story_acts.FRIEND_MISSIONS]
BY_ID = {m.id: m for m in MISSIONS}
REVEAL, FIRST_HIT, NOTEBOOK, SWAP, FORGERY = BY_ID["reveal"], BY_ID["first_hit"], BY_ID["notebook"], BY_ID["swap"], BY_ID["forgery"]
PEOPLE = {  # (mission, step): who's about
    ("jackson", 0): jackson_calls,
    ("henley", 0): henley_in_bathroom,
    ("notebook", 0): notebook_people,
    **story_acts.PEOPLE,
}
DETOURS.update(story_acts.DETOURS)


def acts_done(scene, act):
    life = getattr(scene, "life", None)
    return on(life) and all(m.id in life.story.get("done", []) for m in MISSIONS if m.act == act and not m.side)


def friend_done(scene, who):
    life = getattr(scene, "life", None)
    return on(life) and all(m.id in life.story.get("done", []) for m in MISSIONS if m.friend == who)


def _arcs():
    from .achievements import A, BIG, MEDIUM

    return [
        A("act_1", "Not a narc", "Finish Act 1", MEDIUM, check=lambda s: acts_done(s, 1)),
        A("act_2", "On the payroll", "Finish Act 2", MEDIUM, check=lambda s: acts_done(s, 2)),
        A("act_3", "No blind ban", "Finish Act 3: take apart Henley", BIG, check=lambda s: acts_done(s, 3)),
        A("act_4", "Hostile environment", "Finish Act 4: take apart Jackson", BIG, check=lambda s: acts_done(s, 4)),
        A("act_5", "Go-between", "Finish Act 5: take apart Colton", BIG, check=lambda s: acts_done(s, 5)),
        A("story", "He's blind", "Finish the story", BIG, check=lambda s: bool(on(getattr(s, "life", None)) and s.life.story.get("finished"))),
        A("met_all", "The crew", "Meet Dre, Lil Mike, Quan and Kiara", MEDIUM, check=lambda s: on(getattr(s, "life", None)) and len(s.life.met) >= len(FRIENDS)),
        A("friend_dre", "Passive income", "Finish all of Dre's missions", MEDIUM, check=lambda s: friend_done(s, "dre")),
        A("friend_mike", "Six foot", "Finish all of Lil Mike's missions", MEDIUM, check=lambda s: friend_done(s, "mike")),
        A("friend_quan", "My uncle can't know", "Finish all of Quan's missions", MEDIUM, check=lambda s: friend_done(s, "quan")),
        A("friend_kiara", "Canada says hi", "Finish all of Kiara's missions", MEDIUM, check=lambda s: friend_done(s, "kiara")),
        A("every_way", "Every way there is", "Get Henley's phone all three ways, over replays", BIG, event="mission_way", count=3, mission="his_phone"),
    ]


ARCS = _arcs()


def friend_contact(cid, name, voice, hello, first, topics):
    from .phone import Contact

    return Contact(cid, name, voice, hello, first, topics)


STORY_CONTACTS = {}


def contacts(life):
    """The story's people in your phone: Henley once he's texted, and your friends once you've met."""
    if not on(life):
        return []
    from .phone import Contact

    if not STORY_CONTACTS:
        STORY_CONTACTS["Henley"] = Contact("henley", "Henley", HENLEY, ["Yo. Yo. Who's this. Oh it's you. Hi."],
                                           ["yo u got the geek", "where u at", "what do u sell again. asking for a friend"],
                                           [("Who's asking?", ["Nobody bro. Me. I'm nobody.", "Henley. Why. Who's asking who's asking."]),
                                            ("Stop texting me", ["Okay. Okay. One more question though."])])
        STORY_CONTACTS["Dre"] = Contact("dre", "Dre", DRE, ["Talk to me. I'm in a meeting. With myself."],
                                        ["bro what if vapes but subscription", "invest in me", "I made a logo. it's a D"],
                                        [("What's the plan?", ["Passive income bro. You sleep, it pays.", "Branding."]),
                                         ("You good?", ["I'm thriving.", "I'm always good. That's the brand."])])
        STORY_CONTACTS["Lil Mike"] = Contact("mike", "Lil Mike", MIKE, ["BRO. I'm eating. Hold on. Okay."],
                                             ["are u hungry. im hungry", "bro i hit my head on the door again", "chick fil a?"],
                                             [("Are you hungry?", ["Always bro.", "I was born hungry."]),
                                              ("How tall are you?", ["Six foot. Lil Mike. Don't.", "Tall enough to hit every door."])])
        STORY_CONTACTS["Quan"] = Contact("quan", "Quan", QUAN, ["Ayo. I'm in the car. It's not moving. Don't worry about it."],
                                         ["my uncle asked who drove his car", "the subs bro", "we should go to the car wash"],
                                         [("Can you drive?", ["Kind of.", "In a straight line. Ish."]),
                                          ("How's your uncle?", ["He doesn't know. Keep it that way.", "He thinks the car drove itself."])])
        STORY_CONTACTS["Kiara"] = Contact("kiara", "Kiara", KIARA, ["Hey. I'm busy. Mango busy."],
                                          ["the mango came in", "canada says hi", "dont tell mama johnson i said this but shes my idol"],
                                          [("Tell me about Canada", ["It's cold and everybody says sorry. I lived there two years.", "Moose. Mango guys. Snow."]),
                                           ("Is the mango in?", ["Always.", "Ask Mama Johnson. She's got it in braille now."])])
    if "unknown henley" not in STORY_CONTACTS:  # the same thread as his, just no name on it yet
        STORY_CONTACTS["unknown henley"] = Contact("henley", "Unknown number", HENLEY, ["Yo. Yo. Bathroom bro. Bathroom."],
                                                   ["yo", "bathroom", "u coming or what"],
                                                   [("Who is this?", ["Bathroom bro. You'll see.", "Somebody who got your number. Don't worry about who."])])
    if "Big Mark" not in STORY_CONTACTS:
        STORY_CONTACTS.update(story_acts.contacts())
    out = []
    if done(life, "second_ring"):
        out.append(STORY_CONTACTS["Big Mark"])
    if knows_henley(life):
        out.append(STORY_CONTACTS["Henley"])
    elif "henley" in life.story.get("offered", []):
        out.append(STORY_CONTACTS["unknown henley"])  # his texts, from a number you don't know
    for key, name in (("dre", "Dre"), ("mike", "Lil Mike"), ("quan", "Quan"), ("kiara", "Kiara")):
        if key in life.met:
            out.append(STORY_CONTACTS[name])
    return out


def ensure_contacts():
    contacts(type("L", (), {"story": {"on": True}, "met": {}})())
