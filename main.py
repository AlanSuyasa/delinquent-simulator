"""Start the high school delinquent simulator: python main.py"""

import os
import sys
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def main():
    from medbox_engine.speech import Speech

    speech = Speech()
    from delinquent_game.update import update

    if update(speech):  # a newer version is on its way in; it starts the game again itself
        return 0
    try:
        import delinquent_engine
    except ImportError as e:
        msg = (
            "The sound engine isn't built. From this folder run: "
            "maturin develop --release -m py/Cargo.toml"
        )
        speech.say(msg)
        print(msg, e)
        return 1

    from medbox_engine.sounds import Sounds

    from delinquent_game.app import DelinquentApp
    from delinquent_game.science import SLOW
    from delinquent_game.title import main_menu, welcome

    engine = delinquent_engine.Engine()
    if engine.error():
        speech.say("No sound output: " + engine.error())
    if hasattr(engine, "set_recordings") and (HERE / "sounds" / "dat").is_dir():
        engine.set_recordings(str(HERE / "sounds" / "dat"))  # recorded footsteps and doors
    app = DelinquentApp(engine, speech, Sounds(engine, HERE / "sounds"))
    app.preach = delinquent_engine.preach
    app.grownup = delinquent_engine.grownup
    if hasattr(delinquent_engine, "from_pcm"):
        from delinquent_game import synths

        made = synths.grownup(delinquent_engine.grownup, delinquent_engine.from_pcm, app)
        if made.cast:  # any NVDA synth, from the user's own add-ons, run outside NVDA
            app.has_synths = True
            app.grownup = made
            for voice in set(made.cast.values()):
                synths.ENGINE.warm(voice)
    app.ping = delinquent_engine.ping
    app.embosser = delinquent_engine.embosser
    if hasattr(delinquent_engine, "make_sounder"):
        app.sounder, app.sounder_parts = delinquent_engine.make_sounder, delinquent_engine.sounder_parts
    app.combo = getattr(delinquent_engine, "combo", None)
    app.pa = getattr(delinquent_engine, "pa", None)
    app.made = getattr(delinquent_engine, "made", None)
    app.song_file = getattr(delinquent_engine, "from_file", None)  # your own music, for the De Facto
    app.muffle = getattr(delinquent_engine, "muffle", None)
    app.scratch = getattr(delinquent_engine, "scratch", None)  # the decks
    app.g722 = getattr(delinquent_engine, "g722", None)
    app.room_tone = getattr(delinquent_engine, "room_tone", None)
    app.puff = getattr(delinquent_engine, "puff", None)
    app.beat = getattr(delinquent_engine, "beat", None)
    if delinquent_engine.has_classmates():
        app.classmate = delinquent_engine.classmate
        if hasattr(delinquent_engine, "from_pcm"):
            from delinquent_game import cerence

            if cerence.available():  # the user's own NVDA add-on: nothing of it is in the game
                app.has_cerence = True
                app.classmate = cerence.classmate(delinquent_engine.classmate, delinquent_engine.from_pcm, app)
                from delinquent_game import classmates

                classmates.STRANGERS[:] = app.classmate.strangers  # kids you don't know, in class
                classmates.STRANGER_BOYS[:] = app.classmate.boys  # and the ones who can be in the boys' bathroom
        app.babble = delinquent_engine.crowd
        app.start_babble()
    for arg in sys.argv[1:]:  # an add-on file opened with the game, or dropped on Delinquent.exe
        if arg.lower().endswith(".nvda-addon"):
            app.after(1.5, lambda arg=arg: app.dropped(arg))
    try:
        app.run(welcome(app) if app.first_run else main_menu(app))
    finally:  # don't sit there finishing the hallway's chatter
        SLOW.shutdown(wait=False, cancel_futures=True)
        delinquent_engine.stop_crowd()
        if "delinquent_game.synths" in sys.modules:
            sys.modules["delinquent_game.synths"].ENGINE.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
