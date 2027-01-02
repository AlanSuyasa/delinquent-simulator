"""What makes one school day not like the last, and the morning news about the day before.

Ideas from Puerto Bravo by hxebolax (a city that's different every day, and news about what you
did), written fresh for this game: none of its code, sounds or words are in here.
"""

import random

# Today's thing: what the principal says about it on the morning news. "" is a normal day.
EVENTS = {
    "sub": [
        "Third period math has a substitute today. He does not take attendance. Do not tell him that.",
        "Your math teacher is out today. There is a substitute. He has been told nothing. Be kind to him.",
    ],
    "half_day": [
        "Today is a half day. School lets out after lunch. Try to get all of your crimes done by noon.",
        "Reminder. Half day. After lunch, go home. Do not stay here. I am begging you.",
    ],
    "conference": [
        "I will be at a conference this morning, until lunch. The cameras are watching you. We do not have cameras.",
        "I am out at a conference until lunch. The building is on the honor system. I am already worried.",
    ],
    "fire_drill": [
        "There will be a fire drill today. Walk to the front doors. Do not run. Do not vape in the smoke. There is no smoke.",
        "Fire drill today, at lunch. When the alarm goes, walk out the front. I will be counting heads, and I can count.",
    ],
    "pep_rally": [
        "Pep rally in the gym at lunch. Attendance is mandatory. I will be there. I will be dancing.",
        "There is a pep rally at lunch, in the gym. Wear school colors. Our colors are brown and a different brown.",
    ],
}
NORMAL = 3  # in the draw, how many normal days to each kind of day

# What you did, and what he says about it in the morning, about "a student".
DEEDS = {
    "tuba": ["A student vaped through the band's tuba yesterday. It now plays a B flat that smells like mango. Band is cancelled until it doesn't.",
             "Somebody hotboxed the tuba. The tuba is from nineteen seventy one. It has been through enough."],
    "drum": ["The bass drum was hit yesterday, many times, by somebody who is not in band. Several teachers felt it in their teeth.",
             "Whoever keeps finding the bass drum. Stop finding the bass drum."],
    "conducted": ["The band was conducted yesterday by a student with a cane. They sounded better than they ever have. This is not a compliment to the band.",
                  "Yesterday the band followed a cane instead of Dr. McMillan. Dr. McMillan would like a word, and a hug."],
    "flutes_caught": ["The flute section caught a student yesterday and signed his cane. Flutes, that is not what we mean by a sectional.",
                      "A reminder to the flutes. We do not chase the piano player. We do not sign the piano player."],
    "flutes_escaped": ["A student outran the entire flute section yesterday. The flutes are fine. They are breathing into bags.",
                       "The flute section lost somebody yesterday, and would like him back. He is not theirs."],
    "fights": ["There was a fight in the hallway yesterday. One person had a cane. The other person had regrets.",
               "We had a fight yesterday. Fighting is not allowed. Losing to a cane is also not allowed. I'm told it happened."],
    "late": ["Several students were late yesterday. One of them was very late. You know who you are. I know who you are.",
             "Being late is a choice. Yesterday somebody made it more than once."],
    "pa": ["Somebody got on the PA yesterday. It was not me. I want everybody to know that was not me.",
           "The PA is for announcements. What happened on it yesterday was not an announcement. It was a crime."],
    "pa_him": ["Some of you heard me on the PA yesterday. That was not me. I do not sound like that. I do not talk like that.",
               "I did not say any of what I said on the PA yesterday. Coach, I do not think that about your shorts."],
    "barricade": ["Yesterday a student barricaded himself in my office with my own vending machine. The machine is fine. I am not.",
                  "My vending machine was found in front of my office door yesterday. It does not have wheels. I have questions."],
    "skipped": ["Somebody skipped class yesterday. The class did not notice. I noticed.",
                "A student did not go to class yesterday. If you see a student not in class, that is him."],
    "caught": ["I caught a student yesterday with a vape. I want to be clear. I can smell mango from the office.",
               "Yesterday I found a vape on a student. I am still finding them. I will always be finding them."],
    "confiscated": ["The lost and found now has a vape in it. Nobody will be claiming it. I know, because it's in my desk.",
                    "I confiscated a vape yesterday. It's in my drawer. It keeps lighting up. It's very lonely."],
    "delivered": ["Somebody is delivering packages in this building. We are not a post office.",
                  "Packages are being moved around this school by a student. If you are expecting a package, you are part of it."],
    "cloud": ["Yesterday a cloud came out of the hallway so big the nurse called the weather service.",
              "Somebody in this building has enormous lungs. I would like to see them used for the choir."],
    "hoops": ["A student made shot after shot in the gym yesterday without looking. Coach has asked me to announce that he is crying.",
              "Coach would like whoever was shooting hoops yesterday to try out. Coach would also like to know how."],
    "badminton": ["I was not playing badminton yesterday. I was inspecting the net. The score was nineteen to four.",
                  "There is a rumor I play badminton in the gym during class. I do not. I won, though."],
    "bleachers": ["Nobody goes behind the bleachers. Nothing is behind the bleachers. Stop asking about the goose.",
                  "Somebody went behind the bleachers yesterday and came out. I would like to know how."],
    "threw_up": ["Somebody threw up on my shoes yesterday. They were my good shoes. I have other shoes. These are worse.",
                 "To the student who threw up on me. I am not angry. I am never wearing those shoes again."],
    "clique": ["There is a club in this building that is not about braille. I don't know which one. I have a guess.",
               "Braille club is doing very well this year. Too well. Nobody has learned any braille."],
}
MOST = 3  # deeds read out in one morning


def today(life):
    """Today's thing, the same every time you start the same day. The first day is ordinary."""
    if not life or life.day <= 1 or life.weekend:
        return ""
    rng = random.Random(life.day * 1013 + 7)
    kinds = list(EVENTS)
    pick = rng.randrange(len(kinds) + NORMAL)
    return kinds[pick] if pick < len(kinds) else ""


def deeds(school, gone_before=()):
    """What the morning will say you did today, most talked about first."""
    day, flutes = school.day, school.flutes
    office = getattr(school, "pa", None)  # the principal's
    did = [
        ("threw_up", getattr(school, "puked", False)),
        ("barricade", getattr(office, "sieged", False)),
        ("pa_him", getattr(office, "as_him", False)),
        ("pa", getattr(office, "said", 0) > 0),
        ("tuba", school.fogged),
        ("flutes_caught", getattr(flutes, "got", 0) > 0),
        ("flutes_escaped", flutes.away > 0),
        ("badminton", school.badminton),
        ("bleachers", school.saw or school.told_on),
        ("conducted", bool(school.band_styles)),
        ("hoops", school.best_shots >= 3),
        ("cloud", school.seen_by >= 3 or day.longest >= 10.0),
        ("fights", day.fights > 0),
        ("caught", day.caught_today > 0),
        ("confiscated", bool(set(day.gone) - set(gone_before))),
        ("drum", school.drummed > 0),
        ("delivered", day.delivered > 0),
        ("clique", day.jobs > 0),
        ("skipped", day.skipped > 0),
        ("late", day.late > 0),
    ]
    return [name for name, yes in did if yes]


def news(life, event, rng=random):
    """What the principal reads out this morning, line by line: yesterday first, then today."""
    lines = []
    said = [d for d in (life.news or []) if d in DEEDS][:MOST]
    if said:
        when = "on Friday" if life.weekday == "Monday" else "yesterday"
        lines.append(f"Some news from {when}." if len(said) > 1 else f"One thing from {when}.")
        lines += [rng.choice(DEEDS[d]) for d in said]
    from . import moments

    lines += moments.news(life, rng)  # birthdays and holidays
    if event:
        lines.append(rng.choice(EVENTS[event]))
    return lines
