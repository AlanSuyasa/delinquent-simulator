"""What the screen reader is saying, and what people are saying to you, for people who can't hear it.
And the last fifty things that were said, for anybody who missed one."""

from medbox_engine.menu import Info, Menu

KEPT = 50  # how many things anybody said you can go back and read


def said_by(sound, name, text, aimed=True):
    """Mark a sound to come with who says what, for when it plays. Returns it."""
    sound.line = (name, text, aimed)
    return sound


class Captions:
    """What people are saying to you, over the top of the subtitles. Each goes when they've said it."""

    ROWS, MOST = 3, 3  # lines of each at once, and how many of them

    def __init__(self, subtitles):
        self.subtitles = subtitles  # which knows what fits
        self.saying = []  # [[(rows, seconds)], one for each page, the first of them on the screen]

    def add(self, name, words, seconds):
        rows = self.subtitles.wrap(f"{name}: {words}")
        pages = [rows[i : i + self.ROWS] for i in range(0, len(rows), self.ROWS)]
        size = sum(map(len, rows))
        timed = [[page, max(1.0, seconds * sum(map(len, page)) / size)] for page in pages]
        timed[-1][1] += 0.8  # to finish reading
        self.saying = [*self.saying, timed][-self.MOST :]

    def update(self, dt):
        for pages in self.saying:
            pages[0][1] -= dt
            if pages[0][1] <= 0:
                pages.pop(0)
        self.saying = [pages for pages in self.saying if pages]

    def rows(self):
        return [row for pages in self.saying for row in pages[0][0]]


class Log(Menu):
    """Everything stopped, and what was said just before it did. The newest is where you start."""

    def __init__(self, said):
        super().__init__("Stopped" if said else "Stopped. Nobody has said anything yet", [Info(text) for text in said], start=len(said) - 1)

    def back(self, app):
        app.carry_on()

    def key(self, app, key):
        if key.name in ("y", "escape"):
            if not key.repeat:
                app.carry_on()
        else:
            super().key(app, key)


class Subtitles:
    """What the screen reader is saying, a page at a time."""

    LINES = 3

    def __init__(self):
        self.pages = []  # still to come
        self.page = []  # lines on the screen
        self.left = 0.0
        self.fits = lambda text: len(text) <= 26  # on one line

    def say(self, text, interrupt=True):
        if not text:
            return
        if interrupt:
            self.pages, self.page, self.left = [], [], 0.0
        lines = self.wrap(str(text))
        self.pages += [lines[i : i + self.LINES] for i in range(0, len(lines), self.LINES)]
        if not self.page:
            self.turn()

    def wrap(self, text):
        lines, line = [], ""
        for word in text.split():
            while not self.fits(word):  # a whole equation, say
                n = next((n for n in range(len(word) - 1, 1, -1) if self.fits(word[:n])), 1)
                lines += [line] if line else []
                line, piece, word = "", word[:n], word[n:]
                lines.append(piece)
            longer = f"{line} {word}".strip()
            if self.fits(longer):
                line = longer
            else:
                lines.append(line)
                line = word
        return lines + [line] if line else lines

    def turn(self):
        self.page = self.pages.pop(0) if self.pages else []
        self.left = max(1.1, sum(map(len, self.page)) / 17.0) + (0.0 if self.pages else 1.2) if self.page else 0.0

    def update(self, dt):
        if self.page:
            self.left -= dt * (1.0 + 0.3 * min(6, len(self.pages)))  # it hurries if it's behind
            if self.left <= 0:
                self.turn()
