"""Probation | first-person campus inspection (Z is up)."""
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos, tau, radians, hypot, exp, ceil, sqrt, atan2
from time import perf_counter
import visibility
from controls import Controls
from OpenGL.GL import (glBegin, glEnd, glVertex3f, glColor3f, glClear,
                       glViewport, glMatrixMode, glLoadIdentity, GL_QUADS,
                       GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT,
                       GL_MODELVIEW, GL_PROJECTION)
from OpenGL.GLU import gluPerspective, gluLookAt
from OpenGL.GLUT import (glutInit, glutInitDisplayMode, glutInitWindowSize,
                         glutCreateWindow, glutDisplayFunc, glutSwapBuffers,
                         glutMainLoop, glutKeyboardFunc, glutMouseFunc, glutPostRedisplay,
                         glutIdleFunc,
                         GLUT_DOUBLE, GLUT_RGB, GLUT_DEPTH)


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
CREAM, INK, GLASS = 0xffeedc, 0x323247, 0x719aae
WOOD, STONE, PATH = 0x995c47, 0xb38e81, 0xecd4bc
GRASS, SHADE = 0x8eb866, 0x527b58
EYE_HEIGHT = 25
FOUNTAIN_Y = -305
FIELD = (825,625)
GATE_Y = -1040
PORCH_END = GATE_Y - 200
PORCH_HALF = 100
GATE_HALF = 61  # Inside edges of the two pillar bases
GATE_DEPTH = 21
CLEARANCE = 6

# The residence assignments follow the left/right order in the supplied sketch.
HALL_BY_GENDER = {"female": "cedar", "male": "maple"}


def hall_spawn(gender):
    """Future character feet position on the path clear of the entrance steps."""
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
geometry = []
tree_sites = []
TRUNK_RADIUS = 6.5
BASIN_RADIUS = 76
prop_boxes = []
prop_circles = []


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


seat_arcs = []


def solid_box(x, y, width, depth):
    """Collect physical footprints once, independent of distant mesh detail."""
    if not distant:
        prop_boxes.append((x-width/2, x+width/2, y-depth/2, y+depth/2))


def solid_circle(x, y, radius):
    if not distant:
        prop_circles.append((x,y,radius))

distant = False


def tint(color, light=1):
    return tuple(min(1, ((color >> shift) & 255)*light/255) for shift in (16,8,0))


@dataclass(frozen=True)
class Water:
    kind: str
    phase: float = 0
    direction: float = 0


water_time = 0.0
water_visible = False


def face(color, a, b, c, d, light=1):
    rgb = color if callable(color) or isinstance(color,Water) else tint(color,light)
    poly = list(dict.fromkeys((a,b,c,d)))
    if len(poly) >= 3:
        normal = visibility.plane(poly)
        if normal:
            geometry.append((normal,rgb,poly))


def render_faces(faces):
    """Replay the ordered geometry, retaining colour between adjacent faces."""
    global water_visible
    last = None
    for rgb,poly in faces:
        if isinstance(rgb,Water):
            water_visible = True
            draw_water(rgb,poly,water_time)
            last = None
            continue
        a,b,c,d = poly
        if len(rgb)==4:
            if rgb[0] is not last:
                glColor3f(*rgb[0])
            glVertex3f(*a)
            glColor3f(*rgb[1])
            glVertex3f(*b)
            glColor3f(*rgb[2])
            glVertex3f(*c)
            if rgb[3] is not rgb[2]:
                glColor3f(*rgb[3])
            last = rgb[3]
        else:
            if rgb is not last:
                glColor3f(*rgb)
            last = rgb
            glVertex3f(*a)
            glVertex3f(*b)
            glVertex3f(*c)
        glVertex3f(*d)


def tile(x, y, w, d, color, z=0):
    a, b, s, n = x-w/2, x+w/2, y-d/2, y+d/2
    face(color, (a,s,z), (b,s,z), (b,n,z), (a,n,z))


def box(x, y, z, w, d, h, color):
    """Closed solid, with different shades for each orientation."""
    a, b, s, n, t = x-w/2, x+w/2, y-d/2, y+d/2, z+h
    face(color,(a,s,z),(a,n,z),(b,n,z),(b,s,z))
    # A cooler reflected horizon at the foot of each window, brighter sky above.
    if color == GLASS:
        def glass(u,v,k):
            t = (k-z)/h
            return .16+.50*t,.28+.51*t,.38+.54*t
        color = glass
    elif h >= 22 and w >= 12 and d >= 12:
        base = color
        def wall(light):
            def surface(u,v,k):
                r,g,b = tint(base,light*(.77+.23*min(1,(k-z)/32)))
                return min(1,r*1.05),g,min(1,b+.045*(1-light))
            return surface
        face(wall(.72),(b,n,z),(a,n,z),(a,n,t),(b,n,t))
        face(wall(.88),(a,n,z),(a,s,z),(a,s,t),(a,n,t))
        face(wall(.67),(b,s,z),(b,n,z),(b,n,t),(b,s,t))
        face(wall(.99),(a,s,z),(b,s,z),(b,s,t),(a,s,t))
        tile(x,y,w,d,base,t)
        return
    face(color,(b,n,z),(a,n,z),(a,n,t),(b,n,t),.78)
    face(color,(a,n,z),(a,s,z),(a,s,t),(a,n,t),.70)
    face(color,(b,s,z),(b,n,z),(b,n,t),(b,s,t),.70)
    face(color, (a,s,z), (b,s,z), (b,s,t), (a,s,t), .87)
    tile(x, y, w, d, color, t)


def ring(x, y, z, outer, inner, color, count=24):
    def point(i, r):
        return x+r*cos(tau*i/count), y+r*sin(tau*i/count), z
    for i in range(count):
        face(color, point(i,outer), point(i+1,outer),
             point(i+1,inner), point(i,inner))


def taper(x, y, z, r, top, h, color, count=10):
    """Tapered solids with a continuous directional highlight."""
    def point(i, radius, height):
        return x+radius*cos(tau*i/count), y+radius*sin(tau*i/count), height
    def curved(u,v,k):
        radius = max(.01,r+(top-r)*(k-z)/h)
        return tint(color,.81-.14*(u-x)/radius-.12*(v-y)/radius)
    side = curved if r >= 5 and not distant and not isinstance(color,Water) else color
    ring(x,y,z,0,r,color,count)
    for i in range(count):
        face(side, point(i,r,z), point(i+1,r,z), point(i+1,top,z+h),
             point(i,top,z+h), .84-.14*cos(tau*(i+.5)/count))
    if top:
        ring(x, y, z+h, top, 0, color, count)


def limb(start, end, base, tip, count=6):
    """Tapered bark with parallel cross sections, angled toward a branch tip."""
    for i in range(count):
        a,b = tau*i/count,tau*(i+1)/count
        def vertex(origin,r,angle):
            return origin[0]+r*cos(angle),origin[1]+r*sin(angle),origin[2]
        light = .83-.15*cos(a)-.12*sin(a)+.05*cos(4*a)
        face(0x78543e,vertex(start,base,a),vertex(start,base,b),
             vertex(end,tip,b),vertex(end,tip,a),light)


def foliage(x,y,z,width,height,color,seed,profile,sides):
    """Build a lobed crown or a skirt of needles around an off-centre tip."""
    def shade(u,v,k):
        a,b,c = (u-x)/width,(v-y)/width,(k-z)/height
        light = .54+.61*c-.22*a-.14*b
        return tint(color,light+.085*sin(.31*u+.13*v+.22*k))
    def vertex(i,level):
        t,spread = level
        a = tau*(i%sides)/sides+seed
        radius = width*spread*(1+.15*cos(3*a+seed)+.075*sin(5*a-seed))
        return (x+radius*cos(a)+.13*width*t*cos(seed),
                y+.94*radius*sin(a)+.13*width*t*sin(seed),z+height*t)
    for low,high in zip(profile,profile[1:]):
        for i in range(sides):
            face(shade,vertex(i,low),vertex(i+1,low),
                 vertex(i+1,high),vertex(i,high))


def tree(x, y, pine=False, size=1):
    r = 23*size
    seed = (x*.173+y*.371)%tau
    color = (0x588746,0x719343,0x799e56,0x46764a,0x8b9b43)[int(seed*5/tau)]
    height = r*(1+.09*sin(4*seed))
    if distant:
        box(x,y,0,8,8,1.4*r,WOOD)
        profile = [(0,0),(.14,1),(1,0)] if pine else [(0,0),(.24,1),(.73,.86),(1,0)]
        foliage(x,y,.81*r,r,height*(2.55 if pine else 2.1),
                0x386e55 if pine else color,seed,profile,6)
        return
    tree_sites.append((x,y,r))
    # Keep the trunk upright at eye level so its original collision still fits.
    fork = (x,y,.84*r)
    limb((x,y,0),(x,y,7),TRUNK_RADIUS,4.7,8)
    limb((x,y,7),fork,4.7,3.5,8)
    if pine:
        limb(fork,(x,y,1.55*r),3.5,2)
        for i in range(4):
            foliage(x,y,.75*r+i*.47*height,r*(1-.16*i),height*1.21,
                    (0x285840,0x31694d,0x387653,0x49855e)[i],seed+i*1.2,
                    [(0,0),(.13,1),(.52,.58),(1,0)],8)
        return
    # Forked limbs support staggered masses of leaves instead of one solid crown.
    profile = [(0,0),(.32,1),(.77,.84),(1,0)]
    for i in range(3):
        angle = seed+i*tau/3
        u,v = x+.60*r*cos(angle),y+.60*r*sin(angle)
        base = r*(1.03+.11*cos(angle*2))
        limb(fork,(u,v,base+.39*r),2.45,1.15,5)
        foliage(u,v,base,r*(.55+.05*sin(angle)),height*1.10,color,angle,profile,6)
    limb(fork,(x,y,1.98*r),3.4,1.6)
    foliage(x,y,1.72*r,.80*r,height*1.22,color,seed+.8,profile,8)


def bench(x, y, nx, ny, radius, length=52):
    """Arc seat with its back facing the unit direction (nx, ny)."""
    arc = SeatArc(x,y,nx,ny,radius,length)
    point = arc.point

    def plank(start, end, front, back, z, height, color, segments):
        # Extrude a strip. Only close the two exposed ends of each plank.
        def section(s):
            return (point(s,front,z), point(s,back,z),
                    point(s,back,z+height), point(s,front,z+height))
        a,b,c,d = section(start)
        face(color,a,d,c,b,.76)
        for i in range(1,segments+1):
            e,f,g,h = section(start+(end-start)*i/segments)
            face(color,a,e,h,d,.9)
            face(color,b,c,g,f,.76)
            face(color,d,h,g,c)
            a,b,c,d = e,f,g,h
        face(color,a,b,c,d,.76)

    half = length/2
    if distant:
        plank(-half,half,-7,8,5,11,WOOD,2)
        return
    seat_arcs.append(arc)
    for s in (-half*.7,half*.7):
        plank(s-2,s+2,-6,6,0,9,INK,1)
    for offset in (-5,0,5):
        plank(-half,half,offset-2,offset+2,9,3,WOOD,6)
    plank(-half,half,5,8,12,9,0xaf7047,6)


def path_bench(route, sample, side, face_away=False):
    """Follow the same spline as the curb. Positive side is left of travel."""
    x,y,dx,dy,curvature = path_sample(ROUTES[route],sample/8)
    nx,ny = -dy*side,dx*side
    # Parallel curves share a centre. Keep a subtle bow on straight stretches.
    offset = 63
    bend = -side*curvature
    radius = offset+1/bend if abs(bend)>1e-6 else 160
    radius = max(76,min(160,abs(radius)))*(1 if radius>0 else -1)
    facing = -1 if face_away else 1
    bench(x+offset*nx,y+offset*ny,nx*facing,ny*facing,radius*facing)


BLOOMS = (
    (0xdd4651,0xff9761,0xffedde),
    (0x9768d7,0xd4b2ff,0xfff6e8),
    (0xffbc37,0xff8548,0xc74237),
    (0xee729e,0xffb1bf,0xfff5dc),
)


def flower(x,y,seed,palette):
    """Cupped petals, a pollen centre and two leaves on a slender stem."""
    angle = seed*2.4
    z = 13+2.6*cos(angle)
    size = 3.1+.5*sin(seed)
    color = palette[seed%3]
    # Crossed stem planes remain visible from the sides.
    for dx,dy in ((.32,0),(0,.32)):
        face(0x42733c,(x-dx,y-dy,5),(x+dx,y+dy,5),
             (x+dx,y+dy,z),(x-dx,y-dy,z))
    for side in (-1,1):
        dx,dy = side*cos(angle),side*sin(angle)
        def leaf(r,w):
            return x+dx*r-dy*w,y+dy*r+dx*w,6+.72*r
        face(0x63a84c if side>0 else 0x397446,
             leaf(0,0),leaf(2,-1.35),leaf(4.7,0),leaf(2,1.35))
    for j in range(6):
        a = angle+j*tau/6
        dx,dy = cos(a),sin(a)
        lift = .34+.22*sin(a+angle)
        def petal(r,w):
            return x+dx*r-dy*w,y+dy*r+dx*w,z+lift*r
        def blush(u,v,h):
            return tint(color,.71+.33*min(1,hypot(u-x,v-y)/size))
        face(blush,petal(.25,0),petal(size*.66,-1.22),
             petal(size,0),petal(size*.66,1.22))
    # A hexagonal centre takes two quads.
    rim = [(x+1.14*cos(tau*j/6),y+1.14*sin(tau*j/6),z+.52) for j in range(6)]
    pollen = 0x8b4b21 if color==0xffbc37 else 0xffd863
    face(pollen,*rim[:4])
    face(pollen,*rim[3:],rim[0])


def tussock(x,y,seed):
    """A fan of narrow leaves in two shades of sage."""
    for j in range(7):
        angle = seed+j*2.4
        dx,dy = cos(angle),sin(angle)
        h = 10+4*sin(3*angle)
        point = (x+4.6*dx,y+4.6*dy,h)
        face(0x95ad56 if j%2 else 0x517739,(x-dy,y+dx,5),
             (x+dy,y-dx,5),point,point)


def bed(x, y, width=64):
    solid_box(x,y,width,23)
    seed = int(x*3+y*7)%101
    palette = BLOOMS[seed%len(BLOOMS)]
    box(x,y,0,width,23,5,0xba7655 if seed%2 else STONE)
    tile(x,y,width-5,18,0x427644 if distant else 0x514537,5)
    if distant:
        return
    for dy in (-10,10):
        box(x,y+dy,5,width,3,1.3,CREAM)
    # Keep taller shrubs behind a staggered front row of flowers.
    for j in range(3):
        u = x+(j-1)*width*.31
        if (seed+j)%3==0:
            tussock(u,y+4,seed)
        else:
            foliage(u,y+3,5,6.2,9+2*sin(seed+j),0x51824d,seed+j,
                    [(0,.68),(.58,1),(1,0)],6)
    for i in range(7):
        u = x+(i-3)*(width-10)/7
        flower(u,y-4+1.15*cos(i*2.4+seed),i+seed,palette)


def roof(x, y, z, w, d, color, rise):
    a,b,s,n = x-w/2,x+w/2,y-d/2,y+d/2
    # Close the eaves from below. Keep the ridge at its original height.
    lip = min(2,rise*.15)
    box(x,y,z,w,d,lip,color)
    z += lip
    rise -= lip
    l,r = (a+d*.32,y,z+rise),(b-d*.32,y,z+rise)
    face(color,(b,n,z),(a,n,z),l,r,.74)
    face(color,(a,n,z),(a,s,z),l,l,.84)
    face(color,(b,s,z),(b,n,z),r,r,.64)
    face(color,(a,s,z),(b,s,z),r,l)


def residence_front(x,y,w,d,levels,cap):
    # The long walls face the arrival walk, with a band of framed study windows.
    u = x-w/2 if x>0 else x+w/2
    side = -1 if x>0 else 1
    for floor in range(levels):
        z = 10+39*floor
        box(u+side*3,y,z,8,d,4,CREAM)
        for k in (-2,-1,0,1,2):
            v = y+k*45
            def panel(width,low,high,material):
                a,b = v-side*width/2,v+side*width/2
                face(material,(u,a,z+low),(u,b,z+low),(u,b,z+high),(u,a,z+high))
            def reflection(a,b,k,base=z):
                t = (k-base-10)/20
                return .16+.50*t,.28+.51*t,.38+.54*t
            panel(33,8,33,INK)
            panel(29,10,30,reflection)
            if not distant:
                panel(2,10,30,0x943b32 if x<0 else CREAM)
            panel(35,6,9,CREAM)
        if x > 0:
            v = y+(-45 if floor%2 else 45)
            box(u+side*8,v,z,16,84,4,cap)
            box(u+side*15,v,z+4,3,84,10,0x608690)
            box(u+side*15,v,z+14,4,86,2,CREAM)
        else:
            for dy in (-67,67):
                box(u+side*6,y+dy,z,11,5,39,0x713f32)
    for k in (-1,1):
        v = y+k*(d/2-9)
        box(u+side*8,v,0,17,15,130,cap)
        box(u+side*17,v,0,2,9,130,CREAM)


def panel(x,y,z,width,height,color):
    """South-facing trim or glazing flush with the facade."""
    l,r = x-width/2,x+width/2
    face(color,(l,y,z),(r,y,z),(r,y,z+height),(l,y,z+height))


def arch(x,y,z,width,rise,color):
    def rim(j):
        a = j*tau/20
        return x+width*.5*cos(a),y,z+rise*sin(a)
    for i in range(10):
        face(color,(x,y,z),rim(i),rim(i+1),(x,y,z))


def gable(x,y,z,width,depth,rise,wall,cap):
    l,r = x-width/2,x+width/2
    f,b = y-depth/2,y+depth/2
    apex,rear = (x,f,z+rise),(x,b,z+rise)
    face(wall,(l,f,z),(r,f,z),apex,apex)
    face(wall,(r,b,z),(l,b,z),rear,rear,.74)
    face(cap,(l,f,z),apex,rear,(l,b,z))
    face(cap,apex,(r,f,z),(r,b,z),rear,.7)
    face(cap,(l,f,z),(l,b,z),(r,b,z),(r,f,z),.7)


def roofline(name,spec,z,wall,cap,trim):
    """Keep the main silhouette in both the near and distant scene."""
    x,y,w,d = spec.x,spec.y,spec.width,spec.depth
    _,front = spec.entrance
    if name == "academic":
        roof(x,y,z,w+12,d+12,cap,25)
        for side in (-1,1):
            u = x+side*(w/2-43)
            box(u,front+37,z,86,84,17,wall)
            roof(u,front+37,z+17,96,94,cap,38)
            if not distant:
                for dx in (-21,0,21):
                    panel(u+dx,front-5,z+2,11,12,INK)
    elif name == "faculty":
        # Set-back glazed meeting room and planted terrace.
        box(x,y,z,w+6,d+6,5,cap)
        box(x-42,y+8,z+5,180,120,26,0x45667a)
        box(x-42,y+8,z+31,192,132,6,trim)
        if not distant:
            for dx in range(-126,44,21):
                panel(x+dx,y-52,z+8,4,23,trim)
            box(x+101,front+19,z+5,80,17,12,0x4e854f)
    elif name == "exam":
        # Barrel vault with skylight strips.
        f,b = front-5,y+d/2+5
        face(cap,(x-w/2-5,f,z),(x-w/2-5,b,z),(x+w/2+5,b,z),(x+w/2+5,f,z))
        def edge(i,v):
            a = tau*i/32
            return x+(w/2+5)*cos(a),v,z+52*sin(a)
        for i in range(16):
            color = 0x9cced8 if i in (4,7,8,11) else cap
            face(color,edge(i,f),edge(i,b),edge(i+1,b),edge(i+1,f),.78+.21*sin(i*tau/32))
            face(wall,(x,f,z),edge(i,f),edge(i+1,f),(x,f,z))
            face(wall,(x,b,z),edge(i+1,b),edge(i,b),(x,b,z),.75)
        arch(x,f,z,130,37,trim)
        arch(x,f,z,116,32,INK)
        for dx in (-40,-20,0,20,40):
            panel(x+dx,f,z,3,31*sqrt(1-(dx/58)**2),trim)
    elif name == "library":
        box(x,y,z,w+6,d+6,7,cap)
        gable(x,front+32,z+7,w+9,110,44,trim,cap)
        gable(x,front+31,z+9,w-34,110,35,cap,cap)
        for i,color in enumerate((0xef735b,0xffcd50,0x4cc9ad)):
            u = x+30*(i-1)
            box(u,y+46,z+7,27,70,12,color)
            if not distant:
                for dy in (21,71):
                    tile(u,y+dy,27,4,CREAM,z+19)
    elif name == "cafe":
        roof(x,y,z,w+16,d+16,cap,28)
        box(x+92,y+8,z,22,24,50,0x98523f)
        box(x+92,y+8,z+50,29,30,5,INK)
        gable(x,front+6,z,96,32,22,trim,cap)
    elif name == "cedar":
        roof(x,y,z,w+10,d+8,cap,22)
        for dx in (-66,66):
            gable(x+dx,y,z,109,d+16,50,wall,cap)
            if not distant:
                panel(x+dx,front-8,z+2,24,20,trim)
                panel(x+dx,front-8,z+4,18,16,INK)
                panel(x+dx,front-8,z+4,2,16,trim)
        box(x-78,y+68,z+22,17,19,46,0x944636)
    else:  # Maple Hall
        box(x,y,z,w+10,d+10,5,cap)
        box(x+32,y+20,z+5,w-96,d-74,28,wall)
        box(x+32,y+20,z+33,w-78,d-60,6,cap)
        panel(x+32,front+57,z+10,112,17,0x44637b)
        if not distant:
            for dx in range(-18,90,18):
                panel(x+dx,front+57,z+10,3,17,trim)


def front_window(name,x,y,z,trim,cap):
    """Layer frame and glass on the wall, preserving the projecting sill."""
    def glass(u,v,k):
        t = (k-z)/25
        return .17+.51*t,.31+.49*t,.42+.49*t
    if name == "library":
        arch(x,y,z+17,25,9,trim)
        arch(x,y,z+17,21,7,glass)
    width = {"cafe":31,"faculty":29,"exam":19}.get(name,24)
    h = 17 if name=="library" else 24
    panel(x,y,z,width,h,INK)
    panel(x,y,z+2,width-4,h-3,glass)
    if distant:
        return
    face(0xa3c1ce,(x-9,y,z+6),(x-9,y,z+3),(x+9,y,z+h-5),(x+9,y,z+h-2))
    panel(x,y,z+2,2,h-3,trim if name!="cafe" else cap)
    panel(x,y,z+h-6,width,2,cap)
    box(x,y-2,z-2,width+3,5,3,trim)
    if name=="cedar":
        for side in (-1,1):
            panel(x+side*14,y,z,4,h,cap)


def building(name, spec):
    x,y,w,d,levels = spec.x,spec.y,spec.width,spec.depth,spec.floors
    wall,cap,trim = PALETTES[name]
    _,front = spec.entrance
    height = 10+levels*39
    box(x,y,0,w+6,d+6,10,STONE)
    box(x,y,10,w,d,height-10,wall)
    box(x,y,height,w+12,d+12,6,trim)
    roofline(name,spec,height+6,wall,cap,trim)
    # Wing piers and recessed bands give each frontage a readable silhouette.
    # A dark plinth, bright lintels and repeated vertical trim unify the wings.
    box(x,front-2,9,w,4,7,cap)
    for side in (-1,1):
        u = x+side*(w/2-6)
        box(u,front-3,8,14,12,height-8,trim)
        box(u,front-10,10,7,3,height-12,cap)
        if name=="exam":
            box(x+side*53,front-18,8,14,34,height+13,cap)
            box(x+side*53,front-36,19,6,2,height-16,trim)
        if name=="faculty":
            for level in (1,2):
                u = x+side*84
                z = level*39+10
                box(u,front-14,z,108,29,4,CREAM)
                box(u,front-28,z+15,108,3,3,cap)
                for j in range(8):
                    box(u-49+j*14,front-28,z+4,2,2,12,cap)
    if name=="exam":
        box(x,front-24,height+3,132,48,10,trim)
        roof(x,front-24,height+13,138,52,cap,23)
    if name in ("cedar","maple"):
        residence_front(x,y,w,d,levels,cap)
    for floor in range(levels):
        z = 10+floor*39
        box(x,front-1,z,w,3,4,trim)
        for sign in (-1,1):
            bays = 5 if name=="academic" else 3
            for i in range(bays):
                u = x+sign*(44+i*(w/2-64)/(bays-1))
                front_window(name,u,front,z+9,trim,cap)
    # Repeat windows along both return walls and the rear facade.
    for floor in range(levels):
        z = 20+39*floor
        for side in (() if name in ("cedar","maple") else (-1,1)):
            u = x+side*w/2
            for offset in (-.32,0,.32):
                v = y+d*offset
                if distant:
                    a,b = v-side*14,v+side*14
                    face(INK,(u,a,z),(u,b,z),(u,b,z+22),(u,a,z+22))
                    a,b = v-side*11,v+side*11
                    face(GLASS,(u,a,z+3),(u,b,z+3),(u,b,z+19),(u,a,z+19))
                    continue
                box(u,v,z,4,28,22,INK)
                box(u+side*2,v,z+3,2,22,16,GLASS)
        for i in range(7):
            if distant:
                u,v = x+(i-3)*w/8,y+d/2
                for half,low,high,color in ((11.5,0,22,INK),(9,3,19,GLASS)):
                    face(color,(u+half,v,z+low),(u-half,v,z+low),
                         (u-half,v,z+high),(u+half,v,z+high))
                continue
            box(x+(i-3)*w/8,y+d/2,z,23,4,22,INK)
            box(x+(i-3)*w/8,y+d/2+2,z+3,18,2,16,GLASS)
    if name == "library":
        for dx in (-141,-86,-32,32,86,141):
            box(x+dx,front-10,8,10,16,height-8,trim)
        box(x,front-10,height-6,w,20,7,trim)
    if name == "academic":
        for side in (-1,1):
            for i in range(4):
                u = x+side*(65+i*43)
                box(u,front-6,9,7,11,height-8,trim)
                box(u,front-12,16,3,2,height-22,0xb66250)
            box(x+side*66,front-21,0,12,21,62,trim)
        box(x,front-18,58,156,41,7,cap)
        box(x,front-39,60,156,3,3,0xffc673)
        for dx in (-47,47):
            box(x+dx,front-21,56,24,9,2,0xfff9de)
    box(x,front-4,10,50,8,36,trim)
    for dx in (-10,10):
        box(x+dx,front-9,10,19,4,31,INK)
        box(x+dx,front-12,19,15,2,19,GLASS)
        box(x+dx*.35,front-14,20,2,2,9,0xf6b449)
    for i in range(3):
        box(x,front-16-i*8,0,64+6*i,8,10-i*3,CREAM)
    if name == "cafe":
        for i in range(15):
            u = x+(i-7)*19
            color = cap if i%2 else CREAM
            face(color,(u-9.5,front-35,38),(u+9.5,front-35,38),
                 (u+9.5,front,49),(u-9.5,front,49))
            face(color,(u-9.5,front,49),(u+9.5,front,49),
                 (u+9.5,front-35,38),(u-9.5,front-35,38),.65)
            box(u,front-34,33,19,3,5,color)
    else:
        box(x,front-16,44,66,31,6,cap)
    if name == "academic":
        box(x,front+31,50,60,65,113,wall)
        # Project the dial beyond the cornice and close its rim back to the tower.
        v,back = front-8,front-1.5
        for radius,color in ((23,INK),(20,CREAM)):
            for i in range(24):
                a,b = i*tau/48,(i+1)*tau/48
                left,right = x-radius*cos(a),x-radius*cos(b)
                h,k = radius*sin(a),radius*sin(b)
                face(color,(left,v,132-h),(right,v,132-k),
                     (right,v,132+k),(left,v,132+h))
                if color == INK:
                    face(INK,(left,v,132+h),(right,v,132+k),
                         (right,back,132+k),(left,back,132+h),.9)
                    face(INK,(left,v,132-h),(left,back,132-h),
                         (right,back,132-k),(right,v,132-k),.7)
        for i in range(12):
            a = i*tau/12
            u,z = x+16*cos(a),132+16*sin(a)
            panel(u,v,z-1,2,2,INK)
        panel(x,v,130,3,14,INK)
        panel(x+5,v,130,12,3,INK)
        roof(x,front+31,163,72,76,cap,31)
        box(x,front+31,194,3,3,34,INK)
        box(x+16,front+31,211,30,3,16,0xff5252)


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


def promenade(points, width, color):
    previous = None
    for step in range(8*(len(points)-1)+1):
        x,y,dx,dy,_ = path_sample(points,step/8)
        k = width/2
        left,right = (x-dy*k,y+dx*k,0),(x+dy*k,y-dx*k,0)
        if previous:
            face(color,*previous,right,left)
        if previous and color == PATH and not distant:
            # Narrow expansion joints across the paving.
            a,b = previous
            c = tuple(v+.018*(u-v) for u,v in zip(right,b))
            d = tuple(v+.018*(u-v) for u,v in zip(left,a))
            face(0xb4aa98,a,b,c,d)
        previous = left,right


def lawn(x,y,z):
    return tint(GRASS,.97+.065*sin(.017*x+.011*y)+.05*cos(.031*y-.01*x))


def tree_shadow(x,y,r):
    # Elliptic falloff in the same sun direction as the wall and leaf lighting.
    def shade(u,v,z):
        distance = hypot((u-x-.48*r)/(1.31*r),(v-y-.24*r)/r)
        strength = .52*max(0,1-distance**3)
        return tuple(c*(1-strength) for c in lawn(u,v,z))
    center = x+.48*r,y+.24*r,0
    for j in range(10):
        def edge(i):
            a = tau*i/10
            return center[0]+1.31*r*cos(a),center[1]+r*sin(a),0
        face(shade,center,edge(j),edge(j+1),center)


def grounds():
    tile(0,0,4500,4000,0x718e58)
    if distant:
        tile(0,0,2600,2100,GRASS)
    else:
        for x in range(-1200,1300,160):
            for y in range(-960,1050,160):
                tile(x,y,160,160,lawn)
    shadow_layer = len(geometry)
    # Place projected ground shadows under the paving so paths stay unobstructed.
    for spec in BUILDINGS.values():
        x,y = spec.x,spec.y
        reach = 18+spec.floors*13
        tile(x+reach/2,y+reach*.28,spec.width+reach,spec.depth+reach*.56,SHADE)
    # Winding routes meet at the fountain, plaza and building forecourts.
    for width,color in ((86,0xb78c79),(74,PATH)):
        for path in ROUTES:
            promenade(path,width,color)
    for spec in BUILDINGS.values():
        x,y = spec.entrance
        tile(x,y-48,spec.width+48,112,STONE)
        tile(x,y-48,spec.width+36,104,PATH)
        tile(x,y-7,spec.width+5,14,0x9e9482)
    for x,y,r in [(0,FOUNTAIN_Y,174),(0,-900,149),(0,326,123)]:
        ring(x,y,0,r,0,STONE,48)
        ring(x,y,0,r-9,0,PATH,48)
        ring(x,y,0,r-30,r-34,0xd19a70,48)
        for i in range(32):
            a = i*tau/32
            ring(x+(r-21)*cos(a),y+(r-21)*sin(a),0,5,0,0x955a49,4)
    ring(0,-900,0,86,78,0x28898c)
    for i in range(8):
        a = tau*i/8
        def tip(angle,r):
            return r*cos(angle),-900+r*sin(angle),0
        face(0xbd6246 if i%2 else 0x318d92,tip(a,72),tip(a+.39,21),
             tip(a,0),tip(a-.39,21))


    return shadow_layer


def lamp(x,y,banner=False):
    solid_box(x,y,11,11)
    if distant:
        box(x,y,0,4,4,68,INK)
        box(x,y,68,13,13,15,0xffefaa)
        return
    ring(x+4,y+3,0,8,0,0x625e4a,10)
    box(x,y,0,11,11,6,INK)
    taper(x,y,6,5,2.3,8,0x3f4c5d,8)
    taper(x,y,14,2.3,1.65,49,0x364458,8)
    taper(x,y,63,2,7.5,4,INK,8)
    box(x,y,67,15,15,1.5,INK)
    def lantern(u,v,k):
        glow = max(0,1-abs(k-75)/7)
        return 1,.79+.18*glow,.43+.38*glow
    box(x,y,68.5,11,11,13.5,lantern)
    for dx in (-5.5,5.5):
        for dy in (-5.5,5.5):
            box(x+dx,y+dy,68.5,1,1,13.5,INK)
    # The eave needs a downward-facing underside when seen from eye level.
    box(x,y,82,18,18,2,INK)
    roof(x,y,84,18,18,0x40516a,6)
    taper(x,y,90,1.6,.65,3,0xc69354,6)
    if banner:
        box(x+12,y,59,28,3,3,INK)
        box(x+14,y,27,20,2,32,0x236563)
        face(0xffcc54,(x+14,y-1,32),(x+22,y-1,43),
             (x+14,y-1,54),(x+6,y-1,43))


def cafe_terrace():
    tile(-825,-751,426,148,0xad8061)
    for i in range(12):
        tile(-825,-815+12*i,424,10,0xc89972)
    for x in (-982,-900,-750,-668):
        y = -746
        for side in (-1,1):
            # Angle the corner seat away from the terrace approach.
            angle = 1.24 if x == -982 and side < 0 else 0
            nx,ny = sin(angle),side*cos(angle)
            bench(x+nx*36,y+ny*36,nx,ny,36,40)
        taper(x,y,0,5,4,16,INK,6)
        solid_circle(x,y,22)
        taper(x,y,16,22,22,3,CREAM,10)
        box(x,y,19,3,3,39,WOOD)
        for j in range(10):
            def edge(k):
                return x+37*cos(tau*k/10),y+37*sin(tau*k/10),48
            a,b,c = edge(j),edge(j+1),(x,y,61)
            color = 0xb44736 if j%2 else CREAM
            face(color,a,b,c,c)
            face(color,b,a,c,c,.78)


LAKE_CENTER = (777,-46)
DECK_Y = -39
DECK_START = 515
DECK_PLANKS = 16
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


def lake_contact(x,y):
    """Return the closest shoreline point when the camera would enter water."""
    if DECK_START <= x <= DECK_END-CLEARANCE and abs(y-DECK_Y) <= 31-CLEARANCE:
        return None
    if abs(x-LAKE_CENTER[0])>235 or abs(y-LAKE_CENTER[1])>135:
        return None
    inside = False
    nearest = float("inf")
    # Odd ray crossings mean inside. Check edge distance for camera clearance too.
    for i,(bx,by,_) in enumerate(WATER_EDGE):
        ax,ay,_ = WATER_EDGE[i-1]
        dx,dy = bx-ax,by-ay
        if (ay>y)!=(by>y) and x < ax+(y-ay)*dx/dy:
            inside = not inside
        t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        px,py = ax+t*dx,ay+t*dy
        error = (x-px)**2+(y-py)**2
        if error < nearest:
            nearest,point = error,(px,py)
    if inside or nearest < CLEARANCE**2-1e-7:
        return point
    return None


def lake_step(x,y,u,v):
    contact = lake_contact(u,v)
    if contact is None:
        return u,v
    if DECK_START <= x <= DECK_END-CLEARANCE and abs(y-DECK_Y) <= 31-CLEARANCE:
        return min(u,DECK_END-CLEARANCE),v
    # Each substep is at most CLEARANCE, so the candidate can touch the
    # shore but cannot cross it from the outside. Retain tangential motion.
    nx,ny = u-contact[0],v-contact[1]
    length = hypot(nx,ny)
    if length < 1e-7:
        return x,y
    nx,ny = nx/length,ny/length
    return contact[0]+CLEARANCE*nx,contact[1]+CLEARANCE*ny


def shore_rock(x,y,seed):
    """Irregular rounded stone, contained in its collision footprint."""
    solid_circle(x,y,12)
    height = 8+3*sin(seed*2.3)
    angle = seed*2.4
    base = (0x968e82,0x778587,0xa19b90,0x837f7b)[seed%4]
    def stone(u,v,k):
        sun = .58+.46*k/height-.011*(u-x)-.009*(v-y)
        return tint(base,sun+.045*sin(.77*u+.34*v))
    def vertex(i,level):
        a = (i%count)*tau/count
        r,z = level
        radius = r*(10.6+cos(3*a+angle)+.35*sin(5*a-angle))
        u,v = radius*cos(a),radius*sin(a)*.82
        return (x+u*cos(angle)-v*sin(angle)+1.4*z,
                y+u*sin(angle)+v*cos(angle)-z,height*z)
    count = 6 if distant else 11
    profile = [(1,0),(.8,.63),(0,1)] if distant else [
        (.88,0),(1,.27),(.89,.61),(.62,.88),(.29,.98),(0,1)]
    for bottom,top in zip(profile,profile[1:]):
        for i in range(count):
            face(stone,vertex(i,bottom),vertex(i+1,bottom),
                 vertex(i+1,top),vertex(i,top))


def lake_surface():
    """Subdivide toward the shore, retaining the collision polygon exactly."""
    x,y = LAKE_CENTER
    for i,point in enumerate(BANK):
        face(0xb6a381,(x,y,0),BANK[i-1],point,(x,y,0))
    previous = [(x,y,0)]*len(WATER_EDGE)
    water = Water("lake")
    levels = 5 if distant else 10
    for level in range(1,levels+1):
        t = level/levels
        current = [(x+t*(u-x),y+t*(v-y),0) for u,v,_ in WATER_EDGE]
        for i,point in enumerate(current):
            face(water,previous[i-1],current[i-1],point,previous[i])
        previous = current
    # Broken, tapered streaks catch the light between broader wave crests.
    for i in range(0,38,3 if distant else 1):
        u,v = x+(i*67)%264-132,y+(i*41)%134-67
        w = 4+(i*13)%11
        if u-w-4 < DECK_END and abs(v-DECK_Y) < 35:
            continue
        face(Water("glint",i*2.4),(u-w,v,0),(u,v-.85,0),
             (u+w,v,0),(u,v+.85,0))


@lru_cache(maxsize=4096)
def lake_vertex(x,y):
    """Cache fixed distances and phases, including vertices split by the BSP."""
    u,v = x-LAKE_CENTER[0],y-LAKE_CENTER[1]
    index = int((atan2(v/.64,u/1.16)%tau)*len(WATER_EDGE)/tau)
    ax,ay,_ = WATER_EDGE[index%len(WATER_EDGE)]
    bx,by,_ = WATER_EDGE[(index+1)%len(WATER_EDGE)]
    distance = abs((x-ax)*(by-ay)-(y-ay)*(bx-ax))/hypot(bx-ax,by-ay)
    return min(1,distance/34),.054*u+.071*v,.131*v-.019*u


@lru_cache(maxsize=2048)
def lake_wave(x,y,seconds):
    depth,a,b = lake_vertex(x,y)
    wave = .64*sin(a-1.55*seconds)+.36*sin(b+2.05*seconds)
    crest = max(0,wave)**4
    return depth*wave, (.26-.15*depth+.27*crest,
                        .64-.20*depth+.22*crest+.05*wave,
                        .63-.10*depth+.23*crest+.06*wave)


def park():
    lake_surface()
    for i in range(DECK_PLANKS):
        box(DECK_START+i*10,DECK_Y,0,9,62,4,WOOD if i%2 else 0xd58b52)
    for u in (520,590,661):
        for v in (-69,-9):
            box(u,v,0,7,7,21,INK)
    promenade([(340,-10),(428,-39),(525,-39)],48,PATH)
    for v in (-69,-9):
        solid_box(590,v,150,7)
        box(590,v,21,148,5,4,WOOD)
    for u,v in ((555,69),(526,-138),(976,98),(1002,-132)):
        tree(u,v,False,1.65)
    for sample in (12,18,25,29):
        path_bench(8,sample,-1,face_away=True)
    for i in range(9):
        u,v = 657+i*28,68+13*sin(i)
        shore_rock(u,v,i)


def skyline():
    # Hazy overlapping ridges. Higher-frequency ripples break up straight edges.
    for layer in range(2):
        radius = 3920-1110*layer
        def ridge(t):
            z = (325-142*layer+84*sin(7*t+layer)+54*cos(13*t)
                 +18*sin(29*t+layer)+11*cos(43*t))
            return radius*cos(t),radius*sin(t),z
        def haze(x,y,z,base=(0xa4bbc0,0x79968a)[layer]):
            return tint(base,.95+.00022*z+.025*cos(x*.007+y*.003))
        for i in range(128):
            l,r = ridge(i*tau/128),ridge((i+1)*tau/128)
            face(haze,(*l[:2],-100),(*r[:2],-100),r,l)
    # The cloud banks sit on tangent planes with rounded, irregular outlines.
    def mist(x,y,z):
        return tint(0xfffdf8,min(1,.90+.00011*z))
    for i in range(11):
        a = i*tau/11
        x,y,z = 2970*cos(a),2970*sin(a),765+220*sin(7*a)
        def rim(j):
            t = tau*j/28
            u = 378*cos(t)
            v = (117+32*cos(7*t+i)+24*sin(5*t))*sin(t)
            return x-u*sin(a),y+u*cos(a),z+max(v,v*.36)
        for j in range(28):
            face(mist,(x,y,z),rim(j),rim(j+1),(x,y,z))


def draw_water(material,poly,seconds):
    """Animate only the water vertices after the static scene has been sorted."""
    phase = material.phase
    if material.kind in ("lake","glint"):
        glint = material.kind == "glint"
        drift = 4*sin(1.55*seconds+phase) if glint else 0
        shine = (.5+.5*cos(2.1*seconds+phase))**2 if glint else 0
        for x,y,_ in poly:
            x += drift
            y += .53*drift
            z,rgb = lake_wave(x,y,seconds)
            if glint:
                rgb = tuple(c+(.94-c)*shine for c in rgb)
            glColor3f(*rgb)
            glVertex3f(x,y,z)
    elif material.kind in ("ripple","foam","spray"):
        # Each stream has its own impact patch, inside the 60-unit pool.
        u,v = 51*cos(phase),FOUNTAIN_Y+51*sin(phase)
        cycle = (seconds*1.46+phase*2.73)%1
        if material.kind == "spray":
            # Stagger tiny ballistic splashes around the impact point.
            angle = material.direction
            t = (seconds*(2.7+.35*sin(angle))+phase+angle*.63)%1
            reach = 4.8*t
            dx,dy = reach*cos(angle),reach*sin(angle)
            dz = (3.8+1.6*cos(3*angle))*4*t*(1-t)
            size = min(1,10*t,10*(1-t))
            glColor3f(.82,.97,1)
            for x,y,z in poly:
                glVertex3f(x+dx,y+dy,14+(z-14)*size+dz)
            return
        if material.kind == "foam":
            scale = 1+.13*sin(seconds*12+phase)+.08*cos(seconds*17-phase)
            glColor3f(.74,.94,.96)
        else:
            scale = (2+6*cycle)/6
            brightness = sin(cycle*tau/2)**2
            glColor3f(.28+.43*brightness,.61+.31*brightness,.65+.31*brightness)
        for x,y,z in poly:
            glVertex3f(u+(x-u)*scale,v+(y-v)*scale,z)
    elif material.kind == "column":
        scale = 1+.16*sin(seconds*3.3)+.08*sin(seconds*6.6)
        for x,y,z in poly:
            gleam = .5+.5*sin(seconds*7-z*.3)
            glColor3f(.45+.35*gleam,.83+.15*gleam,.97)
            glVertex3f(x,y,52+(z-52)*scale)
    else:
        for x,y,z in poly:
            rgb,position = jet_sample(x,y,z,phase,seconds)
            glColor3f(*rgb)
            glVertex3f(*position)


def jet_sample(x,y,z,angle,seconds):
    """Sample pressure at launch time so waves travel with the stream."""
    dx,dy = cos(angle),sin(angle)
    t = max(0,min(1,(x*dx+(y-FOUNTAIN_Y)*dy)/51))
    launch = seconds-1.45*t
    pressure = 2.3*sin(3.1*launch+angle)+.9*sin(5.7*launch-angle)
    lift = pressure*4*t*(1-t)
    gleam = (.5+.5*cos(13*launch+angle+.6*sin(7*launch)))**3
    froth = t**6
    light = .32*gleam+.21*froth
    return (.36+light,.74+.47*light,.92+.15*light),(x,y,z+lift)


def impact(angle):
    x,y = 51*cos(angle),FOUNTAIN_Y+51*sin(angle)
    ring(x,y,14,6,5.35,Water("ripple",angle),12)
    ring(x,y,14,2.5,0,Water("foam",angle),8)
    for i in range(4):
        a = angle+i*tau/4
        u,v = x+1.3*cos(a),y+1.3*sin(a)
        drop = Water("spray",angle,a)
        for dx,dy in ((.38,0),(0,.38)):
            bottom,top = (u,v,14),(u,v,15.4)
            l,r = (u-dx,v-dy,14.55),(u+dx,v+dy,14.55)
            face(drop,bottom,r,top,l)
            face(drop,bottom,l,top,r)


def fountain():
    solid_circle(0,FOUNTAIN_Y,BASIN_RADIUS)
    for z,r in ((0,BASIN_RADIUS),(7,68)):
        taper(0,FOUNTAIN_Y,z,r,r,7,CREAM,16 if distant else 48)
    ring(0,FOUNTAIN_Y,14,60,0,0x489ca6)
    taper(0,FOUNTAIN_Y,14,17,9,27,STONE)
    taper(0,FOUNTAIN_Y,41,11,33,11,CREAM,12 if distant else 20)
    ring(0,FOUNTAIN_Y,52,29,0,0x68b2bb)
    taper(0,FOUNTAIN_Y,52,6,2,26,Water("column"),8)
    # Closed cross sections narrow as the falling water accelerates.
    segments = 6 if distant else 12
    for i in range(8):
        a = tau*i/8
        if not distant:
            impact(a)
        jet = Water("jet",a)
        dx,dy = cos(a),sin(a)
        previous = None
        for j in range(segments+1):
            t = j/segments
            radius = 1.55/(1+((88-278*t)/100)**2)**.25
            x,y,z = 51*t*dx,FOUNTAIN_Y+51*t*dy,65+88*t-139*t*t
            section = [(x-dy*r,y+dx*r,z+h) for r,h in
                       ((radius,0),(0,radius),(-radius,0),(0,-radius))]
            if previous:
                for k in range(4):
                    face(jet,previous[k-1],previous[k],section[k],section[k-1])
            previous = section


def sports_ground():
    x,y = FIELD
    tile(x,y,612,367,0xad6048)
    for i in range(10):
        tile(x+(i-4.5)*57,y,57,332,0x56884a if i%2 else 0x609350)
    white = 0xfffdf0
    tile(x,y,3,300,white)
    ring(x,y,0,53,50,white)
    ring(x,y,0,4,0,white)
    for side in (-1,1):
        tile(x,y+side*150,526,3,white)
        u = x+side*263
        tile(u,y,3,300,white)
        tile(u-side*69,y,3,154,white)
        for dy in (-77,77):
            tile(u-side*34,y+dy,70,3,white)
        for dy in (40,-40):
            solid_box(u+side*6.5,y+dy,17,4)
            box(u,y+dy,0,4,4,27,white)
            box(u+side*7,y+dy,0,16,3,3,white)
        box(u,y,27,4,84,4,white)


def fence(x,y,length):
    solid_box(x,y,length+4,5)
    for z in (5,15):
        box(x,y,z,length,3,3,CREAM)
    for i in range(0,length+1,20):
        box(x-length/2+i,y,0,4,5,21,WOOD)


# Five rows of three-bit strokes, drawn directly on the sign board.
GLYPHS = dict(D="65556",A="25755",B="65656",C="34443",E="74747",
              F="74744",G="34553",H="55755",I="72227",L="44447",
              M="57755",N="57555",O="25552",P="65644",R="65655",
              S="34216",T="72222",U="55557",V="55552",X="55255",
              Y="55222",**{" ":"00000"})


def sign(x,y,z,text,size):
    if distant:
        return
    width = (len(text)*4+3)*size
    box(x,y+1,z-size,width,2,7*size,INK)
    for i,ch in enumerate(text):
        for row,mask in enumerate(GLYPHS[ch]):
            bits = format(int(mask),"03b")
            for j in range(3):
                if bits[j]=="1" and (not j or bits[j-1]=="0"):
                    end = (bits+"0").index("0",j)
                    a = x-width/2+(2+i*4+j)*size
                    b = z+(4-row)*size
                    right = a+(end-j)*size
                    face(CREAM,(a,y,b),(right,y,b),(right,y,b+size),(a,y,b+size))


def gate_porch():
    depth = GATE_Y - PORCH_END
    center = PORCH_END + depth/2
    tile(0,center,2*PORCH_HALF,depth,STONE)
    for i in range(8):
        tile(0,PORCH_END+(i+.5)*depth/8,2*PORCH_HALF-12,depth/8-1,PATH)
    for side in (-1,1):
        x = side*PORCH_HALF
        box(x,center,0,6,depth,12,STONE)
        box(x,center,12,7,depth,3,CREAM)
        lamp(side*(PORCH_HALF+14),PORCH_END+22)
    box(0,PORCH_END,0,2*PORCH_HALF,6,12,STONE)
    box(0,PORCH_END,12,2*PORCH_HALF,7,3,CREAM)


def boundary():
    gate_porch()
    box(0,1040,0,2600,16,29,STONE)
    box(0,1040,29,2600,19,4,CREAM)
    for side in (-1,1):
        box(side*1290,0,0,16,2080,29,STONE)
        box(side*1290,0,29,19,2080,4,CREAM)
        box(side*685,-1040,0,1210,16,29,STONE)
        box(side*685,-1040,29,1210,19,4,CREAM)
        for i in range(11):
            x = side*(80+120*i)
            box(x,-1040,0,23,23,38,0xab6952)
            box(x,-1040,38,27,27,5,CREAM)
        x = side*80
        box(x,-1040,0,32,36,81,0x97503e)
        for z in (0,12,66,76):
            box(x,-1040,z,38,42,6,CREAM)
        lamp(side*121,-1077,True)
        bed(side*193,-1068,110)
    box(0,-1040,74,214,36,16,INK)
    roof(0,-1040,90,230,52,0x32636b,23)
    box(0,-1060,90,218,3,4,0xf9aa61)
    for side in (-1,1):
        box(side*80,-1059,7,21,3,56,INK)
        box(side*80,-1061,10,16,2,50,0x288384)
        box(side*80,-1063,17,4,2,36,0xffc760)
        box(side*44,-1040,72,24,9,2,0xfff5d8)
    sign(0,-1061,73,"UNIVERSITY",3.7)


def notice_board(x,y,label):
    solid_box(x,y-2,94,10)
    # Campus wayfinding in painted steel, with a cork strip of pinned flyers.
    for dx in (-43,43):
        box(x+dx,y,0,4,6,61,INK)
    box(x,y,18,94,5,41,INK)
    box(x,y-3,20,88,2,21,0xae7355)
    box(x,y-3,41,88,2,15,0x347c80)
    sign(x,y-5,44,label,1.75)
    for i,color in enumerate((0xffdfa2,0xffede1,0xff9483,0x97d6c7,0xfff5eb)):
        u = x-33+i*16
        z = 23+i%2*3
        box(u,y-5,z,12,1,13,color)
        box(u,y-6,z+8,8,1,2,INK)
        box(u,y-6,z+5,7,1,1,0x726261)
        box(u,y-6,z+12,2,1,2,0xbd3240)
    box(x,y,59,104,15,4,0x394051)
    box(x,y-8,60,104,2,2,0xffb855)


def rear_court():
    # Open-sided study pergolas flank the junction to the exam hall and pitch.
    ring(0,326,0,72,67,0x438484)
    ring(0,326,0,58,0,GRASS)
    tree(0,326,False,1.7)
    for side in (-1,1):
        x = side*343
        y = 332
        tile(x,y,177,92,PATH)
        for dx in (-73,0,73):
            for dy in (-32,32):
                solid_box(x+dx,y+dy,6,6)
                box(x+dx,y+dy,0,6,6,57,WOOD)
        for dy in (-32,32):
            box(x,y+dy,57,172,6,6,INK)
        for i in range(11):
            box(x-80+16*i,y,63,7,91,5,WOOD)
        for dx in (-37,37):
            bench(x+dx,y+15,0,1,100,44)


def draw_campus():
    if not distant:
        tree_sites.clear()
        prop_boxes.clear()
        prop_circles.clear()
        seat_arcs.clear()
    shadow_layer = grounds()
    cafe_terrace()
    park()
    sports_ground()
    for name,spec in BUILDINGS.items():
        building(name,spec)
        x,y = spec.entrance
        sign(x,y-36,44,"EXAM HALL" if name=="exam" else name.upper(),2.45)
        for side in (-1,1):
            bed(x+side*min(112,spec.width/2-39),y-43,76)
            lamp(x+side*76,y-82)
            if name!="cafe":
                box(x+side*30,y-27,8,6,7,36,CREAM)
    fountain()
    for side in (-1,1):
        for y in (-936,-744,-607,-472):
            lamp(side*65,y,True)
            tree(side*121,y+24,False,1.35)
            if y in (-744,-607):
                bed(side*105,y-32)
        for direction in (-1,1):
            nx,ny = side*.72,direction*sqrt(1-.72**2)
            bench(140*nx,FOUNTAIN_Y+140*ny,nx,ny,140,54)
            bed(side*189,FOUNTAIN_Y+direction*158)
        for i in range(10):
            tree(side*(1210+22*sin(i*3)),-858+i*189,i%3,1.3+.3*cos(i))
        for i in range(7):
            tree(side*(115+164*i),968+18*sin(i),True,1.45)
        for x,y in ((275,-438),(300,-193),(301,105),(180,387),(67,732)):
            tree(side*x,y,False,1.45)
        for y in (-77,69):
            lamp(side*420,y,True)

    for x,y in ((-1000,244),(-791,271),(-610,82),(-702,-334),
                (-926,-330),(-629,714),(-895,630),(568,-642),
                (953,-698),(748,-836),(365,750),(572,317)):
        tree(x,y,True,1.7)
        tree(x+57,y-34,False,1.36)
    for x,y in ((-606,322),(-469,408),(-233,449),(174,559),
                (441,367),(300,-379),(-454,-620),(-599,-517),(489,-723)):
        lamp(x,y,True)
    for route,sample,side in (
        (6,7,1),(6,11,1),(8,6,-1),(6,44,1),
        (7,32,-1),(7,36,-1),(7,42,-1),(9,9,1),
        (8,10,1),(4,33,-1),(5,6,-1),(5,12,1),(1,41,1),
    ):
        path_bench(route,sample,side)
    x,y = FIELD
    fence(x,y-205,520)
    for i in range(4):
        solid_box(x,y-243-19*i,356,20)
        box(x,y-243-19*i,0,356,20,9*(i+1),0x58607e)
        tile(x,y-243-19*i,356,16,CREAM if i%2 else 0xe97143,9*(i+1))
    rear_court()
    notice_board(-123,-838,"CAMPUS")
    notice_board(209,-412,"LIBRARY")
    notice_board(-217,210,"EXAM HALL")
    boundary()
    if not distant:
        first = len(geometry)
        for site in tree_sites:
            tree_shadow(*site)
        shadows = geometry[first:]
        del geometry[first:]
        geometry[shadow_layer:shadow_layer] = shadows


START = (0, PORCH_END+40, 0, 0)
cam_x, cam_y, heading, pitch = START
scene = None


SPEED = 156.0
SENSITIVITY = .13
vx = vy = 0.0
controls = None


def keyboard(key, x, y):
    global cam_x, cam_y, heading, pitch, vx, vy
    if key == b'\x1b':
        controls.release()
    elif key.lower() == b'r':
        cam_x, cam_y, heading, pitch = START
        vx = vy = 0.0
        glutPostRedisplay()


def mouse(button, state, x, y):
    if button == 0 and state == 0:
        controls.capture()


def perimeter_step(x, y, dx, dy):
    """Slide along the perimeter. Only the gate connects campus and porch."""
    inner = GATE_Y + GATE_DEPTH + CLEARANCE
    outer = GATE_Y - GATE_DEPTH - CLEARANCE
    opening = GATE_HALF - CLEARANCE
    if y >= inner:
        limit = 1282 - CLEARANCE
    elif y <= outer:
        limit = PORCH_HALF - 3 - CLEARANCE
    else:
        limit = opening
    x = max(-limit, min(limit, x+dx))
    low, high = PORCH_END + 3 + CLEARANCE, 1032 - CLEARANCE
    if abs(x) > opening:
        if y >= inner:
            low = inner
        else:
            high = outer
    return x, max(low, min(high, y+dy))


def building_bounds():
    """Solid exterior rectangles at eye level, including projecting door frames."""
    for name,b in BUILDINGS.items():
        x,front = b.entrance
        side = 17 if name in ("cedar","maple") else 4
        left,right = x-b.width/2-side, x+b.width/2+side
        base = {"library":18, "faculty":16}.get(name, 12)
        yield left, right, front-base, front+b.depth+4
        yield x-25, x+25, front-15, front
        if name != "cafe":
            for sign in (-1,1):
                u = x+sign*30
                yield u-3, u+3, front-31, front
                if name=="academic":
                    u = x+sign*66
                    yield u-6, u+6, front-32, front
                if name=="exam":
                    u = x+sign*53
                    yield u-7, u+7, front-37, front


def bounded_step(x, y, dx, dy):
    """Keep short steps clear of solids, sliding along walls and round edges."""
    distance = hypot(dx,dy)
    steps = max(1,ceil(distance/CLEARANCE))
    dx,dy = dx/steps,dy/steps
    # Filter once per move. Include space for clearance and sliding.
    reach = distance + CLEARANCE
    walls = [(l-CLEARANCE,r+CLEARANCE,f-CLEARANCE,b+CLEARANCE)
             for l,r,f,b in (*building_bounds(), *prop_boxes)
             if l-reach <= x <= r+reach and f-reach <= y <= b+reach]
    circles = [(u,v,r+CLEARANCE) for u,v,r in prop_circles
               if abs(x-u)<=reach+r and abs(y-v)<=reach+r]
    circles.extend((u,v,TRUNK_RADIUS+CLEARANCE) for u,v,_ in tree_sites
                   if abs(x-u)<=reach+TRUNK_RADIUS and abs(y-v)<=reach+TRUNK_RADIUS)
    seats = [arc for arc in seat_arcs
             if hypot(x-arc.x,y-arc.y) <= reach+arc.length/2+9]
    for _ in range(steps):
        u,v = perimeter_step(x,y,dx,dy)
        # Resolve axes separately so a blocked component cannot stop a slide.
        for left,right,front,back in walls:
            if front < y < back and left < u < right:
                u = left if x <= left else right
        for left,right,front,back in walls:
            if left < u < right and front < v < back:
                v = front if y <= front else back
        u,v = lake_step(x,y,u,v)
        obstacles = circles + [(*arc.nearest(u,v),8+CLEARANCE) for arc in seats]
        for cx,cy,radius in obstacles:
            a,b = u-cx,v-cy
            if a*a+b*b < radius*radius:
                length = hypot(a,b)
                if length:
                    u,v = cx+a*radius/length,cy+b*radius/length
                else:
                    u,v = x,y
        # Check again after sliding along rocks, seats or rails.
        if lake_contact(u,v) is not None:
            break
        if any(l<u<r and f<v<b for l,r,f,b in walls):
            break
        if any((u-cx)**2+(v-cy)**2 < r*r-1e-7 for cx,cy,r in circles):
            break
        if any(hypot(u-a,v-b) < 8+CLEARANCE-1e-7
               for seat in seats for a,b in [seat.nearest(u,v)]):
            break
        x,y = u,v
    return x,y


def advance(dt, dx, dy, forward, right):
    global cam_x, cam_y, heading, pitch, vx, vy
    heading = (heading + dx*SENSITIVITY) % 360
    pitch = max(-85,min(85,pitch-dy*SENSITIVITY))
    a = radians(heading)
    speed = SPEED / max(1,hypot(forward,right))
    tx = speed*(forward*sin(a)+right*cos(a))
    ty = speed*(forward*cos(a)-right*sin(a))
    # Integrate exponential acceleration exactly over the frame interval.
    rate = 19 if forward or right else 26
    blend = 1-exp(-rate*dt)
    step_x = tx*dt + (vx-tx)*blend/rate
    step_y = ty*dt + (vy-ty)*blend/rate
    x,y = bounded_step(cam_x,cam_y,step_x,step_y)
    vx += (tx-vx)*blend
    vy += (ty-vy)*blend
    # Remove only the velocity into the obstacle, preserving lateral momentum.
    nx,ny = x-(cam_x+step_x),y-(cam_y+step_y)
    length = hypot(nx,ny)
    if length > 1e-8:
        nx,ny = nx/length,ny/length
        inward = min(0,vx*nx+vy*ny)
        vx -= inward*nx
        vy -= inward*ny
    cam_x,cam_y = x,y


last_frame = 0.0


def idle():
    global vx,vy
    if water_visible and perf_counter()-last_frame >= 1/30:
        glutPostRedisplay()
    sample = controls.poll()
    if sample is None:
        if controls.center is None:
            vx = vy = 0.0
        return
    dt,dx,dy,forward,right = sample
    if dx or dy or forward or right or hypot(vx,vy) > .01:
        advance(*sample)
        glutPostRedisplay()


@lru_cache(maxsize=1)
def visible_faces(eye,a,p):
    # Stationary views only need new water vertices, not another BSP traversal.
    planes = visibility.frustum(eye,a,p)
    ordered = []
    visibility.paint(horizon,eye,ordered,planes)
    # The two solid stretches of wall hide much of the campus from the porch.
    walls = ()
    if eye[1]<GATE_Y-8:
        walls = ((685*side,GATE_Y,1210,16,29) for side in (-1,1))
    visibility.paint_cells(scene,eye,ordered,planes,BUILDINGS.values(),walls=walls)
    return ordered


def display():
    global water_time,last_frame,water_visible
    water_visible = False
    last_frame = perf_counter()
    water_time = last_frame
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0,0,1000,800)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(visibility.VERTICAL_FOV,1.25,0.5,6000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    eye = cam_x,cam_y,EYE_HEIGHT
    a,p = radians(heading),radians(pitch)
    glBegin(GL_QUADS)
    # Fill the viewport before applying the world camera.
    for j in range(14):
        low,high = (j-7)*.1,(j-6)*.1
        for u,v in ((-1,low),(1,low),(1,high),(-1,high)):
            elevation = max(0,sin(p)+v*cos(p))
            t = 1-exp(-2.4*elevation)
            glColor3f(1-.59*t,.87-.21*t,.79+.12*t)
            glVertex3f(u,v,-1)
    glEnd()
    gluLookAt(*eye,cam_x+sin(a)*cos(p),cam_y+cos(a)*cos(p),EYE_HEIGHT+sin(p),0,0,1)
    glBegin(GL_QUADS)
    render_faces(visible_faces(eye,a,p))
    glEnd()
    glutSwapBuffers()


def can_face_camera(item):
    # A level walking camera can never see the back of an opaque floor or roof.
    # Animated water can cross eye height and must keep all its resting geometry.
    (a,b,c,d),material,_ = item
    return a!=0 or b!=0 or c*EYE_HEIGHT+d>=0 or isinstance(material,Water)


def prepare_map():
    global distant
    draw_campus()
    ground, objects = [], []
    for item in geometry:
        if all(v[2]==0 for v in item[2]):
            if item[0][2] > 0:
                ground.append(item)
        elif can_face_camera(item):
            objects.append(item)
    geometry.clear()
    distant = True
    draw_campus()
    distant = False
    simple = [item for item in geometry if can_face_camera(item) and any(v[2]!=0 for v in item[2])]
    far_ground = [item for item in geometry if item[0][2]>0 and all(v[2]==0 for v in item[2])]
    geometry.clear()
    return ((visibility.cells(ground,ground=True),visibility.cells(far_ground,ground=True)),
            (visibility.cells(objects),visibility.cells(simple)))


def main():
    global scene, controls, horizon
    skyline()
    horizon = visibility.build(geometry)
    geometry.clear()
    scene = prepare_map()
    visible_faces.cache_clear()
    visibility.packed.cache_clear()
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000,800)
    glutCreateWindow(b"Probation | Click to look | Esc to release")
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    controls = Controls()
    glutMouseFunc(mouse)
    glutIdleFunc(idle)
    try:
        glutMainLoop()
    finally:
        controls.release()


if __name__ == "__main__":
    main()



