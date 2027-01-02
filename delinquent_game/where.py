"""Where you are, for what people say back (the user, 2027-01-01: "QSLs should be context dependent").

A QSL that only makes sense at school (the hallway, a locker, the bell) isn't said anywhere else.
"""

SCHOOL_ONLY = ("hallway", "locker", "the bell", "this period", "next period")


def of(scene):
    """"lunch", "class", "school", "vip", "club", "arcade", "strip", "train", "home", "out", or None."""
    if scene is None:
        return None
    if getattr(scene, "lesson", None) is not None or hasattr(scene, "buzzed"):
        return "class"
    room = getattr(scene, "room", None)
    if type(scene).__name__ == "School":
        day = getattr(scene, "day", None)
        return "lunch" if day is not None and getattr(day.period, "lunch", False) and room == "cafeteria" else "school"
    if room == "defacto":
        return "vip" if in_vip(scene) else "club"
    if room == "vip":
        return "vip"
    if room == "arcade":
        return "arcade"
    if room in ("train", "trainbath", "station"):
        return "train"
    if type(scene).__name__ == "House":
        return "home"
    if type(scene).__name__ == "Strip":
        return "strip"
    return "out"


def in_vip(scene):
    return getattr(scene, "room", None) == "vip"


def at_school(scene):
    return of(scene) in ("lunch", "class", "school")


def fits(lines, scene):
    """The lines that make sense where you are: all of them at school, else the ones that don't
    need the school around them (all of them again if that's none)."""
    if scene is None or at_school(scene):
        return lines
    kept = [line for line in lines if not (isinstance(line, str) and any(w in line.lower() for w in SCHOOL_ONLY))]
    return kept or lines
