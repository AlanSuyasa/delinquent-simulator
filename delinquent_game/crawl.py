"""The story's crawl: text that scrolls up a line at a time and is read out, with the world stopped
underneath (the user, 2026-12-29: "scrolling storyline text that's like your name is Jayden.
You're blind. That's all anyone ever knows about you"). The lines are story_lines.CRAWLS.

Each line comes up on the screen under the ones before and is read out. The next comes once it's
had time to be said. Down, Enter or Space brings the next one now, Up reads back, Escape skips
the rest. Nothing goes on in the world behind it: the scene under a menu doesn't tick.

Main menu Options, "Story scrolls" (setting crawls): off says only the mission's own lines.
"""

from medbox_engine.menu import Info, Menu

CHARS = 13.0  # characters a second it's given to be read
PAUSE = 1.4  # seconds more between lines
BLANK = 1.2  # an empty line is a beat


def on(app):
    return bool(app.settings.get("crawls", 1))


def seconds(line):
    return BLANK if not line else PAUSE + len(line) / CHARS


class Crawl(Menu):
    def __init__(self, title, lines, then=None):
        self.lines = list(lines)
        self.shown = 1
        self.wait = seconds(self.lines[0]) if self.lines else 0.0
        self.then = then
        self.over = False
        super().__init__(title, [Info(self.lines[0])] if self.lines else [], on_escape=lambda app: self.end(app))

    def enter(self, app):
        app.say(f"{self.title}. {self.lines[0]}" if self.lines else self.title)

    def update(self, app, dt):
        if self.over:
            return
        self.wait -= dt
        if self.wait <= 0:
            self.next(app, interrupt=False)

    def next(self, app, interrupt=True):
        while self.shown < len(self.lines) and not self.lines[self.shown]:  # a beat: nothing to read
            self.shown += 1
            if not interrupt:
                self.wait = BLANK
                return
        if self.shown >= len(self.lines):
            self.end(app)
            return
        line = self.lines[self.shown]
        self.shown += 1
        self.items.append(Info(line))
        self.pos = len(self.items) - 1
        self.wait = seconds(line)
        app.say(line, interrupt=interrupt)

    def key(self, app, key):
        n = key.name
        if key.repeat and n not in ("up", "down"):
            return
        if n == "down" and self.pos < len(self.items) - 1:
            super().key(app, key)  # back down through what you've read
        elif n in ("down", "return", "enter", "space", "right"):
            self.next(app)
        else:
            super().key(app, key)

    def end(self, app):
        if self.over:
            return
        self.over = True
        if app.stack and app.stack[-1] is self:
            app.stack.pop()  # not app.pop: the scene below would read where you are over the story
            below = app.stack[-1] if app.stack else None
            if hasattr(below, "held"):
                below.held.clear()
        if self.then:
            self.then()


def show(scene, title, lines, then):
    """The crawl, then `then`. Without it (the setting, or no lines), straight to `then`."""
    app = scene.app
    if not lines or not on(app):
        then()
        return
    app.push(Crawl(title, lines, then), sound=False)
