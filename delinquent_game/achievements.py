"""Achievements (the user, 2026-12-28: "256 earned achievements that are actually pretty cool and
give you a few points").

Earned ones count across every save slot, like the debug menu (settings["achievements"]). How
far along you are with the ones that count up is kept there too (settings["tallies"]). Each is
worth a few points, into the save you earned it in.

The game tells this what happened through story.event, in a life with the story or without:
achievements.notice gets every event first. A few are about where you stand, not something
that happened (your points, your rep): those are looked at now and then (update).

Three kinds: the sandbox's own (ALL, below), the story's (every main mission, once done: the
mission's badge), and every mission's bonus goals (story.Bonus). Secret ones aren't named in
the list till you've got them.
"""

SMALL, MEDIUM, BIG = 50, 100, 250  # points
HOW_MANY = 256
LOOK_EVERY = 3.0  # seconds between looking at where you stand


class A:
    """One achievement. event: what it counts (with match, and test(what)), count: how many
    times. check: fn(scene) -> whether you have it, for ones about where you stand."""

    def __init__(self, aid, name, text, points=SMALL, event=None, count=1, secret=False, test=None, check=None, **match):
        self.aid, self.name, self.text, self.points = aid, name, text, points
        self.event, self.count, self.secret, self.test, self.check, self.match = event, count, secret, test, check, match

    def fits(self, name, what):
        if self.event != name:
            return False
        if any(what.get(k) != v for k, v in self.match.items()):
            return False
        return not self.test or self.test(what)


def total_points(scene):
    life, day = getattr(scene, "life", None), getattr(scene, "day", None)
    return (life.points if life else 0) + (day.score if day else 0)


def rep_level(scene):
    from . import rep

    life, day = getattr(scene, "life", None), getattr(scene, "day", None)
    return rep.level(life, day) if life and day else 0


def owned(scene):
    day = getattr(scene, "day", None)
    return len([v for v in day.left if v not in day.gone]) if day else 0


def music(scene, n):
    life = getattr(scene, "life", None)
    return bool(life) and any(v >= n for v in getattr(life, "music", {}).values())


def days(scene, n):
    life = getattr(scene, "life", None)
    return bool(life) and life.day >= n


def tiers(event, names, counts, text, points=None, **match):
    """The same thing, more and more times."""
    out = []
    for k, (name, n) in enumerate(zip(names, counts)):
        p = points[k] if points else (SMALL if k < 2 else MEDIUM if k < len(counts) - 1 else BIG)
        out.append(A(f"{event}_{n}" + "".join(f"_{v}" for v in match.values()), name, text.format(n=n, s="" if n == 1 else "s", es="" if n == 1 else "es", ies="y" if n == 1 else "ies"), p, event, n, **match))
    return out


ROOM_HITS = [
    ("bathroom", "Classic", "Hit it in the bathroom"),
    ("office", "Tactile learning", "Hit it in your TVI's office"),
    ("cafeteria", "Lunch break", "Hit it in the cafeteria"),
    ("music", "Sorry Dr. McMillan", "Hit it in the music room. He said not to"),
    ("band", "Band kid", "Hit it in the band hall"),
    ("gym", "Cardio", "Hit it in the gym"),
    ("bleachers", "Under the bleachers", "Hit it behind the bleachers"),
    ("principal", "His own office", "Hit it in the principal's office"),
    ("club", "Old business", "Hit it in braille club"),
    ("defacto", "Last call", "Hit it at the De Facto"),
]

ALL = [
    # Your vapes
    *tiers("hit", ["First cloud", "Regular", "Cloud chaser", "Lungs of steel", "The fog machine", "Weather system", "Climate change"],
           [1, 10, 50, 100, 250, 500, 1000], "Hit it {n} time{s}", [SMALL, SMALL, SMALL, MEDIUM, MEDIUM, BIG, BIG]),
    A("hold_8", "Hold it in", "Pull for eight seconds", SMALL, "hit", test=lambda w: w.get("seconds", 0) >= 8),
    A("hold_11", "The Henley", "Pull for eleven seconds. Like Henley", MEDIUM, "hit", secret=True, test=lambda w: w.get("seconds", 0) >= 11),
    *[A(f"hit_in_{room}", name, text, SMALL, "hit", room=room) for room, name, text in ROOM_HITS],
    A("seen_5", "Audience", "Five people see one hit", SMALL, "seen", test=lambda w: w.get("n", 0) >= 5),
    A("seen_100", "Famous", "A hundred people see you hit it, all told", MEDIUM, "seen", 100),
    A("threw_up", "Mango, twice", "Throw up", SMALL, "threw_up", secret=True),
    A("own_5", "Collector", "Own five vapes", MEDIUM, check=lambda s: owned(s) >= 5),
    A("own_all", "The whole shelf", "Own every vape there is", BIG, check=lambda s: owned(s) >= 12),
    A("wrong_juice", "Wrong juice", "Put the wrong juice in a pod", SMALL, "wrong_juice", secret=True),
    A("infinity", "Infinity", "Fire all three of the Boutiq's tanks at once", SMALL, "hit", test=lambda w: w.get("infinity")),
    # Rep
    *[A(f"rep_{n}", name, f"Get to rep level {n}", SMALL if n < 3 else MEDIUM if n < 5 else BIG, check=lambda s, n=n: rep_level(s) >= n)
      for n, name in ((1, "The kid with the Geek Bar"), (2, "In the group chat"), (3, "Somebody"), (4, "Legend"), (5, "You own the school"))],
    *tiers("gave", ["Sharing is caring", "Philanthropist"], [1, 10], "Give somebody a vape, {n} time{s}", [SMALL, MEDIUM]),
    A("gave_alena", "For Alena", "Give Alena a vape", SMALL, "gave", to="alena"),
    # School
    *tiers("class", ["Present", "Perfect attendance, almost", "Honor roll"], [1, 25, 100], "Get to {n} class{es}"),
    *tiers("busted", ["Busted", "Frequent flyer", "He has a whole drawer"], [1, 10, 25], "Lose a vape to the principal {n} time{s}"),
    *tiers("goose", ["Goose chase", "Wild geese"], [1, 10], "Send Tyler after vapes that aren't there {n} time{s}", [SMALL, MEDIUM]),
    A("pa_first", "On the air", "Say something on the PA", SMALL, "pa"),
    A("pa_50", "Morning announcements", "Fifty lines on the PA", MEDIUM, "pa", 50),
    A("pa_him", "Doing the principal", "Talk on the PA in his voice", SMALL, "pa_voice", voice="Doing the principal"),
    A("pa_error", "Command error", "Get DECtalk to say command error over the PA", SMALL, "pa_error", secret=True),
    A("pa_song", "Hit single", "Sing a whole DECtalk song over the PA", MEDIUM, "pa_song"),
    A("pa_songs_3", "Album", "Three different DECtalk songs over the PA", BIG, "pa_song", 3),
    A("barricade", "Vending machine barricade", "Roll his vending machine in front of his door", SMALL, "barricade"),
    A("pa_window", "Out the window, again", "Get out his window while he pounds on the door", MEDIUM, "pa_window"),
    A("pa_janitor", "He brought the janitor", "Get the principal and the janitor to force his own door", SMALL, "pa_forced", secret=True),
    A("pa_caught", "Detention", "Get caught in the principal's office", SMALL, "pa_caught"),
    A("flutes_escaped", "Fled the flutes", "Get away from the flutes", SMALL, "flutes_escaped"),
    A("flutes_12", "Twelve flutes", "Get away from all twelve of them", BIG, "flutes_escaped", test=lambda w: w.get("n", 0) >= 12),
    A("flutes_caught", "Flute food", "Get caught by the flutes", SMALL, "flutes_caught"),
    A("girlfriend_lie", "I have a girlfriend", "Tell the flutes you have a girlfriend when you don't", SMALL, "girlfriend", secret=True, true=False),
    A("girlfriend_true", "I really do", "Tell the flutes you have a girlfriend, and mean it", MEDIUM, "girlfriend", true=True),
    A("piano", "Chopsticks", "Play the music room piano", SMALL, "piano"),
    A("embosser_10", "Loud for a reason", "Start the embosser ten times", SMALL, "embosser", 10),
    A("iep", "Accommodations", "Add something to your IEP", SMALL, "iep"),
    A("computer", "IT department", "Help your TVI with her computer", SMALL, "computer"),
    A("closet", "Museum of old machines", "Open the closet of old machines", SMALL, "closet"),
    A("office_phone", "TVI's office, how can I help you", "Answer the office phone", SMALL, "office_phone"),
    *tiers("tray", ["Lunch", "Regular at lunch"], [1, 10], "Get {n} tray{s} at lunch", [SMALL, MEDIUM]),
    A("throw", "Yeet", "Throw a tray", SMALL, "throw"),
    A("coach", "Asthma", "Get past Coach with an inhaler", SMALL, "inhaler"),
    A("stall", "Occupied", "Lock yourself in a stall", SMALL, "stall"),
    A("pass", "Pass it", "Pass your vape under the stall", SMALL, "pass_it"),
    A("ask_hit", "Can I get a hit", "Get a hit from the next stall", SMALL, "ask_hit"),
    A("lung_won", "Lung for lung", "Win lung for lung", MEDIUM, "lung", won=True),
    *tiers("club_item", ["Point of order", "Parliamentary procedure", "Robert's rules"], [1, 10, 50], "Settle {n} thing{s} at braille club", [SMALL, SMALL, MEDIUM]),
    *tiers("delivered", ["Delivery boy", "Same day shipping", "Logistics"], [1, 25, 100], "Make {n} deliver{ies}"),
    A("bought_10", "Loyal customer", "Buy ten things at your TVI's desk", SMALL, "bought", 10),
    A("number", "Contacts", "Get a classmate's number", SMALL, "number"),
    A("number_6", "Popular", "Get all six classmates' numbers", MEDIUM, "number", 6),
    A("favor_5", "Favors", "Get five favors from your classmates", MEDIUM, "favor", 5),
    A("paige_number", "Her number", "Get Paige's number", MEDIUM, "paige", stage="number"),
    A("paige_lunch", "Lunch date", "Sit with Paige at lunch", MEDIUM, "paige", stage="lunch"),
    A("paige_yes", "She said yes", "Ask Paige out, and she says yes", BIG, "paige", stage="yes"),
    A("paige_no", "She said no", "Ask Paige out too soon", SMALL, "paige", stage="no", secret=True),
    A("alena_10", "Two blind kids", "Talk to Alena ten times", SMALL, "talk", 10, who="alena"),
    A("fire_alarm", "This is not a drill", "Be at school for the fire drill", SMALL, "fire_alarm"),
    A("bus_home", "Early dismissal", "Take the bus home from the strip on a school day", SMALL, "bus_home"),
    A("back_in", "Back in", "Climb back in the bathroom window", SMALL, "back"),
    A("expelled", "Expelled", "Get expelled", MEDIUM, "expelled", secret=True),
    A("asleep", "Resting my eyes", "Fall asleep in class", SMALL, "asleep", secret=True),
    # Fights
    *tiers("fight_won", ["First blood", "Brawler", "Undefeated"], [1, 10, 50], "Win {n} fight{s}"),
    A("combo", "Combo", "Land three hits in a row", SMALL, "combo"),
    A("cane_fu", "Cane fu", "Win a fight with the cane", SMALL, "fight_won", weapon="cane"),
    A("fists", "Bare knuckle", "Win a fight with your fists", SMALL, "fight_won", weapon="fists"),
    A("fight_lost", "It happens", "Lose a fight", SMALL, "fight_lost"),
    *[A(f"rung_{n}", name, f"Beat rung {n} of fight club", SMALL if n < 3 else MEDIUM if n < 6 else BIG, "rung", rung=n)
      for n, name in ((1, "Caleb's down"), (2, "Second rung"), (3, "Halfway up"), (4, "Fourth rung"), (5, "One more"), (6, "Big Marcus's cousin"))],
    # The strip
    A("strip", "The strip", "Get to the strip", SMALL, "strip"),
    *tiers("food", ["My pleasure", "Regular at Chick-fil-A"], [1, 25], "Order {n} thing{s} at Chick-fil-A", [SMALL, MEDIUM]),
    A("carded_mom", "It's for my mom", "Bluff your way past the clerk", SMALL, "carded", how="bluff"),
    A("carded_fake", "Twenty-one, apparently", "Get past the clerk with a fake ID", SMALL, "carded", how="fake"),
    A("pocketed", "Five finger discount", "Pocket a Geek Bar while the clerk's laughing", MEDIUM, "pocketed"),
    A("banned", "Banned", "Get thrown out of the smoke shop", SMALL, "banned"),
    A("banned_5", "Banned for life", "Get thrown out of the smoke shop five times", MEDIUM, "banned", 5),
    A("simon_8", "Simon says jackpot", "Get eight rounds of Simon", MEDIUM, "simon", test=lambda w: w.get("rounds", 0) >= 8),
    A("moles_20", "Whack", "Hit twenty moles in one game", MEDIUM, "moles", test=lambda w: w.get("hits", 0) >= 20),
    A("claw", "The claw", "Win at the claw machine", MEDIUM, "claw", won=True),
    A("fake_id", "Fake ID", "Buy a fake ID off the hustler", SMALL, "fake_id"),
    A("hustled", "Hustled the hustler", "Win the hustler's bet", MEDIUM, "hustle", won=True),
    A("subs", "Subwoofer", "Lean into the car with the subs", SMALL, "subs"),
    A("ride", "Ride home", "Get a ride from the parking lot", SMALL, "ride"),
    *tiers("tire", ["Car alarm", "Symphony"], [1, 10], "Set off {n} car alarm{s}", [SMALL, MEDIUM]),
    A("ollie", "Ollie", "Ollie on the skateboard", SMALL, "skate", ok=True),
    A("ate_it", "Ate it", "Fall off the skateboard", SMALL, "skate", ok=False),
    A("tunnel", "Clean", "Run the car wash tunnel", SMALL, "tunnel"),
    A("soaked", "Soaked", "Walk into the tunnel while it's going", SMALL, "soaked"),
    A("keys", "The keys", "Take the car wash manager's keys", SMALL, "keys"),
    A("defacto", "De Facto", "Get into the De Facto", SMALL, "room", room="defacto"),
    A("vip", "Gold wristband", "Buy a VIP wristband", MEDIUM, "vip"),
    A("couch", "The couch", "Sit on the VIP couch", SMALL, "vip_thing", thing="couch"),
    A("bottles", "Bottle service", "Get bottle service in VIP", MEDIUM, "vip_thing", thing="bottles"),
    A("shout", "Shout out", "Get Big Mark's shout out on the mic", MEDIUM, "vip_thing", thing="shout"),
    A("trent", "Trent's dad", "Get money off Trent", SMALL, "vip_thing", thing="trent"),
    A("dance", "Every kick", "Hit all sixteen kicks on the dance floor", MEDIUM, "dance", test=lambda w: w.get("good", 0) >= w.get("out_of", 99)),
    A("gig", "Open mic", "Play a gig at the De Facto", MEDIUM, "gig"),
    A("gig_clean", "Not one wrong", "Play a gig at the De Facto without a mistake", BIG, "gig", test=lambda w: w.get("got", 0) >= w.get("out_of", 99)),
    # Music
    A("gear", "Gear", "Buy something at Guitar Center", SMALL, "gear"),
    A("gear_7", "Full rig", "Buy every piece of gear", BIG, "gear", 7),
    A("lesson", "Lessons", "Take a lesson", SMALL, "lesson"),
    A("busk", "Busking", "Busk on the strip's corner", SMALL, "busk"),
    *tiers("jam", ["Jam session", "Woodshedding"], [10, 100], "Play {n} phrases back", [SMALL, MEDIUM]),
    A("skill_50", "Getting good", "Get to 50 on an instrument", MEDIUM, check=lambda s: music(s, 50)),
    A("skill_100", "Virtuoso", "Get to 100 on an instrument", BIG, check=lambda s: music(s, 100)),
    # Home
    A("bong", "Family tradition", "Break out the bong with your mom", SMALL, "bong"),
    A("steaks", "Sunday dinner", "Have Sunday dinner", SMALL, "steaks"),
    A("mom_money", "Allowance", "Ask your mom for money", SMALL, "mom_money"),
    A("mom_money_10", "Bank of Mom", "Ask your mom for money ten times", MEDIUM, "mom_money", 10),
    A("dream", "Dreams", "Have a dream", SMALL, "dream"),
    A("day_7", "A week of school", "Get to day 7", SMALL, check=lambda s: days(s, 7)),
    A("day_30", "A month", "Get to day 30", MEDIUM, check=lambda s: days(s, 30)),
    A("day_100", "Senior", "Get to day 100", BIG, check=lambda s: days(s, 100)),
    A("robbed", "Robbed", "Get robbed", SMALL, "robbed", secret=True),
    A("police", "The police", "Have the police come for you", SMALL, "police"),
    A("drove", "Driver's ed", "Drive the car", MEDIUM, "drove"),
    A("cane", "New cane", "Buy a cane from the cane salesman", SMALL, "cane"),
    # Points
    A("points_1000", "Pocket money", "Have a thousand points", SMALL, check=lambda s: total_points(s) >= 1000),
    A("points_10000", "Rich", "Have ten thousand points", MEDIUM, check=lambda s: total_points(s) >= 10000),
    A("points_100000", "Alimony money", "Have a hundred thousand points", BIG, check=lambda s: total_points(s) >= 100000),
]


def every():
    """Every achievement: the sandbox's, the story's missions', and their bonus goals."""
    from . import story

    if not _every:
        _every.extend(ALL)
        for m in story.MISSIONS:
            if m.badge:
                _every.append(A(f"mission_{m.id}", m.badge, f"{m.title}: finish it", MEDIUM if m.act else SMALL))
            for b in m.bonus:
                _every.append(A(b.aid, b.name, f"{m.title}: {b.text}", MEDIUM, secret=b.secret))
        _every.extend(story.ARCS)
        BY_ID.update({a.aid: a for a in _every})
    return _every


_every = []
BY_ID = {}


def get(aid):
    every()
    return BY_ID.get(aid)


# ----------------------------------------------------------------- earning them


def earned(app):
    return list(app.settings.get("achievements", []))


def has(app, aid):
    return aid in app.settings.get("achievements", [])


def earn(scene, aid, quiet=False):
    """You've got it. Says so, with its points. Once, across every save. quiet: the caller says
    it, with others."""
    app = scene.app
    a = get(aid)
    if not a or has(app, aid) or not on(app):
        return False
    app.settings["achievements"] = earned(app) + [aid]
    app.save_settings()
    day, life = getattr(scene, "day", None), getattr(scene, "life", None)
    if day:
        day.score += a.points
    elif life:
        life.points += a.points
    if quiet:
        return True
    chime(app)
    n = len(app.settings["achievements"])
    app.say(f"Achievement: {a.name}. {a.text}. {a.points} points. {n} of {HOW_MANY}.", interrupt=False)
    return True


def chime(app):
    try:
        app.engine.fx("achievement", gain=0.7)
    except Exception:
        pass  # an engine without the sound


def on(app):
    """Whether achievements count here. Tests turn them off (settings "achievements_on" 0)."""
    return bool(app and hasattr(app, "settings") and app.settings.get("achievements_on", 1))


def notice(scene, name, what):
    """Something happened. It might count."""
    app = getattr(scene, "app", None)
    if not on(app):
        return
    tallies = None
    for a in every():
        if not a.event or not a.fits(name, what) or has(app, a.aid):
            continue
        if a.count > 1:
            if tallies is None:
                tallies = dict(app.settings.get("tallies", {}))
            tallies[a.aid] = tallies.get(a.aid, 0) + 1
            if tallies[a.aid] < a.count:
                continue
        earn(scene, a.aid)
    if tallies is not None:
        app.settings["tallies"] = tallies
        app.save_settings()


def update(scene, dt):
    """Now and then, where you stand."""
    app = getattr(scene, "app", None)
    if not on(app):
        return
    t = getattr(scene, "_achievements_look", LOOK_EVERY) - dt
    scene._achievements_look = t
    if t > 0:
        return
    scene._achievements_look = LOOK_EVERY
    got = [a for a in every() if a.check and not has(app, a.aid) and a.check(scene)]
    if len(got) == 1:
        earn(scene, got[0].aid)
    elif got:  # several at once, the first time an old life is looked at: one line for them all
        for a in got:
            earn(scene, a.aid, quiet=True)
        chime(app)
        n = len(app.settings["achievements"])
        app.say(f"{len(got)} achievements: {', '.join(a.name for a in got)}. {sum(a.points for a in got)} points. {n} of {HOW_MANY}.", interrupt=False)


def finished_mission(scene, m, record):
    if m.badge:
        earn(scene, f"mission_{m.id}")
    from . import story

    for arc in story.ARCS:
        if arc.check and arc.check(scene):
            earn(scene, arc.aid)


def progress(app, aid):
    a = get(aid)
    n = app.settings.get("tallies", {}).get(aid, 0)
    return f", {n} of {a.count}" if a and a.count > 1 and not has(app, aid) else ""


# ----------------------------------------------------------------- the list


def menu(app, scene=None):
    """Achievements: what you've got, and what's left (the secret ones not named)."""
    from medbox_engine.menu import Info, Menu, Submenu

    got = earned(app)
    mine = [get(aid) for aid in got if get(aid)]
    left = [a for a in every() if a.aid not in got]

    def listing(title, items):
        return Menu(title, items or [Info("None")])

    items = [
        Info(f"{len(mine)} of {HOW_MANY}. {sum(a.points for a in mine)} points from them."),
        Submenu(f"Got, {len(mine)}", lambda: listing("Got", [Info(f"{a.name}. {a.text}. {a.points} points.") for a in mine]), hint=None),
        Submenu(f"Still to get, {len(left)}", lambda: listing("Still to get", [
            Info("Secret. Keep playing." if a.secret else f"{a.name}. {a.text}{progress(app, a.aid)}. {a.points} points.") for a in left]), hint=None),
    ]
    return Menu("Achievements", items)
