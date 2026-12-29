"""Cerence voices in the game, outside NVDA (the user, 2026-12-26).

It's the user's own copy of their NVDA add-on (CerenceTTS): copied into third_party/cerence on
this computer (the user, 2026-12-26), else loaded from %APPDATA%/nvda/addons, the way the video
maker does it. It's never in the repository or the release zips: it isn't ours to give away.
Without it, everybody keeps their ReLoq C voice.

Only English voices (CerenceTTS-voice-EN?-<name>-<variant>), and never embedded-high (the user).
Pitch 34, NVDA's percent (the user). Voices added with the add-on's own Voice Manager in NVDA
(Tools, Cerence TTS Voice Manager) are found too; CAST says who speaks with which.
"""

import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from ctypes import POINTER, c_byte, c_size_t, c_void_p, cast, sizeof, string_at

PITCH = 34  # the user's
RATE = 18  # NVDA percent: Cerence goes 50 to 400, so 18 is about 113, a little quicker than normal
VARIANTS = ("embedded-compact", "embedded-pro")
# Kid voices (classmates' KIDS) that speak with Cerence when it's here: (voice, variant), or
# (voice, variant, pitch, rate) for somebody who isn't at the game's own.
CAST = {
    16: ("Samantha", "embedded-compact"),  # Paige
    17: ("Tessa", "embedded-compact"),  # Alena (the user, 2026-12-28: so Kiara can have Samantha pro)
    19: ("Daniel", "embedded-pro"),  # Henley, the snitch (the user, 2026-12-28: "you can download Daniel Pro")
    20: ("Samantha", "embedded-pro", 37, 38),  # Kiara, as in the anime
    30: ("Tom", "embedded-pro"),  # the tuba in braille club (the user, 2026-12-28: "you can download Tom embedded pro")
}
TUBA, TUBA_WITHOUT = 30, 2  # his kid number, and the ReLoq C voice he had before, without Cerence
CAST_ONLY = {"Tessa", "Daniel"}  # voices a part has: no stranger sounds like Alena or Henley
STRANGER = 100  # kid numbers from here on are strangers: kids you don't know, each with an English compact voice
WHISPER = 60  # a breath this much or more is a whisper: quieter, since Cerence can't whisper
UNKNOWN = (3, 4, 5, 6, 7)  # classmates.ANYBODY: the ReLoq C kids a stranger turns back into
TALKING = 78  # scene.TALKING: a kid's speed at RATE

# The game's own copy first (third_party/cerence, kept out of Git and the release: the user's
# copy, not ours to give away), else the user's NVDA add-on itself.
COPY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "third_party", "cerence")
NVDA = os.path.join(os.environ.get("APPDATA", ""), "nvda", "addons")
if os.path.isdir(os.path.join(COPY, "driver")):
    ADDONS, DRIVER = COPY, os.path.join(COPY, "driver")
else:
    ADDONS, DRIVER = NVDA, os.path.join(NVDA, "CerenceTTS", "synthDrivers", "CerenceTTS")
# Voices from the game's downloader (downloads.py): the game's own copy when it runs from source,
# else beside your save.
if getattr(sys, "frozen", False):
    DOWNLOADS = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "Delinquent", "cerence")
else:
    DOWNLOADS = COPY
if not os.path.isdir(DRIVER) and os.path.isdir(os.path.join(DOWNLOADS, "driver")):
    DRIVER = os.path.join(DOWNLOADS, "driver")
FOLDER = re.compile(r"CerenceTTS-voice-(EN[A-Z])-(.+)-(embedded-compact|embedded-pro)$")


def installed():
    """{voice name: {variant: folder}} of the English voices in the add-on, high left out."""
    found = {}
    for where in dict.fromkeys((ADDONS, DOWNLOADS)):
        try:
            names = os.listdir(where)
        except OSError:
            continue
        for name in names:
            m = FOLDER.match(name)
            if m:
                found.setdefault(m.group(2), {}).setdefault(m.group(3), os.path.join(where, name))
    return found


def engine_here():
    """Whether Cerence itself is here, to speak the voices with."""
    return os.path.isfile(os.path.join(DRIVER, "ttsapi", "__init__.py"))


def refresh():
    """After a download: the new voices are found, and talk once the engine starts again."""
    if ENGINE.ready is None:
        ENGINE.voices = installed()


class Cerence:
    """One engine, on one thread of its own: Cerence isn't shared between threads."""

    def __init__(self):
        self.thread = ThreadPoolExecutor(1, thread_name_prefix="cerence")
        self.lock = threading.Lock()
        self.voices = installed()
        self.open = {}  # voice -> instance
        self.ready = None

    def start(self):
        if self.ready is None:
            self.ready = self._start()
        return self.ready

    def _start(self):
        if not self.voices or not os.path.isdir(DRIVER):
            return False
        before = sys.dont_write_bytecode
        sys.dont_write_bytecode = True  # leave nothing in the user's add-on folder
        sys.path.insert(0, DRIVER)
        try:
            import ttsapi
            from ttsapi import veTypes as ve
        except Exception:
            return False
        finally:
            sys.path.remove(DRIVER)
            sys.dont_write_bytecode = before
        self.api, self.ve = ttsapi, ve
        try:
            ttsapi.initialize([p for paths in self.voices.values() for p in paths.values()])
        except Exception:
            return False
        self.pcm = []
        self.buf = (c_byte * 8192)()
        self.marks = (ve.VE_MARKINFO * 100)()
        self.callback = ve.VE_CBOUTNOTIFY(self._notify)
        return True

    def _notify(self, instance, user, message):
        ve = self.ve
        data = cast(message.contents.pParam, POINTER(ve.VE_OUTDATA))
        kind = message.contents.eMessage
        if kind == ve.VE_MSG_OUTBUFREQ:
            data.contents.pOutPcmBuf = cast(self.buf, c_void_p)
            data.contents.cntPcmBufLen = c_size_t(8192)
            data.contents.pMrkList = cast(self.marks, POINTER(ve.VE_MARKINFO))
            data.contents.cntMrkListLen = c_size_t(100 * sizeof(ve.VE_MARKINFO))
        elif kind == ve.VE_MSG_OUTBUFDONE and data.contents.cntPcmBufLen > 0:
            self.pcm.append(string_at(data.contents.pOutPcmBuf, data.contents.cntPcmBufLen))
        return ve.NUAN_OK

    def _say(self, text, voice, variant, pitch, rate):
        if not self.start() or voice not in self.voices:
            return None
        ve = self.ve
        if voice not in self.open:
            self.open[voice], _ = self.api.open(voice, self.callback)
        if variant not in self.voices[voice]:
            variant = next(iter(self.voices[voice]))

        def percent(value, low, high):
            return round(float(value) / 100 * (high - low) + low)

        self.api.setParamList(
            self.open[voice],
            (ve.VE_PARAM_VOICE_OPERATING_POINT, variant),
            (ve.VE_PARAM_PITCH, percent(pitch, ve.PITCH_MIN, ve.PITCH_MAX)),
            (ve.VE_PARAM_SPEECHRATE, percent(rate, ve.RATE_MIN, ve.RATE_MAX)),
        )
        self.pcm = []
        self.api.processText2Speech(self.open[voice], text)
        return b"".join(self.pcm)

    def say(self, text, voice="Samantha", variant="embedded-compact", pitch=PITCH, rate=RATE):
        """16-bit mono samples at 22050 Hz, or None. Any thread may ask; it waits its turn."""
        with self.lock:
            return self.thread.submit(self._say, text, voice, variant, pitch, rate).result()


ENGINE = Cerence()


# The men among the English voices (from the Voice Manager's list): the boys you don't know.
MEN = {"Daniel", "Evan", "Lee", "Malcolm", "Nathan", "Oliver", "Rishi", "Tom"}


def strangers():
    """{kid number: (voice, "embedded-compact")}: every English compact voice here but Samantha
    (she's Paige), each one a kid you don't know (the user, 2026-12-26: "for random characters")."""
    names = sorted(n for n, variants in ENGINE.voices.items() if "embedded-compact" in variants and n != "Samantha" and n not in CAST_ONLY)
    return {STRANGER + k: (n, "embedded-compact") for k, n in enumerate(names)}


def tuba(app):
    """The tuba's kid number: Tom when he can talk, else the old voice."""
    make = getattr(app, "classmate", None)
    on = hasattr(make, "strangers") and app.setting("cerence") and "Tom" in ENGINE.voices
    return TUBA if on else TUBA_WITHOUT


def available():
    return any(v[0] in ENGINE.voices for v in CAST.values()) and os.path.isdir(DRIVER)


def classmate(fallback, from_pcm, app):
    """app.classmate, but the kids in CAST speak with Cerence while the setting is on."""

    others = strangers()

    def make(text, who, breath, speed, seed, excited=0):
        cast_as = CAST.get(who) or others.get(who)
        if cast_as and app.setting("cerence") and cast_as[0] in ENGINE.voices and cast_as[1] in ENGINE.voices[cast_as[0]]:
            voice, variant, pitch, normal = (*cast_as, PITCH, RATE)[:4]
            rate = max(5, min(60, normal + (speed - TALKING) * 0.15 + 5 * min(1, excited)))
            try:
                pcm = ENGINE.say(text, voice, variant, pitch, rate)
            except Exception:
                pcm = None
            if pcm:
                return from_pcm(pcm, 22050, 0.45 if breath >= WHISPER else 0.9)
        if who >= STRANGER:  # Cerence is off: one of the kids you don't know, in ReLoq C
            who = UNKNOWN[who % len(UNKNOWN)]
        elif who == TUBA:
            who = TUBA_WITHOUT
        return fallback(text, who, breath, speed, seed, excited)

    make.strangers = list(others)
    make.names = {k: name for k, (name, _) in others.items()}  # for the PA
    make.boys = [k for k, (name, _) in others.items() if name in MEN]
    return make
