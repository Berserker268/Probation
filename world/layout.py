"""Building footprints, entrance points, routes and lake boundary."""
from config import FOUNTAIN_Y, GATE_Y, HALL_BY_GENDER
from dataclasses import dataclass
from math import cos, hypot, sin, tau


@dataclass(frozen=True)
class Building:
    x: int
    y: int
    width: int
    depth: int
    floors: int

    @property
    def entrance(self):
        return self.x, self.y - self.depth / 2


BUILDINGS = {
    "academic": Building(0, 35, 472, 236, 3),
    "faculty": Building(-875, 42, 320, 186, 3),
    "exam": Building(-335, 707, 392, 220, 2),
    "library": Building(826, -351, 336, 192, 2),
    "cafe": Building(-825, -560, 300, 166, 1),
    "cedar": Building(-304, -650, 240, 264, 3),
    "maple": Building(304, -642, 240, 248, 3),
}
# Facade, roof, trim
PALETTES = {
    "academic": (0xda886a, 0x365966, 0xffe2c8),
    "faculty": (0xf0b996, 0x447976, 0xffeddb),
    "exam": (0xc79897, 0x525270, 0xffdfcd),
    "library": (0x7eacb2, 0x35445e, 0xffce95),
    "cafe": (0xf0b36f, 0xc94a40, 0xffead1),
    "cedar": (0xc97961, 0x365e64, 0xffe1c1),
    "maple": (0xeaa279, 0x59516b, 0xffefda),
}


def hall_spawn(gender):
    """Student feet position on the path clear of the entrance steps."""
    hall = BUILDINGS[HALL_BY_GENDER[gender.strip().lower()]]
    x, y = hall.entrance
    return x, y - 67, 0


# The main axis ends at the clock steps. Two bypasses meet on the rear lawn.
ROUTES = [
    [(0,GATE_Y),(0,-900),(0,-612),(0,FOUNTAIN_Y),(0,-151)],
    [(-825,-857),(-550,-886),(-304,-849),(0,-900),(304,-833),(540,-792),(826,-512)],
    [(-825,-857),(-825,-705)],
    [(-825,-857),(-1068,-766),(-1102,-400),(-1037,-134),(-875,-120)],
    [(-875,-120),(-567,-143),(-380,-303),(0,FOUNTAIN_Y),(364,-298),(546,-469),(826,-512)],
    [(-547,-883),(-545,-575),(-537,-381),(-567,-143)],
    [(-380,-303),(-372,20),(-315,246),(0,326),(295,256),(364,-40),(364,-298)],
    [(-1037,-134),(-1134,-64),(-1115,141),(-938,344),(-609,482),(-335,532),(0,326)],
    [(364,-40),(452,139),(790,217),(1083,78),(1120,-351),(1054,-514),(826,-512)],
    [(0,326),(245,517),(433,621),(535,625)],
    [(0,326),(0,583),(65,820),(476,913),(873,902),(1157,865)],
    [(790,217),(819,304)],
]


def path_sample(points, parameter):
    """Position, unit tangent and signed curvature of a Catmull-Rom route."""
    i = min(int(parameter),len(points)-2)
    t = parameter-i
    knots = points[max(i-1,0)],points[i],points[i+1],points[min(i+2,len(points)-1)]
    coords, tangent, acceleration = [], [], []
    for a,b,c,d in zip(*knots):
        u,v,w = c-a, 2*a-5*b+4*c-d, 3*(b-c)+d-a
        coords.append(b+.5*t*(u+t*(v+t*w)))
        tangent.append(.5*u+t*(v+1.5*t*w))
        acceleration.append(v+3*t*w)
    dx,dy = tangent
    ax,ay = acceleration
    speed = hypot(dx,dy)
    return coords[0],coords[1],dx/speed,dy/speed,(dx*ay-dy*ax)/speed**3


LAKE_CENTER = (777,-46)
DECK_Y = -39
DECK_START = 515
DECK_PLANKS = 16
DECK_HEIGHT = 4
DECK_END = DECK_START + 10*(DECK_PLANKS-1) + 4.5


def shoreline(radius):
    x,y = LAKE_CENTER
    points = []
    for i in range(36):
        a = tau*i/36
        r = radius*(1+.12*sin(3*a))
        points.append((x+1.16*r*cos(a),y+.64*r*sin(a),0))
    return points


WATER_EDGE = shoreline(174)
BANK = shoreline(185)
