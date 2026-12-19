"""Platform input for the inspection camera. No extra GLUT callbacks needed."""
import sys
from time import perf_counter, sleep

# Held arrow keys look; polling avoids GLUT's press-only special callback.
ARROW_YAW = 92
ARROW_PITCH = 68
ACTION_KEYS = ("e", "t", "p", "v", "f", "g", "x", "q", "r", "l", "1", "2", "3", "\r", "\x1b")


def pressed_once(held, previous):
    """Return newly pressed action keys and the current held set."""
    now = {key for key in ACTION_KEYS if held(key)}
    return tuple(key for key in ACTION_KEYS if key in now and key not in previous), now

if sys.platform == "win32":
    from ctypes import Structure, sizeof, WinDLL, byref, POINTER
    from ctypes.wintypes import HWND, POINT, RECT, DWORD, HANDLE, BOOL, SHORT, INT

    api = WinDLL("user32")
    api.GetActiveWindow.restype = api.GetForegroundWindow.restype = HWND
    api.GetAsyncKeyState.argtypes = [INT]
    api.GetAsyncKeyState.restype = SHORT
    api.GetClientRect.argtypes = [HWND, POINTER(RECT)]
    api.ClientToScreen.argtypes = [HWND, POINTER(POINT)]
    api.ScreenToClient.argtypes = [HWND, POINTER(POINT)]
    api.GetCursorPos.argtypes = [POINTER(POINT)]
    api.SetCursorPos.argtypes = [INT, INT]
    api.ShowCursor.argtypes = [BOOL]
    api.PostMessageW.argtypes = [HWND, INT, INT, INT]


    class MonitorInfo(Structure):
        _fields_ = [("size",DWORD), ("bounds",RECT), ("work",RECT), ("flags",DWORD)]


    api.MonitorFromWindow.argtypes = [HWND,DWORD]
    api.MonitorFromWindow.restype = HANDLE
    api.GetMonitorInfoW.argtypes = [HANDLE,POINTER(MonitorInfo)]
    api.GetWindowRect.argtypes = [HWND,POINTER(RECT)]
    api.GetWindowLongW.argtypes = [HWND,INT]
    api.SetWindowLongW.argtypes = [HWND,INT,INT]
    api.SetWindowPos.argtypes = [HWND,HWND,INT,INT,INT,INT,DWORD]


    class Controls:
        def __init__(self):
            self.window = api.GetActiveWindow()
            self.windowed = None
            self.center = None
            self.last = perf_counter()
            self._down = set()

        def toggle_fullscreen(self):
            """Keep the existing GLUT context, changing only its window frame."""
            style_index = -16
            style = api.GetWindowLongW(self.window,style_index)
            if self.windowed is None:
                monitor = api.MonitorFromWindow(self.window,2)
                info = MonitorInfo(sizeof(MonitorInfo))
                old = RECT()
                if not (api.GetMonitorInfoW(monitor,byref(info))
                        and api.GetWindowRect(self.window,byref(old))):
                    return
                saved = style,old
                target = info.bounds
                new_style = style & ~0x00CF0000  # WS_OVERLAPPEDWINDOW
            else:
                new_style,target = self.windowed
                saved = None
            api.SetWindowLongW(self.window,style_index,new_style)
            if api.SetWindowPos(self.window,None,target.left,target.top,
                                target.right-target.left,target.bottom-target.top,
                                0x0024):  # FRAMECHANGED | NOZORDER
                self.windowed = saved
            else:
                api.SetWindowLongW(self.window,style_index,style)

        def request_close(self):
            self.release()
            api.PostMessageW(self.window, 0x0010, 0, 0)  # WM_CLOSE

        def alive(self):
            return bool(self.window and api.GetClientRect(self.window, byref(RECT())))

        def client_size(self):
            rect = RECT()
            if api.GetClientRect(self.window, byref(rect)) and rect.right and rect.bottom:
                return rect.right, rect.bottom
            return None

        def focused(self):
            return self.window and api.GetForegroundWindow() == self.window

        def taps(self):
            if not self.focused():
                self._down = set()
                return ()
            def held(key):
                code = 0x1B if key == "\x1b" else 0x0D if key == "\r" else ord(key.upper())
                return bool(api.GetAsyncKeyState(code) & 0x8000)
            pressed, self._down = pressed_once(held, self._down)
            return pressed

        def release(self):
            if self.center is not None:
                self.center = None
                api.ShowCursor(True)

        def capture(self):
            if not self.focused():
                return
            rect, point = RECT(), POINT()
            if not api.GetClientRect(self.window,byref(rect)):
                return
            point.x, point.y = rect.right//2, rect.bottom//2
            if api.ClientToScreen(self.window,byref(point)) and api.SetCursorPos(point.x,point.y):
                if self.center is None:
                    api.ShowCursor(False)
                self.center = point.x, point.y
                self.last = perf_counter()

        def pointer(self):
            point=POINT()
            if (self.focused() and api.GetCursorPos(byref(point))
                    and api.ScreenToClient(self.window,byref(point))):
                return point.x,point.y

        def drag_position(self):
            """Read a held left button without capturing or warping the cursor."""
            point = POINT()
            if (self.focused() and api.GetAsyncKeyState(1) & 0x8000
                    and api.GetCursorPos(byref(point))
                    and api.ScreenToClient(self.window, byref(point))):
                return point.x, point.y
            return None

        def shift(self):
            return bool(api.GetAsyncKeyState(0xA0) & 0x8000)

        def poll(self):
            if not self.focused():
                self.release()
                sleep(.01)
                return None
            now = perf_counter()
            dt = min(now-self.last, .08)
            if dt < 1/144:
                sleep(.001)
                return None
            self.last = now
            dx = dy = 0
            if self.center is not None:
                point = POINT()
                if not api.GetCursorPos(byref(point)):
                    self.release()
                    return None
                x,y = self.center
                dx,dy = point.x-x,point.y-y
                if (dx or dy) and not api.SetCursorPos(x,y):
                    self.release()
                    return None
            def held(key):
                return int(bool(api.GetAsyncKeyState(ord(key)) & 0x8000))
            def arrow(code):
                return int(bool(api.GetAsyncKeyState(code) & 0x8000))
            return (dt, dx, dy, held('W')-held('S'), held('D')-held('A'),
                    arrow(0x27)-arrow(0x25), arrow(0x26)-arrow(0x28))

elif sys.platform == "darwin":
    from ctypes import (Structure, byref, c_bool, c_char_p, c_double, c_int,
                        c_uint16, c_uint32, c_ulong, c_void_p, cdll)

    objc = cdll.LoadLibrary("/usr/lib/libobjc.A.dylib")
    cdll.LoadLibrary("/System/Library/Frameworks/AppKit.framework/AppKit")
    cg = cdll.LoadLibrary("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
    objc.objc_getClass.restype = c_void_p
    objc.objc_getClass.argtypes = [c_char_p]
    objc.sel_registerName.restype = c_void_p
    objc.sel_registerName.argtypes = [c_char_p]

    KEY_W, KEY_A, KEY_S, KEY_D, KEY_SHIFT = 0x0D, 0x00, 0x01, 0x02, 0x38
    KEY_LEFT, KEY_RIGHT, KEY_DOWN, KEY_UP = 0x7B, 0x7C, 0x7D, 0x7E
    DARWIN_KEYS = {
        "e": 0x0E, "t": 0x11, "p": 0x23, "v": 0x09, "f": 0x03, "g": 0x05,
        "x": 0x07, "q": 0x0C, "r": 0x0F, "l": 0x25, "1": 0x12, "2": 0x13, "3": 0x14,
        "\r": 0x24, "\x1b": 0x35,
    }
    SESSION = 0
    LEFT_BUTTON = 0

    class NSPoint(Structure):
        _fields_ = [("x", c_double), ("y", c_double)]

    class NSSize(Structure):
        _fields_ = [("width", c_double), ("height", c_double)]

    class NSRect(Structure):
        _fields_ = [("origin", NSPoint), ("size", NSSize)]

    class CGPoint(Structure):
        _fields_ = [("x", c_double), ("y", c_double)]

    class CGSize(Structure):
        _fields_ = [("width", c_double), ("height", c_double)]

    class CGRect(Structure):
        _fields_ = [("origin", CGPoint), ("size", CGSize)]

    cg.CGEventCreate.restype = c_void_p
    cg.CGEventCreate.argtypes = [c_void_p]
    cg.CGEventGetLocation.restype = CGPoint
    cg.CGEventGetLocation.argtypes = [c_void_p]
    cg.CGWarpMouseCursorPosition.restype = c_int
    cg.CGWarpMouseCursorPosition.argtypes = [CGPoint]
    cg.CGEventSourceKeyState.restype = c_bool
    cg.CGEventSourceKeyState.argtypes = [c_int, c_uint16]
    cg.CGEventSourceButtonState.restype = c_bool
    cg.CGEventSourceButtonState.argtypes = [c_int, c_uint32]
    cg.CGMainDisplayID.restype = c_uint32
    cg.CGDisplayBounds.restype = CGRect
    cg.CGDisplayBounds.argtypes = [c_uint32]


    def _cls(name):
        return objc.objc_getClass(name.encode())

    def _sel(name):
        return objc.sel_registerName(name.encode())

    def _msg(obj, name, *args, restype=c_void_p, argtypes=None):
        if not obj:
            return None
        send = objc.objc_msgSend
        send.restype = restype
        send.argtypes = [c_void_p, c_void_p] + (argtypes or [])
        return send(obj, _sel(name), *args)

    def _app():
        return _msg(_cls("NSApplication"), "sharedApplication")

    def _window():
        app = _app()
        windows = _msg(app, "windows")
        count = int(_msg(windows, "count", restype=c_ulong) or 0) if windows else 0
        fallback = _msg(app, "keyWindow") or _msg(app, "mainWindow")
        for index in range(count):
            win = _msg(windows, "objectAtIndex:", index, argtypes=[c_ulong])
            title = _msg(win, "title")
            text = _msg(title, "UTF8String", restype=c_char_p) if title else None
            if text and b"Probation" in text:
                return win
            if fallback is None:
                fallback = win
        return fallback

    def _cursor():
        point = cg.CGEventGetLocation(cg.CGEventCreate(None))
        return point.x, point.y

    def _cocoa_to_cg(x, y):
        return x, cg.CGDisplayBounds(cg.CGMainDisplayID()).size.height - y

    class Controls:
        def __init__(self):
            self.window = _window()
            self.windowed = None
            self.center = None
            self.last = perf_counter()
            self.hidden = False
            self._down = set()

        def _ns_window(self):
            self.window = _window() or self.window
            return self.window

        def toggle_fullscreen(self):
            """Keep the existing GLUT context, changing only its window frame."""
            win = self._ns_window()
            if not win:
                return
            if self.windowed is None:
                saved = (_msg(win, "styleMask", restype=c_ulong),
                         _msg(win, "frame", restype=NSRect))
                screen = _msg(win, "screen") or _msg(_cls("NSScreen"), "mainScreen")
                target = _msg(screen, "frame", restype=NSRect)
                _msg(win, "setStyleMask:", 0, argtypes=[c_ulong])
                _msg(win, "setFrame:display:", target, True, argtypes=[NSRect, c_bool])
                self.windowed = saved
            else:
                style, frame = self.windowed
                _msg(win, "setStyleMask:", style, argtypes=[c_ulong])
                _msg(win, "setFrame:display:", frame, True, argtypes=[NSRect, c_bool])
                self.windowed = None
            _msg(win, "makeKeyAndOrderFront:", None, argtypes=[c_void_p])

        def request_close(self):
            self.release()
            win = self._ns_window()
            if win:
                _msg(win, "close")

        def alive(self):
            win = self._ns_window()
            return bool(win and _msg(win, "isVisible", restype=c_bool))

        def client_size(self):
            win = self._ns_window()
            view = _msg(win, "contentView") if win else None
            if not view:
                return None
            bounds = _msg(view, "bounds", restype=NSRect)
            width, height = int(bounds.size.width), int(bounds.size.height)
            if width and height:
                return width, height
            return None

        def focused(self):
            win = self._ns_window()
            # Borderless fullscreen windows often stay non-key on macOS, so
            # treat the visible active window as focused for capture and polling.
            return bool(win and _msg(_app(), "isActive", restype=c_bool)
                        and _msg(win, "isVisible", restype=c_bool))

        def release(self):
            if self.center is not None:
                self.center = None
                if self.hidden:
                    _msg(_cls("NSCursor"), "unhide")
                    self.hidden = False

        def _content_rect(self):
            win = self._ns_window()
            view = _msg(win, "contentView") if win else None
            if not view:
                return None
            bounds = _msg(view, "bounds", restype=NSRect)
            framed = _msg(view, "convertRect:toView:", bounds, None,
                          restype=NSRect, argtypes=[NSRect, c_void_p])
            return _msg(win, "convertRectToScreen:", framed, restype=NSRect, argtypes=[NSRect])

        def capture(self):
            if not self.focused():
                return
            rect = self._content_rect()
            if not rect:
                return
            cocoa_x = rect.origin.x + rect.size.width / 2
            cocoa_y = rect.origin.y + rect.size.height / 2
            target = CGPoint(*_cocoa_to_cg(cocoa_x, cocoa_y))
            if cg.CGWarpMouseCursorPosition(target) == 0:
                if self.center is None and not self.hidden:
                    _msg(_cls("NSCursor"), "hide")
                    self.hidden = True
                self.center = target.x, target.y
                self.last = perf_counter()


        def pointer(self):
            if not self.focused():
                return None
            win = self._ns_window()
            view = _msg(win, "contentView") if win else None
            if not view:
                return None
            mouse = _msg(win, "mouseLocationOutsideOfEventStream", restype=NSPoint)
            point = _msg(view, "convertPoint:fromView:", mouse, None,
                         restype=NSPoint, argtypes=[NSPoint, c_void_p])
            bounds = _msg(view, "bounds", restype=NSRect)
            y = point.y if _msg(view, "isFlipped", restype=c_bool) else bounds.size.height - point.y
            return int(point.x), int(y)

        def drag_position(self):
            """Read a held left button without capturing or warping the cursor."""
            if self.focused() and cg.CGEventSourceButtonState(SESSION, LEFT_BUTTON):
                return self.pointer()
            return None

        def shift(self):
            return bool(cg.CGEventSourceKeyState(SESSION, KEY_SHIFT))

        def taps(self):
            if not self.focused():
                self._down = set()
                return ()
            def held(key):
                return bool(cg.CGEventSourceKeyState(SESSION, DARWIN_KEYS[key]))
            pressed, self._down = pressed_once(held, self._down)
            return pressed

        def poll(self):
            if not self.focused():
                self.release()
                sleep(.01)
                return None
            now = perf_counter()
            dt = min(now-self.last, .08)
            if dt < 1/144:
                sleep(.001)
                return None
            self.last = now
            dx = dy = 0
            if self.center is not None:
                try:
                    point = _cursor()
                except (TypeError, ValueError, OSError):
                    self.release()
                    return None
                x, y = self.center
                dx, dy = point[0]-x, point[1]-y
                if (dx or dy) and cg.CGWarpMouseCursorPosition(CGPoint(x, y)) != 0:
                    self.release()
                    return None
            def held(code):
                return int(bool(cg.CGEventSourceKeyState(SESSION, code)))
            return (dt, dx, dy, held(KEY_W)-held(KEY_S), held(KEY_D)-held(KEY_A),
                    held(KEY_RIGHT)-held(KEY_LEFT), held(KEY_UP)-held(KEY_DOWN))

else:
    raise ImportError("Probation currently supports Windows and macOS.")
