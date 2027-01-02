"""The calendar (the user, 2027-01-01): day 1 is Monday, August 25, 2025, the first day of school.
Jayden's birthday (and his twin sister's) is October 3, Paige's is October 29.

Days go on one after another, weekends too, so a day's date is day 1 plus however many days.
Old saves, whose day 1 was a Saturday, start two days sooner so the weekdays still match.
"""

from datetime import date, timedelta

FIRST = date(2025, 8, 25)  # day 1, a Monday
MONDAY = 2  # life.WEEK.index("Monday"): the usual life.began
BIRTHDAY = (10, 3)  # Jayden's, and his sister's
PAIGE_BIRTHDAY = (10, 29)
BREAK = ((12, 22), (1, 2))  # winter break, from and to


def of(life, day=None):
    """The date of that day of your life (today, by default)."""
    day = life.day if day is None else day
    return FIRST + timedelta(days=day - 1 + getattr(life, "began", MONDAY) - MONDAY)


def spoken(d):
    """ "October 3" """
    return f"{d:%B} {d.day}"


def thanksgiving(year):
    """The fourth Thursday in November."""
    first = date(year, 11, 1)
    return first + timedelta(days=(3 - first.weekday()) % 7 + 21)


def first_day(year):
    """The first day of school that year: the Monday of the week August 25 is in (the user: day 1 is August 25)."""
    d = date(year, 8, 25)
    return d - timedelta(days=d.weekday())


def last_day(year):
    """The last day of school: the Friday before Memorial Day, the last Monday in May."""
    memorial = date(year, 5, 31)
    memorial -= timedelta(days=memorial.weekday())
    return memorial - timedelta(days=3)


def spring_break(year):
    """Its Monday: the Monday on or after March 14."""
    d = date(year, 3, 14)
    return d + timedelta(days=(7 - d.weekday()) % 7)


def prom(year):
    """The last Saturday in April."""
    d = date(year, 4, 30)
    return d - timedelta(days=(d.weekday() - 5) % 7)


def summer(d):
    """Whether it's summer: after the last day of school and before the first day of the next year."""
    return d >= FIRST and last_day(d.year) < d < first_day(d.year)  # old saves start two days before the first


def why_off(life, day=None):
    """Why there's no school on a weekday, or "" if there is."""
    d = of(life, day)
    if d.weekday() >= 5:
        return ""
    if summer(d):
        return "It's summer"
    if spring_break(d.year) <= d <= spring_break(d.year) + timedelta(days=4):
        return "It's spring break"
    if (d.month, d.day) == (7, 4):
        return "It's the Fourth of July"
    t = thanksgiving(d.year)
    if d == t:
        return "It's Thanksgiving"
    if d == t + timedelta(days=1):
        return "It's the day after Thanksgiving"
    if (d.month, d.day) == (1, 1):
        return "It's New Year's Day"
    if (d.month, d.day) >= BREAK[0] or (d.month, d.day) <= BREAK[1]:
        return "It's winter break"
    return ""


def no_school(life, day=None):
    return bool(why_off(life, day))


def is_(life, month_day, day=None):
    d = of(life, day)
    return (d.month, d.day) == month_day


def birthday(life, day=None):
    return is_(life, BIRTHDAY, day)


def paiges_birthday(life, day=None):
    return is_(life, PAIGE_BIRTHDAY, day)


def last_day_before_break(life, day=None):
    """The last school day before winter break: the Friday before it, or whichever weekday is last."""
    today = life.day if day is None else day
    if of(life, today).weekday() >= 5 or no_school(life, today):
        return False
    nxt = next(k for k in range(today + 1, today + 4) if of(life, k).weekday() < 5)  # the next weekday
    return why_off(life, nxt) == "It's winter break"


def season(life, day=None):
    """What's coming up, or today, that everybody talks about: a list of ids, the most important first.
    halloween, thanksgiving, christmas, new_year, valentines, birthday, paige_birthday."""
    d = of(life, day)
    md = (d.month, d.day)
    out = []
    if md == BIRTHDAY:
        out.append("birthday")
    if md == PAIGE_BIRTHDAY:
        out.append("paige_birthday")
    if (10, 24) <= md <= (10, 31):
        out.append("halloween")
    t = thanksgiving(d.year)
    if t - timedelta(days=3) <= d <= t + timedelta(days=1):
        out.append("thanksgiving")
    if (12, 12) <= md <= (12, 26):
        out.append("christmas")
    if md in ((12, 31), (1, 1)):
        out.append("new_year")
    if (2, 9) <= md <= (2, 14):
        out.append("valentines")
    sb = spring_break(d.year)
    if sb - timedelta(days=3) <= d <= sb + timedelta(days=6):
        out.append("spring_break")
    p = prom(d.year)
    if p - timedelta(days=5) <= d <= p:
        out.append("prom")
    ld = last_day(d.year)
    if ld - timedelta(days=4) <= d <= ld:
        out.append("school_out")
    if (7, 1) <= md <= (7, 4):
        out.append("july4")
    fd = first_day(d.year)
    if fd - timedelta(days=6) <= d <= fd + timedelta(days=4) and d != FIRST and d.year > FIRST.year:
        out.append("first_day")
    elif summer(d) and not out:
        out.append("summer")
    return out


def the_day(life, hid, day=None):
    """Whether today is the day itself, not only the days leading up to it."""
    d = of(life, day)
    md = (d.month, d.day)
    return {
        "halloween": md == (10, 31),
        "thanksgiving": d == thanksgiving(d.year),
        "christmas": md == (12, 25),
        "new_year": md == (12, 31),
        "valentines": md == (2, 14),
        "spring_break": d == spring_break(d.year),
        "prom": d == prom(d.year),
        "school_out": d == last_day(d.year),
        "july4": md == (7, 4),
        "first_day": d == first_day(d.year),
        "birthday": md == BIRTHDAY,
        "paige_birthday": md == PAIGE_BIRTHDAY,
    }.get(hid, False)


def once(life, key):
    """Whether it's the first time this year for that thing, and marks it done (life.moments)."""
    tag = f"{key}:{of(life).year}"
    done = life.moments.setdefault("done", [])
    if tag in done:
        return False
    done.append(tag)
    return True


def done_this_year(life, key):
    return f"{key}:{of(life).year}" in life.moments.get("done", [])
