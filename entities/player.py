"""Physical student and locomotion state. No rendering dependencies."""
from dataclasses import replace
from math import cos, exp, hypot, radians, sin, tau

from config import INDOOR_SPEED, CLEARANCE, EYE_HEIGHT, SPEED, START
from entities.student import Student
from systems.collision import bounded_step
from systems.crowd import slide
from world.layout import DECK_START, DECK_END, DECK_Y, DECK_HEIGHT


class Player:
    radius = CLEARANCE
    sprinting = False
    seated = False

    @property
    def ground(self):
        if DECK_START-4.5 <= self.x <= DECK_END and abs(self.y-DECK_Y)<=31:
            return DECK_HEIGHT
        return 0.0

    @property
    def eye_height(self):
        bob = .12*hypot(self.stride,self.strafe)*sin(self.phase*2)
        return self.ground+EYE_HEIGHT+bob-(4 if self.seated else 0)

    def __init__(self):
        self.student = Student()
        self.place(*START[:2])

    def place(self, x, y, student=None, room=None):
        self.seated=False
        self.room = room
        if student is not None:
            self.student = replace(student)
        self.x, self.y = x,y
        self.phase = 0.0
        self.stop()

    def stop(self):
        self.vx = self.vy = 0.0
        self.stride = self.strafe = 0.0

    @property
    def moving(self):
        return hypot(self.vx,self.vy) > .01 or hypot(self.stride,self.strafe) > .005

    def move(self, campus, dt, heading, forward, right, blockers=()):
        if dt <= 0:
            return
        a = radians(heading)
        pace = INDOOR_SPEED if self.room else SPEED
        if self.sprinting:
            pace *= 1.65
        speed = pace / max(1,hypot(forward,right))
        tx = speed*(forward*sin(a)+right*cos(a))
        ty = speed*(forward*cos(a)-right*sin(a))
        # Integrate exponential acceleration exactly over the frame interval.
        rate = 19 if forward or right else 26
        blend = 1-exp(-rate*dt)
        step_x = tx*dt + (self.vx-tx)*blend/rate
        step_y = ty*dt + (self.vy-ty)*blend/rate
        world = self.room or campus
        x,y = slide(world, self.x,self.y,step_x,step_y, blockers) if blockers else bounded_step(world, self.x,self.y,step_x,step_y)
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
        # Measure progress after sliding and collision, in the player's frame.
        dx,dy = x-self.x,y-self.y
        distance = hypot(dx,dy)
        self.phase = (self.phase + tau*distance/(pace*.62)) % tau
        blend = 1-exp(-20*dt)
        normal = max(distance,pace*dt)
        self.stride += ((dx*sin(a)+dy*cos(a))/normal-self.stride)*blend
        self.strafe += ((dx*cos(a)-dy*sin(a))/normal-self.strafe)*blend
        self.x,self.y = x,y
