"""Cut the anime's scenes into sounds/dreams, for the dreams you have when you sleep at home.

Run it from this folder with the video maker's Python, after rendering new episodes:
    ..\\videomaker\\.venv\\Scripts\\python.exe tools\\make_dreams.py
It reads each episode's scene times from its script (as make.py --check does), cuts each scene
out of the rendered mp4's sound, fades it in and out, and writes sounds/dreams/*.ogg with
dreams.json saying what each one is.

Episode 10 (the user's own Arca and Björk on the radio) and 14 (the Grinch movie) stay out.
"""

import json
import subprocess
import sys
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent
MAKER = GAME.parent / "videomaker"
OUT = GAME / "sounds" / "dreams"
EPISODES = ["anime_ep1", "anime_ep2", "anime_ep3", "anime_ep4", "anime_ep5", "anime_ep6", "anime_ep7", "anime_ep8", "anime_ep9",
            "anime_ep11", "anime_ep12", "anime_ep13", "anime_s2_ep1", "anime_s2_ep2"]
SHORTEST, LONGEST, WINDOW, GAP = 15.0, 75.0, 60.0, 150.0  # seconds
FADE = 1.0


def scenes(name):
    sys.path.insert(0, str(MAKER))
    from videomaker.video import Video

    script = MAKER / "videos" / f"{name}.py"
    scope = {"Video": Video, "__file__": str(script), "__name__": "__script__"}
    scope["include"] = lambda n: exec(compile((script.parent / n).read_text(encoding="utf-8"), n, "exec"), scope)
    exec(compile(script.read_text(encoding="utf-8"), str(script), "exec"), scope)
    v = scope["v"]
    total = v.length()
    return [(sc.start, sc.end if sc.end is not None else total, sc.room, sc.title) for sc in v.scenes]


def cuts(rows):
    """(start, seconds, room, title) for each piece worth dreaming."""
    for start, end, room, title in rows:
        long = end - start
        if long < SHORTEST or (room == "none" and not title):
            continue  # title cards and the black between episodes
        if long <= LONGEST:
            yield start, long, room, title
            continue
        at = start
        while at + WINDOW <= end:
            yield at, WINDOW, room, title
            at += GAP


def main():
    ffmpeg = next((MAKER.parent.parent / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages").glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"))
    OUT.mkdir(parents=True, exist_ok=True)
    listed = []
    for name in EPISODES:
        video = MAKER / "out" / f"{name}.mp4"
        for k, (start, long, room, title) in enumerate(cuts(scenes(name)), 1):
            file = f"{name.replace('anime_', '')}_{k:02d}.ogg"
            fade = f"afade=t=in:d={FADE},afade=t=out:st={long - FADE:.2f}:d={FADE}"
            subprocess.run([str(ffmpeg), "-v", "error", "-y", "-ss", f"{start:.2f}", "-t", f"{long:.2f}", "-i", str(video), "-vn", "-ac", "2", "-ar", "48000",
                            "-af", fade, "-c:a", "libvorbis", "-q:a", "2", str(OUT / file)], check=True)
            listed.append({"file": file, "episode": name, "room": room, "title": title.capitalize(), "seconds": round(long, 1)})
        print(name, sum(1 for d in listed if d["episode"] == name), "pieces", flush=True)
    (OUT / "dreams.json").write_text(json.dumps(listed, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(listed), "pieces in all")


if __name__ == "__main__":
    main()
