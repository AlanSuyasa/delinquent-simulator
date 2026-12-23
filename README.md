# High school delinquent simulator

A 2-D side-scrolling game you play by ear. You're a blind kid in high school with a cane, a Geek Bar and a
yart. See how much you can get away with. Every sound is synthesized. It works with screen readers, and there
are stick figures and a text mode for people who look at the screen.

There's a lot of swearing, and a lot of vaping and weed jokes.

How to play is in [release/readme.txt](release/readme.txt). How it all works is in [DESIGN.md](DESIGN.md).

## Building it

Windows only. You need Python 3.13, Rust with Microsoft's C++ build tools, and Clang.

1. The kids' voices are [ReLoq C](https://github.com/hozosch/Reloq-C) (GPL 3). The first build downloads it to
   `third_party/reloq-c` by itself, at the commit the game is tested with, so you need to be online for that once.
   To use your own copy instead, put it there or set `RELOQ_SRC`. Set `RELOQ_OFFLINE=1` to skip the download: the
   game still builds, and the kids say nothing. Read its NOTICE before you give out a build with it in. The adults'
   voices, [Klattara](https://github.com/RetroBunn/Klattara), are fetched by Cargo.
2. In PowerShell, not Git Bash, whose `link` gets in the way of Microsoft's:

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install maturin pygame-ce==2.5.8 prismatoid==0.18.4
$env:VIRTUAL_ENV = "$PWD\.venv"
.venv\Scripts\maturin.exe develop --release -m py\Cargo.toml
```

3. Run `play.bat`. Close the game before you build the engine again.

Tests: `.venv\Scripts\python.exe -m unittest discover tests`, and `cargo test --release`.

`.venv\Scripts\python.exe release\make.py` makes a copy to give to people, in `dist`.

### Releasing a new version

Copies of the game check `version.json` here when they start, and update themselves to a newer version.

1. Change `VERSION` in `delinquent_game/update.py`.
2. `.venv\Scripts\python.exe release\make.py`
3. `.venv\Scripts\python.exe release\publish.py "What's new"` uploads the zips as a GitHub release, then
   changes `version.json` and pushes it.

## What's where

- `delinquent_game/` and `main.py`: the game. `levels/`, `text/` and `sounds/` are what it reads.
- `medbox_game/`: the window, menus and speech, shared with a hospital game, medbox.
- `engine/`: how everything sounds. `medbox-core/`: the mixer, 3D and sound card underneath it, from medbox too.
- `classmates/`: the kids' voices. `py/`: the engine as a Python module.

## Licence

GNU GPL, version 3 or later. See [LICENSE](LICENSE). ReLoq C and its voice data have notices of their own.
