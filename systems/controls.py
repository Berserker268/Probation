"""Windows input for the inspection camera. No extra GLUT callbacks needed."""
from ctypes import Structure, sizeof, WinDLL, byref, POINTER
from ctypes.wintypes import HWND, POINT, RECT, DWORD, HANDLE, BOOL, SHORT, INT
from time import perf_counter, sleep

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

    def client_size(self):
        rect = RECT()
        if api.GetClientRect(self.window, byref(rect)) and rect.right and rect.bottom:
            return rect.right, rect.bottom
        return None

    def focused(self):
        return self.window and api.GetForegroundWindow() == self.window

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
        if self.center is None:
            sleep(.01)
            return None
        now = perf_counter()
        dt = min(now-self.last, .08)
        if dt < 1/144:
            sleep(.001)
            return None
        self.last = now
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
        return dt, dx, dy, held('W')-held('S'), held('D')-held('A')
