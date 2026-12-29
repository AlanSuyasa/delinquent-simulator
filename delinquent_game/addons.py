"""Cerence from your own add-on file (the user, 2026-12-29: "a tool which will let you just put the
addon file in and it takes what it needs").

The game ships no Cerence. Whoever has the CerenceTTS add-on for NVDA (an .nvda-addon file, which is a
zip) gives it to the game: picked from Options, its path typed or pasted, dropped on the window, or
given on the command line. From the engine add-on the game keeps only synthDrivers/CerenceTTS/ttsapi:
its three .py files, common/*.dat and lib/x64's two DLLs (ttsapi finds them beside itself). A voice
add-on (CerenceTTS-voice-ENU-Tom-embedded-pro and the like) is unpacked whole, English only and never
embedded-high. Everything goes in cerence.DOWNLOADS, where cerence.py looks; the voices talk after a
restart, as with the downloader.
"""

import configparser
import io
import os
import shutil
import zipfile

from medbox_engine.menu import Action, Info, Menu, TextEntry

from . import cerence

TTSAPI = "synthDrivers/CerenceTTS/ttsapi/"
# What the game needs of it: nothing 32-bit, no NVDA driver around it.
KEEP = ("__init__.py", "languages.py", "veTypes.py", "common/", "lib/x64/")
WHERE = {"Downloads": "Downloads", "Desktop": "Desktop", "Documents": "Documents"}  # folders searched, as said out loud


def manifest(z):
    """The add-on's manifest.ini as a dict, or {}."""
    try:
        text = z.read("manifest.ini").decode("utf-8", "replace")
    except KeyError:
        return {}
    p = configparser.ConfigParser(interpolation=None)
    try:
        p.read_string("[a]\n" + text)
    except configparser.Error:
        return {}
    return {k: v.strip().strip('"') for k, v in p["a"].items()}


def kind(path):
    """What this file is to the game: ("engine", version), ("voice", folder name), or (None, why not)."""
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        return None, "that isn't an NVDA add-on file"
    with z:
        names = set(z.namelist())
        info = manifest(z)
        if TTSAPI + "__init__.py" in names and TTSAPI + "lib/x64/ve.dll" in names:
            return "engine", info.get("version", "")
        name = info.get("name", "")
        m = cerence.FOLDER.match(name)
        if m:
            return "voice", name
        if "embedded-high" in name:
            return None, "the game doesn't use the high voices"
        if name.startswith("CerenceTTS-voice-"):
            return None, "the game only uses English voices"
        return None, f"{name or 'it'} isn't Cerence"


def safe(base, name):
    path = os.path.normpath(os.path.join(base, name))
    if not path.startswith(os.path.normpath(base) + os.sep):
        raise ValueError(f"a file outside the add-on: {name}")
    return path


def unpack(z, names, strip, to):
    """The names, less `strip` at their start, into a fresh folder `to` (whole or not at all)."""
    part = to + ".part"
    shutil.rmtree(part, ignore_errors=True)
    for name in names:
        if name.endswith("/"):
            continue
        out = safe(part, name[len(strip):])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with z.open(name) as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst)
    if os.path.isdir(to):
        shutil.rmtree(to)
    os.replace(part, to)


def take(path, into=None):
    """Takes what the game needs from the add-on at `path`. Returns what to say."""
    into = into or cerence.DOWNLOADS
    what, about = kind(path)
    if what is None:
        return f"Didn't take it: {about}."
    os.makedirs(into, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if what == "engine":
            keep = [n for n in names if n.startswith(TTSAPI) and n[len(TTSAPI):].startswith(KEEP)]
            driver = os.path.join(into, "driver")
            unpack(z, keep, TTSAPI, os.path.join(driver, "ttsapi"))
            if not cerence.engine_here():
                cerence.DRIVER = driver
            return f"Got Cerence itself{', version ' + about if about else ''}. Start the game again to hear it."
        unpack(z, names, "", os.path.join(into, about))
        cerence.refresh()
        voice = cerence.FOLDER.match(about)
        return f"Got {voice.group(2)}, {'pro' if voice.group(3) == 'embedded-pro' else 'compact'}. Start the game again to hear it."


def found(home=None):
    """The Cerence add-on files lying about: [(path, words)], the engine first."""
    home = home or os.path.expanduser("~")
    out = []
    for folder, said in WHERE.items():
        where = os.path.join(home, folder)
        try:
            files = sorted(os.listdir(where))
        except OSError:
            continue
        for f in files:
            if f.lower().endswith(".nvda-addon") and "cerence" in f.lower():
                path = os.path.join(where, f)
                what, about = kind(path)
                if what == "engine":
                    out.append((path, f"Cerence itself, {f}, in {said}"))
                elif what == "voice":
                    out.append((path, f"A voice, {f}, in {said}"))
    out.sort(key=lambda p: not p[1].startswith("Cerence itself"))
    return out


def given(app, path):
    """A path typed, pasted, dropped or given on the command line."""
    path = path.strip().strip('"')
    if not os.path.isfile(path):
        app.say("There's no file there.")
        return
    try:
        words = take(path)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        words = f"Didn't take it: {e}."
    app.say(words)


def menu(app):
    items = []
    if cerence.engine_here():
        items.append(Info("The game has Cerence itself already. Giving it again replaces it"))
    for path, words in found():
        items.append(Action(words, lambda app, path=path: given(app, path), sound=None))
    items.append(Action("Type or paste where the file is", lambda app: app.push(TextEntry("Where is the add-on file? Paste its path or type it, then press Enter.", lambda app, text: given(app, text))), sound=None))
    items.append(Info("You can also drop an add-on file on the game's window"))
    return Menu("Cerence from your add-on file", items, intro="The CerenceTTS add-on for NVDA, and its voices. The game keeps only what it needs.")
