"""Terminal engine for the screensaver: colours, the Scene contract, input, and the frame loop.

A scene lives in scenes/<name>.py, subclasses Scene, and ends with `SCENE = TheClass`.
"""

import os
import random
import re
import shutil
import sys
import time

BANNER_SECONDS = 7.0
ARROW_LETTERS = {"A": "up", "B": "down", "C": "right", "D": "left"}
ARROW_CODES = {37: "left", 38: "up", 39: "right", 40: "down"}


def rgb(r, g, b):
    """Pack a colour into the int the engine expects. Components are 0..255."""
    return (int(r) << 16) | (int(g) << 8) | int(b)


def shade(c, k):
    """Multiply a colour's brightness by k, clamped at 255."""
    return rgb(
        min(255, ((c >> 16) & 255) * k),
        min(255, ((c >> 8) & 255) * k),
        min(255, (c & 255) * k),
    )


def mix(a, b, t):
    """Blend colour a toward colour b; t=0 gives a, t=1 gives b."""
    return rgb(
        ((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t,
        ((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t,
        (a & 255) * (1 - t) + (b & 255) * t,
    )


class Scene:
    """Base class for one screensaver scene.

    name  short title shown in the banner.
    keys  one-line summary of the scene's own controls, shown in the banner.

    The engine owns left/right (switch scene), Tab, p, h, ?, q, Esc. Everything else,
    including "up", "down" and " ", is passed to key().
    """

    name = "scene"
    keys = ""
    # (width, height) of one character cell in pixels, set before resize() by a
    # host that can draw graphics(); None in a terminal.
    cell = None

    def __init__(self, rng):
        """rng is a random.Random; use it for all randomness."""
        self.rng = rng
        self.cols = 0
        self.rows = 0

    def resize(self, cols, rows):
        """Called before the first frame and whenever the terminal size changes.

        May be called many times; keep the state that still makes sense.
        """
        self.cols, self.rows = cols, rows

    def step(self, dt):
        """Advance the simulation by dt seconds (not called while paused)."""

    def compose(self):
        """Return (chars, fgs, bgs): three fresh lists of `rows` lists of `cols` items.

        chars holds single printable ASCII characters, fgs and bgs hold rgb() ints.
        The engine may modify the returned lists.
        """
        raise NotImplementedError

    def graphics(self):
        """Optional: shapes and text to draw in pixels over the frame compose() just returned.

        Only called while `cell` is set, right after compose(). Positions are pixels
        from the top left of the grid, so cell (col, row) starts at (col * cell[0],
        row * cell[1]). Colours are 0xAARRGGBB. Each item is one of:

          ("rect", x, y, wide, tall, colour)
          ("line", x0, y0, x1, y1, colour, width)      round ends
          ("disc", x, y, radius, colour)
          ("ring", x, y, radius, colour, width)
          ("poly", [(x, y), ...], colour)              filled
          ("path", [(x, y), ...], colour, width)       closed outline
          ("glow", x, y, radiusX, radiusY, colour)     soft light, full at the middle
          ("text", x, baseline, [(string, colour), ...], size, align, bold)

        Text is one line of runs set end to end; align 0 starts it at x, 1 centres
        it on x, 2 ends it at x; size is the height of the font's em in pixels.
        A scene must still read well without it: a terminal never draws it.
        """
        return []

    def key(self, key):
        """Handle a key: a lowercase character, or "up" / "down"."""

    def click(self, col, row, button):
        """Handle a mouse click at a cell. button is 1 for left, 2 for right."""

    def features(self):
        """Optional: the elements draw mode walks through, in order.

        Each entry is (owner, method name) or (owner, method name, dirty flag name).
        owner.method must draw one kind of element while compose() runs; owner can
        be the scene, or a class whose instances compose() draws. When the method
        only runs while a cached layer is rebuilt, name the scene attribute that
        forces the rebuild as the dirty flag. Return [] to show the whole frame.
        """
        return []


BANNER_COLOUR = rgb(205, 225, 230)

FG_CODES = {}
BG_CODES = {}


def encode_row(chars, fgs, bgs):
    parts = []
    curFg = curBg = -1
    for ch, fg, bg in zip(chars, fgs, bgs):
        if bg != curBg:
            code = BG_CODES.get(bg)
            if code is None:
                code = BG_CODES[bg] = "\x1b[48;2;%d;%d;%dm" % (bg >> 16, (bg >> 8) & 255, bg & 255)
            parts.append(code)
            curBg = bg
        if ch != " " and fg != curFg:
            code = FG_CODES.get(fg)
            if code is None:
                code = FG_CODES[fg] = "\x1b[38;2;%d;%d;%dm" % (fg >> 16, (fg >> 8) & 255, fg & 255)
            parts.append(code)
            curFg = fg
        parts.append(ch)
    return "".join(parts)


def enable_windows_vt():
    if os.name != "nt":
        return
    import ctypes

    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)
    mode = ctypes.c_ulong()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)


MOUSE_PATTERN = re.compile(r"\x1b\[<(\d+);(\d+);(\d+)([Mm])")
ARROW_PATTERN = re.compile(r"\x1b[\[O]([ABCD])")
ESCAPE_PATTERN = re.compile(r"\x1b[\[O][0-9;?]*[A-Za-z~]")


class Input:
    """Non-blocking keyboard and mouse events.

    poll() returns a list of ("key", key) and ("click", column, row, button).
    key is a character or "up" / "down" / "left" / "right"; button is 1 for
    left and 2 for right.
    """

    def __enter__(self):
        self.saved = None
        self.handle = None
        if os.name == "nt":
            self.open_windows()
        elif sys.stdin.isatty():
            import termios
            import tty

            self.saved = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())
            sys.stdout.write("\x1b[?1000h\x1b[?1006h")
        return self

    def __exit__(self, *exc):
        if self.handle is not None:
            self.kernel.SetConsoleMode(self.handle, self.saved)
        elif self.saved is not None:
            import termios

            sys.stdout.write("\x1b[?1006l\x1b[?1000l")
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.saved)

    def open_windows(self):
        import ctypes
        from ctypes import wintypes

        class KeyEvent(ctypes.Structure):
            _fields_ = [
                ("down", wintypes.BOOL),
                ("repeat", wintypes.WORD),
                ("vk", wintypes.WORD),
                ("scan", wintypes.WORD),
                ("char", wintypes.WCHAR),
                ("control", wintypes.DWORD),
            ]

        class MouseEvent(ctypes.Structure):
            _fields_ = [
                ("x", wintypes.SHORT),
                ("y", wintypes.SHORT),
                ("buttons", wintypes.DWORD),
                ("control", wintypes.DWORD),
                ("flags", wintypes.DWORD),
            ]

        class Event(ctypes.Union):
            _fields_ = [("key", KeyEvent), ("mouse", MouseEvent)]

        class Record(ctypes.Structure):
            _fields_ = [("type", wintypes.WORD), ("event", Event)]

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetStdHandle.restype = wintypes.HANDLE
        kernel.GetStdHandle.argtypes = [wintypes.DWORD]
        kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.GetNumberOfConsoleInputEvents.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel.ReadConsoleInputW.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(Record),
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
        ]
        handle = kernel.GetStdHandle(wintypes.DWORD(-10 & 0xFFFFFFFF))
        mode = wintypes.DWORD()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            return
        self.kernel = kernel
        self.ctypes = ctypes
        self.record = Record
        self.handle = handle
        self.saved = mode.value
        # processed input (Ctrl+C) + window + mouse + extended flags, with quick edit off
        kernel.SetConsoleMode(handle, 0x0001 | 0x0008 | 0x0010 | 0x0080)

    def poll(self):
        if self.handle is not None:
            return self.poll_windows()
        if self.saved is None:
            return []
        import select

        fd = sys.stdin.fileno()
        data = ""
        while select.select([fd], [], [], 0)[0]:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            data += chunk.decode("utf-8", "ignore")
        events = []
        for button, x, y, kind in MOUSE_PATTERN.findall(data):
            code = int(button)
            if kind == "M" and code & 0x60 == 0 and code & 3 in (0, 2):
                events.append(("click", int(x) - 1, int(y) - 1, 1 if code & 3 == 0 else 2))
        data = MOUSE_PATTERN.sub("", data)
        events.extend(("key", ARROW_LETTERS[letter]) for letter in ARROW_PATTERN.findall(data))
        data = ESCAPE_PATTERN.sub("", data)
        events.extend(("key", ch) for ch in data)
        return events

    def poll_windows(self):
        ctypes = self.ctypes
        count = ctypes.c_ulong()
        events = []
        if not self.kernel.GetNumberOfConsoleInputEvents(self.handle, ctypes.byref(count)) or not count.value:
            return events
        records = (self.record * count.value)()
        got = ctypes.c_ulong()
        if not self.kernel.ReadConsoleInputW(self.handle, records, count.value, ctypes.byref(got)):
            return events
        for record in records[: got.value]:
            if record.type == 1:
                key = record.event.key
                if not key.down:
                    continue
                if key.char != "\x00":
                    events.append(("key", key.char))
                elif key.vk in ARROW_CODES:
                    events.append(("key", ARROW_CODES[key.vk]))
            elif record.type == 2:
                mouse = record.event.mouse
                if mouse.flags == 0 and mouse.buttons & 3:
                    events.append(("click", mouse.x, mouse.y, 1 if mouse.buttons & 1 else 2))
        return events


PANEL_BG = rgb(12, 14, 20)
PANEL_FG = rgb(150, 160, 172)
PANEL_NUMBER = rgb(84, 92, 106)
PANEL_HIT_BG = rgb(24, 44, 34)
PANEL_HIT_FG = rgb(160, 235, 160)
PANEL_TITLE_BG = rgb(40, 48, 66)
PANEL_TITLE_FG = rgb(225, 232, 240)
PANEL_DONE_FG = rgb(96, 150, 108)
PANEL_TODO_FG = rgb(104, 112, 124)
PANEL_TRAIL_FG = rgb(132, 206, 144)
PANEL_TRAIL_BG = rgb(16, 30, 24)
PANEL_COUNT_FG = rgb(240, 190, 90)
PANEL_MIN_ROWS = 8

DRAW_DIM = 0.4
DRAW_PEN_FG = rgb(24, 20, 12)
DRAW_PEN_BG = rgb(255, 210, 96)
DRAW_TODO_FG = rgb(80, 132, 170)
DRAW_LINE_SECONDS = 0.28
DRAW_STEP_SECONDS = 0.12
DRAW_STEP_BUDGET = 90
DRAW_TRAIL = 3
DRAW_TRACE_CAP = 20000
DRAW_MIN_SECONDS = 3.0
DRAW_MAX_SECONDS = 14.0
DRAW_HOLD_SECONDS = 2.5
DRAW_MISSING_SECONDS = 0.6
DRAW_REACH = 2


class CodePanel:
    """Bottom panel that shows the source code behind what just happened.

    While it is on, every key or click handed to a scene is traced, and the
    panel shows the scene function that handled it with the executed lines
    highlighted. Between inputs it shows the scene's step().
    """

    MODES = ("off", "code", "draw")

    def __init__(self):
        self.mode = "off"
        self.title = ""
        self.lines = []
        self.top = 1
        self.end = 0
        self.hit = set()
        self.done = set()
        self.cursor = None
        self.trail = set()
        self.counts = {}
        self.side = "bottom"
        self.cache = {}

    @property
    def on(self):
        """True while key and click handlers are traced."""
        return self.mode == "code"

    def source(self, filename):
        """Return the lines of a source file, or [] when it cannot be found."""
        if filename not in self.cache:
            base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            name = os.path.basename(filename)
            lines = []
            for path in (filename, os.path.join(base, "scenes", name), os.path.join(base, name)):
                try:
                    with open(path, encoding="utf-8") as handle:
                        lines = handle.read().splitlines()
                    break
                except OSError:
                    continue
            self.cache[filename] = lines
        return self.cache[filename]

    def show(self, code, hit, label):
        """Display one function. hit is the set of line numbers that ran."""
        lines = self.source(code.co_filename)
        start = code.co_firstlineno
        end = start
        if 0 < start <= len(lines):
            indent = len(lines[start - 1]) - len(lines[start - 1].lstrip())
            for number in range(start + 1, len(lines) + 1):
                text = lines[number - 1]
                if text.strip() and len(text) - len(text.lstrip()) <= indent:
                    break
                if text.strip():
                    end = number
        inside = [number for number in hit if number > start]
        self.lines = lines
        self.top = max(start, min(inside) - 2) if inside else start
        self.end = end
        self.hit = set(hit)
        self.done = set()
        self.cursor = None
        self.trail = set()
        self.counts = {}
        folder = os.path.basename(os.path.dirname(code.co_filename))
        name = os.path.basename(code.co_filename)
        where = "%s/%s" % (folder, name) if folder else name
        self.title = " %s:%d  %s()  <- %s " % (where, start, code.co_name, label)

    def idle(self, scene):
        self.show(type(scene).step.__code__, set(), "runs every frame")

    def toggle(self, scene):
        """Cycle off, code (trace input), draw (walk through an element's drawing)."""
        self.mode = self.MODES[(self.MODES.index(self.mode) + 1) % len(self.MODES)]
        self.side = "bottom"
        if self.mode == "code":
            self.idle(scene)

    def span(self, code):
        """Return (first line, last non-blank line) of a function in its source file."""
        lines = self.source(code.co_filename)
        start = code.co_firstlineno
        end = start
        if 0 < start <= len(lines):
            indent = len(lines[start - 1]) - len(lines[start - 1].lstrip())
            for number in range(start + 1, len(lines) + 1):
                text = lines[number - 1]
                if text.strip() and len(text) - len(text.lstrip()) <= indent:
                    break
                if text.strip():
                    end = number
        return lines, start, end

    def call(self, scene, handler, args, label):
        """Run a scene's input handler; when the panel is on, show the code it ran."""
        if not self.on:
            handler(*args)
            return
        sceneFile = type(scene).step.__code__.co_filename
        order = []
        ran = {}
        parent = {}

        def local(frame, event, arg):
            if event == "line":
                ran[frame.f_code].add(frame.f_lineno)
            return local

        def tracer(frame, event, arg):
            code = frame.f_code
            if code.co_filename != sceneFile:
                return None
            if code not in ran:
                ran[code] = set()
                order.append(code)
                parent[code] = frame.f_back.f_code if frame.f_back else None
            return local

        sys.settrace(tracer)
        try:
            handler(*args)
        finally:
            sys.settrace(None)
        if not order:
            return
        # The handler usually looks things up first and acts last, so show the
        # last function it called directly that did real work.
        entry = order[0]
        chosen = entry
        for code in order[1:]:
            if parent[code] is entry and len(ran[code]) >= 3 and not code.co_name.startswith("<"):
                chosen = code
        if chosen is not entry:
            label = "%s via %s()" % (label, entry.co_name)
        self.show(chosen, ran[chosen], label)

    def height(self, rows):
        if self.mode == "off" or rows < PANEL_MIN_ROWS:
            return 0
        return max(5, rows // 3)

    def draw(self, chars, fgs, bgs):
        rows = len(chars)
        cols = len(chars[0]) if rows else 0
        tall = self.height(rows)
        if not tall or not cols:
            return
        first = 0 if self.side == "top" else rows - tall
        for i in range(tall):
            y = first + i
            number = self.top + i - 1
            if i == 0:
                text, fg, bg, digits = self.title, PANEL_TITLE_FG, PANEL_TITLE_BG, 0
            elif not self.lines:
                text = "      source file not found" if i == 1 else ""
                fg, bg, digits = PANEL_FG, PANEL_BG, 0
            elif number <= self.end:
                marker = ">" if number == self.cursor else " "
                text = "%5d%s %s" % (number, marker, self.lines[number - 1])
                marked = number in self.hit or number == self.cursor
                trailing = not marked and number in self.trail
                if marked:
                    fg = PANEL_HIT_FG
                elif trailing:
                    fg = PANEL_TRAIL_FG
                elif number in self.done:
                    fg = PANEL_DONE_FG
                elif self.cursor is not None:
                    fg = PANEL_TODO_FG
                else:
                    fg = PANEL_FG
                bg = PANEL_HIT_BG if marked else (PANEL_TRAIL_BG if trailing else PANEL_BG)
                digits = 5
            else:
                text, fg, bg, digits = "", PANEL_FG, PANEL_BG, 0
            count = self.counts.get(number) if 0 < i and number <= self.end else None
            note = "loop %d/%d " % count if count else ""
            room = cols - len(note)
            if note and len(text.rstrip()) + 2 <= room:
                text = text[:room].ljust(room) + note
            else:
                note = ""
            text = text[:cols].ljust(cols)
            chars[y] = [ch if " " <= ch <= "~" else "?" for ch in text]
            fgs[y] = [PANEL_NUMBER] * digits + [fg] * (cols - digits - len(note)) + [PANEL_COUNT_FG] * len(note)
            bgs[y] = [bg] * cols


def _noop(*args, **kwargs):
    return None


class DimCache(dict):
    """Maps a colour to its dimmed version, computing each one once."""

    def __missing__(self, colour):
        dim = self[colour] = shade(colour, DRAW_DIM)
        return dim


class DrawTour:
    """Walks through the function that draws one element, line by line.

    A scene lists its elements with features(), returning entries of
    (owner, method name) or (owner, method name, dirty flag name). The element's
    cells are found by composing the frame twice, once with that method replaced
    by a no-op; the cells that differ are the element. The element then appears
    cell by cell in reading order while the code panel's cursor walks down the
    method. The pacing is for show, it does not follow real execution.
    """

    def __init__(self):
        self.rows = 0
        self.dim = DimCache()
        self.reset()

    def reset(self):
        self.index = 0
        self.clock = 0.0
        self.missing = 0.0
        self.centre = None
        self.kind = None
        self.last = {}
        self.seq = None
        self.play = None

    def next(self):
        self.index += 1
        self.clock = 0.0
        self.missing = 0.0
        if self.centre is not None:
            self.last[self.kind] = self.centre
        self.centre = None
        self.seq = None
        self.play = None

    def entries(self, scene):
        hook = getattr(scene, "features", None)
        if hook is None:
            return []
        try:
            return [entry for entry in hook() if hasattr(entry[0], entry[1])]
        except Exception:
            return []

    def measure(self, scene, entry, target=None):
        """Return (full frame, frame without the element, executed lines).

        The frame without the element is None on failure. When target is a code
        object, the line numbers it executes during the full frame are recorded,
        in order, for its longest call; otherwise the list is empty.
        """
        owner, name = entry[0], entry[1]
        dirty = entry[2] if len(entry) > 2 else None
        rng = getattr(scene, "rng", None)
        state = rng.getstate() if isinstance(rng, random.Random) else None
        if dirty:
            setattr(scene, dirty, True)
        calls = []
        if target is not None:

            def local(frame, event, arg):
                if event == "line" and len(calls[-1]) < DRAW_TRACE_CAP:
                    calls[-1].append(frame.f_lineno)
                return local

            def tracer(frame, event, arg):
                if frame.f_code is target:
                    calls.append([])
                    return local
                return None

            sys.settrace(tracer)
            try:
                full = scene.compose()
            finally:
                sys.settrace(None)
        else:
            full = scene.compose()
        if state is not None:
            rng.setstate(state)
        own = name in vars(owner)
        saved = vars(owner).get(name)
        bare = None
        try:
            setattr(owner, name, _noop)
            if dirty:
                setattr(scene, dirty, True)
            bare = scene.compose()
        except Exception:
            bare = None
        finally:
            if own:
                setattr(owner, name, saved)
            else:
                delattr(owner, name)
            if dirty:
                setattr(scene, dirty, True)
        return full, bare, max(calls, key=len) if calls else []

    def pick(self, cells):
        """Group differing cells into clusters and keep the one being followed."""
        left = set(cells)
        groups = []
        while left:
            seed = left.pop()
            group = [seed]
            queue = [seed]
            while queue:
                y, x = queue.pop()
                for dy in range(-DRAW_REACH, DRAW_REACH + 1):
                    for dx in range(-DRAW_REACH, DRAW_REACH + 1):
                        other = (y + dy, x + dx)
                        if other in left:
                            left.remove(other)
                            group.append(other)
                            queue.append(other)
            groups.append(group)
        if not groups:
            return []

        def centre(group):
            return (sum(y for y, _ in group) / len(group), sum(x for _, x in group) / len(group))

        best = max(groups, key=len)
        previous = self.last.get(self.kind)
        if self.centre is None and previous is not None:
            # a new round: prefer a different element of the same kind
            ly, lx = previous
            fresh = [g for g in groups if len(g) >= 3 and abs(centre(g)[0] - ly) * 2 + abs(centre(g)[1] - lx) > 8]
            if fresh:
                best = max(fresh, key=len)
        if self.centre is not None:
            near = [g for g in groups if len(g) >= 3]
            if near:
                cy, cx = self.centre
                best = min(near, key=lambda g: abs(centre(g)[0] - cy) * 2 + abs(centre(g)[1] - cx))
        self.centre = centre(best)
        return sorted(best)

    def compose(self, scene, dt, panel, rows):
        """Return the frame for draw mode and point the code panel at the method."""
        self.rows = rows
        entries = self.entries(scene)
        if not entries:
            chars, fgs, bgs = scene.compose()
            code = type(scene).compose.__code__
            self.seq = self.play = None
            self.walk(panel, code, "the whole frame", 1, 1, 0, True, 0, 0)
            return chars, fgs, bgs
        entry = entries[self.index % len(entries)]
        owner, name = entry[0], entry[1]
        method = getattr(owner, name)
        code = getattr(method, "__func__", method).__code__
        self.kind = code
        full, bare, seq = self.measure(scene, entry, code if self.seq is None else None)
        if self.seq is None:
            lines, start, end = panel.span(code)
            seq = [n for n in seq if start <= n <= end]
            if not seq:
                seq = [n for n in range(start, end + 1) if n <= len(lines) and lines[n - 1].strip()]
            headers = {n for n in set(seq) if lines[n - 1].lstrip().startswith(("for ", "while "))}
            self.seq = seq
            self.play = self.plan(seq, headers)
        if bare is None:
            self.next()
            return full
        chars, fgs, bgs = full
        bareCh, bareFg, bareBg = bare
        cells = []
        for y in range(len(chars)):
            chRow, fgRow, bgRow = chars[y], fgs[y], bgs[y]
            if chRow == bareCh[y] and fgRow == bareFg[y] and bgRow == bareBg[y]:
                continue
            oCh, oFg, oBg = bareCh[y], bareFg[y], bareBg[y]
            cells.extend(
                (y, x)
                for x in range(len(chRow))
                if chRow[x] != oCh[x] or fgRow[x] != oFg[x] or bgRow[x] != oBg[x]
            )
        cells = self.pick(cells)
        if not cells:
            self.missing += dt
            if self.missing > DRAW_MISSING_SECONDS:
                self.next()
            return full
        self.missing = 0.0
        self.place(panel, cells, rows)
        tall = panel.height(rows)
        hidden = range(0, tall) if panel.side == "top" else range(rows - tall, rows)
        if all(y in hidden for y, _ in cells):
            self.missing += dt
            if self.missing > DRAW_MISSING_SECONDS:
                self.next()

        play = self.play or [0]
        duration = max(DRAW_MIN_SECONDS, len(play) * DRAW_STEP_SECONDS)
        self.clock += dt
        if self.clock > duration + DRAW_HOLD_SECONDS:
            self.next()
            play = [0]
        step = min(len(play) - 1, int(self.clock / DRAW_STEP_SECONDS))
        finished = self.clock >= duration or self.seq is None
        if finished:
            drawn = len(cells)
        else:
            drawn = int((play[step] + 1) / len(self.seq) * len(cells))

        dim = self.dim.__getitem__
        outCh = [row[:] for row in bareCh]
        outFg = [list(map(dim, row)) for row in bareFg]
        outBg = [list(map(dim, row)) for row in bareBg]
        for i, (y, x) in enumerate(cells):
            if i < drawn:
                outCh[y][x] = chars[y][x]
                outFg[y][x] = fgs[y][x]
                outBg[y][x] = bgs[y][x]
            elif i == drawn and not finished:
                ch = chars[y][x]
                outCh[y][x] = ch if ch != " " else "#"
                outFg[y][x] = DRAW_PEN_FG
                outBg[y][x] = DRAW_PEN_BG
            elif (x + y) % 2 == 0:
                outCh[y][x] = "."
                outFg[y][x] = DRAW_TODO_FG
        if name.startswith("draw_"):
            label = name[5:]
        elif isinstance(owner, type):
            label = owner.__name__.lower()
        else:
            label = name
        self.walk(panel, code, label.replace("_", " "), self.index % len(entries) + 1, len(entries), step, finished, drawn, len(cells))
        return outCh, outFg, outBg

    def place(self, panel, cells, rows):
        """Move the panel to the top or bottom, whichever hides less of the element."""
        tall = panel.height(rows)
        if not tall:
            return
        below = sum(1 for y, _ in cells if y >= rows - tall)
        above = sum(1 for y, _ in cells if y < tall)
        current = below if panel.side == "bottom" else above
        other = above if panel.side == "bottom" else below
        if other < current:
            panel.side = "top" if panel.side == "bottom" else "bottom"

    def plan(self, seq, headers):
        """Choose the recorded steps to play, one line at a time.

        Short runs play in full. Long ones play whole loop passes from the start
        and from the end, and skip the passes in between.
        """
        total = len(seq)
        if total <= DRAW_STEP_BUDGET:
            return list(range(total))
        bounds = sorted({0, total} | {i for i, n in enumerate(seq) if n in headers})
        headWant = int(DRAW_STEP_BUDGET * 0.6)
        tailWant = DRAW_STEP_BUDGET - headWant
        headEnd = next((b for b in bounds if b >= headWant), total)
        if headEnd > DRAW_STEP_BUDGET * 0.8:
            headEnd = headWant
        tailStart = next((b for b in reversed(bounds) if total - b >= tailWant), 0)
        if total - tailStart > DRAW_STEP_BUDGET * 0.6:
            tailStart = total - tailWant
        tailStart = max(tailStart, headEnd)
        return list(range(headEnd)) + list(range(tailStart, total))

    def walk(self, panel, code, label, number, count, step, finished, drawn, total):
        """Put the method in the panel with the highlight on the current line.

        The highlight replays the recorded line order one line per step, so it
        visibly goes round each loop. The lines just before it glow faintly and
        each loop header counts its passes. Skipped passes make the count jump.
        """
        lines, start, end = panel.span(code)
        seq = self.seq or [n for n in range(start, end + 1) if n <= len(lines) and lines[n - 1].strip()]
        play = self.play or list(range(len(seq)))
        panel.lines = lines
        panel.end = end
        panel.hit = set()
        panel.trail = set()
        panel.counts = {}
        tall = max(1, panel.height(self.rows) - 1)
        skipping = False
        if not seq:
            panel.cursor = None
            panel.done = set()
        else:
            step = max(0, min(step, len(play) - 1))
            at = len(seq) - 1 if finished else play[step]
            panel.cursor = None if finished else seq[at]
            panel.done = set(seq) if finished else set(seq[:at])
            if not finished:
                panel.trail = {seq[play[j]] for j in range(max(0, step - DRAW_TRAIL), step)} - {panel.cursor}
                skipping = any(play[j] - play[j - 1] > 1 for j in range(max(1, step - 6), step + 1))
            done = seq[: at + 1]
            for n in set(seq):
                text = lines[n - 1].lstrip() if n <= len(lines) else ""
                if text.startswith(("for ", "while ")):
                    runs = done.count(n)
                    if runs:
                        panel.counts[n] = (runs, seq.count(n))
            focus = panel.cursor or end
            if end - start + 1 <= tall:
                panel.top = start
            elif not panel.top + 1 <= focus < panel.top + tall - 1:
                panel.top = focus - tall // 3
            panel.top = max(start, min(panel.top, end - tall + 1))
        folder = os.path.basename(os.path.dirname(code.co_filename))
        where = "%s/%s" % (folder, os.path.basename(code.co_filename)) if folder else code.co_filename
        if finished:
            state = "done"
        elif skipping:
            state = "drawing %d/%d cells  >> skipping loop passes" % (drawn, total)
        else:
            state = "drawing %d/%d cells" % (drawn, total)
        panel.title = " %s:%d  %s()  drawing the %s  [%d/%d]  %s " % (
            where, start, code.co_name, label, number, count, state)


def banner_text(scene, cols):
    parts = ["<- %s ->" % scene.name]
    if scene.keys:
        parts.append(scene.keys)
    parts.append("tab code/draw   p pause   h keys   q quit")
    return (" " + "   ".join(parts) + " ")[:cols]


def run(sceneClasses, rng, fps, start, panelMode="off"):
    """Run the screensaver until the user quits. Left and right switch scenes, Tab cycles the code panel."""
    enable_windows_vt()
    out = sys.stdout
    frame = 1.0 / fps
    instances = {}
    sized = {}
    index = start
    size = (0, 0)
    previous = []
    paused = False
    showHelp = False
    panel = CodePanel()
    tour = DrawTour()
    bannerUntil = time.perf_counter() + BANNER_SECONDS

    def current():
        scene = instances.get(index)
        if scene is None:
            scene = instances[index] = sceneClasses[index](random.Random(rng.random()))
        if sized.get(index) != size:
            sized[index] = size
            scene.resize(*size)
        return scene

    out.write("\x1b[?1049h\x1b[?25l\x1b[?7l")
    try:
        with Input() as keys:
            deadline = time.perf_counter()
            running = True
            while running:
                term = shutil.get_terminal_size()
                now = (max(1, term.columns), max(1, term.lines))
                if now != size:
                    size = now
                    previous = [None] * size[1]
                    out.write("\x1b[0m\x1b[2J")
                scene = current()
                while panel.mode != panelMode and panelMode in CodePanel.MODES:
                    panel.toggle(scene)
                panelMode = None
                for event in keys.poll():
                    if event[0] == "click":
                        _, col, row, button = event
                        if 0 <= col < size[0] and 0 <= row < size[1]:
                            label = "%s click at %d,%d" % ("left" if button == 1 else "right", col, row)
                            panel.call(scene, scene.click, (col, row, button), label)
                        continue
                    key = event[1]
                    if len(key) == 1:
                        key = key.lower()
                    if key in ("q", "\x1b", "\x03"):
                        running = False
                    elif key in ("left", "right"):
                        index = (index + (1 if key == "right" else -1)) % len(sceneClasses)
                        scene = current()
                        panel.idle(scene)
                        tour.reset()
                        bannerUntil = time.perf_counter() + BANNER_SECONDS
                    elif key == "\t":
                        panel.toggle(scene)
                        tour.reset()
                    elif key == "p":
                        paused = not paused
                    elif key in ("h", "?"):
                        showHelp = not showHelp
                        bannerUntil = 0.0
                    else:
                        name = "space" if key == " " else key
                        panel.call(scene, scene.key, (key,), "key %s" % name)
                if not paused:
                    scene.step(frame)
                if panel.mode == "draw":
                    chars, fgs, bgs = tour.compose(scene, frame, panel, size[1])
                else:
                    chars, fgs, bgs = scene.compose()
                panel.draw(chars, fgs, bgs)
                if showHelp or time.perf_counter() < bannerUntil:
                    text = banner_text(scene, size[0])
                    first = (size[0] - len(text)) // 2
                    below = panel.height(size[1]) if panel.side == "bottom" else 0
                    line = max(0, size[1] - 1 - below)
                    for i, ch in enumerate(text):
                        chars[line][first + i] = ch
                        fgs[line][first + i] = BANNER_COLOUR
                parts = []
                for y in range(size[1]):
                    row = encode_row(chars[y], fgs[y], bgs[y])
                    if row != previous[y]:
                        previous[y] = row
                        parts.append("\x1b[%d;1H%s" % (y + 1, row))
                if parts:
                    out.write("".join(parts))
                    out.flush()
                deadline += frame
                delay = deadline - time.perf_counter()
                if delay > 0:
                    time.sleep(delay)
                else:
                    deadline = time.perf_counter()
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\x1b[?7h\x1b[?25h\x1b[?1049l")
        out.flush()


def snapshot(sceneClass, rng, seconds, cols, rows, panelMode="off"):
    """Print one colourless frame after `seconds` of simulation.

    In code mode a left click in the middle is traced and the panel drawn. In draw
    mode the last two seconds run as a draw tour, so the element is part drawn.
    """
    scene = sceneClass(rng)
    scene.resize(cols, rows)
    panel = CodePanel()
    tour = DrawTour()
    while panel.mode != panelMode and panelMode in CodePanel.MODES:
        panel.toggle(scene)
    ticks = int(seconds * 20)
    for tick in range(ticks):
        scene.step(0.05)
        if panel.mode == "draw" and tick >= ticks - 40:
            tour.compose(scene, 0.05, panel, rows)
    if panel.mode == "code":
        col, row = cols // 2, rows // 3
        panel.call(scene, scene.click, (col, row, 1), "left click at %d,%d" % (col, row))
    if panel.mode == "draw":
        chars, fgs, bgs = tour.compose(scene, 0.05, panel, rows)
    else:
        chars, fgs, bgs = scene.compose()
    panel.draw(chars, fgs, bgs)
    print("\n".join("".join(row) for row in chars))


def bench(sceneClass):
    """Exercise a scene at several sizes with input and report cost per frame."""
    poke = random.Random(5)
    for cols, rows in ((10, 4), (37, 11), (200, 55)):
        scene = sceneClass(random.Random(1))
        scene.resize(cols, rows)
        total = 0
        began = time.perf_counter()
        for i in range(200):
            if i % 25 == 0:
                scene.click(poke.randrange(cols), poke.randrange(rows), 1 + (i // 25) % 2)
            if i % 40 == 0:
                for key in ("up", "down", " ", "f", "s", "+", "-", "x", "up", "up"):
                    scene.key(key)
            if i == 100:
                scene.resize(cols, rows)
            scene.step(0.05)
            chars, fgs, bgs = scene.compose()
            for layer in (chars, fgs, bgs):
                assert len(layer) == rows and all(len(r) == cols for r in layer), "wrong frame size"
            assert all(len(c) == 1 and " " <= c <= "~" for r in chars for c in r), "non-ASCII cell"
            total += sum(len(encode_row(chars[y], fgs[y], bgs[y])) for y in range(rows))
        elapsed = time.perf_counter() - began
        print("%3dx%-3d  %6.2f ms/frame  %7d bytes/frame" % (cols, rows, elapsed * 5, total // 200))
