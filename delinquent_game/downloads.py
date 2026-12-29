"""Downloading Cerence voices in the game (the user, 2026-12-28: "you can build the downloader...
I will allow for downloads from an outside provider").

The voices come from AccessMind's own list, the one its Voice Manager reads, with a SHA-1 for each
file; nothing is kept that doesn't match. English only, and never embedded-high (the user). They go
in cerence.DOWNLOADS, where cerence.installed() finds them. The engine itself (ve.dll and its data)
isn't on the list: it comes with the CerenceTTS add-on for NVDA.

Everything over the network happens on a thread of its own; what it finds comes back to the game's
own thread with app.after, so the game keeps going while it downloads.
"""

import hashlib
import io
import json
import os
import threading
import urllib.request
import zipfile

from medbox_engine.menu import Action, Info, Menu

from . import cerence

LIST = "https://files.accessmind.io/ve-voices/voices.json"
HOST = "https://files.accessmind.io/"  # nothing is downloaded from anywhere else
AGENT = "Delinquent-Simulator-voices"
KINDS = {"embedded-compact": "compact", "embedded-pro": "pro"}  # never embedded-high
# What the game casts (cerence.CAST) beyond the compact voices, which all play strangers.
CAST = {("Samantha", "embedded-pro"), ("Tom", "embedded-pro"), ("Daniel", "embedded-pro")}
TIMEOUT = 30


def fetch(url, timeout=TIMEOUT):
    if not url.startswith(HOST):
        raise ValueError(f"not from AccessMind: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def english(voices):
    """The ones the game can use, in the order a person would look for them."""
    keep = [v for v in voices if str(v.get("lang_code", "")).startswith("EN") and v.get("voice_type") in KINDS and v.get("download_url", "").startswith(HOST)]
    return sorted(keep, key=lambda v: (v["voice_type"] != "embedded-pro", v.get("language", ""), v.get("voice_name", "")))


def folder(v):
    return f"CerenceTTS-voice-{v['lang_code']}-{v['voice_name']}-{v['voice_type']}"


def have(v):
    return v["voice_name"] in cerence.installed() and v["voice_type"] in cerence.installed()[v["voice_name"]]


def wanted(v):
    """Whether the game gives this one a part."""
    return v["voice_type"] == "embedded-compact" or (v["voice_name"], v["voice_type"]) in CAST


def install(v, data):
    """Check it, and unpack it where the game looks. Returns the folder."""
    if hashlib.sha1(data).hexdigest().lower() != str(v.get("package_hash", "")).lower():
        raise ValueError("the download doesn't match AccessMind's list")
    to = os.path.join(cerence.DOWNLOADS, folder(v))
    part = to + ".part"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            path = os.path.normpath(os.path.join(part, name))
            if not path.startswith(os.path.normpath(part) + os.sep):
                raise ValueError(f"a file outside the voice: {name}")
        z.extractall(part)
    with open(os.path.join(part, "manifest.ini"), "w", encoding="utf-8") as f:
        f.write(f'name = {folder(v)}\nsummary = "Cerence TTS {v["voice_name"]}, {v.get("language", "")} {v["voice_type"]} voice"\nauthor = Cerence\n')
    if os.path.isdir(to):
        import shutil

        shutil.rmtree(to)
    os.replace(part, to)
    return to


def describe(v):
    size = round(int(v.get("size_in_bytes", 0)) / 1e6)
    who = {"Male": "a man", "Female": "a woman"}.get(v.get("gender"), "a voice")
    part = ", the game uses it" if wanted(v) else ""
    got = ", installed" if have(v) else ""
    return f"{v['voice_name']}, {v.get('language', '')}, {who}, {KINDS[v['voice_type']]}, {size} megabytes{part}{got}"


class Downloads:
    """The list, then whatever you pick, one download at a time."""

    def __init__(self, app):
        self.app = app
        self.voices = None
        self.busy = None  # the voice being downloaded
        self.menu = None

    def later(self, fn):
        self.app.after(0.0, fn)  # back on the game's own thread

    def thread(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    def open(self):
        self.menu = Menu("Download Cerence voices", [Info("Getting the list from AccessMind")])
        if self.voices is not None:
            self.show()
        else:
            self.thread(self.get_list)
        return self.menu

    def get_list(self):
        try:
            voices = english(json.loads(fetch(LIST)))
            self.later(lambda: self.got_list(voices))
        except Exception as e:
            self.later(lambda e=e: self.failed(f"Couldn't get the list: {e}"))

    def got_list(self, voices):
        self.voices = voices
        self.show()

    def failed(self, words):
        self.app.say(words, interrupt=False)

    def show(self):
        menu = self.menu
        top = self.app.stack[-1] is menu if self.app.stack else False
        items = []
        if not cerence.engine_here():
            items.append(Info("These need Cerence itself, which comes with the CerenceTTS add-on for NVDA. It isn't here yet, so they won't talk till it is"))
        missing = [v for v in self.voices if wanted(v) and not have(v)]
        if missing:
            size = round(sum(int(v.get("size_in_bytes", 0)) for v in missing) / 1e6)
            items.append(Action(f"Everything the game uses that you don't have: {len(missing)} voices, {size} megabytes", lambda app: self.start(missing), confirm="Do you want to download these?", sound=None))
        for v in self.voices:
            if have(v):
                items.append(Info(describe(v)))
            else:
                items.append(Action(describe(v), lambda app, v=v: self.start([v]), confirm="Do you want to download this?", sound=None))
        menu.items = items
        menu.pos = min(menu.pos, len(items) - 1)
        if top:
            self.app.say(f"{len(self.voices)} voices. {items[0].text()}", interrupt=False)

    def start(self, voices):
        if self.busy:
            self.app.say(f"Still downloading {self.busy}. One thing at a time.")
            return
        self.busy = voices[0]["voice_name"] if len(voices) == 1 else f"{len(voices)} voices"
        self.app.say(f"Downloading {self.busy}. You can keep playing.")
        self.thread(lambda: self.download(voices))

    def download(self, voices):
        done, wrong = [], []
        for v in voices:
            try:
                install(v, fetch(v["download_url"], timeout=600))
                done.append(v["voice_name"])
            except Exception as e:
                wrong.append(f"{v['voice_name']}: {e}")
        self.later(lambda: self.finished(done, wrong))

    def finished(self, done, wrong):
        self.busy = None
        cerence.refresh()
        words = []
        if done:
            words.append(f"{', '.join(done)} {'is' if len(done) == 1 else 'are'} ready. Start the game again to hear {'it' if len(done) == 1 else 'them'}.")
        if wrong:
            words.append("Didn't work: " + ". ".join(wrong))
        self.app.say(" ".join(words), interrupt=False)
        if self.voices is not None and self.menu:
            self.show()


def menu(app):
    if not hasattr(app, "downloads"):
        app.downloads = Downloads(app)
    return app.downloads.open()
