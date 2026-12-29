"""Any NVDA synth as a voice in the game (the user, 2026-12-26: "a universal wrapper that takes
any speech synthesizer for NVDA and uses it", for the SSI 263 as old technology).

Each driver runs in its own process, tools/nvda_host.py, the video maker's host: NVDA's own synth
machinery from its library.zip (so it needs this same Python, 3.13, and NVDA installed), the rest
of NVDA faked, and the driver from the user's add-ons (%APPDATA%/nvda/addons). Nothing of any synth
is in the game. Without NVDA, or in the frozen release, it's all just not there, and everybody
keeps their own voice.

The SSI 263 is the exception: the game has it itself (ssi263.py, the user got permission to ship it),
so "ssi263" talks everywhere, the release too, with no NVDA.

A voice is a name in VOICES, or "<add-on>/<driver>" for any driver at all, with its settings.
CAST says which of the game's grown-up voices use which. The host refuses the user's forbidden
ones: Mac voices, PC Talker, Eloquence and OpenEVV.
"""

import array
import atexit
import json
import os
import subprocess
import sys
import tempfile
import threading
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import ssi263 as built_in

GAME = Path(__file__).resolve().parent.parent
HOST = GAME / "tools" / "nvda_host.py"
NVDA = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "NVDA" / "library.zip"
ADDONS = Path(os.environ.get("APPDATA", "")) / "nvda" / "addons"
REPLY = "@@SYNTH "
WAIT = 40.0  # seconds a line may take: some synths are slow to answer (the user)
FORBIDDEN = ("macintalk", "pctalker", "outspoken", "panthera", "classicvoices", "eloquence", "openevv", "cerencetts")  # Cerence has cerence.py

# Named voices: (add-on, driver, settings in NVDA's terms).
VOICES = {
    # The Braille Lite 2000, for old technology (the user): English, everything else as it comes.
    # Its pitch only moves when the sentence ends with a period.
    "ssi263": ("ssi263_speech", "ssi263", {"firmwareType": "braillelite2000", "voice": "en"}),
    "dectalk": ("dectalk", "dectalknew", {}),
    "doubletalk": ("doubletalkPC", "doubletalkpc", {}),
    "echo": ("echotalk", "echotalk", {}),
    "amiga": ("amigaNarrator", "amiga", {}),
    "prose": ("prose2000", "prose2000", {}),
}
# Voices the game has itself, NVDA or not: name -> the unit.
BUILT_IN = {"ssi263": built_in}
# The game's grown-up voices (scene.talk with a name) that speak with an NVDA synth instead.
CAST = {
    "machine": "ssi263",  # everything old that talks in the TVI's closet
}


def python():
    """The Python to run the host with: this one, with a console that's never shown."""
    if getattr(sys, "frozen", False):
        return None
    exe = Path(sys.executable)
    console = exe.with_name("python.exe")
    return str(console if console.exists() else exe)


def drivers():
    """[(add-on, driver)] of every synth driver in the user's add-ons that may be used."""
    found = []
    if not ADDONS.is_dir():
        return found
    for addon in sorted(ADDONS.iterdir()):
        folder = addon / "synthDrivers"
        if not folder.is_dir() or any(f in addon.name.lower() for f in FORBIDDEN):
            continue
        for d in sorted(folder.iterdir()):
            name = d.stem
            if name.startswith("_") or any(f in name.lower() for f in FORBIDDEN):
                continue
            if d.suffix == ".py" or (d.is_dir() and (d / "__init__.py").exists()):
                found.append((addon.name, name))
    return found


def resolve(voice):
    """(add-on, driver, settings) for a name in VOICES or "add-on/driver"."""
    if voice in VOICES:
        return VOICES[voice]
    addon, _, driver = voice.partition("/")
    return addon, driver or addon, {}


def pcm16(path):
    """(mono 16-bit samples, rate) from a WAV of any width and channels."""
    with wave.open(str(path), "rb") as w:
        channels, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(w.getnframes())
    if width == 1:
        x = array.array("h", ((b - 128) << 8 for b in raw))
    elif width == 2:
        x = array.array("h")
        x.frombytes(raw[: len(raw) // 2 * 2])
    elif width == 4:
        wide = array.array("i")
        wide.frombytes(raw[: len(raw) // 4 * 4])
        x = array.array("h", (v >> 16 for v in wide))
    else:
        raise ValueError(f"{width * 8}-bit audio")
    if channels > 1:
        x = array.array("h", (sum(x[k:k + channels]) // channels for k in range(0, len(x) - channels + 1, channels)))
    return x.tobytes(), rate


class Host:
    """One driver's process, asked one line at a time on a thread of its own."""

    def __init__(self, addon, driver):
        self.addon, self.driver = addon, driver
        self.proc = None
        self.thread = ThreadPoolExecutor(1, thread_name_prefix=f"nvda-{driver}")
        self.folder = Path(tempfile.mkdtemp(prefix="delinquent_synth_"))
        self.count = 0
        self.broken = False

    def _start(self):
        exe = python()
        if exe is None or not HOST.exists() or not NVDA.exists():
            raise RuntimeError("no NVDA here")
        self.proc = subprocess.Popen(
            [exe, str(HOST), "serve", self.addon, self.driver], cwd=str(GAME),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    def _say(self, text, settings):
        if self.proc is None or self.proc.poll() is not None:
            self._start()
        self.count += 1
        out = self.folder / f"{self.count}.wav"
        self.proc.stdin.write(json.dumps({"text": text, "out": str(out), "settings": settings}) + "\n")
        self.proc.stdin.flush()
        for line in self.proc.stdout:
            if line.startswith(REPLY):
                answer = json.loads(line[len(REPLY):])
                break
        else:
            raise RuntimeError(f"{self.driver} stopped")
        if "error" in answer:
            raise RuntimeError(answer["error"])
        try:
            return pcm16(out)
        finally:
            out.unlink(missing_ok=True)

    def say(self, text, settings):
        if self.broken:
            return None
        future = self.thread.submit(self._say, text, settings)
        try:
            return future.result(WAIT)
        except Exception:
            self.close()  # a fresh one next time, unless it can't start at all
            if self.proc is None:
                self.broken = True
            self.proc = None
            return None

    def close(self):
        if self.proc is not None:
            try:
                self.proc.kill()
            except OSError:
                pass


class Synths:
    def __init__(self):
        self.hosts = {}
        self.lock = threading.Lock()

    def host(self, addon, driver):
        with self.lock:
            key = (addon, driver)
            if key not in self.hosts:
                self.hosts[key] = Host(addon, driver)
            return self.hosts[key]

    def say(self, voice, text, settings=None):
        """(16-bit mono samples, rate), or None."""
        if voice in BUILT_IN and BUILT_IN[voice].here():
            return BUILT_IN[voice].UNIT.say(text)
        addon, driver, base = resolve(voice)
        return self.host(addon, driver).say(text, {**base, **(settings or {})})

    def warm(self, voice):
        """Start a driver now, in the background, so its first line isn't slow."""
        threading.Thread(target=self.say, args=(voice, "."), daemon=True).start()

    def close(self):
        for h in self.hosts.values():
            h.close()


ENGINE = Synths()
atexit.register(ENGINE.close)


def available(voice):
    """Whether that voice's driver is installed here, and NVDA with it (or the game has it itself)."""
    if voice in BUILT_IN and BUILT_IN[voice].here():
        return True
    if python() is None or not NVDA.exists() or not HOST.exists():
        return False
    addon, driver, _ = resolve(voice)
    return (addon, driver) in drivers()


def grownup(fallback, from_pcm, app):
    """app.grownup, but the voices in CAST speak with their NVDA synth while the setting is on."""
    cast = {who: voice for who, voice in CAST.items() if available(voice)}

    def make(text, who, seed):
        voice = cast.get(who)
        if isinstance(who, str) and who.startswith("synth:"):  # any of them, by name: on the PA
            voice, who = who[6:], "machine"
        if voice and app.setting("nvda_synths"):
            said = ENGINE.say(voice, text)
            if said and said[0]:
                return from_pcm(said[0], said[1], 0.8)
        return fallback(text, who, seed)

    make.cast = cast
    make.voices = lambda: [v for v in VOICES if available(v)]
    return make
