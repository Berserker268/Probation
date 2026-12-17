"""First-person camera motion and orientation."""
from config import SENSITIVITY, SPEED, START
from math import cos, exp, hypot, radians, sin
from systems.collision import bounded_step


class Camera:
    def __init__(self):
        self.x, self.y, self.heading, self.pitch = START
        self.vx = self.vy = 0.0

    def advance(self, campus, dt, dx, dy, forward, right):
        self.heading = (self.heading + dx*SENSITIVITY) % 360
        self.pitch = max(-85,min(85,self.pitch-dy*SENSITIVITY))
        a = radians(self.heading)
        speed = SPEED / max(1,hypot(forward,right))
        tx = speed*(forward*sin(a)+right*cos(a))
        ty = speed*(forward*cos(a)-right*sin(a))
        # Integrate exponential acceleration exactly over the frame interval.
        rate = 19 if forward or right else 26
        blend = 1-exp(-rate*dt)
        step_x = tx*dt + (self.vx-tx)*blend/rate
        step_y = ty*dt + (self.vy-ty)*blend/rate
        x,y = bounded_step(campus, self.x,self.y,step_x,step_y)
        self.vx += (tx-self.vx)*blend
        self.vy += (ty-self.vy)*blend
        # Remove only the velocity into the obstacle, preserving lateral momentum.
        nx,ny = x-(self.x+step_x),y-(self.y+step_y)
        length = hypot(nx,ny)
        if length > 1e-8:
            nx,ny = nx/length,ny/length
            inward = min(0,self.vx*nx+self.vy*ny)
            self.vx -= inward*nx
            self.vy -= inward*ny
        self.x,self.y = x,y
