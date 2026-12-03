#!/usr/bin/env python3
"""Windows animated wallpaper: a scene plays itself behind the desktop icons.

Build it with tools/build_wallpaper.bat. As with the screensaver, the file's own
name picks the scenes: TerminalWallpaper.exe rotates through all of them and
TerminalWallpaper-forest.exe shows only the forest. Starting one while another
is running replaces it.

It lives in the notification area: right-click its icon to pause, to have it
start with Windows, or to quit. It pauses by itself on any monitor whose desktop
is hidden by a maximised or full-screen window, and slows down on battery.

Windows has no supported way to draw behind the icons. This uses the same
unofficial one as other animated wallpaper programs: ask the desktop to split
off the layer its own wallpaper effects use, and put a window in it. Where that
layer sits differs between Windows versions; find_layer() knows three layouts.

Standard library only.
"""

import random
import sys
import time

import scenes
from screensaver import SCENE_SECONDS, TARGET_ROWS, Show, pick_scenes

FPS = 15
BATTERY_FPS = 8
CHECK_SECONDS = 0.5  # how often to look at what covers the desktop, and at the power
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "TerminalWallpaper"
TRAY_CLASS = "TerminalWallpaperTray"
SCENE_CLASS = "TerminalWallpaperScene"
# windows that are the desktop itself, so being in front of them hides nothing
DESKTOP_CLASSES = ("Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", TRAY_CLASS, SCENE_CLASS)
MENU_PAUSE, MENU_NEXT, MENU_STARTUP, MENU_QUIT = 1, 2, 3, 4


def starts_with_windows(path):
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return winreg.QueryValueEx(key, RUN_NAME)[0].strip('"').lower() == path.lower()
    except OSError:
        return False


def set_starts_with_windows(path, on):
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if on:
                winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, '"%s"' % path)
            else:
                winreg.DeleteValue(key, RUN_NAME)
    except OSError:
        pass


def run_windows():
    import ctypes
    from ctypes import wintypes as wt

    import winscreen
    from winscreen import INT, LRESULT, H, P

    win = winscreen.Win()
    user32, kernel32 = win.user32, win.kernel32
    shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    ENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    class NOTIFYICONDATA(ctypes.Structure):
        _fields_ = [
            ("cbSize", wt.DWORD),
            ("hWnd", wt.HWND),
            ("uID", wt.UINT),
            ("uFlags", wt.UINT),
            ("uCallbackMessage", wt.UINT),
            ("hIcon", wt.HANDLE),
            ("szTip", wt.WCHAR * 128),
            ("dwState", wt.DWORD),
            ("dwStateMask", wt.DWORD),
            ("szInfo", wt.WCHAR * 256),
            ("uVersion", wt.UINT),
            ("szInfoTitle", wt.WCHAR * 64),
            ("dwInfoFlags", wt.DWORD),
            ("guidItem", ctypes.c_byte * 16),
            ("hBalloonIcon", wt.HANDLE),
        ]

    class POWERSTATUS(ctypes.Structure):
        _fields_ = [
            ("ACLineStatus", ctypes.c_byte),
            ("BatteryFlag", ctypes.c_byte),
            ("BatteryLifePercent", ctypes.c_byte),
            ("SystemStatusFlag", ctypes.c_byte),
            ("BatteryLifeTime", wt.DWORD),
            ("BatteryFullLifeTime", wt.DWORD),
        ]

    win.declare(
        [
            (user32, "FindWindowW", H, [wt.LPCWSTR, wt.LPCWSTR]),
            (user32, "FindWindowExW", H, [H, H, wt.LPCWSTR, wt.LPCWSTR]),
            (user32, "EnumWindows", wt.BOOL, [ENUMPROC, wt.LPARAM]),
            (user32, "SendMessageTimeoutW", LRESULT, [H, wt.UINT, wt.WPARAM, wt.LPARAM, wt.UINT, wt.UINT, P]),
            (user32, "PostMessageW", wt.BOOL, [H, wt.UINT, wt.WPARAM, wt.LPARAM]),
            (user32, "RegisterWindowMessageW", wt.UINT, [wt.LPCWSTR]),
            (user32, "GetWindowRect", wt.BOOL, [H, ctypes.POINTER(wt.RECT)]),
            (user32, "SetWindowPos", wt.BOOL, [H, H, INT, INT, INT, INT, wt.UINT]),
            (user32, "SetLayeredWindowAttributes", wt.BOOL, [H, wt.DWORD, wt.BYTE, wt.DWORD]),
            (user32, "RedrawWindow", wt.BOOL, [H, P, H, wt.UINT]),
            (user32, "GetForegroundWindow", H, []),
            (user32, "GetClassNameW", INT, [H, wt.LPWSTR, INT]),
            (user32, "IsZoomed", wt.BOOL, [H]),
            (user32, "MonitorFromWindow", H, [H, wt.DWORD]),
            (user32, "LoadIconW", H, [H, P]),
            (user32, "CreatePopupMenu", H, []),
            (user32, "AppendMenuW", wt.BOOL, [H, wt.UINT, ctypes.c_size_t, wt.LPCWSTR]),
            (user32, "TrackPopupMenu", wt.BOOL, [H, wt.UINT, INT, INT, INT, H, P]),
            (user32, "DestroyMenu", wt.BOOL, [H]),
            (user32, "SystemParametersInfoW", wt.BOOL, [wt.UINT, wt.UINT, P, wt.UINT]),
            (shell32, "Shell_NotifyIconW", wt.BOOL, [wt.DWORD, ctypes.POINTER(NOTIFYICONDATA)]),
            (kernel32, "GetSystemPowerStatus", wt.BOOL, [ctypes.POINTER(POWERSTATUS)]),
        ]
    )

    # A wallpaper already running (this scene or another) makes way for this one.
    kernel32.CreateMutexW(None, False, "TerminalSaver.Wallpaper")
    if ctypes.get_last_error() == 183:
        old = user32.FindWindowW(TRAY_CLASS, None)
        if old:
            user32.PostMessageW(old, winscreen.WM_CLOSE, 0, 0)
            for _ in range(60):
                if not user32.IsWindow(old):
                    break
                time.sleep(0.05)

    path = win.program_path()
    found = pick_scenes(path, scenes.load())
    random.shuffle(found)
    shows = {}  # monitor position -> its Show, kept when the windows are rebuilt
    screens = {}  # scene window -> (Screen, monitor handle)
    state = {"running": True, "paused": False, "rebuild": True, "layer": "", "parent": None}

    def class_of(hwnd):
        name = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, name, 64)
        return name.value

    def find_layer():
        """Return (parent for our windows, window to sit just beneath or None, layout name)."""
        progman = user32.FindWindowW("Progman", None)
        if not progman:
            return None, None, "no desktop"
        # Undocumented: tells the desktop to create the layer it draws wallpaper effects in.
        result = ctypes.c_size_t()
        user32.SendMessageTimeoutW(progman, 0x052C, 0xD, 0x1, 0, 1000, ctypes.byref(result))
        holders = []

        def on_window(hwnd, data):
            if user32.FindWindowExW(hwnd, None, "SHELLDLL_DefView", None):
                holders.append(hwnd)
            return True

        user32.EnumWindows(ENUMPROC(on_window), 0)
        # Windows 10 and early 11: the icons moved into one top-level WorkerW, and the
        # next WorkerW after it is the empty layer between the icons and the wallpaper.
        if holders and holders[0] != progman:
            layer = user32.FindWindowExW(None, holders[0], "WorkerW", None)
            if layer:
                return layer, None, "layer window"
        # Windows 11 24H2 and later: the icons and the layer are both children of Progman.
        # Sit inside Progman, directly beneath the icons.
        icons = user32.FindWindowExW(progman, None, "SHELLDLL_DefView", None)
        if icons and user32.FindWindowExW(progman, None, "WorkerW", None):
            return progman, icons, "inside desktop"
        # Unknown layout: inside Progman at the back is the best remaining guess.
        return progman, icons or None, "fallback"

    def clear():
        """Take down the scene windows. They are forgotten first, so that their being
        destroyed is not mistaken for Explorer removing them."""
        old = list(screens.items())
        screens.clear()
        for hwnd, (screen, _) in old:
            screen.release()
            if user32.IsWindow(hwnd):
                user32.DestroyWindow(hwnd)

    def build():
        """(Re)create a scene window on every monitor, inside the desktop's layer."""
        clear()
        parent, beneath, state["layer"] = find_layer()
        state["parent"] = parent
        if not parent:
            return
        origin = wt.RECT()
        user32.GetWindowRect(parent, ctypes.byref(origin))
        places = win.monitors()
        for i, (monitor, x, y, width, height) in enumerate(places):
            if width <= 0 or height <= 0:
                continue
            layered = 0x00080000 if beneath else 0
            hwnd = user32.CreateWindowExW(
                layered, SCENE_CLASS, "", winscreen.WS_CHILD_VISIBLE, x - origin.left, y - origin.top, width, height, parent, None, win.instance, None
            )
            if not hwnd:
                continue
            if beneath:
                # Inside Progman a child only shows when it is layered; 2 = use the alpha value.
                user32.SetLayeredWindowAttributes(hwnd, 0, 255, 2)
                user32.SetWindowPos(hwnd, beneath, 0, 0, 0, 0, 0x0013)  # keep size and place, no focus
            show = shows.get((x, y))
            if show is None:
                show = shows[(x, y)] = Show(found, i * len(found) // len(places))
            screens[hwnd] = (winscreen.Screen(win, hwnd, width, height, show, TARGET_ROWS), monitor)
        set_tip()

    def restore_desktop():
        """Make Windows repaint its own wallpaper where the scene was."""
        current = ctypes.create_unicode_buffer(1024)
        user32.SystemParametersInfoW(0x0073, 1024, current, 0)  # get the wallpaper's path
        if current.value:
            user32.SystemParametersInfoW(0x0014, 0, current, 0)  # and set it again
        elif state["parent"]:
            user32.RedrawWindow(state["parent"], None, None, 0x0185)  # invalidate, erase, children, now

    icon = NOTIFYICONDATA()
    icon.cbSize = ctypes.sizeof(NOTIFYICONDATA)
    icon.uID = 1
    icon.uFlags = 0x7  # message, icon, tip
    icon.uCallbackMessage = WM_TRAY = 0x8001
    icon.hIcon = user32.LoadIconW(None, 32512)  # the stock application icon

    def set_tip():
        names = ", ".join(name for name, _ in found) if len(found) < 4 else "all scenes"
        note = "paused" if state["paused"] else state["layer"]
        icon.szTip = ("TerminalWallpaper: %s (%s)" % (names, note))[:127]
        shell32.Shell_NotifyIconW(1, ctypes.byref(icon))  # modify

    def show_menu(hwnd):
        menu = user32.CreatePopupMenu()
        user32.AppendMenuW(menu, 0x8 if state["paused"] else 0, MENU_PAUSE, "Pause")
        if len(found) > 1:
            user32.AppendMenuW(menu, 0, MENU_NEXT, "Next scene")
        user32.AppendMenuW(menu, 0x8 if starts_with_windows(path) else 0, MENU_STARTUP, "Start with Windows")
        user32.AppendMenuW(menu, 0x800, 0, None)  # separator
        user32.AppendMenuW(menu, 0, MENU_QUIT, "Quit")
        point = wt.POINT()
        user32.GetCursorPos(ctypes.byref(point))
        user32.SetForegroundWindow(hwnd)  # or the menu will not close when clicked away from
        choice = user32.TrackPopupMenu(menu, 0x0182, point.x, point.y, 0, hwnd, None)  # return the choice
        user32.DestroyMenu(menu)
        if choice == MENU_PAUSE:
            state["paused"] = not state["paused"]
            set_tip()
        elif choice == MENU_NEXT:
            for show in shows.values():
                show.time = SCENE_SECONDS
        elif choice == MENU_STARTUP:
            set_starts_with_windows(path, not starts_with_windows(path))
        elif choice == MENU_QUIT:
            state["running"] = False

    taskbarCreated = user32.RegisterWindowMessageW("TaskbarCreated")

    def on_tray(hwnd, message, wparam, lparam):
        if message == WM_TRAY:
            if (lparam & 0xFFFF) in (0x0202, 0x0205, 0x007B):  # left or right button up, menu key
                show_menu(hwnd)
            return 0
        if message == taskbarCreated:
            # Explorer restarted: the icon is gone and so is the layer the scenes were in.
            shell32.Shell_NotifyIconW(0, ctypes.byref(icon))
            state["rebuild"] = True
            return 0
        if message == 0x007E:  # the displays changed
            state["rebuild"] = True
            return 0
        if message in (winscreen.WM_CLOSE, 0x0016):  # asked to close, or Windows is shutting down
            state["running"] = False
            return 0
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    def on_scene(hwnd, message, wparam, lparam):
        if message == winscreen.WM_PAINT and hwnd in screens:
            screens[hwnd][0].paint()
            return 0
        if message == winscreen.WM_ERASEBKGND:
            return 1
        if message == winscreen.WM_DESTROY and hwnd in screens:
            state["rebuild"] = True  # Explorer took our window down with its layer
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    win.make_class(SCENE_CLASS, on_scene)
    win.make_class(TRAY_CLASS, on_tray)
    # An ordinary window that is never shown: unlike a message-only one it hears broadcasts.
    tray = user32.CreateWindowExW(0x80, TRAY_CLASS, "TerminalWallpaper", 0x80000000, 0, 0, 0, 0, None, None, win.instance, None)
    if not tray:
        return 1
    icon.hWnd = tray
    shell32.Shell_NotifyIconW(0, ctypes.byref(icon))  # add

    def covered_monitors():
        """Monitors whose desktop is hidden by a maximised or full-screen window in front."""
        front = user32.GetForegroundWindow()
        if not front or class_of(front) in DESKTOP_CLASSES:
            return ()
        monitor = user32.MonitorFromWindow(front, 2)  # nearest
        if user32.IsZoomed(front):
            return (monitor,)
        box = wt.RECT()
        user32.GetWindowRect(front, ctypes.byref(box))
        for handle, x, y, width, height in win.monitors():
            if handle == monitor and box.left <= x and box.top <= y and box.right >= x + width and box.bottom >= y + height:
                return (monitor,)
        return ()

    power = POWERSTATUS()
    covered = ()
    frame = 1.0 / FPS
    deadline = nextCheck = nextBuild = time.perf_counter()
    while state["running"]:
        if not win.pump():
            break
        now = time.perf_counter()
        if state["rebuild"] and now >= nextBuild:
            state["rebuild"] = False
            build()
            if not screens:
                # No desktop to attach to yet, as when Explorer is still restarting: try again shortly.
                state["rebuild"] = True
                nextBuild = now + 2.0
        if not win.wait_until(deadline):
            continue
        if now >= nextCheck:
            nextCheck = now + CHECK_SECONDS
            covered = covered_monitors()
            kernel32.GetSystemPowerStatus(ctypes.byref(power))
            frame = 1.0 / (BATTERY_FPS if power.ACLineStatus == 0 else FPS)
            if any(not user32.IsWindow(hwnd) for hwnd in screens):
                state["rebuild"] = True
        if not state["paused"]:
            for screen, monitor in list(screens.values()):
                if monitor not in covered:
                    screen.tick(frame)
        deadline = max(deadline + frame, time.perf_counter() - frame)

    shell32.Shell_NotifyIconW(2, ctypes.byref(icon))  # delete
    clear()
    restore_desktop()
    user32.DestroyWindow(tray)
    return 0


def main():
    if sys.platform != "win32":
        print("wallpaper.py is the Windows wallpaper. On this system run: python terminalsaver.py")
        return 1
    return run_windows()


if __name__ == "__main__":
    sys.exit(main())
