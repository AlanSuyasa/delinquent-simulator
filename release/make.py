"""Make a copy of the game to give to people: python release/make.py

It ends up in dist/, as a folder and a zip, with the source beside it. Everything is built apart
from the copy you play, so the game can be open. Nothing in it says whose computer it was made on.
"""

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
WORK = GAME / "target" / "release-copy"
OUT = GAME / "dist"
NAME = "Delinquent Simulator"
VENV = WORK / "venv"
PY = VENV / "Scripts" / "python.exe"
RELOQ = GAME / "third_party" / "reloq-c"
# Whose computer this is, which is nobody's business.
PRIVATE = re.compile("|".join(re.escape(s) for s in {str(Path.home()), Path.home().as_posix()}).encode(), re.I)

def run(*args, **more):
    print(">", *[str(a) for a in args][:6], flush=True)
    subprocess.run([str(a) for a in args], check=True, cwd=GAME, env={**os.environ, **more})


def engine():
    """The sound engine, as a wheel, with your folders left out of its error messages."""
    wheels = WORK / "wheels"
    shutil.rmtree(wheels, ignore_errors=True)
    flags = [f"--remap-path-prefix={Path.home()}=home", f"--remap-path-prefix={GAME}=game"]
    c = f'-ffile-prefix-map="{GAME.as_posix()}"=game'
    run(GAME / ".venv/Scripts/maturin.exe", "build", "--release", "-m", GAME / "py/Cargo.toml", "-i", PY, "-o", wheels,
        CARGO_ENCODED_RUSTFLAGS="\x1f".join(flags), CARGO_TARGET_DIR=str(WORK / "cargo"), CFLAGS=c)
    return next(wheels.glob("*.whl"))


def vendor():
    """vendor/ as it goes in the game: without Python's caches, which have your folders in them."""
    to = WORK / "vendor"
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(GAME / "vendor", to, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return to


def freeze():
    if not PY.exists():
        run(sys.executable, "-m", "venv", VENV)
    run(PY, "-m", "pip", "install", "-q", "pyinstaller", "pygame-ce==2.5.8", "prismatoid==0.18.4")
    run(PY, "-m", "pip", "install", "-q", "--force-reinstall", "--no-deps", engine())
    # Prism adds this folder to its own path as it starts, which PyInstaller can't know.
    speech = VENV / "Lib/site-packages/prism/_native/_prism_cffi.pyd"
    run(PY, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--name", "Delinquent", "--distpath", WORK / "dist", "--workpath", WORK / "work", "--specpath", WORK,
        "--paths", GAME, "--collect-all", "prism", "--add-binary", f"{speech};prism/_native", "--hidden-import", "_cffi_backend", "--add-data", f"{GAME / 'levels'};levels", "--add-data", f"{GAME / 'text'};text",
        "--add-data", f"{GAME / 'sounds/menu'};sounds/menu", "--add-data", f"{GAME / 'sounds/dat'};sounds/dat", "--add-data", f"{GAME / 'sounds/dreams'};sounds/dreams",
        "--add-data", f"{vendor()};vendor", GAME / "main.py")


def reloq_commit():
    """Which version of it this is: a clone knows, and a copy has it written down."""
    note = RELOQ / "COMMIT"
    if note.exists():
        return note.read_text(encoding="utf-8").strip()
    return subprocess.run(["git", "-C", str(RELOQ), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()


def licenses(to):
    to.mkdir()
    shutil.copy(GAME / "LICENSE", to / "Delinquent Simulator, GPL 3.txt")
    shutil.copy(Path(sys.base_prefix) / "LICENSE.txt", to / "Python.txt")
    site = VENV / "Lib/site-packages"
    shutil.copytree(next(site.glob("prismatoid-*.dist-info")) / "licenses", to / "Prism")
    shutil.copy(next(site.glob("cffi-*.dist-info/licenses/LICENSE")), to / "cffi.txt")
    shutil.copy(next(to.glob("Prism/LICENSES/nvdaController/lgpl-2.1.txt")), to / "pygame-ce and SDL, LGPL 2.1.txt")
    shutil.copy(RELOQ / "NOTICE", to / "ReLoq C.txt")
    shutil.copytree(GAME / "vendor/ssi263_blazie/licenses", to / "SSI 263")
    shutil.copy(RELOQ / "vendor/openevv61/NOTICE", to / "OpenEVV notice.txt")
    shutil.copy(RELOQ / "vendor/openevv61/LICENSE", to / "OpenEVV.txt")
    klattara = next((Path.home() / ".cargo/git/checkouts").glob("klattara-*/*/LICENSE"))
    shutil.copy(klattara, to / "Klattara.txt")
    shutil.copy(klattara.with_name("THIRD-PARTY-NOTICES.txt"), to / "Klattara, other notices.txt")
    commit = reloq_commit()
    (to / "Where the source is.txt").write_text(
        f"The source code of the game is in {NAME} source.zip, from the same place you got this.\n\n"
        "The parts by other people:\n"
        f"ReLoq C, the kids' voices: https://github.com/hozosch/Reloq-C, commit {commit}. It's in the source zip too.\n"
        "Klattara, the adults' voices: https://github.com/RetroBunn/Klattara\n"
        "The SSI 263, the Braille Lite 2000 in the TVI's closet: https://github.com/tgeczy/ssi263-speech, its add-on's version 0.9.6, shipped with permission. Its code is MIT; its notices are in licenses/SSI 263.\n"
        "Prism, which talks to screen readers: https://github.com/ethindp/prism\n"
        "pygame-ce, the window: https://github.com/pygame-community/pygame-ce\n", encoding="utf-8")


YOURS = re.compile(r"save\d*\.json|settings\.json")  # every save slot, and your settings
MUSIC, MUSIC_NOTE = GAME / "music", "Put your music here.txt"  # the folder goes with the game, not what's in it


def source(path):
    """Everything it takes to build this, and nothing of yours."""
    skip = {"cerence", "__pycache__", ".git", ".venv", "target", "dist", "save.json", "settings.json", "CLAUDE.local.md", "DESIGN.md"}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, inside, files in os.walk(GAME):
            inside[:] = sorted(set(inside) - skip)
            for name in sorted(set(files) - skip):
                if YOURS.fullmatch(name):
                    continue  # save2.json and the other save slots too
                f = Path(folder) / name
                if MUSIC in f.parents and f != MUSIC / MUSIC_NOTE:
                    continue  # your own music stays yours
                z.write(f, f.relative_to(GAME))


def check(folder, source_zip):
    """Refuse to hand it over if it can't talk, or has your save or your name in it."""
    inside = {f.name for f in folder.rglob("*")}
    for part in ("ssi263speech.dll", "BL2ENG.BNS", "_prism_cffi.pyd", "prism.dll", "_cffi_backend.cp313-win_amd64.pyd", "delinquent_engine.pyd", "bible.txt", "move.wav", "house.txt"):
        if part not in inside:
            sys.exit(f"{part} is missing")  # without the first three it runs, and says nothing
    for f in folder.rglob("*"):
        if YOURS.fullmatch(f.name) or f.is_file() and PRIVATE.search(f.read_bytes()):
            sys.exit(f"{f} is private, or has your folders in it")
    with zipfile.ZipFile(source_zip) as z:
        for n in z.namelist():
            if "cerence/" in n.lower().replace("\\", "/") and not n.endswith("cerence.py") or "CerenceTTS" in n:
                sys.exit(f"{n}: Cerence is the user's own, never in a zip")
            if YOURS.fullmatch(n.replace("\\", "/").rsplit("/", 1)[-1]) or PRIVATE.search(z.read(n)):
                sys.exit(f"{n} in the source is private, or has your folders in it")


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    freeze()
    folder = OUT / NAME
    shutil.rmtree(folder, ignore_errors=True)
    OUT.mkdir(exist_ok=True)
    shutil.copytree(WORK / "dist/Delinquent", folder)
    (folder / "music").mkdir(exist_ok=True)
    shutil.copy(MUSIC / MUSIC_NOTE, folder / "music" / MUSIC_NOTE)
    words = (GAME / "release/readme.txt").read_text(encoding="utf-8")
    (folder / "readme.txt").write_text(words, encoding="utf-8", newline="\r\n")
    sys.path.insert(0, str(GAME))
    from delinquent_game.update import VERSION

    (folder / "version.txt").write_text(VERSION + "\n", encoding="utf-8")
    licenses(folder / "licenses")
    source(OUT / f"{NAME} source.zip")
    check(folder, OUT / f"{NAME} source.zip")
    with zipfile.ZipFile(OUT / f"{NAME}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(OUT))
    print("done:", folder)


if __name__ == "__main__":
    main()
