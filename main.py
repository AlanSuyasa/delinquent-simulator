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
    app = DelinquentApp(engine, speech, Sounds(engine, HERE / "sounds"))
    app.preach = delinquent_engine.preach
    app.grownup = delinquent_engine.grownup
    app.ping = delinquent_engine.ping
    app.embosser = delinquent_engine.embosser
    if hasattr(delinquent_engine, "make_sounder"):
        app.sounder, app.sounder_parts = delinquent_engine.make_sounder, delinquent_engine.sounder_parts
    app.combo = getattr(delinquent_engine, "combo", None)
    app.room_tone = getattr(delinquent_engine, "room_tone", None)
    app.puff = getattr(delinquent_engine, "puff", None)
    app.beat = getattr(delinquent_engine, "beat", None)
    if delinquent_engine.has_classmates():
        app.classmate = delinquent_engine.classmate
        app.babble = delinquent_engine.crowd
        app.start_babble()
    try:
        app.run(welcome(app) if app.first_run else main_menu(app))
    finally:  # don't sit there finishing the hallway's chatter
        SLOW.shutdown(wait=False, cancel_futures=True)
        delinquent_engine.stop_crowd()
    return 0


if __name__ == "__main__":
    sys.exit(main())
