"""Where things are kept. A copy you give to people keeps your save out of its own folder, so that
getting a newer copy doesn't lose it."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # the levels and the Bible


def game_folder():
    """The folder the game is in: where its music folder is."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return HERE


def music():
    """Your own music, for the De Facto and Savory's DJ (the user, 2026-12-29: "a music folder
    inside the game that I can put stuff in")."""
    return game_folder() / "music"


def yours():
    """The folder for your save and your settings."""
    if not getattr(sys, "frozen", False):
        return HERE
    folder = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Delinquent"
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass  # then nothing is kept, but the game still runs
    return folder
