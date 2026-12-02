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

import os
import random
import re
import sys
import time

import engine
import scenes

FPS = 20
SCENE_SECONDS = 90.0  # how long one scene stays up
FADE_SECONDS = 1.5  # fade from and to black at each end of a scene
FADE_STEPS = 12
ACTION_GAP = (4.0, 11.0)  # seconds between two things the Player does
TARGET_ROWS = 54  # text rows on a full screen, whatever its resolution
PREVIEW_ROWS = 18
MOUSE_SLACK = 10  # pixels the mouse may drift before it counts as movement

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
}
DEFAULT_ACTIONS = [(3, "click", 1), (1, "click", 2)]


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

    def step(self, dt):
        self.scene.step(dt)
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


class Show:
    """Cycles through the scenes for one screen, fading between them."""

    def __init__(self, found, first=0):
        """found is [(name, sceneClass)] in playing order; first is where this screen starts."""
        self.found = found
        self.index = first % len(found)
        self.rng = random.Random()
        self.players = {}
        self.sized = {}
        self.size = (1, 1)
        self.time = 0.0
        self.dims = [Dim(i / FADE_STEPS) for i in range(FADE_STEPS)]

    def resize(self, cols, rows):
        self.size = (max(1, cols), max(1, rows))

    def player(self):
        player = self.players.get(self.index)
        if player is None:
            name, sceneClass = self.found[self.index]
            player = self.players[self.index] = Player(name, sceneClass, self.rng)
        if self.sized.get(self.index) != self.size:
            self.sized[self.index] = self.size
            player.scene.resize(*self.size)
        return player

    def frame(self, dt):
        """Advance by dt seconds and return (chars, fgs, bgs) for the screen."""
        self.time += dt
        if self.time >= SCENE_SECONDS and len(self.found) > 1:
            self.time = 0.0
            self.index = (self.index + 1) % len(self.found)
        player = self.player()
        player.step(dt)
        chars, fgs, bgs = player.scene.compose()
        level = int(min(self.time, SCENE_SECONDS - self.time) / FADE_SECONDS * FADE_STEPS)
        if level < FADE_STEPS and len(self.found) > 1:
            dim = self.dims[max(0, level)]
            fgs = [[dim[c] for c in row] for row in fgs]
            bgs = [[dim[c] for c in row] for row in bgs]
        return chars, fgs, bgs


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
        (gdi32, "SelectObject", H, [H, H]),
        (gdi32, "CreateFontW", H, [INT] * 5 + [wt.DWORD] * 8 + [wt.LPCWSTR]),
        (gdi32, "GetTextExtentPoint32W", wt.BOOL, [H, wt.LPCWSTR, INT, ctypes.POINTER(wt.SIZE)]),
        (gdi32, "SetTextColor", wt.DWORD, [H, wt.DWORD]),
        (gdi32, "SetBkColor", wt.DWORD, [H, wt.DWORD]),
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
    colourRefs = {}

    class Screen:
        """One window, its off-screen picture and the Show it displays."""

        def __init__(self, hwnd, width, height, show, wantRows):
            self.hwnd, self.width, self.height, self.show = hwnd, width, height, show
            dc = user32.GetDC(hwnd)
            self.mem = gdi32.CreateCompatibleDC(dc)
            gdi32.SelectObject(self.mem, gdi32.CreateCompatibleBitmap(dc, width, height))
            user32.ReleaseDC(hwnd, dc)
            # height, width, escapement, orientation, weight; then italic, underline, strikeout,
            # charset (default), precision x2, quality (antialiased), pitch (fixed, modern)
            font = gdi32.CreateFontW(max(4, height // wantRows), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 4, 49, "Consolas")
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
            show.resize(self.cols, self.rows)

        def tick(self, dt):
            chars, fgs, bgs = self.show.frame(dt)
            mem, cols, rows, cellW, cellH = self.mem, self.cols, self.rows, self.cellW, self.cellH
            rect = wt.RECT()
            area = ctypes.byref(rect)
            setBack, setText, textOut = gdi32.SetBkColor, gdi32.SetTextColor, gdi32.ExtTextOutW
            dirtyTop = dirtyBottom = None
            for y in range(rows):
                rowChars, rowFg, rowBg = chars[y], fgs[y], bgs[y]
                row = (rowChars, rowFg, rowBg)
                if row == self.previous[y]:
                    continue
                self.previous[y] = row
                rect.top = 0 if y == 0 else self.top + y * cellH
                rect.bottom = self.height if y == rows - 1 else self.top + (y + 1) * cellH
                if dirtyTop is None:
                    dirtyTop = rect.top
                dirtyBottom = rect.bottom
                textY = self.top + y * cellH
                # One call per run of cells that share colours. Spaces take any foreground.
                start, back, text = 0, rowBg[0], -1
                for x in range(cols + 1):
                    if x < cols:
                        b = rowBg[x]
                        f = -1 if rowChars[x] == " " else rowFg[x]
                        if b == back and (f == -1 or text == -1 or f == text):
                            if f != -1:
                                text = f
                            continue
                    ref = colourRefs.get(back)
                    if ref is None:
                        ref = colourRefs[back] = ((back & 255) << 16) | (back & 0xFF00) | (back >> 16)
                    setBack(mem, ref)
                    if text != -1:
                        ref = colourRefs.get(text)
                        if ref is None:
                            ref = colourRefs[text] = ((text & 255) << 16) | (text & 0xFF00) | (text >> 16)
                        setText(mem, ref)
                    rect.left = 0 if start == 0 else self.left + start * cellW
                    rect.right = self.width if x == cols else self.left + x * cellW
                    # 6 = opaque (fill the rectangle) + clipped (keep glyphs inside it)
                    textOut(mem, self.left + start * cellW, textY, 6, area, "".join(rowChars[start:x]), x - start, self.advance)
                    if x < cols:
                        start, back, text = x, b, f
            if dirtyTop is not None:
                dc = user32.GetDC(self.hwnd)
                gdi32.BitBlt(dc, 0, dirtyTop, self.width, dirtyBottom - dirtyTop, mem, 0, dirtyTop, SRCCOPY)
                user32.ReleaseDC(self.hwnd, dc)

        def paint(self):
            dc = user32.GetDC(self.hwnd)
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
