"""The King James Bible, and picking passages from it at random.

text/bible.txt has a verse a line: the reference, a tab, and the words.
"""

import random
import re
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "text" / "bible.txt"
MOST_VERSES = 5
ENOUGH_WORDS = 70  # a passage stops growing once it has this many

_verses = None


def verses():
    """Every verse: (reference, words)."""
    global _verses
    if _verses is None:
        lines = FILE.read_text(encoding="utf-8").splitlines()
        _verses = [tuple(line.split("\t", 1)) for line in lines if "\t" in line]
    return _verses


def speakable(text):
    """Words printed in capitals, like LORD, as ordinary words, so they aren't spelled out."""
    return re.sub(r"\b[A-Z]{2,}\b", lambda m: m[0].capitalize(), text)


def book(reference):
    return reference.rsplit(" ", 1)[0]


def passage(rng=random):
    """A few verses in a row from anywhere in the Bible: [(reference, words)]."""
    all_verses = verses()
    i = rng.randrange(len(all_verses))
    out, words = [], 0
    for reference, text in all_verses[i : i + MOST_VERSES]:
        if out and (book(reference) != book(out[0][0]) or words >= ENOUGH_WORDS):
            break
        out.append((reference, speakable(text)))
        words += len(text.split())
    return out


def fires(count, rng=random):
    """How worked up he is over a passage: (from, to) for each verse, each starting where
    the last left off, and always ending at a shout."""
    start = rng.uniform(0.05, 0.25)
    curve = rng.uniform(0.8, 1.7)
    steps = [start + (1.0 - start) * (k / count) ** curve for k in range(count + 1)]
    return list(zip(steps, steps[1:]))
