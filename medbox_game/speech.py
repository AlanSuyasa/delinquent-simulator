# SPDX-License-Identifier: GPL-3.0-or-later
"""Speech through Prism: the screen reader if one is running, otherwise the system voice."""


class Speech:
    def __init__(self):
        self.backend = None
        self.name = "none"
        try:
            import prism

            self._ctx = prism.Context()
            self.backend = self._ctx.create_best()
            self.name = self.backend.name
        except Exception as e:  # No speech at all: print instead, so the game still runs.
            print(f"speech unavailable: {e}")

    def say(self, text, interrupt=True):
        if not text:
            return
        if self.backend is None:
            print(text)
            return
        try:
            self.backend.speak(text, interrupt=interrupt)
        except Exception as e:
            print(f"speech failed: {e}: {text}")

    def stop(self):
        if self.backend is not None:
            try:
                self.backend.stop()
            except Exception:
                pass
