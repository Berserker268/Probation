"""First-person eye position and view angles."""
from config import SENSITIVITY, START
from entities.player import Player


class Camera:
    def __init__(self):
        self.player = Player()
        self.reset()

    def reset(self):
        self.player.place(*START[:2])
        self.heading,self.pitch = START[2:]

    @property
    def x(self):
        return self.player.x

    @property
    def y(self):
        return self.player.y

    def advance(self, campus, dt, dx, dy, forward, right):
        self.heading = (self.heading + dx*SENSITIVITY) % 360
        self.pitch = max(-89,min(85,self.pitch-dy*SENSITIVITY))
        self.player.move(campus,dt,self.heading,forward,right)
