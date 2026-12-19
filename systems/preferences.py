"""Local camera preferences shared by solo and LAN input."""
from dataclasses import asdict, dataclass
import json
import os
import sys
from pathlib import Path

from config import SENSITIVITY

if sys.platform == "darwin":
    ROOT = Path.home() / "Library" / "Application Support"
else:
    ROOT = Path(os.environ.get("LOCALAPPDATA", Path.home()))
FILE = ROOT / "Probation" / "settings.json"


@dataclass
class Preferences:
    sensitivity: int = 100
    fov: int = 70
    invert: bool = False

    def adjust(self, action):
        step = -1 if action.endswith("<") else 1
        if action.startswith("speed"):
            self.sensitivity = max(25, min(200, self.sensitivity + 5*step))
        elif action.startswith("fov"):
            self.fov = max(55, min(95, self.fov + 5*step))
        elif action == "invert":
            self.invert = not self.invert
        elif action == "reset":
            self.__init__()

    def look(self, camera, dx, dy):
        scale = SENSITIVITY*self.sensitivity/100
        camera.heading = (camera.heading + dx*scale) % 360
        pitch = camera.pitch + dy*scale*(1 if self.invert else -1)
        camera.pitch = max(-89, min(85, pitch))

    def save(self, path=FILE):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(asdict(self)), encoding="utf8")
            return True
        except OSError:
            return False

    @classmethod
    def load(cls, path=FILE):
        try:
            prefs = cls(**json.loads(path.read_text(encoding="utf8")))
            if (type(prefs.sensitivity) is int and 25 <= prefs.sensitivity <= 200
                    and type(prefs.fov) is int and 55 <= prefs.fov <= 95
                    and type(prefs.invert) is bool):
                return prefs
        except (OSError, ValueError, TypeError):
            pass
        return cls()
