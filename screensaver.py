#!/usr/bin/env python3
"""Windows screensaver: the scenes play themselves, full screen, on every monitor.

Build it into TerminalSaver.scr with tools/build_scr.bat. Windows starts a .scr with
/s (run), /p <window> (draw inside the preview box of Screen Saver Settings) or
/c (settings; there are none). With no argument it runs.

The file's own name picks the scenes. TerminalSaver.scr rotates through all of
them; a copy named after a scene, such as TerminalSaver-forest.scr, shows only
that one, and TerminalSaver-koi-rain.scr rotates those two. The build script
makes one copy per scene, so each appears on its own in Windows' list.

Nobody is at the keyboard, so a Player presses each scene's keys and clicks for it.
Any real key, click or mouse movement closes the screensaver.

Standard library only. The Show and Player classes are plain Python and run anywhere;
only run_windows() touches Win32, through ctypes.
"""

import array
import itertools
import os
import random
import re
import sys
import time

import engine
import scenes

FPS = 20
SCENE_SECONDS = 90.0  # how long one scene stays up, unless it asks for more
FADE_SECONDS = 1.5  # fade from and to black at each end of a scene
FADE_STEPS = 12
ACTION_GAP = (4.0, 11.0)  # seconds between two things the Player does
TARGET_ROWS = 54  # text rows on a full screen, whatever its resolution
PREVIEW_ROWS = 18
MOUSE_SLACK = 10  # pixels the mouse may drift before it counts as movement
WORDS = re.compile("[^ ]+")

# What the Player may do in each scene: (weight, kind, argument).
#   key    press that key
#   click  click a random cell with that button (1 left, 2 right)
#   level  press up or down, staying within one step of where the scene started
#   pulse  press a key now and again after that many seconds, for a toggle that should not stay on
LEVEL = (1, "level", None)
ACTIONS = {
    "koi": [(5, "click", 1), (2, "click", 2), (1, "key", "f"), (1, "key", "s")],
    "rain": [(2, "click", 1), (2, "click", 2), (1, "key", "w"), (3, "key", "c"), (1, "key", " "), LEVEL],
    "snow": [(4, "click", 1), (3, "key", "w"), (1, "key", "a"), (2, "key", "f"), (2, "key", "s"), LEVEL],
    "campfire": [
        (3, "click", 1),
        (2, "click", 2),
        (2, "key", " "),
        (1, "key", "f"),
        (1, "key", "s"),
        (1, "key", "m"),
        LEVEL,
    ],
    "space": [(3, "click", 1), (1, "click", 2), (3, "key", "c"), (1, "key", " "), (1, "pulse", ("w", 5.0))],
    "lighthouse": [(4, "click", 1), (2, "click", 2), (1, "key", "f"), (1, "key", "b"), (2, "key", " "), LEVEL],
    "sakura": [(3, "click", 1), (2, "click", 2), (3, "key", "g"), (1, "key", "t"), (1, "key", "b"), LEVEL],
    "deepsea": [(4, "click", 1), (2, "click", 2), (1, "key", " "), (1, "key", "w"), (1, "key", "s"), LEVEL],
    "balloons": [
        (3, "click", 1),
        (1, "click", 2),
        (2, "key", "b"),
        (3, "key", "f"),
        (1, "key", "a"),
        (1, "key", "v"),
        (1, "key", "t"),
        LEVEL,
    ],
    "train": [
        (3, "click", 1),
        (1, "click", 2),
        (2, "key", "t"),
        (2, "key", "s"),
        (2, "key", "b"),
        (2, "key", "x"),
        (1, "key", "r"),
        (1, "key", "f"),
        (1, "key", "l"),
        (1, "key", " "),
        LEVEL,
    ],
    "forest": [
        (2, "click", 1),
        (2, "click", 2),
        (2, "key", "d"),
        (2, "key", "r"),
        (1, "key", "f"),
        (2, "key", "s"),
        (1, "key", "h"),
        (2, "key", "b"),
        (2, "key", "w"),
        LEVEL,
    ],
    "war": [(3, "click", 1), (1, "click", 2), (2, "key", "v"), (1, "key", "t")],
    "constantinople": [(3, "click", 1), (1, "click", 2), (2, "key", "b")],
    "modern": [(3, "click", 1), (1, "click", 2), (2, "key", "f")],
    "dogfight": [(2, "click", 1), (1, "click", 2)],
}
DEFAULT_ACTIONS = [(3, "click", 1), (1, "click", 2)]


def memory_path(name):
    """Where a scene's `history` is kept between runs of the screensaver."""
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "TerminalSaver", name + ".txt")


def load_memory(name):
    """Return the lines saved for a scene, or [] when there are none."""
    try:
        with open(memory_path(name), encoding="utf-8") as handle:
            return [line.strip() for line in handle if line.strip()]
    except OSError:
        return []


def save_memory(name, lines):
    try:
        os.makedirs(os.path.dirname(memory_path(name)), exist_ok=True)
        with open(memory_path(name), "w", encoding="utf-8") as handle:
            handle.write("".join(line + chr(10) for line in lines))
    except OSError:
        pass  # a screensaver that cannot write still plays


class Player:
    """One scene plus the stand-in for the person who would be pressing its keys."""

    def __init__(self, name, sceneClass, rng):
        self.rng = rng
        self.scene = sceneClass(random.Random(rng.random()))
        self.actions = ACTIONS.get(name, DEFAULT_ACTIONS)
        self.weights = [action[0] for action in self.actions]
        self.wait = rng.uniform(*ACTION_GAP)
        self.level = 0
        self.pending = []  # [seconds left, key] for the second half of a pulse
        # A scene with a `history` list (war: its endings, constantinople: its stories) carries it from one
        # lock to the next, so it can avoid repeating itself.
        self.name = name
        self.saved = None
        if isinstance(getattr(self.scene, "history", None), list):
            self.scene.history[:] = load_memory(name)
            self.saved = list(self.scene.history)

    def step(self, dt):
        self.scene.step(dt)
        if self.saved is not None and self.scene.history != self.saved:
            self.saved = list(self.scene.history)
            save_memory(self.name, self.saved)
        for item in self.pending:
            item[0] -= dt
        for item in [item for item in self.pending if item[0] <= 0]:
            self.pending.remove(item)
            self.scene.key(item[1])
        self.wait -= dt
        if self.wait <= 0:
            self.wait = self.rng.uniform(*ACTION_GAP)
            self.act()

    def act(self):
        scene, rng = self.scene, self.rng
        _, kind, arg = rng.choices(self.actions, self.weights)[0]
        if kind == "key":
            scene.key(arg)
        elif kind == "click":
            if scene.cols > 0 and scene.rows > 0:
                scene.click(rng.randrange(scene.cols), rng.randrange(scene.rows), arg)
        elif kind == "level":
            move = -self.level if self.level else rng.choice((-1, 1))
            self.level += move
            scene.key("up" if move > 0 else "down")
        elif kind == "pulse":
            key, seconds = arg
            if not self.pending:
                scene.key(key)
                self.pending.append([seconds, key])


class Dim(dict):
    """Colour -> the same colour at a fixed brightness, worked out once per colour."""

    def __init__(self, k):
        super().__init__()
        self.k = k

    def __missing__(self, colour):
        value = self[colour] = engine.shade(colour, self.k)
        return value


class Painter:
    """Draws a scene's graphics() with GDI+: smooth shapes and text in pixels, over the text grid.

    engine.Scene.graphics() describes the items. Making one raises OSError or
    AttributeError where GDI+ is missing or will not start.
    """

    FACES = ("Bahnschrift", "Segoe UI", "Arial")  # the first one installed is used
    FADES = 16
    GLOW = 128  # pixels across the picture of a glow, which is stretched to size

    def __init__(self):
        import ctypes

        P, F, I, U = ctypes.c_void_p, ctypes.c_float, ctypes.c_int, ctypes.c_uint32
        out = ctypes.POINTER(P)

        class PointF(ctypes.Structure):
            _fields_ = [("x", F), ("y", F)]

        class RectF(ctypes.Structure):
            _fields_ = [("x", F), ("y", F), ("wide", F), ("tall", F)]

        class Startup(ctypes.Structure):
            _fields_ = [("version", U), ("callback", P), ("noThread", I), ("noCodecs", I)]

        gp = self.gp = ctypes.WinDLL("gdiplus")
        self.byref, self.P, self.PointF, self.RectF = ctypes.byref, P, PointF, RectF
        points, box, text = ctypes.POINTER(PointF), ctypes.POINTER(RectF), ctypes.c_wchar_p
        # Every call returns a status, 0 for success. Handles are 64 bits wide, so the types are spelled out.
        for name, argtypes in [
            ("GdiplusStartup", [ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(Startup), P]),
            ("GdipCreateFromHDC", [P, out]),
            ("GdipDeleteGraphics", [P]),
            ("GdipSetSmoothingMode", [P, I]),
            ("GdipSetTextRenderingHint", [P, I]),
            ("GdipTranslateWorldTransform", [P, F, F, I]),
            ("GdipCreateSolidFill", [U, out]),
            ("GdipCreatePen1", [U, F, I, out]),
            ("GdipSetPenStartCap", [P, I]),
            ("GdipSetPenEndCap", [P, I]),
            ("GdipSetPenLineJoin", [P, I]),
            ("GdipFillRectangle", [P, P, F, F, F, F]),
            ("GdipFillEllipse", [P, P, F, F, F, F]),
            ("GdipDrawEllipse", [P, P, F, F, F, F]),
            ("GdipDrawLine", [P, P, F, F, F, F]),
            ("GdipFillPolygon", [P, P, points, I, I]),
            ("GdipDrawPolygon", [P, P, points, I]),
            ("GdipCreateFontFamilyFromName", [text, P, out]),
            ("GdipGetEmHeight", [P, I, ctypes.POINTER(ctypes.c_uint16)]),
            ("GdipGetCellAscent", [P, I, ctypes.POINTER(ctypes.c_uint16)]),
            ("GdipCreateFont", [P, F, I, I, out]),
            ("GdipStringFormatGetGenericTypographic", [out]),
            ("GdipCloneStringFormat", [P, out]),
            ("GdipSetStringFormatFlags", [P, I]),
            ("GdipMeasureString", [P, text, I, P, box, P, box, P, P]),
            ("GdipDrawString", [P, text, I, P, box, P, P]),
        ]:
            function = getattr(gp, name)
            function.restype, function.argtypes = I, argtypes

        gdi32, msimg32 = ctypes.WinDLL("gdi32"), ctypes.WinDLL("msimg32")
        self.gdi32, self.blend = gdi32, msimg32.AlphaBlend
        self.blend.restype, self.blend.argtypes = I, [P] + [I] * 4 + [P] + [I] * 4 + [U]
        gdi32.CreateCompatibleDC.restype, gdi32.CreateCompatibleDC.argtypes = P, [P]
        gdi32.CreateDIBSection.restype, gdi32.CreateDIBSection.argtypes = P, [P, P, U, out, P, U]
        gdi32.SelectObject.restype, gdi32.SelectObject.argtypes = P, [P, P]
        class Rect(ctypes.Structure):
            _fields_ = [("left", I), ("top", I), ("right", I), ("bottom", I)]

        gdi32.GetClipBox.restype, gdi32.GetClipBox.argtypes = I, [P, ctypes.POINTER(Rect)]
        self.words, self.memmove, self.Rect, self.glows = U * 10, ctypes.memmove, Rect, {}

        token = ctypes.c_size_t()
        if gp.GdiplusStartup(ctypes.byref(token), ctypes.byref(Startup(1, None, 0, 0)), None):
            raise OSError("GDI+ did not start")
        self.family = P()
        for face in self.FACES:
            if gp.GdipCreateFontFamilyFromName(face, None, ctypes.byref(self.family)) == 0:
                break
        else:
            raise OSError("GDI+ found none of its fonts")
        # The typographic format sets text without the padding the default one adds at each end.
        generic, self.format = P(), P()
        gp.GdipStringFormatGetGenericTypographic(ctypes.byref(generic))
        if gp.GdipCloneStringFormat(generic, ctypes.byref(self.format)):
            raise OSError("GDI+ gave no text format")
        gp.GdipSetStringFormatFlags(self.format, 0x5804)  # exact widths, trailing spaces count, one line, no clipping
        em, ascent = ctypes.c_uint16(), ctypes.c_uint16()
        self.rise = {}  # font style -> how far the baseline lies below the top of a line, in ems
        for style in (0, 1):
            gp.GdipGetEmHeight(self.family, style, ctypes.byref(em))
            gp.GdipGetCellAscent(self.family, style, ctypes.byref(ascent))
            self.rise[style] = ascent.value / em.value if em.value else 1.0
        self.brushes, self.pens, self.fonts, self.widths = {}, {}, {}, {}

    def tint(self, colour, level):
        return (((colour >> 24) * level // self.FADES) << 24) | (colour & 0xFFFFFF)

    def brush(self, colour, level):
        key = (colour, level)
        brush = self.brushes.get(key)
        if brush is None:
            brush = self.brushes[key] = self.P()
            self.gp.GdipCreateSolidFill(self.tint(colour, level), self.byref(brush))
        return brush

    def pen(self, colour, level, width):
        key = (colour, level, int(width * 4 + 0.5))
        pen = self.pens.get(key)
        if pen is None:
            pen = self.pens[key] = self.P()
            self.gp.GdipCreatePen1(self.tint(colour, level), max(0.25, key[2] / 4.0), 2, self.byref(pen))  # 2: pixels
            for rounded in (self.gp.GdipSetPenStartCap, self.gp.GdipSetPenEndCap, self.gp.GdipSetPenLineJoin):
                rounded(pen, 2)
        return pen

    def font(self, size, bold):
        """Return (font, pixels from the top of its line down to the baseline)."""
        key = (max(1, int(size + 0.5)), 1 if bold else 0)
        found = self.fonts.get(key)
        if found is None:
            font = self.P()
            self.gp.GdipCreateFont(self.family, key[0], key[1], 2, self.byref(font))
            found = self.fonts[key] = (font, key[0] * self.rise[key[1]], key)
        return found

    def glow(self, colour):
        """Return a device context holding a round soft light in this colour, made once for each colour."""
        found = self.glows.get(colour)
        if found is None:
            size, half = self.GLOW, (self.GLOW - 1) / 2.0
            shades = {}

            def cell(x, y):
                away = (x - half) ** 2 + (y - half) ** 2
                shade = shades.get(away)
                if shade is None:
                    r = min(1.0, away ** 0.5 / half)
                    k = 0.5 * (1.0 - r * r) ** 3 + 0.5 * (1.0 - r) ** 3  # a wide halo with a brighter heart
                    # blue, green, red, alpha, each already multiplied by the alpha
                    shade = shades[away] = bytes(int(v * k + 0.5) for v in (colour & 255, (colour >> 8) & 255, (colour >> 16) & 255, 255))
                return shade

            rows = [b"".join(cell(x, y) for x in range(size)) for y in range(size // 2)]
            pixels = b"".join(rows + rows[::-1])
            bits = self.P()
            found = self.glows[colour] = self.gdi32.CreateCompatibleDC(None)
            header = self.words(40, size, (-size) & 0xFFFFFFFF, 1 | (32 << 16))
            self.gdi32.SelectObject(found, self.gdi32.CreateDIBSection(found, header, 0, self.byref(bits), None, 0))
            if bits:
                self.memmove(bits, pixels, len(pixels))
        return found

    def extent(self, items):
        """Return the first and one past the last row of pixels the items can touch, or None for no items."""
        low = high = None
        for item in items:
            kind = item[0]
            if kind in ("disc", "ring"):
                a, b = item[2] - item[3], item[2] + item[3]
            elif kind == "line":
                a, b = min(item[2], item[4]) - item[6], max(item[2], item[4]) + item[6]
            elif kind == "rect":
                a, b = item[2], item[2] + item[4]
            elif kind == "text":
                a, b = item[2] - item[4] * 1.2, item[2] + item[4] * 0.5
            elif kind == "glow":
                a, b = item[2] - item[4], item[2] + item[4]
            else:
                ys = [y for _, y in item[1]]
                a, b = min(ys), max(ys)
            if low is None or a < low:
                low = a
            if high is None or b > high:
                high = b
        if low is None:
            return None
        return int(low) - 4, int(high) + 5

    def draw(self, dc, left, top, items, fade):
        """Draw the items on a device context with their (0, 0) at (left, top), at `fade` (0..1) of their strength."""
        gp, byref = self.gp, self.byref
        canvas = None  # GDI+ draws everything but the glows; the two do not share a surface at once
        level = max(0, min(self.FADES, int(fade * self.FADES + 0.5)))
        clip = self.Rect()
        self.gdi32.GetClipBox(dc, byref(clip))
        brush, pen = self.brush, self.pen
        box, bound, none = self.RectF(), self.RectF(), self.RectF()
        for item in items:
            kind = item[0]
            if kind == "glow":
                if canvas:
                    gp.GdipDeleteGraphics(canvas)
                    canvas = None
                _, x, y, rx, ry, colour = item
                strength = int((colour >> 24) * fade)
                if strength > 0 and rx >= 1 and ry >= 1:
                    # Only the part on the surface: what is off it costs as much. Whole pixels of the picture of
                    # the glow, so that it lies the same wherever it is cut.
                    spans = []
                    for middle, reach, low, high in ((left + x, rx, clip.left, clip.right), (top + y, ry, clip.top, clip.bottom)):
                        size = 2.0 * reach / self.GLOW
                        first = max(0, int((low - middle + reach) / size))
                        last = min(self.GLOW, int((high - middle + reach) / size) + 1)
                        start = int(middle - reach + first * size)
                        spans.append((first, last - first, start, int(middle - reach + last * size) - start))
                    (sx, sw, dx, dw), (sy, sh, dy, dh) = spans
                    if sw > 0 and sh > 0 and dw > 0 and dh > 0:
                        # the last word: plain "over", nothing, the strength, and "the picture has its own alpha"
                        self.blend(dc, dx, dy, dw, dh, self.glow(colour & 0xFFFFFF), sx, sy, sw, sh, (strength << 16) | (1 << 24))
                continue
            if canvas is None:
                canvas = self.P()
                if gp.GdipCreateFromHDC(dc, byref(canvas)):
                    return
                gp.GdipSetSmoothingMode(canvas, 4)  # antialiased
                gp.GdipSetTextRenderingHint(canvas, 4)  # antialiased, not pulled onto the pixel grid
                gp.GdipTranslateWorldTransform(canvas, left, top, 0)
            if kind == "disc":
                _, x, y, r, colour = item
                gp.GdipFillEllipse(canvas, brush(colour, level), x - r, y - r, 2 * r, 2 * r)
            elif kind == "ring":
                _, x, y, r, colour, width = item
                gp.GdipDrawEllipse(canvas, pen(colour, level, width), x - r, y - r, 2 * r, 2 * r)
            elif kind == "line":
                _, x0, y0, x1, y1, colour, width = item
                gp.GdipDrawLine(canvas, pen(colour, level, width), x0, y0, x1, y1)
            elif kind == "rect":
                _, x, y, wide, tall, colour = item
                gp.GdipFillRectangle(canvas, brush(colour, level), x, y, wide, tall)
            elif kind == "poly":
                spots = (self.PointF * len(item[1]))(*item[1])
                gp.GdipFillPolygon(canvas, brush(item[2], level), spots, len(spots), 0)
            elif kind == "path":
                spots = (self.PointF * len(item[1]))(*item[1])
                gp.GdipDrawPolygon(canvas, pen(item[2], level, item[3]), spots, len(spots))
            elif kind == "text":
                _, x, y, runs, size, align, bold = item
                font, rise, fontKey = self.font(size, bold)
                widths = []
                for string, _ in runs:
                    key = (fontKey, string)
                    wide = self.widths.get(key)
                    if wide is None:
                        if len(self.widths) > 4000:
                            self.widths.clear()
                        gp.GdipMeasureString(canvas, string, len(string), font, byref(none), self.format, byref(bound), None, None)
                        wide = self.widths[key] = bound.wide
                    widths.append(wide)
                box.x, box.y = x - sum(widths) * align / 2.0, y - rise
                for (string, colour), wide in zip(runs, widths):
                    gp.GdipDrawString(canvas, string, len(string), font, byref(box), self.format, brush(colour, level))
                    box.x += wide
        if canvas:
            gp.GdipDeleteGraphics(canvas)


class Show:
    """Cycles through the scenes for one screen, fading between them."""

    def __init__(self, found, first=0):
        """found is [(name, sceneClass)] in playing order; first is where this screen starts."""
        self.found = found
        self.index = first % len(found)
        self.rng = random.Random()
        self.players = {}
        self.sized = {}
        self.size = (1, 1, None)
        self.time = 0.0
        self.fade = 1.0
        self.dims = [Dim(i / FADE_STEPS) for i in range(FADE_STEPS)]

    def seconds(self):
        """How long the scene now up stays: SCENE_SECONDS, or what its class asks for with wantSeconds."""
        return max(SCENE_SECONDS, min(300.0, getattr(self.found[self.index][1], "wantSeconds", SCENE_SECONDS)))

    def resize(self, cols, rows, cell=None):
        """cell is the (width, height) of a character in pixels where a scene's graphics() can be drawn."""
        self.size = (max(1, cols), max(1, rows), cell)

    def detail(self, dt):
        """How many times the usual number of rows the scene that frame(dt) will show asks for.

        A scene class may set wantRows to the full-screen row count it is drawn for.
        """
        index = self.index
        if self.time + dt >= self.seconds() and len(self.found) > 1:
            index = (index + 1) % len(self.found)
        return max(0.5, min(3.0, getattr(self.found[index][1], "wantRows", TARGET_ROWS) / TARGET_ROWS))

    def player(self):
        player = self.players.get(self.index)
        if player is None:
            name, sceneClass = self.found[self.index]
            player = self.players[self.index] = Player(name, sceneClass, self.rng)
        if self.sized.get(self.index) != self.size:
            self.sized[self.index] = self.size
            player.scene.cell = self.size[2]
            player.scene.resize(*self.size[:2])
        return player

    def frame(self, dt):
        """Advance by dt seconds and return (chars, fgs, bgs) for the screen."""
        self.time += dt
        if self.time >= self.seconds() and len(self.found) > 1:
            self.time = 0.0
            self.index = (self.index + 1) % len(self.found)
        player = self.player()
        player.step(dt)
        chars, fgs, bgs = player.scene.compose()
        level = int(min(self.time, self.seconds() - self.time) / FADE_SECONDS * FADE_STEPS)
        self.fade = 1.0
        if level < FADE_STEPS and len(self.found) > 1:
            dim = self.dims[max(0, level)]
            self.fade = dim.k
            fgs = [[dim[c] for c in row] for row in fgs]
            bgs = [[dim[c] for c in row] for row in bgs]
        return chars, fgs, bgs

    def graphics(self):
        """Return what the scene frame() just showed wants drawn over it, and how strongly (0..1) in the fade."""
        scene = self.player().scene
        return (scene.graphics() if scene.cell else []), self.fade


def pick_scenes(path, found):
    """Return the scenes named in a file name, or all of them when it names none.

    found is [(name, sceneClass)]. A name counts when it stands alone between
    punctuation: "TerminalSaver-koi.scr" names koi, "Koikeeper.scr" does not.
    """
    stem = os.path.splitext(os.path.basename(path))[0].lower()
    words = re.split(r"[^a-z0-9]+", stem)
    named = [entry for entry in found if entry[0] in words]
    return named or list(found)


def parse_args(args):
    """Return (mode, window handle) from a screensaver command line: 's', 'p' or 'c'."""
    if not args:
        return "s", 0
    first = args[0].lower().lstrip("/-")
    mode = first[:1] if first[:1] in ("s", "p", "c") else "s"
    rest = first[1:].lstrip(":") or (args[1] if len(args) > 1 else "")
    return mode, int(rest) if rest.isdigit() else 0


def run_windows(mode, parent):
    import ctypes
    from ctypes import wintypes as wt

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    if mode == "c":
        user32.MessageBoxW(None, "TerminalSaver has no settings.", "TerminalSaver", 0x40)
        return 0
    preview = mode == "p"
    if preview and not parent:
        return 0
    if not preview:
        kernel32.CreateMutexW(None, False, "TerminalSaver.ScreenSaver")
        if ctypes.get_last_error() == 183:  # already running
            return 0

    LRESULT = ctypes.c_ssize_t
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
    MONITORENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HANDLE, wt.HDC, ctypes.POINTER(wt.RECT), wt.LPARAM)

    class WNDCLASS(ctypes.Structure):
        _fields_ = [
            ("style", wt.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int),
            ("hInstance", wt.HINSTANCE),
            ("hIcon", wt.HANDLE),
            ("hCursor", wt.HANDLE),
            ("hbrBackground", wt.HANDLE),
            ("lpszMenuName", wt.LPCWSTR),
            ("lpszClassName", wt.LPCWSTR),
        ]

    # Handles are 64 bits wide, so every call that takes or returns one needs its types spelled out.
    INT, H, P = ctypes.c_int, wt.HANDLE, ctypes.c_void_p
    for dll, name, restype, argtypes in [
        (kernel32, "GetModuleHandleW", H, [wt.LPCWSTR]),
        (user32, "RegisterClassW", wt.ATOM, [ctypes.POINTER(WNDCLASS)]),
        (user32, "CreateWindowExW", H, [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, INT, INT, INT, INT, H, H, H, P]),
        (user32, "DefWindowProcW", LRESULT, [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]),
        (user32, "DestroyWindow", wt.BOOL, [H]),
        (user32, "IsWindow", wt.BOOL, [H]),
        (user32, "PeekMessageW", wt.BOOL, [ctypes.POINTER(wt.MSG), H, wt.UINT, wt.UINT, wt.UINT]),
        (user32, "DispatchMessageW", LRESULT, [ctypes.POINTER(wt.MSG)]),
        (user32, "MsgWaitForMultipleObjectsEx", wt.DWORD, [wt.DWORD, P, wt.DWORD, wt.DWORD, wt.DWORD]),
        (user32, "GetDC", H, [H]),
        (user32, "ReleaseDC", INT, [H, H]),
        (user32, "ValidateRect", wt.BOOL, [H, P]),
        (user32, "GetClientRect", wt.BOOL, [H, ctypes.POINTER(wt.RECT)]),
        (user32, "GetCursorPos", wt.BOOL, [ctypes.POINTER(wt.POINT)]),
        (user32, "SetCursor", H, [H]),
        (user32, "SetForegroundWindow", wt.BOOL, [H]),
        (user32, "EnumDisplayMonitors", wt.BOOL, [H, P, MONITORENUMPROC, wt.LPARAM]),
        (gdi32, "CreateCompatibleDC", H, [H]),
        (gdi32, "CreateCompatibleBitmap", H, [H, INT, INT]),
        (gdi32, "CreateDIBSection", H, [H, P, wt.UINT, ctypes.POINTER(P), H, wt.DWORD]),
        (gdi32, "SelectObject", H, [H, H]),
        (gdi32, "CreateFontW", H, [INT] * 5 + [wt.DWORD] * 8 + [wt.LPCWSTR]),
        (gdi32, "GetTextExtentPoint32W", wt.BOOL, [H, wt.LPCWSTR, INT, ctypes.POINTER(wt.SIZE)]),
        (gdi32, "SetTextColor", wt.DWORD, [H, wt.DWORD]),
        (gdi32, "SetBkColor", wt.DWORD, [H, wt.DWORD]),
        (gdi32, "SetStretchBltMode", INT, [H, INT]),
        (gdi32, "StretchDIBits", INT, [H] + [INT] * 8 + [P, P, wt.UINT, wt.DWORD]),
        (gdi32, "ExtTextOutW", wt.BOOL, [H, INT, INT, wt.UINT, ctypes.POINTER(wt.RECT), wt.LPCWSTR, wt.UINT, P]),
        (gdi32, "BitBlt", wt.BOOL, [H, INT, INT, INT, INT, H, INT, INT, wt.DWORD]),
    ]:
        function = getattr(dll, name)
        function.restype, function.argtypes = restype, argtypes

    # Without this a scaled display reports a smaller size and Windows stretches the picture.
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except AttributeError:
        user32.SetProcessDPIAware()
    try:
        ctypes.WinDLL("winmm").timeBeginPeriod(1)  # 1 ms sleeps, for an even frame rate
    except OSError:
        pass

    WM_DESTROY, WM_PAINT, WM_CLOSE, WM_ERASEBKGND = 0x0002, 0x000F, 0x0010, 0x0014
    WM_ACTIVATEAPP, WM_SETCURSOR, WM_SYSCOMMAND, WM_MOUSEMOVE = 0x001C, 0x0020, 0x0112, 0x0200
    # key down, system key down, left, right, middle and extra buttons down, wheel
    WAKE_MESSAGES = (0x0100, 0x0104, 0x0201, 0x0204, 0x0207, 0x020B, 0x020A)
    SRCCOPY = 0x00CC0020
    try:
        painter = Painter()
    except (OSError, AttributeError):
        painter = None  # no GDI+: scenes get no cell size, and draw everything in characters

    class Screen:
        """One window, its off-screen picture and the Show it displays."""

        def __init__(self, hwnd, width, height, show, wantRows):
            self.hwnd, self.width, self.height, self.show = hwnd, width, height, show
            self.wantRows = wantRows
            self.fonts = {}  # rows asked for -> font, kept so a scene coming round again reuses its own
            dc = user32.GetDC(hwnd)
            self.mem = self.picture(dc)
            gdi32.SetStretchBltMode(self.mem, 3)  # cells stay square-edged
            user32.ReleaseDC(hwnd, dc)
            # A scene's graphics are drawn on a second picture, so the text under them stays clean on the first.
            self.over = None
            self.band = None  # the rows of pixels the graphics covered last frame
            self.detail = None
            self.set_grid(show.detail(0.0))

        def picture(self, dc):
            """Make an off-screen picture the size of the window; returns the device context that holds it.

            It is a 32-bit section, whose memory drawing goes straight into; a device bitmap does not allow
            that, and there the graphics took four times as long.
            """
            made = gdi32.CreateCompatibleDC(dc)
            header = (wt.DWORD * 10)(40, self.width, (-self.height) & 0xFFFFFFFF, 1 | (32 << 16))
            bitmap = gdi32.CreateDIBSection(dc, header, 0, ctypes.byref(P()), None, 0)
            gdi32.SelectObject(made, bitmap or gdi32.CreateCompatibleBitmap(dc, self.width, self.height))
            return made

        def set_grid(self, detail):
            """Pick the font and the grid for a scene that wants detail times the usual rows."""
            self.detail = detail
            width, height = self.width, self.height
            want = max(1, int(self.wantRows * detail + 0.5))
            font = self.fonts.get(want)
            if font is None:
                # height, width, escapement, orientation, weight; then italic, underline, strikeout,
                # charset (default), precision x2, quality (antialiased), pitch (fixed, modern)
                font = self.fonts[want] = gdi32.CreateFontW(max(4, height // want), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 4, 49, "Consolas")
            gdi32.SelectObject(self.mem, font)
            extent = wt.SIZE()
            gdi32.GetTextExtentPoint32W(self.mem, "M" * 16, 16, ctypes.byref(extent))
            self.cellW = max(1, extent.cx // 16)
            self.cellH = max(1, extent.cy)
            self.cols = max(1, width // self.cellW)
            self.rows = max(1, height // self.cellH)
            # The grid rarely divides the screen exactly; centre it and let the edge cells fill the gap.
            self.left = (width - self.cols * self.cellW) // 2
            self.top = (height - self.rows * self.cellH) // 2
            self.advance = (INT * self.cols)(*[self.cellW] * self.cols)
            self.previous = [None] * self.rows
            self.show.resize(self.cols, self.rows, (self.cellW, self.cellH) if painter else None)

        def draw_rows(self, chars, fgs, bgs, first, last):
            """Paint rows first..last-1 on the off-screen picture. Returns the pixel rows covered."""
            mem, cellW, cellH = self.mem, self.cellW, self.cellH
            # The backgrounds go down as one small picture, a pixel to a cell, stretched to size. One more
            # cell on every side, the same as its neighbour, fills the gap between the grid and the edge.
            spread = [bgs[y] for y in range(first, last)]
            top, bottom = self.top + first * cellH, self.top + last * cellH
            if first == 0:
                spread.insert(0, spread[0])
                top -= cellH
            if last == self.rows:
                spread.append(spread[-1])
                bottom += cellH
            pixels = array.array("I", itertools.chain.from_iterable(itertools.chain(row[:1], row, row[-1:]) for row in spread))
            # a BITMAPINFOHEADER as ten words: size, width, height (negative: top row first), 1 plane of 32 bits
            header = (wt.DWORD * 10)(40, self.cols + 2, (-len(spread)) & 0xFFFFFFFF, 1 | (32 << 16))
            gdi32.StretchDIBits(
                mem, self.left - cellW, top, (self.cols + 2) * cellW, bottom - top, 0, 0, self.cols + 2, len(spread), pixels.buffer_info()[0], header, 0, SRCCOPY
            )
            # Then the characters, one call for each run of cells that share both colours.
            rect = wt.RECT()
            area = ctypes.byref(rect)
            for y in range(first, last):
                line, colours, backs = "".join(chars[y]), fgs[y], bgs[y]
                runs = []
                for word in WORDS.finditer(line):
                    x, end = word.span()
                    while x < end:
                        colour, back, start = colours[x], backs[x], x
                        x += 1
                        while x < end and colours[x] == colour and backs[x] == back:
                            x += 1
                        if runs and runs[-1][2] == colour and runs[-1][3] == back and backs[runs[-1][1] : start].count(back) == start - runs[-1][1]:
                            runs[-1][1] = x  # the same colours all the way from the word before
                        else:
                            runs.append([start, x, colour, back])
                rect.top = textY = self.top + y * cellH
                rect.bottom = textY + cellH
                for start, end, colour, back in runs:
                    gdi32.SetTextColor(mem, ((colour & 255) << 16) | (colour & 0xFF00) | (colour >> 16))
                    gdi32.SetBkColor(mem, ((back & 255) << 16) | (back & 0xFF00) | (back >> 16))
                    rect.left = self.left + start * cellW
                    rect.right = self.left + end * cellW
                    # 6 = opaque (fill the rectangle) + clipped (keep glyphs inside it)
                    gdi32.ExtTextOutW(mem, rect.left, textY, 6, area, line[start:end], end - start, self.advance)
            return max(0, top), min(self.height, bottom)

        def tick(self, dt):
            detail = self.show.detail(dt)
            if detail != self.detail:
                self.set_grid(detail)  # the change falls in the dark between two scenes
            chars, fgs, bgs = self.show.frame(dt)
            dirtyTop = dirtyBottom = first = None
            for y in range(self.rows + 1):
                changed = False
                if y < self.rows:
                    row = (chars[y], fgs[y], bgs[y])
                    changed = row != self.previous[y]
                    self.previous[y] = row
                if changed and first is None:
                    first = y
                elif not changed and first is not None:  # rows first..y-1 changed
                    a, b = self.draw_rows(chars, fgs, bgs, first, y)
                    dirtyTop, dirtyBottom, first = a if dirtyTop is None else dirtyTop, b, None
            mem = self.mem
            items, fade = self.show.graphics() if painter else ((), 0.0)
            band = painter.extent(items) if items else None
            if band:
                band = (max(0, self.top + band[0]), min(self.height, self.top + band[1]))
                if band[0] >= band[1]:
                    band = None  # all of it off the screen
            if band or self.band:
                # Text that changed, and all the graphics touch or touched, goes to the second picture; they
                # are drawn there and that stretch shown, so the screen never has one without the other.
                spans = [span for span in (band, self.band) if span]
                if dirtyTop is not None:
                    spans.append((dirtyTop, dirtyBottom))
                first, last = min(span[0] for span in spans), max(span[1] for span in spans)
                dc = user32.GetDC(self.hwnd)
                if self.over is None:
                    self.over = self.picture(dc)
                gdi32.BitBlt(self.over, 0, first, self.width, last - first, mem, 0, first, SRCCOPY)
                if band:
                    painter.draw(self.over, self.left, self.top, items, fade)
                gdi32.BitBlt(dc, 0, first, self.width, last - first, self.over, 0, first, SRCCOPY)
                user32.ReleaseDC(self.hwnd, dc)
                self.band = band
            elif dirtyTop is not None:
                dc = user32.GetDC(self.hwnd)
                gdi32.BitBlt(dc, 0, dirtyTop, self.width, dirtyBottom - dirtyTop, mem, 0, dirtyTop, SRCCOPY)
                user32.ReleaseDC(self.hwnd, dc)

        def paint(self):
            dc = user32.GetDC(self.hwnd)
            if self.band:  # the text above and below the graphics, then the stretch that holds them
                first, last = self.band
                gdi32.BitBlt(dc, 0, 0, self.width, first, self.mem, 0, 0, SRCCOPY)
                gdi32.BitBlt(dc, 0, first, self.width, last - first, self.over, 0, first, SRCCOPY)
                gdi32.BitBlt(dc, 0, last, self.width, self.height - last, self.mem, 0, last, SRCCOPY)
            else:
                gdi32.BitBlt(dc, 0, 0, self.width, self.height, self.mem, 0, 0, SRCCOPY)
            user32.ReleaseDC(self.hwnd, dc)
            user32.ValidateRect(self.hwnd, None)

    screens = {}
    state = {"running": True}
    origin = wt.POINT()
    user32.GetCursorPos(ctypes.byref(origin))

    def stop():
        state["running"] = False

    def on_message(hwnd, message, wparam, lparam):
        if message in (WM_CLOSE, WM_DESTROY):
            stop()
            return 0
        if message == WM_PAINT and hwnd in screens:
            screens[hwnd].paint()
            return 0
        if message == WM_ERASEBKGND:
            return 1
        if not preview:
            if message in WAKE_MESSAGES or (message == WM_ACTIVATEAPP and not wparam):
                stop()
                return 0
            if message == WM_MOUSEMOVE:
                # Windows sends a move when a window appears under a still mouse, so compare positions.
                point = wt.POINT()
                user32.GetCursorPos(ctypes.byref(point))
                if abs(point.x - origin.x) > MOUSE_SLACK or abs(point.y - origin.y) > MOUSE_SLACK:
                    stop()
                return 0
            if message == WM_SETCURSOR:
                user32.SetCursor(None)
                return 1
            if message == WM_SYSCOMMAND and (wparam & 0xFFF0) == 0xF140:
                return 0  # Windows asking to start a screensaver: one is already up
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    instance = kernel32.GetModuleHandleW(None)
    windowClass = WNDCLASS()
    windowClass.lpfnWndProc = WNDPROC(on_message)
    windowClass.hInstance = instance
    windowClass.lpszClassName = "TerminalSaverWindow"
    user32.RegisterClassW(ctypes.byref(windowClass))

    # Windows often starts a screensaver by its short name (TERMIN~1.SCR); ask for the real one.
    path = sys.executable if getattr(sys, "frozen", False) else sys.argv[0]
    full = ctypes.create_unicode_buffer(1024)
    if kernel32.GetLongPathNameW(path, full, 1024):
        path = full.value
    found = pick_scenes(path, scenes.load())
    random.shuffle(found)
    if preview:
        box = wt.RECT()
        user32.GetClientRect(parent, ctypes.byref(box))
        places = [(0, 0, box.right, box.bottom)]
        style, exStyle, wantRows = 0x50000000, 0, PREVIEW_ROWS  # child, visible
    else:
        places = []

        def on_monitor(monitor, dc, area, data):
            box = area.contents
            places.append((box.left, box.top, box.right - box.left, box.bottom - box.top))
            return True

        user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(on_monitor), 0)
        style, exStyle, wantRows = 0x90000000, 0x00000008, TARGET_ROWS  # popup, visible; topmost
    for i, (x, y, width, height) in enumerate(places):
        if width <= 0 or height <= 0:
            continue
        hwnd = user32.CreateWindowExW(
            exStyle, windowClass.lpszClassName, "TerminalSaver", style, x, y, width, height, parent or None, None, instance, None
        )
        if hwnd:
            # Each monitor starts at a different point in the same shuffled order.
            show = Show(found, i * len(found) // len(places))
            screens[hwnd] = Screen(hwnd, width, height, show, wantRows)
    if not screens:
        return 1
    if not preview:
        user32.SetForegroundWindow(next(iter(screens)))

    message = wt.MSG()
    frame = 1.0 / FPS
    deadline = time.perf_counter()
    while state["running"]:
        while user32.PeekMessageW(ctypes.byref(message), None, 0, 0, 1):
            if message.message == 0x0012:  # WM_QUIT
                stop()
            user32.DispatchMessageW(ctypes.byref(message))
        if preview and not user32.IsWindow(parent):
            break
        now = time.perf_counter()
        if now < deadline:
            # Sleep until the next frame is due, waking early for any message.
            user32.MsgWaitForMultipleObjectsEx(0, None, int((deadline - now) * 1000) + 1, 0x04FF, 0x0004)
            continue
        for screen in screens.values():
            screen.tick(frame)
        deadline = max(deadline + frame, time.perf_counter() - frame)
    for hwnd in list(screens):
        user32.DestroyWindow(hwnd)
    return 0


def main():
    if sys.platform != "win32":
        print("screensaver.py is the Windows screensaver. On this system run: python terminalsaver.py")
        return 1
    return run_windows(*parse_args(sys.argv[1:]))


if __name__ == "__main__":
    sys.exit(main())
