"""Keeping a copy you gave to people up to date.

When the game starts, a copy made by release/make.py reads version.json from GitHub. If the version
there is newer than this one, it downloads that release, closes, puts the new files over its own
folder, and starts again. Your save and settings are kept elsewhere (see places.py), so they stay.
Running from the source, it does nothing: you've got git for that.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

VERSION = "0.8.1"
REPO = "AlanSuyasa/delinquent-simulator"
FEED = os.environ.get("DELINQUENT_UPDATE_FEED") or f"https://raw.githubusercontent.com/{REPO}/main/version.json"
AGENT = "Delinquent-Simulator-updater"


def parse(v):
    """'0.6' or 'v0.6.1' as (0, 6) or (0, 6, 1), for comparing."""
    return tuple(int(p) for p in str(v).strip().lstrip("vV").split("."))


def newer(theirs, ours=VERSION):
    try:
        a, b = parse(theirs), parse(ours)
    except ValueError:
        return False
    n = max(len(a), len(b))
    return a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def latest(timeout=4):
    """What version.json says, or None if it can't be read."""
    try:
        req = urllib.request.Request(FEED, headers={"User-Agent": AGENT, "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            info = json.loads(r.read().decode("utf-8"))
        return info if isinstance(info, dict) and "version" in info and "download" in info else None
    except Exception:
        return None


def _writable(folder):
    try:
        probe = folder / ".update-check"
        probe.write_bytes(b"")
        probe.unlink()
        return True
    except OSError:
        return False


def _download(url, to, speech):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=30) as r, open(to, "wb") as f:
        size = int(r.headers.get("Content-Length") or 0)
        done, told = 0, 0
        while chunk := r.read(1 << 16):
            f.write(chunk)
            done += len(chunk)
            if size and done * 4 // size > told:  # a quarter at a time
                told = done * 4 // size
                if told < 4:
                    speech.say(f"{told * 25} percent", interrupt=False)


SCRIPT = """@echo off
chcp 65001 >nul
rem Puts the new version of the delinquent simulator over the old one, then starts it.
:wait
tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul && (timeout /t 1 /nobreak >nul & goto wait)
robocopy "{new}" "{game}" /E /R:10 /W:1 /NFL /NDL /NJH /NJS /NP >nul
start "" "{exe}"
(goto) 2>nul & rmdir /s /q "{work}"
"""


def update(speech):
    """Checks for a newer version, and if there is one, gets it ready and returns True: the game
    should then close straight away, and starts again by itself. Otherwise returns False."""
    if not getattr(sys, "frozen", False) or os.environ.get("DELINQUENT_NO_UPDATE"):
        return False
    info = latest()
    if not info or not newer(info["version"]):
        return False
    # If the last try at this same version still left us on this one, the download must be wrong:
    # don't go round and round updating to it.
    from .places import yours

    tried = yours() / "update-tried.txt"
    try:
        if tried.read_text(encoding="utf-8").strip() == str(info["version"]):
            return False
    except OSError:
        pass
    exe = Path(sys.executable).resolve()
    game = exe.parent
    v = info["version"]
    if not _writable(game):
        speech.say(f"Version {v} is out, but this folder can't be changed, so get it from GitHub yourself.")
        time.sleep(3)
        return False
    work = Path(tempfile.mkdtemp(prefix="delinquent-update-"))
    try:
        speech.say(f"Version {v} is out. You've got {VERSION}. Downloading it, hang on.")
        archive = work / "update.zip"
        _download(info["download"], archive, speech)
        new = work / "new"
        with zipfile.ZipFile(archive) as z:
            z.extractall(new)
        archive.unlink()
        found = next(new.rglob(exe.name), None)
        if found is None:
            raise RuntimeError(f"no {exe.name} in the download")
        script = work / "update.bat"
        script.write_text(SCRIPT.format(pid=os.getpid(), new=found.parent, game=game, exe=exe, work=work), encoding="utf-8")
        flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        try:
            tried.write_text(str(info["version"]), encoding="utf-8")
        except OSError:
            pass
        subprocess.Popen(["cmd", "/c", str(script)], creationflags=flags, close_fds=True)
    except Exception as e:
        print("update failed:", e)
        speech.say("Couldn't update. Playing this version.")
        subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(work)], creationflags=subprocess.CREATE_NO_WINDOW)
        time.sleep(2)
        return False
    speech.say(f"Got it. Starting version {v}.")
    time.sleep(2)  # so that gets said before the game goes away
    return True
