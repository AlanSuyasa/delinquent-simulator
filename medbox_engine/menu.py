# SPDX-License-Identifier: GPL-3.0-or-later
"""Audio-game menus.

Up and Down move. Enter or Right opens or activates. Escape, or Left on an item that has no
value, goes back. On a value: Left and Right step it, Page Up and Page Down take big steps,
Home and End jump to the limits, and Enter on a number lets you type one. A letter jumps to
the next item starting with it.

A Menu is a scene. Items talk to the app only through `app.say`, `app.ui` (an interface
sound), `app.push` and `app.pop`, so the menus can be tested without sound or a window.
"""


def fmt_number(v, decimals):
    if decimals <= 0:
        return str(int(round(v)))
    return f"{v:.{decimals}f}"


class Item:
    label = ""
    adjustable = False  # Left and Right change it instead of going back

    def text(self):
        return self.label

    def activate(self, menu, app):
        pass

    def adjust(self, menu, app, direction, big=False):
        pass

    def jump(self, menu, app, to_end):
        pass


class Info(Item):
    """A line of text to read; Enter reads it again."""

    def __init__(self, label, get=None):
        self.label = label
        self.get = get

    def text(self):
        return self.get() if self.get else self.label

    def activate(self, menu, app):
        app.say(self.text())


class Action(Item):
    """Runs `fn(app)`. With `confirm`, asks a yes-or-no question first, and No is first."""

    def __init__(self, label, fn, confirm=None, sound="select"):
        self.label = label
        self.fn = fn
        self.confirm = confirm
        self.sound = sound

    def activate(self, menu, app):
        if self.confirm:
            def yes(app):
                app.pop(sound=False)
                self.run(app)

            def no(app):
                app.pop()

            app.push(Menu(self.confirm, [Action("No", no, sound=None), Action("Yes", yes, sound=None)]))
        else:
            self.run(app)

    def run(self, app):
        if self.sound:
            app.ui(self.sound)
        said = self.fn(app)
        if said:
            app.say(said)


class Submenu(Item):
    """Opens another menu, made fresh each time by `build()` so it shows current values."""

    def __init__(self, label, build, hint="menu"):
        self.label = label
        self.build = build
        self.hint = hint

    def text(self):
        return f"{self.label}, {self.hint}" if self.hint else self.label

    def activate(self, menu, app):
        child = self.build()
        if child.hotkeys is None:
            child.hotkeys = menu.hotkeys
        if child.holds is None:
            child.holds = menu.holds
        app.push(child)


class Toggle(Item):
    def __init__(self, label, get, set):
        self.label = label
        self.get = get
        self.set = set

    def state(self):
        return "on" if self.get() else "off"

    def text(self):
        return f"{self.label}, {self.state()}"

    def activate(self, menu, app):
        said = self.set(not self.get())
        app.ui("on" if self.get() else "off")
        app.say(said or self.state())


class Number(Item):
    adjustable = True

    def __init__(self, label, get, set, lo, hi, step=1.0, big_step=None, unit="", decimals=0):
        self.label = label
        self.get = get
        self.set = set
        self.lo, self.hi = lo, hi
        self.step = step
        self.big_step = big_step or step * 10
        self.unit = unit
        self.decimals = decimals

    def value_text(self):
        v = fmt_number(self.get(), self.decimals)
        return f"{v} {self.unit}" if self.unit else v

    def text(self):
        return f"{self.label}, {self.value_text()}"

    def put(self, app, v, prefix=""):
        """Set a value; says it back, or plays the limit sound if nothing moved."""
        before = self.get()
        v = max(self.lo, min(self.hi, v))
        said = self.set(v)
        after = self.get()
        if abs(after - before) < 1e-9:
            app.ui("limit")
        else:
            app.ui("adjust")
        app.say(prefix + (said or self.value_text()))

    def adjust(self, menu, app, direction, big=False):
        step = self.big_step if big else self.step
        v = self.get() + direction * step
        # Land on the step grid, so 4.95 + 0.1 doesn't end up 5.05000001.
        if self.step > 0:
            v = round(v / self.step) * self.step
        self.put(app, v)

    def jump(self, menu, app, to_end):
        self.put(app, self.hi if to_end else self.lo)

    def activate(self, menu, app):
        app.push(NumberEntry(self))


class Choice(Item):
    adjustable = True

    def __init__(self, label, get, set, choices):
        self.label = label
        self.get = get
        self.set = set
        self.choices = list(choices)

    def index(self):
        return max(0, min(len(self.choices) - 1, int(round(self.get()))))

    def value_text(self):
        return self.choices[self.index()] if self.choices else ""

    def text(self):
        return f"{self.label}, {self.value_text()}"

    def put(self, app, i):
        said = self.set(i)
        app.ui("adjust")
        app.say(said or self.value_text())

    def adjust(self, menu, app, direction, big=False):
        i = self.index() + direction
        if i < 0 or i >= len(self.choices):
            app.ui("limit")
            app.say(self.value_text())
        else:
            self.put(app, i)

    def jump(self, menu, app, to_end):
        self.put(app, len(self.choices) - 1 if to_end else 0)

    def activate(self, menu, app):
        """A list of the choices, starting on the current one."""

        def pick(i):
            def fn(app):
                app.pop(sound=False)
                self.put(app, i)

            return fn

        items = [Action(c, pick(i), sound=None) for i, c in enumerate(self.choices)]
        app.push(Menu(self.label, items, start=self.index()))


class Menu:
    """A list of items. `hotkeys` maps a key name to fn(app). `holds` maps a key name to
    (pressed, released) functions, for keys you hold, like Backspace to breathe in.
    Submenus share both."""

    def __init__(self, title, items, start=0, hotkeys=None, on_escape=None, intro=None, holds=None):
        self.title = title
        self.items = items
        self.pos = max(0, min(start, len(items) - 1)) if items else 0
        self.hotkeys = hotkeys
        self.holds = holds
        self.on_escape = on_escape  # fn(app) instead of going back
        self.intro = intro  # said after the title when the menu opens

    # Scene interface ---------------------------------------------------------------------

    def enter(self, app):
        parts = [self.title]
        if self.intro:
            parts.append(self.intro)
        if self.items:
            parts.append(self.items[self.pos].text())
        app.say(" ".join(p if p[-1:] in ".?!:" else p + "." for p in parts[:-1]) + " " + parts[-1] if len(parts) > 1 else parts[0])

    def resume(self, app):
        """Back from a submenu: read where we are."""
        if self.items:
            app.say(self.items[self.pos].text())

    def update(self, app, dt):
        pass

    def key_up(self, app, key):
        if self.holds and key.name in self.holds:
            self.holds[key.name][1](app)

    def key(self, app, key):
        if self.holds and key.name in self.holds:
            if not key.repeat:
                self.holds[key.name][0](app)
            return
        if self.hotkeys and key.name in self.hotkeys:
            self.hotkeys[key.name](app)
            return
        if not self.items:
            if key.name == "escape":
                self.back(app)
            return
        item = self.items[self.pos]
        n = key.name
        if n == "up":
            self.move(app, -1)
        elif n == "down":
            self.move(app, 1)
        elif n == "home" and not item.adjustable:
            self.move_to(app, 0)
        elif n == "end" and not item.adjustable:
            self.move_to(app, len(self.items) - 1)
        elif n in ("return", "enter", "space"):
            item.activate(self, app)
        elif n == "right":
            if item.adjustable:
                item.adjust(self, app, 1)
        elif n == "left":
            if item.adjustable:
                item.adjust(self, app, -1)
        elif n == "page up" and item.adjustable:
            item.adjust(self, app, 1, big=True)
        elif n == "page down" and item.adjustable:
            item.adjust(self, app, -1, big=True)
        elif n == "home":
            item.jump(self, app, False)
        elif n == "end":
            item.jump(self, app, True)
        elif n == "escape":
            self.back(app)
        elif key.char and key.char.isalnum() and not key.ctrl:
            self.letter(app, key.char.lower())

    # -------------------------------------------------------------------------------------

    def back(self, app):
        if self.on_escape:
            self.on_escape(app)
        else:
            app.pop()

    def move(self, app, d):
        p = self.pos + d
        if p < 0 or p >= len(self.items):
            app.ui("edge")
            app.say(self.items[self.pos].text())
            return
        self.pos = p
        app.ui("move")
        app.say(self.items[p].text())

    def move_to(self, app, p):
        if p == self.pos:
            app.ui("edge")
        else:
            self.pos = p
            app.ui("move")
        app.say(self.items[self.pos].text())

    def letter(self, app, c):
        n = len(self.items)
        for k in range(1, n + 1):
            i = (self.pos + k) % n
            if self.items[i].label.lower().startswith(c):
                self.pos = i
                app.ui("move")
                app.say(self.items[i].text())
                return
        app.ui("edge")


class NumberEntry:
    """Type a number for a Number item. Enter sets it, Escape cancels."""

    def __init__(self, item):
        self.item = item
        self.text = ""

    def enter(self, app):
        lo = fmt_number(self.item.lo, self.item.decimals)
        hi = fmt_number(self.item.hi, self.item.decimals)
        app.say(f"Type {self.item.label.lower()}, from {lo} to {hi}, then Enter. Now {self.item.value_text()}.")

    def resume(self, app):
        pass

    def update(self, app, dt):
        pass

    def key_up(self, app, key):
        pass

    def key(self, app, key):
        n = key.name
        if n in ("return", "enter"):
            try:
                v = float(self.text)
            except ValueError:
                app.ui("error")
                app.say("Not a number. Type again, or Escape to cancel." if self.text else "Nothing typed. Escape to cancel.")
                self.text = ""
                return
            app.pop(sound=False)
            prefix = ""
            if v < self.item.lo:
                prefix = "Too low, so the lowest: "
            elif v > self.item.hi:
                prefix = "Too high, so the highest: "
            self.item.put(app, v, prefix)
        elif n == "escape":
            app.pop()
            app.say("Cancelled. " + self.item.text())
        elif n == "backspace":
            if self.text:
                gone = self.text[-1]
                self.text = self.text[:-1]
                app.ui("type")
                app.say(say_char(gone))
            else:
                app.ui("edge")
        elif key.char and (key.char.isdigit() or key.char in ".-,"):
            c = "." if key.char == "," else key.char
            self.text += c
            app.ui("type")
            app.say(say_char(c))
        elif n in ("up", "down", "f2"):
            app.say(self.text or "Nothing typed.")


def say_char(c):
    return {".": "point", "-": "minus", " ": "space"}.get(c, c)


def clipboard():
    """The text on the clipboard, or ""."""
    try:
        import pygame

        if pygame.display.get_init():
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            text = pygame.scrap.get_text()
            if text:
                return text
    except Exception:
        pass
    try:  # Windows, without a window
        import ctypes

        user, kernel = ctypes.windll.user32, ctypes.windll.kernel32
        user.GetClipboardData.restype = kernel.GlobalLock.restype = ctypes.c_void_p
        user.GetClipboardData.argtypes = [ctypes.c_uint]
        kernel.GlobalLock.argtypes = kernel.GlobalUnlock.argtypes = [ctypes.c_void_p]
        if not user.OpenClipboard(None):
            return ""
        try:
            handle = user.GetClipboardData(13)  # CF_UNICODETEXT
            if not handle:
                return ""
            at = kernel.GlobalLock(handle)
            try:
                return ctypes.wstring_at(at) if at else ""
            finally:
                kernel.GlobalUnlock(handle)
        finally:
            user.CloseClipboard()
    except Exception:
        return ""


def word_at(text, i):
    """The word the cursor is in, or the one after it."""
    while i < len(text) and text[i] == " ":
        i += 1
    j = i
    while j < len(text) and text[j] != " ":
        j += 1
    return text[i:j]


class TextEntry:
    """An edit box: type a line of text. Enter gives it to `done(app, text)`, Escape cancels.
    Left and Right move by a letter and Control with them by a word, Home and End to the ends,
    Backspace and Delete take a letter out (Control with Backspace a word), Control+V pastes,
    and Up, Down or F2 read what you have typed. With `keep_open`, the box stays open and
    empties after each Enter, for typing one message after another; `done` then decides what to say."""

    def __init__(self, prompt, done, text="", cancel=None, keep_open=False, allow_empty=False, hotkeys=None):
        self.prompt = prompt
        self.done = done
        self.text = text
        self.cancel = cancel
        self.keep_open = keep_open
        self.allow_empty = allow_empty
        self.hotkeys = hotkeys or {}
        self.pos = len(text)  # the cursor: how many letters are before it
        self.had = text

    def enter(self, app):
        app.say(self.prompt + (f" Now: {self.text}" if self.text else ""))

    def resume(self, app):
        app.say(self.prompt)

    def update(self, app, dt):
        pass

    def key_up(self, app, key):
        pass

    def put(self, text, pos):
        self.text, self.pos, self.had = text, max(0, min(len(text), pos)), text

    def here(self, app):
        """Say the letter under the cursor."""
        app.say(say_char(self.text[self.pos]) if self.pos < len(self.text) else "blank")

    def key(self, app, key):
        n = key.name
        if self.text != self.had:  # somebody changed it from outside: the cursor goes to the end
            self.put(self.text, len(self.text))
        if n in self.hotkeys:
            self.hotkeys[n](app)
            return
        text, i = self.text, self.pos
        if n in ("return", "enter"):
            text = self.text.strip()
            if not text and not self.allow_empty:
                app.ui("error")
                app.say("Nothing typed. Escape to cancel.")
                return
            if self.keep_open:
                self.put("", 0)
            else:
                app.pop(sound=False)
            said = self.done(app, text)
            if said:
                app.say(said)
        elif n == "escape":
            app.pop()
            if self.cancel:
                self.cancel(app)
        elif n == "v" and key.ctrl:
            pasted = " ".join(clipboard().split())
            if not pasted:
                app.ui("edge")
                app.say("Nothing to paste.")
                return
            self.put(text[:i] + pasted + text[i:], i + len(pasted))
            app.ui("type")
            app.say(pasted)
        elif n == "backspace":
            if i == 0:
                app.ui("edge")
                return
            j = i - 1
            if key.ctrl:
                j = len(text[:i].rstrip())
                while j > 0 and text[j - 1] != " ":
                    j -= 1
            gone = text[j:i]
            self.put(text[:j] + text[i:], j)
            app.ui("type")
            app.say(say_char(gone) if len(gone) == 1 else gone.strip() or "space")
        elif n == "delete":
            if i >= len(text):
                app.ui("edge")
                app.say("blank")
                return
            self.put(text[:i] + text[i + 1 :], i)
            app.ui("type")
            self.here(app)
        elif n in ("left", "right"):
            if key.ctrl:
                j = i
                if n == "right":
                    while j < len(text) and text[j] != " ":
                        j += 1
                    while j < len(text) and text[j] == " ":
                        j += 1
                else:
                    while j > 0 and text[j - 1] == " ":
                        j -= 1
                    while j > 0 and text[j - 1] != " ":
                        j -= 1
            else:
                j = i + (1 if n == "right" else -1)
            if j < 0 or j > len(text) or j == i:
                app.ui("edge")
                self.here(app)
                return
            self.pos = j
            if key.ctrl:
                app.say(word_at(text, j) or "blank")
            else:
                self.here(app)
        elif n == "home":
            self.pos = 0
            self.here(app)
        elif n == "end":
            self.pos = len(text)
            app.say("blank")
        elif n in ("up", "down", "f2"):
            app.say(self.text or "Nothing typed.")
        elif key.char and not key.ctrl:
            self.put(text[:i] + key.char + text[i:], i + 1)
            app.ui("type")
            app.say(say_char(key.char))
