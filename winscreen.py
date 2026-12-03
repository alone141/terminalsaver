"""Win32 plumbing shared by the screensaver and the wallpaper, through ctypes.

Win loads the system libraries and declares the calls both programs make.
Screen is one window with an off-screen picture that a Show is drawn into as a
grid of coloured text. Nothing here runs at import, so the module loads on any
system; creating a Win needs Windows.
"""

import ctypes
import sys
import time
from ctypes import wintypes as wt

INT, H, P = ctypes.c_int, wt.HANDLE, ctypes.c_void_p
LRESULT = ctypes.c_ssize_t

WM_DESTROY, WM_PAINT, WM_CLOSE, WM_QUIT, WM_ERASEBKGND = 0x0002, 0x000F, 0x0010, 0x0012, 0x0014
SRCCOPY = 0x00CC0020
WS_CHILD_VISIBLE = 0x50000000
WS_POPUP_VISIBLE = 0x90000000


class Win:
    """The libraries, the callback and structure types, and a few helpers built on them."""

    def __init__(self):
        self.user32 = user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.gdi32 = gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
        self.kernel32 = kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.WNDPROC = WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
        self.MONITORENUMPROC = MONITORENUMPROC = ctypes.WINFUNCTYPE(
            wt.BOOL, wt.HANDLE, wt.HDC, ctypes.POINTER(wt.RECT), wt.LPARAM
        )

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

        self.WNDCLASS = WNDCLASS
        self.classes = []  # window classes are kept so their callbacks stay alive
        self.colourRefs = {}
        self.declare(
            [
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
                (gdi32, "DeleteObject", wt.BOOL, [H]),
                (gdi32, "DeleteDC", wt.BOOL, [H]),
                (gdi32, "CreateFontW", H, [INT] * 5 + [wt.DWORD] * 8 + [wt.LPCWSTR]),
                (gdi32, "GetTextExtentPoint32W", wt.BOOL, [H, wt.LPCWSTR, INT, ctypes.POINTER(wt.SIZE)]),
                (gdi32, "SetTextColor", wt.DWORD, [H, wt.DWORD]),
                (gdi32, "SetBkColor", wt.DWORD, [H, wt.DWORD]),
                (gdi32, "ExtTextOutW", wt.BOOL, [H, INT, INT, wt.UINT, ctypes.POINTER(wt.RECT), wt.LPCWSTR, wt.UINT, P]),
                (gdi32, "BitBlt", wt.BOOL, [H, INT, INT, INT, INT, H, INT, INT, wt.DWORD]),
            ]
        )
        # Without this a scaled display reports a smaller size and Windows stretches the picture.
        try:
            user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except AttributeError:
            user32.SetProcessDPIAware()
        try:
            ctypes.WinDLL("winmm").timeBeginPeriod(1)  # 1 ms sleeps, for an even frame rate
        except OSError:
            pass
        self.instance = kernel32.GetModuleHandleW(None)

    def declare(self, calls):
        """Set return and argument types. Handles are 64 bits wide, so every call that
        takes or returns one needs its types spelled out."""
        for dll, name, restype, argtypes in calls:
            function = getattr(dll, name)
            function.restype, function.argtypes = restype, argtypes

    def make_class(self, name, handler):
        """Register a window class whose messages go to handler(hwnd, message, wparam, lparam)."""
        windowClass = self.WNDCLASS()
        windowClass.lpfnWndProc = self.WNDPROC(handler)
        windowClass.hInstance = self.instance
        windowClass.lpszClassName = name
        self.user32.RegisterClassW(ctypes.byref(windowClass))
        self.classes.append(windowClass)
        return name

    def monitors(self):
        """Return [(monitor handle, left, top, width, height)] for every display."""
        found = []

        def on_monitor(monitor, dc, area, data):
            box = area.contents
            found.append((monitor, box.left, box.top, box.right - box.left, box.bottom - box.top))
            return True

        self.user32.EnumDisplayMonitors(None, None, self.MONITORENUMPROC(on_monitor), 0)
        return found

    def program_path(self):
        """Full path of the running program. Windows may start it by a short name (TERMIN~1.SCR)."""
        path = sys.executable if getattr(sys, "frozen", False) else sys.argv[0]
        full = ctypes.create_unicode_buffer(1024)
        if self.kernel32.GetLongPathNameW(path, full, 1024):
            path = full.value
        return path

    def pump(self):
        """Hand every waiting message to its window. Returns False once a quit message arrives."""
        message = wt.MSG()
        alive = True
        while self.user32.PeekMessageW(ctypes.byref(message), None, 0, 0, 1):
            if message.message == WM_QUIT:
                alive = False
            self.user32.DispatchMessageW(ctypes.byref(message))
        return alive

    def wait_until(self, deadline):
        """Sleep until the deadline (a perf_counter time), waking early for any message.

        Returns True when the deadline has passed and a frame is due.
        """
        now = time.perf_counter()
        if now >= deadline:
            return True
        self.user32.MsgWaitForMultipleObjectsEx(0, None, int((deadline - now) * 1000) + 1, 0x04FF, 0x0004)
        return False


class Screen:
    """One window, its off-screen picture and the Show it displays."""

    def __init__(self, win, hwnd, width, height, show, wantRows):
        self.win, self.hwnd, self.width, self.height, self.show = win, hwnd, width, height, show
        user32, gdi32 = win.user32, win.gdi32
        dc = user32.GetDC(hwnd)
        self.mem = gdi32.CreateCompatibleDC(dc)
        self.bitmap = gdi32.CreateCompatibleBitmap(dc, width, height)
        gdi32.SelectObject(self.mem, self.bitmap)
        user32.ReleaseDC(hwnd, dc)
        # height, width, escapement, orientation, weight; then italic, underline, strikeout,
        # charset (default), precision x2, quality (antialiased), pitch (fixed, modern)
        self.font = gdi32.CreateFontW(max(4, height // wantRows), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 4, 49, "Consolas")
        gdi32.SelectObject(self.mem, self.font)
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
        user32, gdi32, colourRefs = self.win.user32, self.win.gdi32, self.win.colourRefs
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
        user32 = self.win.user32
        dc = user32.GetDC(self.hwnd)
        self.win.gdi32.BitBlt(dc, 0, 0, self.width, self.height, self.mem, 0, 0, SRCCOPY)
        user32.ReleaseDC(self.hwnd, dc)
        user32.ValidateRect(self.hwnd, None)

    def release(self):
        """Free the off-screen picture. The window itself is the caller's to destroy."""
        gdi32 = self.win.gdi32
        gdi32.DeleteDC(self.mem)
        gdi32.DeleteObject(self.bitmap)
        gdi32.DeleteObject(self.font)
