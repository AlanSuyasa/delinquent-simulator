"""DECtalk singing on the PA: [:phoneme on], then [dah<300,20>]: a phoneme, how long in
milliseconds, and which note (1 to 37). The user, 2026-12-27: points "if I successfully pull off a
DECtalk song without command error in phoneme". This checks it the way DECtalk reads it, and says
where it went wrong; DECtalk itself, from the user's NVDA add-on, sings it.
"""

import re

# DECtalk's ARPAbet. Two letters are tried before one.
VOWELS = "aa ae ah ao aw ax ay eh er ey ih ix iy ow oy rr uh uw yu ar ir or ur".split()
CONSONANTS = "b ch d dh dx el em en f g hx jh k l lx m n nx p q r rx s sh t th tx v w yx z zh".split()
PHONEMES = set(VOWELS + CONSONANTS)
STRESS = "'`\""
VOICES = "np nh nf nd nb nk nu nr nw nv nx".split()  # Paul, Harry, Frank, Dennis, Betty, Kit, Ursula, Rita, Wendy, Val
COMMANDS = {"phoneme", "phone", "rate", "ra", "volume", "vo", "dv", "tone", "comma", "cp", "period", "pp", "punct", "pu", "mode", "say", "sync", "index", "dial", "pause", "name", "n", "skip", "dic", "log", "error", "arpabet", *VOICES}
LONGEST = 5000  # milliseconds a note can be
NOTES = (1, 37)  # DECtalk's notes: C2 to C5
SONG = 4  # notes it takes to be a song
POINTS, EACH, MOST = 50, 25, 600  # a clean song: to start, for each note, and the most it's worth


class Checked:
    def __init__(self):
        self.markup = False  # whether there's anything for DECtalk in it at all
        self.notes = 0  # phonemes with a note
        self.errors = []  # what went wrong, and where

    @property
    def song(self):
        return self.markup and not self.errors and self.notes >= SONG

    def points(self):
        return min(MOST, POINTS + EACH * self.notes) if self.song else 0


def markup(text):
    """Whether this is meant for DECtalk."""
    return "[" in text or "]" in text


def check(text):
    found = Checked()
    found.markup = markup(text)
    phonemes = False
    i = 0
    while i < len(text):
        c = text[i]
        if c == "]":
            found.errors.append(f"a closing bracket with no opening one, at {snippet(text, i)}")
            i += 1
            continue
        if c != "[":
            i += 1
            continue
        end = text.find("]", i + 1)
        inner_open = text.find("[", i + 1)
        if end < 0 or (0 <= inner_open < end):
            found.errors.append(f"no closing bracket after {snippet(text, i)}")
            i = end + 1 if end >= 0 else len(text)
            if end < 0:
                break
            continue
        body = text[i + 1 : end]
        if body.startswith(":"):
            on = command(body[1:], found, snippet(text, i))
            if on is not None:
                phonemes = on
        elif not phonemes:
            found.errors.append(f"phonemes in brackets, but no [:phoneme on] before them, at {snippet(text, i)}")
        else:
            sing(body, found)
        i = end + 1
    return found


def snippet(text, i):
    return text[i : i + 14].strip()


def command(body, found, where):
    """A [:command]. Returns whether it turns phonemes on or off, or None."""
    parts = body.strip().split(None, 1)
    if not parts:
        found.errors.append(f"an empty command, at {where}")
        return None
    name, args = parts[0].lower(), (parts[1].strip().lower() if len(parts) > 1 else "")
    if name not in COMMANDS:
        found.errors.append(f"no command called {name}, at {where}")
        return None
    if name in ("phoneme", "phone"):
        words = args.split()
        if "on" in words:
            return True
        if "off" in words:
            return False
        found.errors.append(f"phoneme needs on or off, at {where}")
        return None
    if name in ("rate", "ra"):
        if not args.isdigit() or not 75 <= int(args) <= 600:
            found.errors.append(f"rate takes a number from 75 to 600, at {where}")
    elif name == "tone":
        if not re.fullmatch(r"\d+\s*,\s*\d+", args):
            found.errors.append(f"tone takes a frequency and a length, like [:tone 440,500], at {where}")
    return None


def sing(body, found):
    """[dah<300,20> _<100>]: phonemes, each with a length and maybe a note."""
    for word in body.split():
        k = 0
        while k < len(word):
            if word[k] in ",.?!":  # a pause, as in words
                k += 1
                continue
            start = k
            while k < len(word) and word[k] in STRESS:
                k += 1
            if k < len(word) and word[k] == "_":
                k += 1
            elif word[k : k + 2].lower() in PHONEMES:
                k += 2
            elif word[k : k + 1].lower() in PHONEMES:
                k += 1
            else:
                bad = word[k : k + 2] if k < len(word) else word[start:]
                found.errors.append(f"{bad} isn't a DECtalk phoneme, in {word}")
                break
            if k < len(word) and word[k] == "<":
                close = word.find(">", k)
                if close < 0:
                    found.errors.append(f"no closing angle bracket, in {word}")
                    break
                timing = word[k + 1 : close].split(",")
                k = close + 1
                if not all(t.strip().isdigit() for t in timing) or len(timing) > 2:
                    found.errors.append(f"<{','.join(timing)}> should be a length, or a length and a note, in {word}")
                    break
                if not 1 <= int(timing[0]) <= LONGEST:
                    found.errors.append(f"{timing[0]} milliseconds is too long, in {word}")
                    break
                if len(timing) == 2:
                    if not NOTES[0] <= int(timing[1]) <= NOTES[1]:
                        found.errors.append(f"note {timing[1]} isn't one of DECtalk's, 1 to 37, in {word}")
                        break
                    found.notes += 1
            elif k < len(word) and word[k] == ">":
                found.errors.append(f"an angle bracket with no opening one, in {word}")
                break
