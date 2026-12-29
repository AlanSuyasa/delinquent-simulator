"""Tracking, as the car wash simulator does it (the user, 2026-12-29: "get rid of the pinging friend and
add the tracking system from car wash simulator. T track something, W tells you where it is. J tracks a
person. Both of those menus have stop tracking").

T: a menu of things you can track here (every door and spot, in every room you can walk to from here).
J: a menu of people about (Devin, the classmates, Paige, Alena, the principal, whoever's in the room).
W: where whatever you're tracking is from you, with a ping from it when it's in the same room.
You track one thing at a time; picking something new stops the last. Both menus end with Stop tracking.

A scene gives `track_things()` and `track_people()`, each [(key, name)], and `track_where(kind, key)`,
(room, x, height) or None. Scene has defaults for one room; School knows its whole building.
"""

from medbox_engine.menu import Action, Info, Menu

from . import world
from .play import metres

UP = 1.0  # how much higher counts as upstairs
HELP = "T tracks something, J tracks a person, and W says where they are from you. Both menus end with Stop tracking"


def tracking(app):
    return getattr(app, "tracked", None)  # (kind, key, name)


def menu(scene, kind):
    """T (kind "thing") or J ("person")."""
    app = scene.app
    found = scene.track_things() if kind == "thing" else scene.track_people()

    def pick(key, name):
        def fn(app):
            app.tracked = (kind, key, name)
            app.pop(sound=False)
            app.say(f"Tracking {name}. W says where {'they are' if kind == 'person' else 'it is'}.")
            where(scene, ping_only=True)

        return fn

    def stop(app):
        app.tracked = None
        app.pop(sound=False)
        app.say("Stopped tracking.")

    items = [Action(f"{name[0].upper()}{name[1:]}. {said(scene, kind, key, short=True)}", pick(key, name), sound=None) for key, name in found]
    if not items:
        items = [Info("Nobody to track here." if kind == "person" else "Nothing to track here.")]
    title = "Track a person" if kind == "person" else "Track something"
    now = tracking(app)
    return Menu(title, [*items, Action("Stop tracking", stop, sound=None)], intro=f"Tracking {now[2]}." if now else None)


def said(scene, kind, key, short=False):
    """Where it is from you, in words."""
    at = scene.track_where(kind, key)
    if not at:
        return "Not around."
    room, x, height = at
    if room == scene.room:
        off = x - scene.x
        side = "right here" if abs(off) <= world.AT else f"{metres(abs(off))} {'right' if off > 0 else 'left'}"
        floor = ", upstairs" if height > scene.height + UP else ", downstairs" if height < scene.height - UP else ""
        return f"{side[0].upper()}{side[1:]}{floor}."
    door = scene.door_to(room)
    name = scene.room_name(room)
    if door is None:
        return f"In {name}."
    if short:
        return f"In {name}."
    off = door.x - scene.x
    side = "right here" if abs(off) <= world.AT else f"{metres(abs(off))} {'right' if off > 0 else 'left'}"
    floor = ", upstairs" if door.height > scene.height + UP else ", downstairs" if door.height < scene.height - UP else ""
    return f"In {name}. The way there is {side}{floor}."


def where(scene, ping_only=False):
    """W."""
    app = scene.app
    now = tracking(app)
    if not now:
        if not ping_only:
            app.say("You're not tracking anything. T tracks a thing, J a person.")
        return
    kind, key, name = now
    at = scene.track_where(kind, key)
    if at and at[0] == scene.room and getattr(app, "ping", None):
        pitch = 1.5 if at[2] > scene.height + UP else 0.7 if at[2] < scene.height - UP else 1.0
        sounds = scene.__dict__.setdefault("track_pings", {})
        if pitch not in sounds:
            sounds[pitch] = app.ping(pitch)
        place = scene.heard(at[1], at[2], 0.5)
        scene.engine.play_made(sounds[pitch], **place)  # one ping from it
    if not ping_only:
        app.say(f"{name[0].upper()}{name[1:]}. {said(scene, kind, key)}")
