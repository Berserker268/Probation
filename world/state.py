"""Geometry and collision data belonging to one campus."""
from dataclasses import dataclass
from math import atan2, cos, sin


@dataclass(frozen=True)
class SeatArc:
    x: float
    y: float
    nx: float
    ny: float
    radius: float
    length: float

    def point(self, s, offset, z):
        angle = s/self.radius
        along = (self.radius+offset)*sin(angle)
        across = (self.radius+offset)*cos(angle)-self.radius
        return (self.x+self.ny*along+self.nx*across,
                self.y-self.nx*along+self.ny*across,z)

    def nearest(self, x, y):
        # Project onto the seat centreline and clamp to the two ends.
        dx,dy = x-self.x,y-self.y
        along = dx*self.ny-dy*self.nx
        across = dx*self.nx+dy*self.ny
        angle = atan2(along/self.radius,1+across/self.radius)
        half = self.length/2
        s = max(-half,min(half,angle*self.radius))
        return self.point(s,.5,0)[:2]


def solid_box(campus, x, y, width, depth):
    """Collect physical footprints once, independent of distant mesh detail."""
    if not campus.distant:
        campus.prop_boxes.append((x-width/2, x+width/2, y-depth/2, y+depth/2))


def solid_circle(campus, x, y, radius):
    if not campus.distant:
        campus.prop_circles.append((x,y,radius))


class Campus:
    """Collect both detail passes, keeping only the detailed collision shapes."""
    indoor = False

    def __init__(self):
        self.geometry = []
        self.tree_sites = []
        self.prop_boxes = []
        self.prop_circles = []
        self.seat_arcs = []
        self.distant = False
