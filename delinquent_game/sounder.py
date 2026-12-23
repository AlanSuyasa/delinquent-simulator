"""The morning news sounder. You build two bars of music on your computer, hide things in it, and
the whole school hears it over the speakers in the morning.
"""

from medbox_engine.menu import Action, Choice, Number, Submenu, TextEntry, Toggle

from .scene import Live

TUNES = [
    ("Going down", [7, 6, 4, 2, 5, 4, 2, 0]),
    ("Alarm", [7, 4, 7, 4, 8, 4, 8, 4]),
    ("Serious news", [0, 0, 0, 2, 4, 4, 3, 2]),
    ("Stairs", [0, 2, 4, 7, 9, 7, 4, 2]),
    ("Barely awake", [4, -1, -1, 3, -1, -1, 0, -1]),
]
TOP = 11  # the highest note
SHOUTER = 4  # the engine's kid who says what you type: you
NAMES = ["A", "B", "C", "D", "E", "F", "G"]


def new_song():
    return dict(beat=2, bass=1, lead=0, notes=list(TUNES[0][1]), bpm=100, ending=1, cough=False, shout="")


def fits(song):
    """Whether a song from a save file is one we can play."""
    fresh = new_song()
    return isinstance(song, dict) and all(type(song.get(k)) is type(v) or (k == "bpm" and isinstance(song.get(k), float)) for k, v in fresh.items())


def note_name(n):
    if n < 0:
        return "rest"
    return f"{NAMES[n % 7]}{', high' if n >= 7 else ''}"


def worth(song, last, speakers=False, focus=1.0):
    """(points, why) for this going out to the whole school."""
    points, why = 50, []
    fresh = sum(song[k] != last.get(k) for k in ("beat", "bass", "lead", "notes", "ending")) if last else 5
    points += 15 * fresh
    if fresh <= 1:
        why.append("It's the same one as last time.")
    if song["shout"]:
        points += 40
        why.append("The whole school heard your shoutout.")
    if song["cough"]:
        if last and last.get("cough"):
            why.append("They were listening for the cough this time.")
        else:
            points += 100
            why.append("Nobody can work out who coughed.")
    return round(points * (1.5 if speakers else 1.0) * focus), " ".join(why)


def render(app, song, pa, seed):
    return app.sounder(song["beat"], song["bass"], song["lead"], list(song["notes"]), float(song["bpm"]), song["ending"], song["cough"], pa, seed)


def perform(scene, song, x, height, loud, pa=False):
    """Play it, with whatever you said over it."""
    sound = scene.reader.ahead(render, scene.app, song, pa, scene.rng.randrange(1 << 32))
    scene.voices.append((sound, scene.room, x, height, loud))
    if song["shout"] and scene.app.classmate:
        said = scene.voice(song["shout"], SHOUTER, speed=58)
        bars = 8 * 60.0 / song["bpm"]
        room = scene.room

        def shout():
            if scene.room == room:
                scene.voices.append((said, room, x, height, loud))

        scene.soon(0.45 * bars, shout)


class LiveEntry(TextEntry):
    """Typing, while the world carries on."""

    def __init__(self, scene, *args, **kw):
        super().__init__(*args, **kw)
        self.scene = scene

    def update(self, app, dt):
        self.scene.world(dt)


class Tune:
    """Eight notes. Left and Right go along them, Up and Down change one."""

    def __init__(self, scene, song):
        self.scene, self.song = scene, song
        self.at = 0

    def enter(self, app):
        self.app = app
        app.say(f"Your tune, eight notes. Left and Right move, Up and Down change the note, Delete makes a rest, Space plays it, Enter is done. 1, {note_name(self.song['notes'][0])}.")

    def resume(self, app):
        pass

    def key_up(self, app, key):
        pass

    def update(self, app, dt):
        self.scene.world(dt)

    def hear(self, notes):
        s = self.scene
        song = dict(self.song, notes=notes, beat=0, bass=0, ending=0, cough=False, shout="")
        s.voices.append((s.reader.ahead(render, self.app, song, False, 1), s.room, s.x, s.height, 0.6))

    def key(self, app, key):
        n, notes = key.name, self.song["notes"]
        if n in ("left", "right"):
            to = self.at + (1 if n == "right" else -1)
            if not 0 <= to < len(notes):
                app.ui("edge")
            self.at = max(0, min(len(notes) - 1, to))
        elif n in ("up", "down"):
            notes[self.at] = max(-1, min(TOP, notes[self.at] + (1 if n == "up" else -1)))
        elif n in ("delete", "backspace"):
            notes[self.at] = -1
        elif n == "space":
            self.hear(list(notes))
            return
        elif n in ("return", "enter", "escape"):
            app.pop()
            return
        else:
            return
        app.say(f"{self.at + 1}, {note_name(notes[self.at])}.")
        if notes[self.at] >= 0:
            self.hear([notes[self.at]])


def studio(house):
    """The menu on your computer."""
    app, life = house.app, house.life
    song = house.song
    beats, basses, leads, endings = app.sounder_parts()

    def pick(label, key, names):
        return Choice(label, lambda: song[key], lambda i: song.__setitem__(key, int(i)), names)

    def shoutout():
        def done(app, text):
            song["shout"] = text[:80]
            return f"Over the music: {text[:80]}" if text else "Nothing over the music."

        return LiveEntry(house, "Type what you want to say to the whole school.", done, text=song["shout"], allow_empty=True)

    def tunes():
        def use(notes):
            def fn(app):
                song["notes"] = list(notes)
                app.pop(sound=False)

            return fn

        items = [Action(name, use(notes), sound=None) for name, notes in TUNES]
        return Live(house, "Tune", [Action("Write your own, note by note", lambda app: app.push(Tune(house, song)), sound=None), *items])

    def play(app):
        perform(house, song, house.x, house.height, 0.7)

    def send(app):
        life.song = dict(song, notes=list(song["notes"]), focus=app.focus())
        life.save()
        house.news = "Sent. It goes out on {} morning news.".format("tomorrow's" if house.life.school_tomorrow else "Monday's") + (" You were very focused." if app.focus() > 1 else "")
        app.pop()

    return Live(
        house,
        "The news sounder",
        [
            Action("Play it", play, sound=None),
            pick("Beat", "beat", beats),
            pick("Bass", "bass", basses),
            pick("Instrument", "lead", leads),
            Submenu("Tune", tunes, hint=None),
            Number("Speed", lambda: song["bpm"], lambda v: song.__setitem__("bpm", int(v)), 70, 160, 5, 20, "beats a minute"),
            pick("Ending", "ending", endings),
            Toggle("Hide a cough in it", lambda: song["cough"], lambda on: song.__setitem__("cough", bool(on))),
            Action("Say something over it", lambda app: app.push(shoutout()), sound=None),
            Action("Send it to the school", send, sound=None),
        ],
    )
