"""Put a new version on GitHub, for copies of the game to update to: python release/publish.py

First change VERSION in delinquent_game/update.py, and run release/make.py. This uploads the zips
from dist/ as a GitHub release, then changes version.json and pushes it, which is what the copies
out there look at. In that order, so nobody is told about a download that isn't there yet.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
DIST = GAME / "dist"
sys.path.insert(0, str(GAME))
from delinquent_game.update import REPO, VERSION  # noqa: E402

ASSET = "Delinquent-Simulator.zip"
SOURCE = "Delinquent-Simulator-source.zip"


def run(*args):
    print(">", *args, flush=True)
    subprocess.run(args, check=True, cwd=GAME)


def main():
    notes = sys.argv[1] if len(sys.argv) > 1 else f"Version {VERSION}."
    built = DIST / "Delinquent Simulator.zip"
    if not built.exists():
        sys.exit("No dist/Delinquent Simulator.zip: run release/make.py first.")
    built_as = (DIST / "Delinquent Simulator" / "version.txt").read_text(encoding="utf-8").strip()
    if built_as != VERSION:
        sys.exit(f"dist/ is version {built_as}, but update.py says {VERSION}: run release/make.py again.")
    staged = GAME / "target" / "publish"
    shutil.rmtree(staged, ignore_errors=True)
    staged.mkdir(parents=True)
    shutil.copy(built, staged / ASSET)
    shutil.copy(DIST / "Delinquent Simulator source.zip", staged / SOURCE)
    tag = f"v{VERSION}"
    run("gh", "release", "create", tag, str(staged / ASSET), str(staged / SOURCE), "--repo", REPO, "--title", f"Version {VERSION}", "--notes", notes)
    feed = {"version": VERSION, "download": f"https://github.com/{REPO}/releases/download/{tag}/{ASSET}", "notes": notes}
    (GAME / "version.json").write_text(json.dumps(feed, indent=2) + "\n", encoding="utf-8")
    run("git", "add", "version.json")
    run("git", "commit", "-m", f"Version {VERSION}\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    run("git", "push")


if __name__ == "__main__":
    main()
