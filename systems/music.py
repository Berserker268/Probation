"""Play the bundled soundtrack with the operating system's WAV player."""
from math import hypot
from pathlib import Path
import atexit
import os
import signal
import subprocess
import sys

from systems.term import PASS
from config import FIELD, FOUNTAIN_Y, GATE_Y
from world.layout import BUILDINGS, LAKE_CENTER

ROOT = Path(__file__).resolve().parent.parent
TRACKS = {
    "title": ROOT / "probation-music" / "01-title-screen.wav",
    "halls": ROOT / "probation-music" / "02-residence-halls.wav",
    "plaza": ROOT / "probation-music" / "03-main-gate-plaza.wav",
    "fountain": ROOT / "probation-music" / "04-courtyard-fountain.wav",
    "park": ROOT / "probation-music" / "05-campus-park.wav",
    "sports": ROOT / "probation-music" / "06-sports-ground.wav",
    "academic": ROOT / "probation-music" / "07-academic-building.wav",
    "faculty": ROOT / "probation-music" / "08-faculty-offices.wav",
    "exam": ROOT / "probation-music 2" / "09-exam-hall.wav",
    "exam_urgent": ROOT / "probation-music 2" / "09b-exam-hall-urgent.wav",
    "library": ROOT / "probation-music 2" / "10-aysha-abed-library.wav",
    "cafe": ROOT / "probation-music 2" / "11-tripti-cafeteria.wav",
    "caught": ROOT / "probation-music 2" / "12-stinger-caught.wav",
    "detention": ROOT / "probation-music 2" / "13-loop-detention-5s.wav",
    "pass": ROOT / "probation-music 2" / "14-stinger-graduation-pass.wav",
    "fail": ROOT / "probation-music 2" / "15-stinger-course-fail.wav",
}
LOOPS = {
    "title", "halls", "plaza", "fountain", "park", "sports",
    "academic", "faculty", "exam", "exam_urgent", "library", "cafe", "detention",
}
ROOMS = {
    "academic": "academic", "faculty": "faculty", "exam": "exam",
    "library": "library", "cafe": "cafe", "cedar": "halls", "maple": "halls",
}


def outdoor_track(x, y):
    cedar = BUILDINGS["cedar"].entrance
    maple = BUILDINGS["maple"].entrance
    if hypot(x - cedar[0], y - cedar[1]) < 190 or hypot(x - maple[0], y - maple[1]) < 190:
        return "halls"
    if hypot(x, y - FOUNTAIN_Y) < 170:
        return "fountain"
    if hypot(x - LAKE_CENTER[0], y - LAKE_CENTER[1]) < 240:
        return "park"
    if hypot(x - FIELD[0], y - FIELD[1]) < 200:
        return "sports"
    if y < GATE_Y + 280:
        return "plaza"
    return "plaza"


def track_for(play, creator):
    if creator.landing or creator.active or play.mode == "creator":
        return "title"
    user = play.user
    game = play.game
    if user and game:
        if game.finished:
            grades = [record.grade() for record in user.records]
            return "pass" if min(grades) >= PASS else "fail"
        if user.detention:
            return "detention"
        player = user.camera.player
        if player.room:
            name = ROOMS[player.room.name]
            if name == "exam" and game.kind == "EXAM" and game.remaining <= 30:
                return "exam_urgent"
            return name
        return outdoor_track(player.x, player.y)
    return "title"


# Keep afplay alive only while the game process is alive. Cocoa quit can
# end Python without running atexit, so the player itself watches the parent.
_GUARD = """
import os, signal, subprocess, sys, time
parent = int(sys.argv[1])
player = subprocess.Popen(["afplay", sys.argv[2]])

def stop(*_):
    if player.poll() is None:
        player.terminate()
        try:
            player.wait(timeout=0.4)
        except subprocess.TimeoutExpired:
            player.kill()
    raise SystemExit(0)

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)
while player.poll() is None:
    try:
        os.kill(parent, 0)
    except OSError:
        stop()
    time.sleep(0.12)
"""


def _mci(command):
    from ctypes import windll, create_unicode_buffer
    buf = create_unicode_buffer(256)
    windll.winmm.mciSendStringW(command, buf, 255, None)


def _start(path, loop):
    path = str(path)
    if sys.platform == "win32":
        alias = "probation_music_loop" if loop else "probation_music_sting"
        _mci(f"close {alias}")
        _mci(f'open "{path}" type waveaudio alias {alias}')
        _mci(f"play {alias}" + (" repeat" if loop else ""))
        return alias
    return subprocess.Popen(
        [sys.executable, "-c", _GUARD, str(os.getpid()), path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def _stop(handle):
    if sys.platform == "win32":
        if handle:
            _mci(f"stop {handle}")
            _mci(f"close {handle}")
        return
    if not handle or handle is True:
        return
    pid = handle.pid
    try:
        os.killpg(pid, signal.SIGTERM)
    except OSError:
        if handle.poll() is None:
            handle.terminate()
    try:
        handle.wait(timeout=.4)
    except subprocess.TimeoutExpired:
        handle.kill()
        try:
            os.killpg(pid, signal.SIGKILL)
        except OSError:
            pass


def _sweep():
    if sys.platform == "win32":
        return
    subprocess.run(["pkill", "-f", "afplay .*probation-music"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class Music:
    def __init__(self, play_loop=None, play_sting=None, stop=None):
        self.play_loop = play_loop or self._loop
        self.play_sting = play_sting or self._sting
        self.stop = stop or self._stop_all
        self.current = None
        self.handle = None
        self.sting = None
        self.detention = 0
        self.ended = False
        self.handles = []
        self.closed = False
        atexit.register(self.close)

    def _loop(self, name):
        self._stop_loop()
        path = TRACKS[name]
        if path.is_file():
            self.handle = _start(path, True)
            self.handles.append(self.handle)

    def _sting(self, name):
        path = TRACKS[name]
        if path.is_file():
            self.sting = _start(path, False)
            self.handles.append(self.sting)

    def _stop_loop(self):
        _stop(self.handle)
        self.handle = None

    def _stop_all(self):
        self._stop_loop()
        _stop(self.sting)
        for handle in self.handles:
            _stop(handle)
        self.handles = []
        self.sting = None
        self.current = None
        _sweep()

    def update(self, play, creator):
        if self.closed:
            return
        user = play.user
        detention = user.detention if user else 0
        if detention and not self.detention:
            self.play_sting("caught")
        self.detention = detention
        name = track_for(play, creator)
        if name in ("pass", "fail"):
            if not self.ended:
                self.stop()
                self.play_sting(name)
                self.ended = True
                self.current = name
            return
        self.ended = False
        if name != self.current:
            self.play_loop(name)
            self.current = name
            return
        if sys.platform != "win32" and self.handle and self.handle is not True:
            if self.handle.poll() is not None and name in LOOPS:
                self.play_loop(name)

    def close(self):
        self.closed = True
        self.stop()
        _sweep()
