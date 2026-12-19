"""Play the bundled cartoon cues with the operating system's WAV player."""
from math import hypot
from pathlib import Path
import atexit
import os
import signal
import subprocess
import sys

from config import FOUNTAIN_Y

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "probation-sfx"
CUES = {path.stem: path for path in sorted(PACK.glob("*.wav"))}
NEAR = 220


def _state(play):
    user = play.user
    game = play.game
    player = user.camera.player if user else None
    peers = []
    if game and user:
        for peer in game.players.values():
            if peer is user:
                continue
            other = peer.camera.player
            peers.append((peer.id, other.x, other.y, bool(other.room), other.moving,
                          peer.item, peer.detention, peer.suspicion, peer.message))
    return {
        "area": None if not player else (("campus", 0) if not player.room else (player.room.name, player.room.level)),
        "item": user.item if user else "",
        "detention": user.detention if user else 0,
        "overlay": play.overlay,
        "moving": bool(player and player.moving),
        "indoor": bool(player and player.room),
        "sprinting": bool(player and player.sprinting),
        "stamina": user.stamina if user else 100,
        "suspicion": user.suspicion if user else 0,
        "message": user.message if user else "",
        "proxies": tuple(sorted(game.proxies)) if game else (),
        "kind": game.kind if game else "",
        "slot": (game.day, game.slot) if game else (0, 0),
        "remaining": game.remaining if game else 0,
        "exam": bool(game and game.kind == "EXAM"),
        "flights": len(game.flights) if game else 0,
        "items": len(game.items) if game else 0,
        "books": tuple(sorted(user.paper.books)) if user and user.paper else (),
        "submitted": tuple(record.submitted for record in user.records) if user else (),
        "present": user.present if user else False,
        "x": player.x if player else 0,
        "y": player.y if player else 0,
        "peers": tuple(peers),
        "note": user.message if user and user.notice else "",
    }


def cues_for(play, previous):
    now = _state(play)
    shots = []
    if previous:
        if now["area"] != previous["area"]:
            shots.append("door-open" if now["area"] and now["area"][0] != "campus" else "door-close")
        if now["item"] and now["item"] != previous["item"]:
            shots.append("assignment-grab" if now["item"] == "ASSIGNMENT" else "item-pickup")
        if previous["item"] and not now["item"] and now["flights"] > previous["flights"]:
            shots.append("item-throw")
        elif previous["item"] and not now["item"]:
            shots.append("item-drop")
        if now["flights"] < previous["flights"] or (now["items"] > previous["items"] and previous["flights"]):
            shots.append("food-splat" if previous["item"] == "FOOD" or now["item"] == "FOOD" else "prop-impact-distraction")
        if now["stamina"] > previous["stamina"] + 20:
            shots.append("snack-eat")
        if now["suspicion"] > previous["suspicion"] + 20 and not now["detention"]:
            shots.append("teacher-suspicious")
        if now["detention"] and not previous["detention"]:
            shots.extend(("teacher-alert-whistle", "detention-bell"))
        if now["proxies"] != previous["proxies"] and len(now["proxies"]) > len(previous["proxies"]):
            shots.append("dummy-place")
        if "DUMMY FOUND" in now["note"] and now["note"] != previous["note"]:
            shots.append("dummy-poof")
        if now["submitted"] != previous["submitted"] and any(now["submitted"]):
            shots.append("assignment-submit")
        if "RECORDS UPDATED" in now["note"] and now["note"] != previous["note"]:
            shots.extend(("op100-typing", "op100-success"))
        if now["books"] != previous["books"]:
            shots.append("book-page-flip")
        if "ANSWER" in now["note"] and now["note"] != previous["note"]:
            shots.append("answer-pass")
        if now["present"] and not previous["present"]:
            shots.append("school-bell")
        if now["slot"] != previous["slot"] and now["kind"] == "CLASS":
            shots.append("school-bell")
        if now["exam"] and now["remaining"] <= 30 and int(now["remaining"]) != int(previous["remaining"]):
            shots.append("exam-tick-urgent")
        if now["overlay"] and now["overlay"] != previous["overlay"]:
            shots.append("ui-confirm" if now["overlay"] == "confirm" else "ui-click")
        if previous["overlay"] == "confirm" and now["overlay"] is None:
            shots.append("ui-confirm")
        if now["sprinting"] and now["stamina"] < 20 and previous["stamina"] >= 20:
            shots.append("sprint-pant-low-stamina")
        for peer, old in zip(now["peers"], previous["peers"]):
            if hypot(peer[1] - now["x"], peer[2] - now["y"]) > NEAR:
                continue
            if peer[5] and peer[5] != old[5]:
                shots.append("item-pickup")
            if peer[6] and not old[6]:
                shots.append("teacher-alert-whistle")
        if now["moving"]:
            indoor = now["indoor"]
            step = "footstep-indoor-1" if indoor else "footstep-outdoor-1"
            alt = "footstep-indoor-2" if indoor else "footstep-outdoor-2"
            shots.append(alt if previous.get("step") == step else step)
            now["step"] = shots[-1]
        for peer in now["peers"]:
            if peer[4] and hypot(peer[1] - now["x"], peer[2] - now["y"]) <= NEAR:
                shots.append("footstep-indoor-2" if peer[3] else "footstep-outdoor-2")
                break
    fountain = bool(play.user and not play.user.camera.player.room
                    and hypot(now["x"], now["y"] - FOUNTAIN_Y) < 170
                    and not (play.briefing))
    now["oneshots"] = shots
    now["fountain"] = fountain
    return now


def _mci(command):
    from ctypes import windll, create_unicode_buffer
    buf = create_unicode_buffer(256)
    windll.winmm.mciSendStringW(command, buf, 255, None)


def _start(path, loop, alias):
    path = str(path)
    if sys.platform == "win32":
        _mci(f"close {alias}")
        _mci(f'open "{path}" type waveaudio alias {alias}')
        _mci(f"play {alias}" + (" repeat" if loop else ""))
        return alias
    handle = subprocess.Popen(
        [sys.executable, "-c", _GUARD, str(os.getpid()), path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    return handle


def _stop(handle):
    if sys.platform == "win32":
        if handle:
            _mci(f"stop {handle}")
            _mci(f"close {handle}")
        return
    if not handle:
        return
    pid = handle.pid
    try:
        os.killpg(pid, signal.SIGTERM)
    except OSError:
        if handle.poll() is None:
            handle.terminate()
    try:
        handle.wait(timeout=.3)
    except subprocess.TimeoutExpired:
        handle.kill()
        try:
            os.killpg(pid, signal.SIGKILL)
        except OSError:
            pass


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


class Sfx:
    def __init__(self, play_oneshot=None, play_loop=None, stop=None):
        self.play_oneshot = play_oneshot or self._oneshot
        self.play_loop = play_loop or self._loop
        self.stop = stop or self._stop_all
        self.previous = None
        self.handles = []
        self.fountain = None
        self.closed = False
        self.alias = 0
        self.foot = 0
        atexit.register(self.close)

    def _oneshot(self, name):
        path = CUES.get(name)
        if not path or not path.is_file():
            return
        self.alias += 1
        handle = _start(path, False, f"probation_sfx_{self.alias}")
        self.handles.append(handle)
        self.handles = [item for item in self.handles if sys.platform == "win32" or item.poll() is None][-12:]

    def _loop(self, name):
        path = CUES.get(name)
        if path and path.is_file():
            self.fountain = _start(path, True, "probation_fountain")

    def _stop_all(self):
        _stop(self.fountain)
        self.fountain = None
        for handle in self.handles:
            _stop(handle)
        self.handles = []
        if sys.platform != "win32":
            subprocess.run(["pkill", "-f", "afplay .*probation-sfx"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def update(self, play, creator):
        if self.closed:
            return
        if creator.landing or creator.active or play.mode != "play" or not play.user:
            if self.fountain:
                _stop(self.fountain)
                self.fountain = None
            self.previous = None
            return
        state = cues_for(play, self.previous)
        for name in state["oneshots"]:
            if name.startswith("footstep"):
                self.foot += 1
                if self.foot % 8:
                    continue
            self.play_oneshot(name)
        if state["fountain"] and not self.fountain:
            self.play_loop("fountain-loop")
        elif not state["fountain"] and self.fountain:
            _stop(self.fountain)
            self.fountain = None
        elif state["fountain"] and sys.platform != "win32" and self.fountain and self.fountain.poll() is not None:
            self.play_loop("fountain-loop")
        self.previous = state

    def close(self):
        self.closed = True
        self.stop()
