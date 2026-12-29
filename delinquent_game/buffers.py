"""Message buffers, the same as the car wash simulator's (mrisim/CWSIM chat.py), with a Dialog one.

Everything the game says is also kept in a buffer, as audio games do:

- Left and Right brackets go to the previous and next buffer. All is first; then Dialog (who
  said what out loud, you included), Phone (texts both ways) and Game (everything else the game
  tells you).
- Comma and Period read the previous and next message in the buffer you're on; Shift with
  them jumps to the first and the last.
- Backslash mutes or unmutes that buffer: its messages are still kept, but not spoken as
  they arrive. Muting All silences everything. Muting Dialog only stops the screen reader
  reading lines out: the voices still talk.
"""

BUFFERS = ["All", "Dialog", "Phone", "Game"]
KEEP = 500  # messages kept in each
HELP = "Left and Right brackets change the message buffer: All, Dialog, Phone and Game. Comma and Period read back through it, Shift with them the first and the last. Backslash mutes one"


class Buffers:
    def __init__(self):
        self.lines = {b: [] for b in BUFFERS}
        self.pos = {b: -1 for b in BUFFERS}  # -1: past the newest, so Comma reads the newest
        self.current = 0
        self.muted = set()

    @property
    def name(self):
        return BUFFERS[self.current]

    def add(self, buffer, text, speak=True):
        """Keep a message, and say whether it should be spoken now."""
        if not text:
            return False
        for b in (buffer, "All"):
            self.lines[b].append(text)
            if len(self.lines[b]) > KEEP:
                del self.lines[b][: len(self.lines[b]) - KEEP]
                if self.pos[b] >= 0:
                    self.pos[b] = max(0, self.pos[b] - 1)
        return speak and not self.quiet(buffer)

    def quiet(self, buffer):
        return buffer in self.muted or "All" in self.muted

    def describe(self):
        n = len(self.lines[self.name])
        muted = ", muted" if self.name in self.muted else ""
        what = "empty" if n == 0 else ("1 message" if n == 1 else f"{n} messages")
        return f"{self.name}{muted}, {what}"

    def switch(self, d):
        """Go to the next or previous buffer. Returns what to say and whether it hit an end."""
        to = self.current + d
        if to < 0 or to >= len(BUFFERS):
            return self.describe(), True
        self.current = to
        return self.describe(), False

    def toggle_mute(self):
        b = self.name
        if b in self.muted:
            self.muted.discard(b)
            return f"{b} unmuted."
        self.muted.add(b)
        return f"{b} muted. Its messages are kept but not spoken." if b != "All" else "All muted: nothing is spoken as it arrives."

    def step(self, d):
        """Read the previous (-1) or next (1) message. Returns (text, hit an end)."""
        lines = self.lines[self.name]
        if not lines:
            return f"{self.name} is empty.", True
        p = self.pos[self.name]
        if p < 0:
            p = len(lines)
        to = p + d
        if to < 0:
            self.pos[self.name] = 0
            return lines[0], True
        if to >= len(lines):
            self.pos[self.name] = len(lines) - 1
            return lines[-1], True
        self.pos[self.name] = to
        return lines[to], False

    def first_last(self, last):
        lines = self.lines[self.name]
        if not lines:
            return f"{self.name} is empty."
        self.pos[self.name] = len(lines) - 1 if last else 0
        return lines[self.pos[self.name]]


def key(app, key):
    """Handle a buffer key. True if it was one. Read back with interrupt, and never kept again."""
    b = app.buffers
    n = key.name
    if n not in ("[", "]", "\\", ",", "."):
        return False
    if key.repeat and n not in (",", "."):
        return True
    read = app.read_back
    if n in ("[", "]"):
        text, edge = b.switch(-1 if n == "[" else 1)
        app.ui("edge" if edge else "move")
        read(text)
    elif n == "\\":
        app.ui("off" if b.name not in b.muted else "on")
        read(b.toggle_mute())
    elif key.shift:
        app.ui("edge")
        read(b.first_last(n == "."))
    else:
        text, edge = b.step(-1 if n == "," else 1)
        if edge:
            app.ui("edge")
        read(text)
    return True
